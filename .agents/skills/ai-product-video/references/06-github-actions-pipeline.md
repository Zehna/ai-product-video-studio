# Stage 6 — Fast Sharded GitHub Actions Render Pipeline

## Why This Pipeline Is Fast
1. **Zero Heavy Bundler**: Renders `templates/product_showcase.html` directly via headless Chromium (`puppeteer`) -> FFmpeg `image2pipe`, skipping webpack/Vite/Remotion bundle overhead.
2. **Parallel Matrix Sharding**: Splits the timeline into `4` (up to `8`) parallel `ubuntu-latest` runners via `render-product-fast.yml` (`~10–15s` render per shard for a 15–20s 30fps vertical ad).
3. **Smart Multi-Layer Caching**:
   - Restores `.cache-vo` TTS clips by script hash.
   - Uses runner-installed `/usr/bin/google-chrome` when available (skips downloading 130MB headless Chrome!).
   - Caches `pip` & `npm` dependencies (`package-lock.json` / `requirements.txt`).
4. **Optional Pre-Baked GHCR Image**: Run `build-runner-image.yml` once to build `ghcr.io/<owner>/product-video-runner:latest` if even faster cold startup is needed.

## Workflows Included

| Workflow | Trigger | Purpose |
| :--- | :--- | :--- |
| `preflight-preview.yml` | Push / PR | `< 20s` validation of JSON, WPM, Safe Zone, syntax, and Prompt Pack export |
| `render-product-fast.yml` | Manual dispatch or push to `campaigns/` | Parallel 4-shard cloud render + Edge-TTS VO + `-14 LUFS` BGM/SFX + QA contact sheet |
| `ai-media-batch.yml` | Manual dispatch | Parallel shot-by-shot AI keyframe generation (`GEMINI_API_KEY`, idempotent skip-if-exists) |
| `build-runner-image.yml` | Manual dispatch / Docker edit | Builds slim GHCR container image |

## Operator Commands

```bash
# 1. Create a new campaign scaffold
python3 scripts/new_campaign.py --slug my-product --name "My Product"

# 2. Extract brand colors from product hero PNG
python3 scripts/extract_palette.py campaigns/my-product/assets/product_hero.png

# 3. Validate before pushing (WPM, safe zone, assets, prompts)
python3 scripts/preflight_product_video.py campaigns/my-product

# 4. Trigger fast 4-shard cloud render on GitHub
gh workflow run render-product-fast.yml -f campaign=my-product -f shards=4

# 5. Watch status & download final MP4 + qa_contact_sheet.png
gh run watch
gh run download --name product-video-my-product
```
