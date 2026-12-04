# Stage 4 — Script & Natural Copywriting (`03_script.md`)

## 1. WPM Budget (Strict Pacing Law)
Natural Indonesian & English ad narration sits at **120–145 words per minute (WPM)** (~2.0–2.4 words/sec):

| Target Video Length | Ideal Word Budget | Max Word Ceiling |
| :--- | :--- | :--- |
| **15 seconds** | 30–35 words | 40 words |
| **20 seconds** | 40–48 words | 54 words |
| **30 seconds** | 60–70 words | 80 words |

`scripts/preflight_product_video.py` enforces per-shot WPM (`<= 152` target, `> 185` hard error).

## 2. Anti-AI-Slop Copywriting Rules
AI models default to stiff brochure language. Replace clichés immediately:
- **BAD (Brochure/AI)**: *"Temukan solusi revolusioner untuk pengalaman ngopi terbaik abad ini. Jangan lewatkan kesempatan emas ini!"*
- **GOOD (Human Conversational)**: *"Masih deg-degan minum kopi jam dua siang? Coba seduhan dingin delapan belas jam yang lebih ramah di lambung."*

Guidelines:
1. Write like someone sending a voice note to a friend: short sentences (6–11 words).
2. Read numbers as spoken words inside `voText` when using Indonesian TTS (`"18 jam"` -> `"delapan belas jam"`, `"30%"` -> `"tiga puluh persen"`) so pronunciation is crisp.
3. Put visual shorthand (`"18H"`, `"30%"`, `"4.9★"`) in `headline`, `subline`, `badge`, and `features[]`—keep `voText` purely spoken!

## 3. Prosody Tags & Breath Rhythm
Use `prosody` per shot in `production.json`:
- `hook` / `curious`: slightly brighter pitch (`+2Hz` to `+3Hz`) to arrest attention.
- `narrative`: calm, grounded conversational pace (`-2%` rate).
- `proof`: confident steady emphasis (`+1Hz`).
- `cta`: upbeat decisive lift (`+3%` rate, `+2Hz`).

Use ellipses (`...`) or commas sparingly to give TTS natural phrasing pauses.
