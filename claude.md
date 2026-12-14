Here are my parameters for Stage 1, plus routing instructions so you maximize all four of my connected MCP tools (**NexLev**, **TubeLab**, **vidIQ**, and my **`youtube-mcp-server`** repo) without wasting credits or daily quota:

### 1. Stage 1 Parameters
* **Topics (Seed Ideas + Broad Data-Led Sweep):**
  * **Run both:** Evaluate my four seed concepts *and* run an unfiltered, broad discovery pass (`latest_discovered_faceless_niches` + high-outlier NexLev queries) so the data leads you to breakout niches I haven't thought of.
  * **My 4 Seed Concepts:**
    1. **Data-Driven Ancient Mysteries ("Measured Monoliths" angle):** Investigating ancient megaliths, sites, or timelines where primary geological, LIDAR, or archaeological measurements contradict the mainstream narrative.
    2. **Declassified UAP / FOIA Case Files:** *Unsolved Mysteries*-style investigative retellings of documented sightings, military encounters, and declassified government/FOIA records.
    3. **High-Retention Systems Explainers:** Visual breakdowns of hidden mechanics, complex supply chains, infrastructure, or overlooked geopolitical/historical events.
    4. **Obscure Pivotal Figures (Fern-style):** Narrative deep dives into unknown or forgotten individuals who quietly altered history, science, or global events.
* **On Camera:** **100% Faceless** (voiceover + archival visuals, declassified docs, maps, 2D motion graphics, or stock/B-roll).
* **Income Goal:** **AdSense RPM + Sponsorships** as a high-upside side project (prioritize evergreen browse/search longevity and active sponsor demand over low-RPM trend-chasing).
* **Output Cadence:** **1 long-form video per week** (solo creator workflow—filter out niches requiring heavy custom 3D animation or unsustainable 60+ hour production cycles per video).

---

### 2. Multi-Tool Orchestration & Credit Guardrails
Before running bulk queries, check auth status and credit/quota balances across all four tools:

* **Stage 1 — Broad Candidate Generation (NexLev + `youtube-mcp-server`):**
  * Use **NexLev** (`search_niche_finder_channels`, `latest_discovered_faceless_niches`, `faceless_outliers_videos`) to generate both seed-aligned and data-discovered faceless niche candidates.
  * Use **`youtube-mcp-server`** (`youtube_search_suggestions` — **0 quota cost**) to expand seed keywords into real viewer autocomplete queries.
  * Check **`youtube_auth_status`** and **`youtube_get_channel`** to inspect my existing channel (**Measured Monoliths**) and verify my 10,000-unit quota counter. **Do not burn quota on `youtube_search` (100 units/call)**—use NexLev/TubeLab/vidIQ for search.
* **Stage 2 & 3 — Demand, Saturation & Small-Channel Outliers (TubeLab + vidIQ):**
  * Narrow down to the **top 6–8 candidates** before spending paid credits.
  * Run **TubeLab** (`analyze_niche`, `search_outliers`) and **vidIQ** (`vidiq_keyword_research`, `vidiq_outliers`) to verify search volume, saturation/momentum, and whether new/small channels are breaking out.
* **Stage 4 — Monetization & Sponsor Verification (NexLev + TubeLab):**
  * Pull **NexLev** RPM/revenue estimates (`get_video_rpm`) and **TubeLab** active sponsors (`search_sponsors`) for the top 4–5 finalists.
* **Stage 5 — Outlier Script & Comment Teardown (`youtube-mcp-server` + BuzzSearch):**
  * For the top 3 finalist niches, take the highest-performing outlier video IDs and use **`youtube-mcp-server`** (`youtube_get_video`, `youtube_get_transcript`, `youtube_list_comments` — 1 unit each) alongside **BuzzSearch** to extract hook structure, pacing, average runtime, and recurring viewer requests/gaps.
* **Stage 6 — Final Decision & Post-Launch Automation Plan:**
  * Save the top finalists to my **NexLev swipefile**.
  * Write the complete Stage 1–6 scoring matrix, Top 3 Niche Blueprints (data case, 1/week production workflow, 3 validated pilot title/thumbnail concepts, red flags), and a post-launch weekly workflow mapping out how we will use **`youtube-mcp-server`** (`youtube_upload_video`, `youtube_set_thumbnail`, `youtube_analytics_retention`, `youtube_analytics_day_of_week`) to `niche_research_report.md` in my current working directory.
  * Summarize the top winners and exact credit/quota usage in chat.
