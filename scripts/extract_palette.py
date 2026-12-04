#!/usr/bin/env python3
"""
Extract a balanced 60-30-10 brand palette from a product image or logo.
Inspired by color extraction pipelines in code-driven video generators.
"""
import argparse
import colorsys
import json
from pathlib import Path
from PIL import Image


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return "#{:02X}{:02X}{:02X}".format(*[max(0, min(255, int(c))) for c in rgb])


def luminance(rgb: tuple[int, int, int]) -> float:
    r, g, b = [c / 255.0 for c in rgb]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def saturation(rgb: tuple[int, int, int]) -> float:
    r, g, b = [c / 255.0 for c in rgb]
    return colorsys.rgb_to_hls(r, g, b)[2]


def extract_palette(image_path: Path, dark_mode: bool = True) -> dict[str, str]:
    img = Image.open(image_path).convert("RGBA")
    img.thumbnail((160, 160))

    # Ignore fully/mostly transparent pixels so studio cutout PNGs extract product hues, not alpha black
    raw_pixels = img.get_flattened_data() if hasattr(img, "get_flattened_data") else img.getdata()
    opaque_pixels = [
        (r, g, b)
        for (r, g, b, a) in raw_pixels
        if a > 180 and not (r > 246 and g > 246 and b > 246)
    ]
    if not opaque_pixels:
        return {
            "bg": "#111318" if dark_mode else "#F7F5F0",
            "surface": "#1D212B" if dark_mode else "#FFFFFF",
            "primary": "#FF6B35",
            "accent": "#FFD166",
            "text": "#F8FAFC" if dark_mode else "#111827",
            "muted": "#A0AEC0" if dark_mode else "#4B5563",
        }

    # Quantize via Pillow adaptive palette on reconstructed strip
    strip = Image.new("RGB", (len(opaque_pixels), 1))
    strip.putdata(opaque_pixels)
    quant = strip.quantize(colors=8, method=Image.Quantize.MEDIANCUT).convert("RGB")
    colors = sorted(quant.getcolors(maxcolors=64) or [], key=lambda x: x[0], reverse=True)
    candidates = [rgb for _, rgb in colors]

    # Pick most vibrant color for primary, second vibrant or lighter complementary for accent
    vibrant = sorted(
        candidates,
        key=lambda c: saturation(c) * (1.0 - abs(luminance(c) - 0.5)),
        reverse=True,
    )
    primary = vibrant[0]
    accent_candidates = [c for c in vibrant[1:] if c != primary]
    if accent_candidates:
        accent = accent_candidates[0]
    else:
        h, l, s = colorsys.rgb_to_hls(*(c / 255.0 for c in primary))
        r, g, b = colorsys.hls_to_rgb((h + 0.08) % 1.0, min(0.75, l + 0.16), min(1.0, s + 0.1))
        accent = (int(r * 255), int(g * 255), int(b * 255))

    # Build cohesive dark/light surface anchored around primary hue
    ph, _, ps = colorsys.rgb_to_hls(*(c / 255.0 for c in primary))
    if dark_mode:
        # Ensure primary & accent maintain crisp legibility against dark background
        pr, pg, pb = colorsys.hls_to_rgb(ph, max(0.45, colorsys.rgb_to_hls(*(c / 255.0 for c in primary))[1]), max(0.55, ps))
        primary = (int(pr * 255), int(pg * 255), int(pb * 255))
        ah, al, asat = colorsys.rgb_to_hls(*(c / 255.0 for c in accent))
        ar, ag, ab = colorsys.hls_to_rgb((ah + 0.04) % 1.0, max(0.66, al), max(0.65, asat))
        accent = (int(ar * 255), int(ag * 255), int(ab * 255))
        bg_rgb = tuple(int(v * 255) for v in colorsys.hls_to_rgb(ph, 0.06, min(0.35, ps * 0.6)))
        surf_rgb = tuple(int(v * 255) for v in colorsys.hls_to_rgb(ph, 0.12, min(0.38, ps * 0.65)))
        text_hex = "#FFFDF9"
        muted_hex = "#CFC6BC"
    else:
        bg_rgb = tuple(int(v * 255) for v in colorsys.hls_to_rgb(ph, 0.96, min(0.25, ps * 0.4)))
        surf_rgb = (255, 255, 255)
        text_hex = "#141414"
        muted_hex = "#5A5A5A"

    return {
        "bg": rgb_to_hex(bg_rgb),
        "surface": rgb_to_hex(surf_rgb),
        "primary": rgb_to_hex(primary),
        "accent": rgb_to_hex(accent),
        "text": text_hex,
        "muted": muted_hex,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract product brand palette")
    parser.add_argument("image", type=Path, help="Path to product image or logo")
    parser.add_argument("--light", action="store_true", help="Generate light-theme surface colors")
    parser.add_argument("--out", type=Path, default=None, help="Optional JSON output path")
    args = parser.parse_args()

    palette = extract_palette(args.image, dark_mode=not args.light)
    out_str = json.dumps(palette, indent=2)
    if args.out:
        args.out.write_text(out_str + "\n", encoding="utf-8")
    print(out_str)


if __name__ == "__main__":
    main()
