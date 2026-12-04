#!/usr/bin/env python3
"""
Scaffold a new product video campaign folder with all 5 research/storyboard/prompt artifacts.
Usage:
  python3 scripts/new_campaign.py --slug "serum-vitc-glow" --name "GlowLab Vitamin C Serum" --mode motion-showcase
"""
import argparse
import json
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="Scaffold a new AI Product Video campaign")
    parser.add_argument("--slug", required=True, help="URL-safe folder slug (e.g. kopi-senja-coldbrew)")
    parser.add_argument("--name", required=True, help="Product display name")
    parser.add_argument("--mode", default="motion-showcase", choices=["motion-showcase", "hybrid-ai-broll", "ai-ugc-stitch"])
    parser.add_argument("--aspect", default="9:16", choices=["9:16", "16:9", "1:1"])
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    cdir = repo_root / "campaigns" / args.slug
    (cdir / "assets").mkdir(parents=True, exist_ok=True)

    dims = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080)}[args.aspect]

    (cdir / "01_research.md").write_text(
        f"""# 01 — Riset Produk & Audiens: {args.name}

## 1. Profil Produk
- **Nama Produk**: {args.name}
- **Kategori**: [Skincare / F&B / SaaS / Gadget / Fashion]
- **Harga & Promo**: [Isi harga normal & penawaran]
- **Core USP (1 kalimat)**: [Manfaat utama paling membedakan]

## 2. Target Audiens & Review Mining
- **Buyer Persona**: [Usia, keseharian, kebiasaan scroll]
- **Top 3 Pain Points (Bahasa Pelanggan Asli)**:
  1. [Keluhan utama #1]
  2. [Keluhan utama #2]
  3. [Keraguan/keberatan sebelum beli]
- **Bukti Sosial / Proof Points**: [Angka terjual, rating, hasil uji, testimoni]

## 3. Website vs Social Voice Gap
- **Bahasa Resmi Brand**: [Formal/teknis]
- **Kalibrasi Naskah Video**: [Conversational, jujur, tidak terdengar seperti brosur]
""",
        encoding="utf-8",
    )

    (cdir / "02_brainstorm.md").write_text(
        f"""# 02 — Brainstorming Konsep & Hook: {args.name}

## 3 Variasi Hook (0–3 Detik)
- **Hook A (Pattern Interrupt)**: "..."
- **Hook B (POV / Relatable)**: "..."
- **Hook C (Result-First / Bold Claim)**: "..."

## Format Terpilih
- **Track**: `{args.mode}` (`{args.aspect}`)
- **Struktur Narasi**: Hook -> Problem/Agitate -> Product Reveal/Demo -> Proof -> CTA
""",
        encoding="utf-8",
    )

    (cdir / "03_script.md").write_text(
        f"""# 03 — Draft Naskah & Voiceover: {args.name}

Target durasi: **15 detik** (~32–36 kata @ ~132 WPM agar natural dan tidak terburu-buru).

| Beat | Waktu | Visual | Naskah VO (Natural) | On-Screen Safe-Zone Text |
| :--- | :--- | :--- | :--- | :--- |
| 1. Hook | 0.0–3.0s | Close-up hero produk | ... | ... |
| 2. Problem | 3.0–6.5s | Kontras masalah harian | ... | ... |
| 3. Reveal/Demo | 6.5–11.5s | Fitur utama & tekstur | ... | ... |
| 4. Proof & CTA | 11.5–15.0s | Rating + badge promo | ... | ... |
""",
        encoding="utf-8",
    )

    prompts_json = {
        "product_anchor": {
            "name": args.name,
            "shape_silhouette": "[Exact packaging shape, dimensions relative to hand]",
            "materials": "[Matte/glossy/glass/brushed aluminum]",
            "color_palette": "[Primary brand hex, label background, cap color]",
            "exact_label_text": args.name.upper(),
            "negative_prompt": "warped label text, misspelled brand name, melted packaging, extra fingers, plastic CGI skin, ring light glare, watermark",
        },
        "shots": [
            {
                "shot_id": "shot_01_hook",
                "role": "hook",
                "first_frame_prompt": f"Raw handheld iPhone 15 Pro close-up photo of {args.name} on natural wooden desk, morning window light, realistic texture, shallow depth of field.",
                "video_prompt": {
                    "seedance_2_0": f"Smooth macro push-in onto {args.name}, condensation glistening in warm morning sunlight, locked label geometry, 24fps commercial product reveal.",
                    "kling_3_0": f"Subtle handheld push-in toward {args.name}, warm window light shifting softly across packaging, keep exact label legible and stationary.",
                    "sora_2": f"Camera: handheld iPhone close-up.\nSubject: hand lifts {args.name} slightly into sunlight.\nAudio: crisp room tone, soft cap tap, no music.\nEnvironment: morning kitchen counter, natural clutter.",
                    "veo_3_1": f"Cinematic 9:16 macro tracking shot gliding around {args.name}, crisp specular highlights, authentic physical material reflections.",
                },
            }
        ],
    }
    (cdir / "04_prompts.json").write_text(json.dumps(prompts_json, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    production_json = {
        "campaign": args.slug,
        "title": f"{args.name} — Promo Video",
        "mode": args.mode,
        "aspect": args.aspect,
        "width": dims[0],
        "height": dims[1],
        "fps": 30,
        "voice": {"provider": "edge", "id": "id-ID-GadisNeural", "language": "id", "targetWpm": 132},
        "audio": {"mood": "warm-modern", "bpm": 116, "bgmGain": 0.20, "targetLufs": -14.0},
        "brand": {
            "name": args.name,
            "tagline": "Kualitas Premium • Teruji Nyata",
            "cta": "Pesan Sekarang • Link di Bio",
            "palette": {
                "bg": "#111318",
                "surface": "#1C212B",
                "primary": "#E07A3F",
                "accent": "#F4C95D",
                "text": "#F8FAFC",
                "muted": "#B8C1CE",
            },
        },
        "productAnchor": {
            "name": args.name,
            "invariants": ["Preserve exact packaging silhouette and front label text"],
            "negativePrompt": "warped text, distorted bottle, extra fingers, watermark",
        },
        "shots": [
            {
                "id": "shot_01_hook",
                "beat": "hook",
                "duration": 3.0,
                "layout": "hook-impact",
                "asset": "assets/product_hero.png",
                "headline": f"Kenapa semua orang pindah ke {args.name}?",
                "subline": "Buktikan bedanya dalam 15 detik",
                "badge": "PILIHAN FAVORIT",
                "voText": f"Penasaran kenapa banyak yang langsung cocok sama {args.name}?",
                "prosody": "curious",
                "sfx": "whoosh_impact",
                "motion": "zoom-in-punch",
            },
            {
                "id": "shot_02_problem",
                "beat": "problem",
                "duration": 4.0,
                "layout": "problem-split",
                "asset": "assets/product_hero.png",
                "headline": "Produk lama ribet & hasilnya tanggung?",
                "subline": "Saatnya upgrade ke formula yang lebih simpel",
                "badge": "MASALAH UMUM",
                "voText": "Daripada buang waktu coba produk yang hasilnya gitu-gitu aja,",
                "prosody": "narrative",
                "sfx": "ui_pop",
                "motion": "slide-up",
            },
            {
                "id": "shot_03_reveal",
                "beat": "reveal",
                "duration": 4.5,
                "layout": "feature-callout",
                "asset": "assets/product_hero.png",
                "headline": "Praktis, cepat meresap, aman tiap hari",
                "subline": "3 keunggulan utama dalam satu genggaman",
                "badge": "3X LEBIH EFEKTIF",
                "features": ["Bahan Pilihan Teruji", "Nyaman Dipakai Harian", "Hasil Konsisten"],
                "voText": f"{args.name} diracik praktis supaya hasilnya langsung terasa tiap hari.",
                "prosody": "narrative",
                "sfx": "whoosh_soft",
                "motion": "orbit-float",
            },
            {
                "id": "shot_04_cta",
                "beat": "cta",
                "duration": 3.5,
                "layout": "cta-offer",
                "asset": "assets/product_hero.png",
                "headline": f"Ambil {args.name} Hari Ini",
                "subline": "Stok promo terbatas • Garansi puas",
                "badge": "DISKON HARI INI",
                "voText": "Cek keranjang sekarang mumpung promonya masih jalan!",
                "prosody": "cta",
                "sfx": "chime_resolve",
                "motion": "hero-lock",
            },
        ],
    }
    (cdir / "production.json").write_text(json.dumps(production_json, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Scaffolded campaign: {cdir}")


if __name__ == "__main__":
    main()
