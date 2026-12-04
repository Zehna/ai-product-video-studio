#!/usr/bin/env python3
"""
Generate high-res studio product mockup PNGs for zero-dependency testing & sample campaigns.
Creates crisp 3D-shaded amber cold-brew bottle & lifestyle iced pour visuals using Pillow.
"""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont


def _load_font(size: int, bold: bool = True):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
    ]
    for c in candidates:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def make_coldbrew_hero(out_path: Path) -> None:
    w, h = 900, 1200
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Soft studio floor shadow
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    sdraw.ellipse([240, 1020, 660, 1110], fill=(0, 0, 0, 150))
    shadow = shadow.filter(ImageFilter.GaussianBlur(24))
    img = Image.alpha_composite(img, shadow)
    draw = ImageDraw.Draw(img)

    # Bottle body (amber apothecary silhouette)
    bx0, by0, bx1, by1 = 270, 340, 630, 1055
    draw.rounded_rectangle([bx0, by0, bx1, by1], radius=68, fill=(102, 46, 14, 255))
    # Shoulder taper
    draw.polygon([(285, 390), (385, 225), (515, 225), (615, 390)], fill=(116, 54, 18, 255))
    # Neck
    draw.rectangle([385, 165, 515, 240], fill=(92, 40, 12, 255))
    # Matte black ribbed cap
    draw.rounded_rectangle([372, 105, 528, 175], radius=14, fill=(24, 24, 28, 255))
    for rx in range(384, 520, 14):
        draw.line([(rx, 112), (rx, 168)], fill=(48, 48, 54, 255), width=3)

    # Rich amber inner glow + glass specular stripe
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    gdraw.rounded_rectangle([305, 380, 420, 1020], radius=36, fill=(224, 138, 48, 130))
    gdraw.rounded_rectangle([320, 400, 346, 995], radius=12, fill=(255, 225, 175, 140))
    gdraw.rounded_rectangle([585, 410, 608, 1005], radius=10, fill=(255, 190, 110, 85))
    glow = glow.filter(ImageFilter.GaussianBlur(10))
    img = Image.alpha_composite(img, glow)
    draw = ImageDraw.Draw(img)

    # Minimalist cream paper label
    lx0, ly0, lx1, ly1 = 296, 495, 604, 895
    draw.rounded_rectangle([lx0, ly0, lx1, ly1], radius=16, fill=(247, 239, 226, 255), outline=(210, 182, 140, 255), width=3)
    draw.rectangle([lx0 + 18, ly0 + 18, lx1 - 18, ly1 - 18], outline=(165, 110, 52, 140), width=2)

    # Label typography
    f_brand = _load_font(44, bold=True)
    f_sub = _load_font(22, bold=True)
    f_sm = _load_font(18, bold=False)

    draw.text((450, 555), "EST. 2026 • GAYO", font=f_sm, fill=(135, 86, 42, 255), anchor="mm")
    draw.text((450, 625), "KOPI SENJA", font=f_brand, fill=(28, 19, 14, 255), anchor="mm")
    draw.line([(355, 665), (545, 665)], fill=(217, 130, 43, 255), width=3)
    draw.text((450, 705), "COLD BREW", font=f_sub, fill=(166, 82, 22, 255), anchor="mm")
    draw.text((450, 748), "18H SLOW STEEP", font=f_sm, fill=(85, 65, 50, 255), anchor="mm")
    draw.rounded_rectangle([355, 792, 545, 836], radius=18, fill=(28, 19, 14, 255))
    draw.text((450, 814), "AREN ORGANIK", font=f_sm, fill=(245, 196, 105, 255), anchor="mm")
    draw.text((450, 862), "250 ML • LOW ACID", font=f_sm, fill=(110, 85, 65, 255), anchor="mm")

    # Fresh condensation droplets
    drops = [(310, 425, 6), (590, 455, 7), (332, 945, 8), (565, 920, 6), (480, 355, 5), (415, 965, 7)]
    for dx, dy, dr in drops:
        draw.ellipse([dx - dr, dy - dr, dx + dr, dy + dr], fill=(255, 240, 210, 175), outline=(255, 255, 255, 210))

    img.save(out_path, "PNG")


def make_lifestyle_pour(out_path: Path) -> None:
    w, h = 900, 1200
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Frosted clear glass tumbler with iced coffee swirl
    draw.polygon([(270, 320), (630, 320), (575, 1020), (325, 1020)], fill=(240, 232, 220, 55), outline=(255, 245, 230, 150))
    # Dark cold brew liquid inside
    draw.polygon([(292, 470), (608, 470), (565, 995), (335, 995)], fill=(78, 35, 12, 240))
    # Caramel milk/oat cream swirl ribbon
    swirl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sw = ImageDraw.Draw(swirl)
    sw.pieslice([310, 430, 590, 690], start=10, end=190, fill=(242, 216, 180, 210))
    sw.ellipse([335, 560, 520, 740], fill=(215, 158, 92, 165))
    swirl = swirl.filter(ImageFilter.GaussianBlur(14))
    img = Image.alpha_composite(img, swirl)
    draw = ImageDraw.Draw(img)

    # Ice cubes
    for ix, iy in [(340, 430), (470, 415), (405, 505)]:
        draw.rounded_rectangle([ix, iy, ix + 115, iy + 95], radius=18, fill=(255, 250, 244, 155), outline=(255, 255, 255, 215), width=3)

    # Glass rim + highlight
    draw.ellipse([270, 295, 630, 345], outline=(255, 250, 240, 195), width=4)
    draw.line([(310, 380), (345, 960)], fill=(255, 255, 255, 120), width=8)
    img.save(out_path, "PNG")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    make_coldbrew_hero(args.out_dir / "product_hero.png")
    make_lifestyle_pour(args.out_dir / "product_lifestyle.png")
    print(f"Generated sample product assets in {args.out_dir}")


if __name__ == "__main__":
    main()
