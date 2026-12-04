#!/usr/bin/env python3
"""
Idempotent Multi-Provider AI Image/Video Generator & Prompt Pack Exporter.
Reads `04_prompts.json` + `production.json`:
  - Always writes a clean human/operator-ready `prompt_pack.md` into out/<slug>/
  - When `--provider` is `gemini` / `muapi` / `fal` (with matching API key env),
    generates missing keyframes or video clips into `campaigns/<slug>/assets/generated/`
    and skips already-rendered files so credits are never spent twice.
"""
import argparse
import base64
import json
import os
from pathlib import Path

import requests


def export_prompt_pack(campaign_dir: Path, out_dir: Path) -> Path:
    prompts_path = campaign_dir / "04_prompts.json"
    out_md = out_dir / "prompt_pack.md"
    out_dir.mkdir(parents=True, exist_ok=True)

    if not prompts_path.exists():
        out_md.write_text("# Prompt Pack\n\nNo `04_prompts.json` found.\n", encoding="utf-8")
        return out_md

    data = json.loads(prompts_path.read_text(encoding="utf-8"))
    anchor = data.get("product_anchor", {})
    lines = [
        f"# Product Detail Prompt Pack — {anchor.get('name', campaign_dir.name)}",
        "",
        "## Product Visual Anchor (Anti-Hallucination Invariants)",
        f"- **Shape / Silhouette**: {anchor.get('shape_silhouette', '-')}",
        f"- **Materials**: {anchor.get('materials', '-')}",
        f"- **Exact Label Text**: `{anchor.get('exact_label_text', '-')}`",
        f"- **Negative Prompt**: `{anchor.get('negative_prompt', '-')}`",
        "",
    ]
    for shot in data.get("shots", []):
        lines.append(f"## Shot `{shot.get('shot_id')}` ({shot.get('role', 'beat')})")
        if shot.get("first_frame_prompt"):
            lines += ["### First-Frame Prompt (Nano Banana / GPT Image / Flux)", "```text", shot["first_frame_prompt"], "```", ""]
        vp = shot.get("video_prompt", {})
        if isinstance(vp, dict):
            for model_key, prompt_val in vp.items():
                lines += [f"### Video Prompt (`{model_key}`)", "```text", prompt_val, "```", ""]
        elif isinstance(vp, str) and vp:
            lines += ["### Video Prompt", "```text", vp, "```", ""]

    out_md.write_text("\n".join(lines), encoding="utf-8")
    return out_md


def _generate_gemini_image(prompt: str, aspect: str, dest: Path) -> None:
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/imagen-3.0-generate-002:predict?key={api_key}"
    resp = requests.post(
        url,
        json={"instances": [{"prompt": prompt}], "parameters": {"sampleCount": 1, "aspectRatio": aspect}},
        timeout=90,
    )
    resp.raise_for_status()
    preds = resp.json().get("predictions", [])
    if not preds or "bytesBase64Encoded" not in preds[0]:
        raise RuntimeError(f"Unexpected Imagen response: {resp.text[:300]}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(base64.b64decode(preds[0]["bytesBase64Encoded"]))


def main() -> None:
    parser = argparse.ArgumentParser(description="Export prompt pack and optionally generate AI media")
    parser.add_argument("campaign_dir", type=Path)
    parser.add_argument("--out-dir", type=Path, default=None)
    parser.add_argument("--provider", default="prompt-only", choices=["prompt-only", "gemini-image"])
    parser.add_argument("--shot-id", default=None, help="Optional single shot_id for matrix execution")
    args = parser.parse_args()

    prod = json.loads((args.campaign_dir / "production.json").read_text(encoding="utf-8"))
    out_dir = args.out_dir or (Path("out") / prod["campaign"])
    pack = export_prompt_pack(args.campaign_dir, out_dir)
    print(f"PROMPT_PACK_OK: {pack}")

    if args.provider == "prompt-only":
        return

    prompts_path = args.campaign_dir / "04_prompts.json"
    if not prompts_path.exists():
        return
    pdata = json.loads(prompts_path.read_text(encoding="utf-8"))
    anchor = pdata.get("product_anchor", {})
    aspect = prod.get("aspect", "9:16")
    gen_dir = args.campaign_dir / "assets" / "generated"

    for shot in pdata.get("shots", []):
        sid = shot["shot_id"]
        if args.shot_id and sid != args.shot_id:
            continue
        dest = gen_dir / f"{sid}_frame.png"
        if dest.exists():
            print(f"SKIP_CACHED: {dest}")
            continue
        base_prompt = shot.get("first_frame_prompt", "")
        full_prompt = (
            f"{base_prompt}\n"
            f"Product visual invariants: {anchor.get('shape_silhouette', '')}, "
            f"exact label '{anchor.get('exact_label_text', '')}'. "
            f"Avoid: {anchor.get('negative_prompt', '')}."
        ).strip()
        if args.provider == "gemini-image":
            _generate_gemini_image(full_prompt, aspect, dest)
            print(f"GENERATED: {dest}")


if __name__ == "__main__":
    main()
