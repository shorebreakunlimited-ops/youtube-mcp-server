# Privacy Policy

_Last updated: 2026-12-13_

`youtube-studio-mcp` is open-source software that you run on your own computer. It is not a hosted service, and the developer operates no servers that receive your data.

## What the software accesses

When you authorize it with your Google account, the software can access, through the YouTube Data, YouTube Analytics and YouTube Reporting APIs, the data you grant it permission to use: your channel and video metadata, analytics and revenue reports, playlists, comments, captions, and (if you use the upload tools) videos you choose to upload.

## How data is used and stored

- Data is requested from Google only when you or your MCP client invoke a tool, and is returned to that MCP client on your machine.
- Your OAuth token is stored locally at `~/.youtube-mcp/token.json` (or your configured `YOUTUBE_MCP_CONFIG_DIR`) with owner-only permissions. Delete this file to remove local access.
- The developer does not collect, receive, store, sell, or share your data. Data returned by a tool is passed to whichever MCP client or AI assistant you have connected, and is then subject to that client's own privacy policy.
- The transcript tool may also fetch public caption data from YouTube directly.

## Google API Services User Data Policy

The use and transfer of information received from Google APIs adheres to the [Google API Services User Data Policy](https://developers.google.com/terms/api-services-user-data-policy), including the Limited Use requirements.

## Revoking access

Revoke access at any time at <https://myaccount.google.com/permissions>, and delete `~/.youtube-mcp/token.json`.

## Contact

Questions: open an issue at <https://github.com/shorebreakunlimited-ops/youtube-mcp-server/issues>.
