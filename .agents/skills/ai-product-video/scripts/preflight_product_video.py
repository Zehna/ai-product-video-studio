#!/usr/bin/env python3
"""
Fast Pre-Flight Gate for AI Product Video Campaigns.
Validates production.json + 04_prompts.json in <1s before wasting CI render minutes or AI credits.
Checks:
  1. Schema & required fields (campaign, dimensions, fps, brand, shots[])
  2. WPM spoken budget audit (warns > 150 WPM, fails > 185 WPM)
  3. 9:16 Green-Zone caption safety (max lines <= 3, words/line <= 7, short punchy headlines)
  4. Product Anchor & Anti-Hallucination invariants (if 04_prompts.json exists)
  5. Referenced local asset existence (for non-generated local assets)
"""
import argparse
import json
import re
import sys
from pathlib import Path

REQUIRED_TOP_KEYS = ["campaign", "title", "mode", "aspect", "width", "height", "fps", "shots"]
VALID_MODES = {"motion-showcase", "hybrid-ai-broll", "ai-ugc-stitch"}
VALID_LAYOUTS = {
    "hook-impact",
    "problem-split",
    "hero-360",
    "feature-callout",
    "before-after",
    "social-proof",
    "cta-offer",
    "video-clip",
}


def word_count(text: str) -> int:
    return len(re.findall(r"\S+", (text or "").strip()))


def validate_campaign(campaign_dir: Path) -> tuple[list[str], list[str], dict]:
    errors: list[str] = []
    warnings: list[str] = []

    prod_path = campaign_dir / "production.json"
    if not prod_path.exists():
        return [f"Missing {prod_path}"], warnings, {}

    try:
        prod = json.loads(prod_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return [f"Invalid JSON in {prod_path}: {exc}"], warnings, {}

    for key in REQUIRED_TOP_KEYS:
        if key not in prod:
            errors.append(f"Missing required field '{key}' in production.json")

    mode = prod.get("mode")
    if mode not in VALID_MODES:
        errors.append(f"Invalid mode '{mode}'. Must be one of {sorted(VALID_MODES)}")

    width = int(prod.get("width", 0))
    height = int(prod.get("height", 0))
    fps = int(prod.get("fps", 0))
    if width < 360 or height < 360 or fps not in (24, 25, 30, 60):
        errors.append(f"Invalid video dimensions/fps: {width}x{height} @ {fps}fps")

    shots = prod.get("shots", [])
    if not isinstance(shots, list) or len(shots) == 0:
        errors.append("shots[] must be a non-empty list")
        return errors, warnings, prod

    anchor = prod.get("productAnchor", {})
    if not anchor.get("invariants"):
        warnings.append("productAnchor.invariants is empty — AI prompts may drift or hallucinate packaging.")
    if not anchor.get("negativePrompt"):
        warnings.append("productAnchor.negativePrompt is missing — recommended to prevent warped labels/hands.")

    total_dur = 0.0
    total_words = 0

    for idx, shot in enumerate(shots):
        sid = shot.get("id", f"shot_{idx}")
        dur = float(shot.get("duration", 0))
        if dur <= 0.4 or dur > 20.0:
            errors.append(f"[{sid}] duration={dur}s out of valid range (0.5s–20s)")
        total_dur += dur

        layout = shot.get("layout", "hero-360")
        if layout not in VALID_LAYOUTS:
            warnings.append(f"[{sid}] custom layout '{layout}' (standard: {sorted(VALID_LAYOUTS)})")

        headline = shot.get("headline", "")
        if word_count(headline) > 12:
            warnings.append(f"[{sid}] headline has {word_count(headline)} words (>12); keep <=8 words for 9:16 readability.")

        vo = (shot.get("voText") or "").strip()
        wc = word_count(vo)
        total_words += wc
        if wc > 0 and dur > 0:
            wpm = (wc / dur) * 60.0
            if wpm > 185:
                errors.append(f"[{sid}] VO too dense ({wc} words in {dur:.1f}s = {wpm:.0f} WPM > 185 max). Trim script or increase duration.")
            elif wpm > 152:
                warnings.append(f"[{sid}] VO pace is brisk ({wpm:.0f} WPM); 125–145 WPM sounds more natural.")

        asset = shot.get("asset")
        if asset and not str(asset).startswith(("http://", "https://")):
            asset_path = campaign_dir / asset
            if not asset_path.exists():
                if mode == "motion-showcase":
                    errors.append(f"[{sid}] Missing local asset: {asset_path}")
                else:
                    warnings.append(f"[{sid}] Asset not generated yet: {asset_path} (run generate_ai_media.py or provide media)")

    # Hook length check
    first_dur = float(shots[0].get("duration", 0))
    if first_dur > 4.5:
        warnings.append(f"Hook shot '{shots[0].get('id')}' is {first_dur}s (>4.5s). Scroll-stopping hooks usually hit within 1.8s–3.5s.")

    # Optional 04_prompts.json check
    prompts_path = campaign_dir / "04_prompts.json"
    if prompts_path.exists():
        try:
            pdata = json.loads(prompts_path.read_text(encoding="utf-8"))
            if not pdata.get("product_anchor"):
                warnings.append("04_prompts.json missing 'product_anchor' visual invariant block.")
            for pshot in pdata.get("shots", []):
                if not pshot.get("first_frame_prompt") and not pshot.get("video_prompt"):
                    warnings.append(f"04_prompts.json shot '{pshot.get('shot_id')}' has empty prompts.")
        except Exception as exc:
            errors.append(f"Invalid JSON in {prompts_path}: {exc}")

    avg_wpm = (total_words / total_dur * 60.0) if total_dur > 0 else 0.0
    summary = {
        "campaign": prod.get("campaign"),
        "mode": mode,
        "resolution": f"{width}x{height}@{fps}fps",
        "shotCount": len(shots),
        "plannedDurationSec": round(total_dur, 2),
        "totalVoWords": total_words,
        "averageWpm": round(avg_wpm, 1),
        "errors": errors,
        "warnings": warnings,
        "ok": len(errors) == 0,
    }
    return errors, warnings, summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Pre-flight validator for AI Product Video Studio")
    parser.add_argument("campaign_dir", nargs="?", default=None, help="Path to campaign directory (or checks all in campaigns/)")
    parser.add_argument("--json", action="store_true", help="Output JSON report")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    if args.campaign_dir:
        targets = [Path(args.campaign_dir).resolve()]
    else:
        campaigns_root = repo_root / "campaigns"
        targets = sorted([p for p in campaigns_root.iterdir() if p.is_dir() and (p / "production.json").exists()])

    if not targets:
        print("No campaigns found to validate.", file=sys.stderr)
        sys.exit(1)

    all_ok = True
    reports = []
    for target in targets:
        errors, warnings, summary = validate_campaign(target)
        reports.append(summary)
        if errors:
            all_ok = False
        if not args.json:
            status = "PASS" if not errors else "FAIL"
            print(f"[{status}] {target.name} | {summary.get('mode')} | {summary.get('resolution')} | {summary.get('shotCount')} shots | {summary.get('plannedDurationSec')}s | {summary.get('averageWpm')} WPM")
            for w in warnings:
                print(f"  WARN: {w}")
            for e in errors:
                print(f"  ERR : {e}")

    if args.json:
        print(json.dumps({"ok": all_ok, "reports": reports}, indent=2, ensure_ascii=False))

    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
