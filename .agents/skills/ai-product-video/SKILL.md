---
name: ai-product-video
description: >-
  End-to-end AI Product Video & UGC Ad Production Skill covering product research,
  brainstorming & hook angles, beat-by-beat storyboard (`production.json`), natural
  Indonesian/English script copywriting (WPM-gated), anti-hallucination product detail
  prompts (Nano Banana / Imagen, Seedance 2.0, Sora 2, Kling 3, Veo 3.1, Wan 2.1),
  and fast sharded GitHub Actions cloud rendering. Activate whenever creating product
  promo videos, UGC ads, TikTok/Reels/Shorts product showcases, product video scripts,
  storyboards, or product image/video prompts.
---

# AI Product Video Studio — Master Pipeline

Use this skill to take any product (physical e-commerce, F&B, skincare, gadget, or SaaS/app) from raw idea/URL/photo to a validated creative pack and fast-rendered `9:16` / `16:9` / `1:1` video via GitHub Actions.

## Choose the Production Track First

| Track (`mode`) | Best For | Speed & Cost | Required Assets |
| :--- | :--- | :--- | :--- |
| **`motion-showcase`** (Default Fast) | Product promo, catalog showcase, offer ads, SaaS cards | **~45–90s** on GitHub Actions, **$0 API cost** | Product photo(s) or logo PNG |
| **`hybrid-ai-broll`** | Real product/UI captures + AI sensory B-roll + green-zone captions | Fast, low API cost | Real clips/photos + optional AI B-roll |
| **`ai-ugc-stitch`** | Full AI spokesperson A-roll + product B-roll ads | Depends on external video API | `04_prompts.json` + API secrets (`GEMINI_API_KEY` / `FAL_KEY` / `MUAPI_KEY`) |

---

## Mandatory 6-Stage Workflow

Do NOT jump straight to video generation or rendering. Build the campaign sequentially inside `campaigns/<slug>/` (scaffold instantly with `python3 scripts/new_campaign.py --slug <slug> --name "<Name>"`):

### Stage 1 — Product Research (`01_research.md`)
Read [references/01-product-research.md](./references/01-product-research.md).
- Extract Core USP, unique mechanism, price framing, and verified proof points.
- Perform review mining to capture real customer pain vocabulary.
- Calibrate the **Website-vs-Social Voice Gap** so scripts sound like a real human creator, not a corporate brochure.

### Stage 2 — Brainstorming & Hook Angles (`02_brainstorm.md`)
Read [references/02-brainstorming-hooks.md](./references/02-brainstorming-hooks.md).
- Pick the narrative structure (`PAS`, `Feature Cascade`, `Before/After`, `Social Proof Stack`, `Product 360 Hero`, or `SaaS Speedrun`).
- Draft **at least 3 distinct 0–3s hook variations** (Pattern Interrupt, Pain Question, POV, Bold Stat/Claim) with matching opening emotion or visual hook.

### Stage 3 — Storyboard & Rhythm Sheet (`production.json`)
Read [references/03-storyboard-rhythm.md](./references/03-storyboard-rhythm.md).
- Segment into discrete beats (`hook` <= 3.5s, `problem`, `reveal`, `proof`, `cta`).
- Enforce **TikTok/Reels/Shorts Green Zone**: keep all headlines & captions inside `X: 60–960px, Y: 210–1480px` on `1080x1920`.
- Extract brand palette from product hero image via `python3 scripts/extract_palette.py <image>`.

### Stage 4 — Script & Copywriting (`03_script.md` -> `voText` in `production.json`)
Read [references/04-script-copywriting.md](./references/04-script-copywriting.md).
- Keep spoken pace between **120–145 WPM** (~30–36 words for a 15s ad; ~60–72 words for a 30s ad).
- Write natural conversational phrasing (Indonesian or English), strip AI clichés, and tag prosody (`curious`, `narrative`, `proof`, `cta`).

### Stage 5 — Product Detail Prompts (`04_prompts.json`)
Read [references/05-product-detail-prompts.md](./references/05-product-detail-prompts.md).
- Define **`product_anchor`** FIRST (exact silhouette, dimensions relative to hand, material finish, hex colors, **exact label text**, and strict `negative_prompt`) so AI models never warp labels or melt packaging.
- Write model-specific prompts for every generative shot:
  - **First-Frame Keyframe**: Nano Banana / Gemini Imagen / GPT Image / Flux (iPhone UGC realism OR commercial macro).
  - **Video Motion**: Tailored blocks for **Seedance 2.0**, **Sora 2**, **Kling 3.0**, **Veo 3.1**, and **Wan 2.1**.
- Rule for SaaS/Apps: NEVER let generative AI hallucinate UI screens—use real screen captures or HTML showcase cards.

### Stage 6 — Pre-Flight Gate & Fast Cloud Render (GitHub Actions)
Read [references/06-github-actions-pipeline.md](./references/06-github-actions-pipeline.md).
1. Always validate locally BEFORE pushing or spending credits:
   ```bash
   python3 scripts/preflight_product_video.py campaigns/<slug>
   python3 scripts/generate_ai_media.py campaigns/<slug> --provider prompt-only
   ```
2. Push to GitHub and trigger the parallel sharded render:
   ```bash
   gh workflow run render-product-fast.yml -f campaign=<slug> -f shards=4
   ```
3. Inspect `qa_contact_sheet.png` and `ffprobe` / `-14 LUFS` / `freezedetect` outputs from the workflow artifact before publishing.
