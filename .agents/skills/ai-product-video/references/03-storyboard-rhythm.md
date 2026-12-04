# Stage 3 — Storyboard, Rhythm & 9:16 Safe-Zone Contract (`production.json`)

The storyboard is encoded directly into `campaigns/<slug>/production.json` so automated preflight, TTS timing, HTML motion rendering, and FFmpeg assembly stay 100% locked.

## 1. Beat Segmentation Rules
- **15–18s Ad (Optimal TikTok/Reels Hook Test)**: 4 shots (~3.0s hook, ~4.0s problem, ~4.5–5.5s reveal/demo, ~3.5–4.0s proof/CTA).
- **25–35s Ad (Full Story/Demo)**: 6–7 shots (max 1–2 beats per shot so visual energy refreshes every ~3.5–5s).
- **Never rush**: If VO needs 4.8s, make the shot 4.8s—never cram 15 words into 3 seconds.

## 2. Universal 9:16 Green Zone (`1080x1920`)
TikTok, Instagram Reels, and YouTube Shorts cover the edges of vertical video with search bars, follow/like buttons, and description text:
- **Safe Horizontal Band**: `X: 60px – 960px` (keep right 120px clear for like/comment/share stack!).
- **Safe Vertical Band**: `Y: 210px – 1480px` (avoid top 210px search/notch and bottom 440px caption/nav area!).
- **Typography Rules**:
  - Headlines: upper-middle safe band (`Y ~ 310–520px`), max 8–10 words.
  - Karaoke Captions: lower safe band (`Y ~ 1220–1440px`), max 5–6 words per chunk, max 2–3 lines, high-contrast pill box or dark outline.

## 3. Cut & B-Roll Choreography
- **Cut on Beat Boundaries**: Transition shots between clauses/sentences, never mid-word.
- **A-Roll -> B-Roll Payoff**: If using AI UGC clips, let the face deliver the hook/setup, then hard-cut to product B-roll (`Kling 3` / real capture) while the continuous VO track runs smoothly underneath.
- **Motion Performs, Never Idles**: Avoid generic continuous floating wobble; give each shot one intentional kinetic move (`zoom-in-punch`, `slide-up`, `orbit-float`, `hero-lock`).
