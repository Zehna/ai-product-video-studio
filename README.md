# AI Product Video Studio

Studio produksi video AI & iklan produk otomatis (`9:16` / `16:9` / `1:1`) yang dirancang dari hasil riset ekosistem open-source video generator + pipeline **GitHub Actions paralel (sharded cloud render)** agar proses dari riset hingga video MP4 final berjalan **lancar, cepat (~45–90 detik di cloud), dan hemat kredit API**.

---

## Ringkasan Riset Repo & Alat Pembuat Video AI Produk

| Kategori | Repo / Alat | Keunggulan Utama | Catatan Praktis |
| :--- | :--- | :--- | :--- |
| **Open-Source UGC Ad SaaS** | [`Anil-matcha/Open-AI-UGC`](https://github.com/Anil-matcha/Open-AI-UGC) | Alternatif open-source Arcads/MakeUGC (Next.js + MUAPI, Veo 3.1, Seedance 2, Grok Video) | Butuh API key berbayar eksternal untuk render video |
| **Agent Skill UGC Factory** | [`charlesdove977/UGC-Factory`](https://github.com/charlesdove977/UGC-Factory) | 15 style skill (incl. `09-product-360`, `07-ecommerce-ad`), Higgsfield Elements lock karakter & produk | Terikat ke ekosistem Higgsfield MCP |
| **Anti-Polish UGC Suite** | [`TheMattBerman/scrollclaw`](https://github.com/TheMattBerman/scrollclaw) | Pipeline riset brand, review mining, first-frame iPhone realism, A-roll Sora 2 + B-roll Kling 3, TikTok Green Zone | Butuh multi-provider keys (`FAL_KEY`, `REPLICATE_API_TOKEN`) |
| **Ad Framework Skill** | [`creatify-ai/video-ad-generator`](https://github.com/creatify-ai/video-ad-generator) | Creative brief, hook formulas, PAS/Feature Cascade/Before-After/Social Proof Stack | Cocok untuk fondasi copywriting & struktur iklan |
| **SaaS/App Promo Skill** | [`Xabilimon1/reeljet`](https://github.com/Xabilimon1/reeljet) | Gabungkan screen recording asli + palette extractor + idempotent B-roll + `-14 LUFS` FFmpeg | Membuktikan UI aplikasi harus pakai rekaman asli, bukan generasi video AI |
| **Mass Short Video** | `MoneyPrinterTurbo` / `ShortGPT` | Generasi otomatis narasi + stok video + subtitle untuk volume tinggi | Kurang menjaga konsistensi bentuk/label produk spesifik |
| **Foundation Open Models** | [`Wan-Video/Wan2.1`](https://github.com/Wan-Video/Wan2.1) / LTX / HunyuanVideo | Fisika material & cairan sangat realistis untuk B-roll lokal (ComfyUI / GPU) | Membutuhkan GPU VRAM besar jika dijalankan lokal |

**Keunggulan `ai-product-video-studio` ini**: menggabungkan metodologi terbaik dari semua repo di atas ke dalam **satu kontrak `production.json` + skill `ai-product-video` + GitHub Actions sharded renderer** yang bisa langsung jalan **gratis tanpa GPU lokal & tanpa wajib API video berbayar** (`motion-showcase`), sekaligus siap pakai untuk mode `hybrid-ai-broll` maupun `ai-ugc-stitch`.

---

## Mengapa GitHub Actions di Repo Ini Cepat & Lancar?

1. **Zero Heavy Bundler**: Tidak memakai `webpack`/`Remotion` bundle saat render mode `motion-showcase`—langsung menjalankan `templates/product_showcase.html` via headless Chromium + FFmpeg pipe.
2. **Parallel Matrix Sharding (`render-product-fast.yml`)**: Timeline dipecah otomatis ke `4` (hingga `8`) runner GitHub paralel secara bersamaan.
3. **Smart Runner Reuse & Multi-Layer Cache**:
   - Memakai `/usr/bin/google-chrome` bawaan runner `ubuntu-latest` jika tersedia (melewati unduhan browser ~130MB).
   - Cache `pip`, `npm`, dan `.cache-vo` TTS clips agar render ulang hanya butuh puluhan detik.
4. **Pre-Flight Gate (<1 detik)**: Mengecek WPM naskah (`120–152 WPM` ideal), batas aman Green-Zone 9:16, kelengkapan aset, dan *Product Anchor* sebelum membuang menit CI.
5. **Audio Broadcast `-14 LUFS` Otomatis**: Edge-TTS multi-prosodi + *word-level karaoke timings* + BGM/SFX NumPy ringan + *vocal-pocket ducking*.

---

## Quick Start

```bash
# 1. Buat kerangka campaign produk baru (riset, brainstorm, naskah, prompt detail, production.json)
python3 scripts/new_campaign.py --slug "serum-vitc" --name "GlowLab Serum Vit C"

# 2. (Opsional) Ekstrak palet warna harmonis dari foto produk
python3 scripts/extract_palette.py campaigns/serum-vitc/assets/product_hero.png

# 3. Validasi cepat sebelum push / render
python3 scripts/preflight_product_video.py campaigns/serum-vitc

# 4. Jalankan render paralel cepat di GitHub Actions
gh workflow run render-product-fast.yml -f campaign=serum-vitc -f shards=4

# 5. Pantau & unduh MP4 + qa_contact_sheet.png
gh run watch
gh run download --name product-video-serum-vitc
```

## Struktur Skill Terpasang (`ai-product-video`)

Skill tersedia di `.agents/skills/ai-product-video/` dan terpasang global untuk Antigravity / Agent CLI:
- `01-product-research.md`: Riset USP, *review mining*, dan *website-vs-social voice gap*.
- `02-brainstorming-hooks.md`: 6 format struktur iklan & formula hook 3 detik.
- `03-storyboard-rhythm.md`: Kontrak beat-by-beat & zona aman TikTok/Reels/Shorts (`Green Zone`).
- `04-script-copywriting.md`: Draf naskah natural berbatas WPM anti-klise AI.
- `05-product-detail-prompts.md`: *Product Visual Anchor* anti-halusinasi + template prompt untuk Nano Banana/Imagen, Seedance 2.0, Sora 2, Kling 3, Veo 3.1, & Wan 2.1.
- `06-github-actions-pipeline.md`: Panduan operasional render cepat GitHub Actions.
