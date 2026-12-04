#!/usr/bin/env python3
"""
Lightweight Procedural Commercial Sound & Audio Mastering Engine (48kHz Stereo, -14 LUFS).
Generates warm commercial BGM + shot-synchronized SFX (whoosh, sub-drop, UI pop, resolve chime)
using pure NumPy and ducks BGM smoothly underneath active voiceover segments.
"""
import argparse
import json
import subprocess
import wave
from pathlib import Path

import numpy as np


def _make_whoosh(sr: int, dur: float = 0.36, bright: bool = True, seed: int = 1) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(round(dur * sr))
    t = np.linspace(0.0, 1.0, n)
    noise = rng.normal(0.0, 1.0, n)
    freqs = np.fft.rfftfreq(n, 1.0 / sr)
    center = 1600.0 if bright else 650.0
    bw = 900.0 if bright else 400.0
    spec = np.fft.rfft(noise) * np.exp(-0.5 * ((freqs - center) / bw) ** 2)
    shaped = np.fft.irfft(spec, n=n)
    shaped /= max(1e-5, float(np.max(np.abs(shaped))))
    env = np.sin(np.pi * (t ** 0.75)) ** 1.4
    mono = shaped * env * 0.42
    return np.column_stack((mono * 0.94, mono * 1.06))


def _make_sub_drop(sr: int, dur: float = 0.45) -> np.ndarray:
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / sr
    freq = 115.0 * np.exp(-t * 5.2) + 44.0
    phase = 2.0 * np.pi * np.cumsum(freq) / sr
    env = np.exp(-t * 6.5) * np.minimum(1.0, t / 0.008)
    mono = np.sin(phase) * env * 0.55
    return np.column_stack((mono, mono))


def _make_ui_pop(sr: int, dur: float = 0.09) -> np.ndarray:
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / sr
    freq = 540.0 + 380.0 * np.exp(-t * 45.0)
    phase = 2.0 * np.pi * np.cumsum(freq) / sr
    env = np.exp(-t * 38.0) * np.minimum(1.0, t / 0.003)
    mono = np.sin(phase) * env * 0.35
    return np.column_stack((mono, mono))


def _make_chime_resolve(sr: int, dur: float = 0.85) -> np.ndarray:
    n = int(round(dur * sr))
    t = np.arange(n, dtype=np.float64) / sr
    env = np.exp(-t * 3.8) * np.minimum(1.0, t / 0.01)
    # Warm major9 chord shimmer (C5 + E5 + G5 + D6)
    sig = (
        0.42 * np.sin(2.0 * np.pi * 523.25 * t)
        + 0.30 * np.sin(2.0 * np.pi * 659.25 * t)
        + 0.25 * np.sin(2.0 * np.pi * 783.99 * t)
        + 0.16 * np.sin(2.0 * np.pi * 1174.66 * t)
    )
    mono = sig * env * 0.28
    return np.column_stack((mono * 0.96, mono * 1.04))


def _build_commercial_bgm(duration: float, bpm: float, mood: str, sr: int = 48000) -> np.ndarray:
    n_total = int(round(duration * sr))
    t = np.arange(n_total, dtype=np.float64) / sr
    beat_sec = 60.0 / max(70.0, min(150.0, bpm))
    canvas = np.zeros((n_total, 2), dtype=np.float64)

    # 4-bar chord progression (Fmaj7 -> G6 -> Em7 -> Am7) warm uplifting commercial groove
    chords = [
        [174.61, 261.63, 329.63, 440.00],
        [196.00, 293.66, 392.00, 493.88],
        [164.81, 246.94, 329.63, 392.00],
        [220.00, 261.63, 329.63, 440.00],
    ]
    bar_sec = beat_sec * 4.0

    # Gentle warm pad
    bar_idx = np.floor(t / bar_sec).astype(int) % len(chords)
    pad = np.zeros(n_total, dtype=np.float64)
    for idx, freqs in enumerate(chords):
        mask = bar_idx == idx
        if np.any(mask):
            tt = t[mask]
            val = sum(np.sin(2.0 * np.pi * f * tt) for f in freqs) / len(freqs)
            pad[mask] = val * 0.18
    canvas[:, 0] += pad
    canvas[:, 1] += pad * 0.95

    # Warm melodic pluck on 8th-note subdivisions
    step = beat_sec * 0.5
    steps = int(duration / step)
    pattern = [0, 2, 1, 3, 2, 1, 3, 2]
    for s in range(steps):
        t0 = s * step
        i0 = int(round(t0 * sr))
        chord = chords[int(t0 / bar_sec) % len(chords)]
        freq = chord[pattern[s % len(pattern)]] * (2.0 if mood == "upbeat-pop" else 1.0)
        p_len = min(n_total - i0, int(0.32 * sr))
        if p_len <= 16:
            continue
        pt = np.arange(p_len, dtype=np.float64) / sr
        env = np.exp(-pt * 10.5) * np.minimum(1.0, pt / 0.006)
        pluck = (0.75 * np.sin(2.0 * np.pi * freq * pt) + 0.25 * np.sin(4.0 * np.pi * freq * pt)) * env * 0.22
        pan = 0.85 if s % 2 == 0 else 1.15
        canvas[i0 : i0 + p_len, 0] += pluck * (2.0 - pan) * 0.5
        canvas[i0 : i0 + p_len, 1] += pluck * pan * 0.5

    # Soft kick pulse on beats 1 and 3
    k_step = beat_sec * 2.0
    for k in range(int(duration / k_step)):
        i0 = int(round(k * k_step * sr))
        k_len = min(n_total - i0, int(0.18 * sr))
        if k_len <= 16:
            continue
        kt = np.arange(k_len, dtype=np.float64) / sr
        kfreq = 95.0 * np.exp(-kt * 24.0) + 46.0
        kphase = 2.0 * np.pi * np.cumsum(kfreq) / sr
        kenv = np.exp(-kt * 16.0) * np.minimum(1.0, kt / 0.004)
        kick = np.sin(kphase) * kenv * 0.26
        canvas[i0 : i0 + k_len, 0] += kick
        canvas[i0 : i0 + k_len, 1] += kick

    # Smooth fade in/out
    fi = min(n_total, int(0.25 * sr))
    fo = min(n_total, int(0.50 * sr))
    canvas[:fi] *= np.linspace(0.0, 1.0, fi)[:, None]
    canvas[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]
    return canvas


def main() -> None:
    parser = argparse.ArgumentParser(description="Build procedural BGM + SFX + -14 LUFS master audio")
    parser.add_argument("campaign_dir", type=Path)
    parser.add_argument("--out-dir", type=Path, default=None)
    args = parser.parse_args()

    prod = json.loads((args.campaign_dir / "production.json").read_text(encoding="utf-8"))
    slug = prod["campaign"]
    out_dir = args.out_dir or (Path("out") / slug)
    timings = json.loads((out_dir / "vo_timings.json").read_text(encoding="utf-8"))

    sr = 48000
    duration = float(timings["totalDurationSec"])
    n_total = max(1, int(round(duration * sr)))

    audio_cfg = prod.get("audio", {})
    bpm = float(audio_cfg.get("bpm", 116))
    mood = audio_cfg.get("mood", "warm-lofi")
    bgm_gain = float(audio_cfg.get("bgmGain", 0.22))

    bgm = _build_commercial_bgm(duration, bpm, mood, sr=sr) * bgm_gain

    # Vocal-pocket sidechain ducking around spoken words
    duck = np.ones(n_total, dtype=np.float64)
    for w in timings.get("words", []):
        i0 = max(0, int(round((float(w["start"]) - 0.10) * sr)))
        i1 = min(n_total, int(round((float(w["end"]) + 0.14) * sr)))
        duck[i0:i1] = 0.42
    # Smooth O(N) moving-average ducking curve (fast on any CPU)
    win = int(0.08 * sr)
    if win > 4:
        pad = win // 2
        padded = np.pad(duck, (pad, win - 1 - pad), mode="edge")
        cs = np.cumsum(np.insert(padded, 0, 0.0))
        duck = (cs[win:] - cs[:-win]) / float(win)
    bgm *= duck[:, None]

    # Add per-shot SFX cues
    sfx_canvas = np.zeros((n_total, 2), dtype=np.float64)
    for idx, shot in enumerate(timings.get("shots", [])):
        sfx = shot.get("sfx")
        t0 = float(shot["startSec"])
        i0 = int(round(t0 * sr))
        if sfx == "whoosh_impact":
            clip = np.vstack([_make_whoosh(sr, 0.30, bright=True, seed=idx + 1)])
            drop = _make_sub_drop(sr, 0.42)
            for arr, gain in [(clip, 0.48), (drop, 0.40)]:
                i1 = min(n_total, i0 + len(arr))
                if i1 > i0:
                    sfx_canvas[i0:i1] += arr[: i1 - i0] * gain
        elif sfx == "whoosh_soft":
            clip = _make_whoosh(sr, 0.34, bright=False, seed=idx + 11)
            i1 = min(n_total, i0 + len(clip))
            if i1 > i0:
                sfx_canvas[i0:i1] += clip[: i1 - i0] * 0.38
        elif sfx == "ui_pop":
            clip = _make_ui_pop(sr)
            i1 = min(n_total, i0 + len(clip))
            if i1 > i0:
                sfx_canvas[i0:i1] += clip[: i1 - i0] * 0.45
        elif sfx == "chime_resolve":
            clip = _make_chime_resolve(sr)
            i1 = min(n_total, i0 + len(clip))
            if i1 > i0:
                sfx_canvas[i0:i1] += clip[: i1 - i0] * 0.45

    bed_wav = out_dir / "bed_raw.wav"
    with wave.open(str(bed_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        mixed = np.clip(bgm + sfx_canvas, -0.96, 0.96)
        wf.writeframes((mixed * 32767.0).astype(np.int16).tobytes())

    vo_wav = out_dir / "vo_studio.wav"
    master_wav = out_dir / "master_audio.wav"
    target_lufs = float(audio_cfg.get("targetLufs", -14.0))

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(vo_wav),
            "-i",
            str(bed_wav),
            "-filter_complex",
            f"[0:a]apad[vo];[1:a]equalizer=f=2200:t=q:w=1.4:g=-2.5[bed];"
            f"[vo][bed]amix=inputs=2:duration=longest:normalize=0,"
            f"loudnorm=I={target_lufs}:TP=-1.0:LRA=7[out]",
            "-map",
            "[out]",
            "-t",
            f"{duration:.3f}",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-c:a",
            "pcm_s16le",
            str(master_wav),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    bed_wav.unlink(missing_ok=True)
    print(f"AUDIO_OK: {master_wav} ({duration:.2f}s @ {target_lufs} LUFS)")


if __name__ == "__main__":
    main()
