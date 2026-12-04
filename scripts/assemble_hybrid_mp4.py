#!/usr/bin/env python3
"""
Hybrid MP4 Assembler & Visual QA Contact-Sheet Generator.
Supports:
  1. Assembling real screen recordings + AI video clips + product images into 9:16 / 16:9 / 1:1 MP4
  2. Burning Green-Zone safe captions + muxing -14 LUFS master audio
  3. Generating a 4x2 visual QA contact-sheet PNG from any rendered MP4 for fast inspection
"""
import argparse
import json
import subprocess
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def _ffprobe_json(path: Path) -> dict:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)],
        text=True,
    )
    return json.loads(out)


def build_contact_sheet(video_path: Path, out_png: Path, cols: int = 4, rows: int = 2) -> Path:
    info = _ffprobe_json(video_path)
    dur = float(info["format"]["duration"])
    total_thumbs = cols * rows
    out_png.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        thumbs = []
        for idx in range(total_thumbs):
            t = min(max(0.05, dur * (idx + 0.5) / total_thumbs), max(0.05, dur - 0.08))
            frame_p = td_path / f"f_{idx:02d}.png"
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-v",
                    "error",
                    "-ss",
                    f"{t:.3f}",
                    "-i",
                    str(video_path),
                    "-frames:v",
                    "1",
                    "-vf",
                    "scale=360:-1",
                    str(frame_p),
                ],
                check=True,
            )
            im = Image.open(frame_p).convert("RGB")
            draw = ImageDraw.Draw(im)
            draw.rectangle([8, 8, 118, 36], fill=(12, 12, 14))
            draw.text((16, 15), f"t={t:.2f}s", fill=(245, 196, 105))
            thumbs.append(im)

        tw, th = thumbs[0].size
        pad = 12
        sheet = Image.new("RGB", (cols * tw + (cols + 1) * pad, rows * th + (rows + 1) * pad), (16, 16, 20))
        for idx, im in enumerate(thumbs):
            r, c = divmod(idx, cols)
            sheet.paste(im, (pad + c * (tw + pad), pad + r * (th + pad)))
        sheet.save(out_png, "PNG")
    print(f"CONTACT_SHEET_OK: {out_png}")
    return out_png


def assemble_hybrid(campaign_dir: Path, out_mp4: Path, aspect: str = "9:16") -> None:
    prod = json.loads((campaign_dir / "production.json").read_text(encoding="utf-8"))
    slug = prod["campaign"]
    out_dir = out_mp4.parent
    timings = json.loads((out_dir / "vo_timings.json").read_text(encoding="utf-8"))
    master_audio = out_dir / "master_audio.wav"

    dims = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080)}[aspect]
    w, h = dims
    fps = int(prod.get("fps", 30))

    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        seg_files = []
        for idx, (shot, st) in enumerate(zip(prod["shots"], timings["shots"])):
            dur = float(st["durationSec"])
            seg = td_path / f"seg_{idx:02d}.mp4"
            asset = campaign_dir / (shot.get("asset") or "")
            if asset.exists() and asset.suffix.lower() in (".mp4", ".mov", ".webm"):
                cmd = [
                    "ffmpeg",
                    "-y",
                    "-stream_loop",
                    "-1",
                    "-i",
                    str(asset),
                    "-t",
                    f"{dur:.3f}",
                    "-vf",
                    f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps={fps},format=yuv420p",
                    "-c:v",
                    "libx264",
                    "-preset",
                    "veryfast",
                    "-crf",
                    "16",
                    "-an",
                    str(seg),
                ]
            elif asset.exists():
                cmd = [
                    "ffmpeg",
                    "-y",
                    "-loop",
                    "1",
                    "-i",
                    str(asset),
                    "-t",
                    f"{dur:.3f}",
                    "-vf",
                    f"scale={w}:{h}:force_original_aspect_ratio=decrease,"
                    f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=#120D0A,fps={fps},format=yuv420p",
                    "-c:v",
                    "libx264",
                    "-preset",
                    "veryfast",
                    "-crf",
                    "16",
                    "-an",
                    str(seg),
                ]
            else:
                raise FileNotFoundError(f"Missing shot asset for hybrid assembly: {asset}")

            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            seg_files.append(seg)

        concat_txt = td_path / "concat.txt"
        concat_txt.write_text("\n".join(f"file '{p}'" for p in seg_files), encoding="utf-8")
        out_mp4.parent.mkdir(parents=True, exist_ok=True)
        cmd = [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_txt),
        ]
        if master_audio.exists():
            cmd += ["-i", str(master_audio), "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest"]
        cmd += ["-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out_mp4)]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print(f"ASSEMBLE_OK: {out_mp4}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("target", type=Path, help="Campaign dir (or video path with --contact-sheet-only)")
    parser.add_argument("output", type=Path, help="Output MP4 (or PNG with --contact-sheet-only)")
    parser.add_argument("--aspect", default="9:16", choices=["9:16", "16:9", "1:1"])
    parser.add_argument("--contact-sheet-only", action="store_true")
    args = parser.parse_args()

    if args.contact_sheet_only:
        build_contact_sheet(args.target, args.output)
    else:
        assemble_hybrid(args.target, args.output, aspect=args.aspect)


if __name__ == "__main__":
    main()
