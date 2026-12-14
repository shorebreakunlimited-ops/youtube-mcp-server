"""OAuth 2.0 authentication for YouTube APIs.

Users must provide their own client_secret.json from their Google Cloud project.
On first use, a browser-based OAuth consent flow runs and stores the token locally.
"""

import logging
import os
import sys
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# All scopes we need across all phases
SCOPES = [
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/youtube",
    "https://www.googleapis.com/auth/youtube.upload",
    # Required by the comment endpoints (commentThreads.list/insert,
    # comments.insert). Without it, youtube_list_comments / youtube_post_comment
    # / youtube_reply_to_comment fail with HTTP 403 insufficientPermissions.
    "https://www.googleapis.com/auth/youtube.force-ssl",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
    "https://www.googleapis.com/auth/yt-analytics-monetary.readonly",
]

DEFAULT_CONFIG_DIR = Path.home() / ".youtube-mcp"
TOKEN_FILE = "token.json"

# How long to wait for the user to finish the browser consent before giving up.
OAUTH_TIMEOUT_SECONDS = int(os.environ.get("YOUTUBE_MCP_OAUTH_TIMEOUT", "300"))

logger = logging.getLogger(__name__)


class AuthError(Exception):
    pass


class YouTubeAuth:
    """Manages OAuth 2.0 credentials and builds API service clients."""

    def __init__(
        self,
        client_secret_path: str | Path | None = None,
        config_dir: str | Path | None = None,
        api_key: str | None = None,
    ):
        self.config_dir = Path(config_dir) if config_dir else DEFAULT_CONFIG_DIR
        self.token_path = self.config_dir / TOKEN_FILE
        self._credentials: Credentials | None = None

        # Resolve client_secret.json path
        if client_secret_path:
            self.client_secret_path = Path(client_secret_path)
        else:
            env_path = os.environ.get("YOUTUBE_MCP_CLIENT_SECRET")
            if env_path:
                self.client_secret_path = Path(env_path)
            else:
                self.client_secret_path = self.config_dir / "client_secret.json"

        # API key fallback for public-only operations
        self.api_key = api_key or os.environ.get("YOUTUBE_API_KEY")

    def _load_token(self) -> Credentials | None:
        """Load saved credentials from token file."""
        if not self.token_path.exists():
            return None
        try:
            # Deliberately omit `scopes=SCOPES` here: passing a non-None
            # scopes argument makes from_authorized_user_info() ignore the
            # file's own "scopes" field entirely (it only falls back to the
            # file when scopes is None), which would make creds.scopes always
            # report today's SCOPES regardless of what was actually granted.
            creds = Credentials.from_authorized_user_file(str(self.token_path))
            return creds
        except Exception:
            return None

    def _save_token(self, creds: Credentials):
        """Save credentials to token file."""
        self.config_dir.mkdir(parents=True, exist_ok=True)
        # Create the file 0600 from the start: it holds a long-lived refresh token.
        fd = os.open(self.token_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as f:
            f.write(creds.to_json())
        try:
            os.chmod(self.token_path, 0o600)
        except OSError:
            pass

    @staticmethod
    def _has_required_scopes(creds: Credentials | None) -> bool:
        """Return True if the cached credential covers every scope in SCOPES.

        google-auth's `creds.valid` only reflects token expiry, not scope
        coverage. When SCOPES is expanded, a previously saved token still
        reports valid but will 403 on any newly-required API. We must detect
        the mismatch and drop back to the OAuth flow.
        """
        if creds is None:
            return False
        granted = set(creds.scopes or [])
        return set(SCOPES).issubset(granted)

    def _invalidate_token_file(self):
        """Remove stale token so a fresh OAuth flow can overwrite it."""
        try:
            self.token_path.unlink(missing_ok=True)
        except OSError:
            pass

    def authenticate(self) -> Credentials:
        """Get valid credentials, running OAuth flow if needed.

        Returns valid credentials. Raises AuthError if client_secret.json
        is missing or the flow fails.
        """
        creds = self._load_token()

        if creds and creds.valid and self._has_required_scopes(creds):
            self._credentials = creds
            return creds

        if creds and creds.expired and creds.refresh_token and self._has_required_scopes(creds):
            try:
                creds.refresh(Request())
                self._save_token(creds)
                self._credentials = creds
                return creds
            except Exception as e:
                # Typically invalid_grant: revoked, or the 7-day refresh-token
                # expiry Google applies to OAuth apps left in "Testing" status.
                logger.warning("Token refresh failed (%s); re-running OAuth flow.", e)

        # Either no token, expired without refresh, or scopes insufficient.
        # Drop the stale token so we do not keep reusing it.
        if creds is not None and not self._has_required_scopes(creds):
            self._invalidate_token_file()

        # Need to run the OAuth flow
        if not self.client_secret_path.exists():
            raise AuthError(
                f"client_secret.json not found at {self.client_secret_path}. "
                f"Download it from your Google Cloud Console "
                f"(APIs & Services > Credentials > OAuth 2.0 Client IDs) "
                f"and place it at this path, or set YOUTUBE_MCP_CLIENT_SECRET env var."
            )

        return self._run_oauth_flow()

    def _run_oauth_flow(self) -> Credentials:
        """Run the interactive browser consent flow and persist the token."""
        # Google may return a different scope set than requested (e.g. the user
        # unticks a box, or previously granted scopes are merged in). oauthlib
        # raises on any mismatch unless relaxed; our own _has_required_scopes
        # check still enforces what we actually need.
        os.environ.setdefault("OAUTHLIB_RELAX_TOKEN_SCOPE", "1")
        open_browser = os.environ.get("YOUTUBE_MCP_NO_BROWSER", "").lower() not in (
            "1",
            "true",
            "yes",
        )
        try:
            flow = InstalledAppFlow.from_client_secrets_file(
                str(self.client_secret_path), SCOPES
            )
            # NOTE: stdout is the MCP stdio transport. The library's default
            # prompt is print()ed to stdout and corrupts the JSON-RPC stream, so
            # disable it and log the URL to stderr instead.
            auth_url_holder: dict[str, str] = {}
            orig_authorization_url = flow.authorization_url

            def _authorization_url(*args, **kwargs):
                url, state = orig_authorization_url(*args, **kwargs)
                auth_url_holder["url"] = url
                print(
                    f"[youtube-mcp] Open this URL to authorize: {url}",
                    file=sys.stderr,
                    flush=True,
                )
                return url, state

            flow.authorization_url = _authorization_url  # type: ignore[method-assign]
            creds = flow.run_local_server(
                port=0,
                open_browser=open_browser,
                authorization_prompt_message="",
                success_message="Authentication complete. You can close this tab.",
                timeout_seconds=OAUTH_TIMEOUT_SECONDS,
                # Without consent + offline, Google often omits the refresh
                # token on re-authorization, forcing a new flow every hour.
                access_type="offline",
                prompt="consent",
            )
        except Exception as e:
            raise AuthError(f"OAuth flow failed: {e}") from e

        if not self._has_required_scopes(creds):
            missing = sorted(set(SCOPES) - set(creds.scopes or []))
            raise AuthError(
                "Authorization was granted without all required permissions. "
                f"Missing scopes: {', '.join(missing)}. Re-run youtube_auth and "
                "tick every permission box on the consent screen."
            )
        if not creds.refresh_token:
            logger.warning("Google returned no refresh token; re-auth will be needed on expiry.")
        self._save_token(creds)
        self._credentials = creds
        return creds

    @property
    def credentials(self) -> Credentials:
        """Get current credentials, authenticating if needed."""
        if self._credentials and self._credentials.valid:
            return self._credentials
        return self.authenticate()

    def build_youtube_service(self):
        """Build a YouTube Data API v3 service client."""
        return build("youtube", "v3", credentials=self.credentials)

    def build_youtube_analytics_service(self):
        """Build a YouTube Analytics API service client."""
        return build("youtubeAnalytics", "v2", credentials=self.credentials)

    def build_youtube_reporting_service(self):
        """Build a YouTube Reporting API service client."""
        return build("youtubereporting", "v1", credentials=self.credentials)

    def build_public_youtube_service(self):
        """Build a YouTube Data API client using API key only (public data)."""
        if not self.api_key:
            raise AuthError(
                "No API key available. Set YOUTUBE_API_KEY env var for public-only access."
            )
        return build("youtube", "v3", developerKey=self.api_key)

    def status(self) -> dict:
        """Return current auth status."""
        creds = self._load_token()
        if creds and creds.valid and not self._has_required_scopes(creds):
            return {
                "authenticated": False,
                "reason": "token is missing required scopes; run youtube_auth to re-authorize",
                "missing_scopes": sorted(set(SCOPES) - set(creds.scopes or [])),
                "token_path": str(self.token_path),
            }
        if creds and creds.valid:
            return {
                "authenticated": True,
                "scopes": creds.scopes or [],
                "token_path": str(self.token_path),
                "expired": False,
            }
        if creds and creds.expired and creds.refresh_token and self._has_required_scopes(creds):
            # Will be refreshed transparently on the next API call.
            return {
                "authenticated": True,
                "expired": True,
                "refreshable": True,
                "scopes": creds.scopes or [],
                "token_path": str(self.token_path),
            }
        if creds and creds.expired:
            return {
                "authenticated": False,
                "expired": True,
                "has_refresh_token": bool(creds.refresh_token),
                "token_path": str(self.token_path),
            }
        return {
            "authenticated": False,
            "token_exists": self.token_path.exists(),
            "client_secret_exists": self.client_secret_path.exists(),
            "client_secret_path": str(self.client_secret_path),
        }
