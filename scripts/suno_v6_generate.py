#!/usr/bin/env python3
"""
By T8star，B站：https://space.bilibili.com/385085361，vibex应用地址：https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099

Suno v6 (`suno-generation`) music generator + optional beat/drop/spectrum analyzer
for https://api.seedance.nz/v1/music/generations (docs: https://api.seedance.nz/docs/llms.txt).

Security: NEVER hardcode API keys. Reads `SEEDANCE_API_KEY` env var or `--prompt-key`.
"""

from __future__ import annotations

import argparse
import getpass
import json
import os
import subprocess
import sys
import time
from pathlib import Path

try:
    import requests
except ImportError:
    raise SystemExit("ERROR: `requests` is required. Run: pip install -r requirements.txt")

DEFAULT_BASE_URL = "https://api.seedance.nz"
USER_AGENT = "RH-Vibex-T8-AutoMatic/1.1"


def configure_stdout():
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def submit_suno(
    base_url: str,
    api_key: str,
    title: str,
    style: str,
    prompt: str,
    version: str = "v6",
    custom: bool = True,
    instrumental: bool = True,
    vocal_gender: str | None = None,
) -> str:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "User-Agent": USER_AGENT,
    }
    payload: dict = {
        "model": "suno",
        "version": version,
        "custom": custom,
        "instrumental": instrumental,
        "prompt": prompt,
    }
    if custom:
        if title:
            payload["title"] = title
        if style:
            payload["style"] = style
    if vocal_gender:
        payload["vocal_gender"] = vocal_gender

    resp = requests.post(f"{base_url.rstrip('/')}/v1/music/generations", headers=headers, json=payload, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    print(f"[SUBMIT] title={title!r} version={version} -> {json.dumps(data, ensure_ascii=False)}", flush=True)
    items = data.get("data")
    if isinstance(items, list) and items and items[0].get("task_id"):
        return str(items[0]["task_id"])
    raise RuntimeError(f"Unexpected Suno submit response: {data}")


def poll_suno(base_url: str, api_key: str, task_id: str, timeout_s: int = 360) -> dict:
    headers = {"Authorization": f"Bearer {api_key}", "User-Agent": USER_AGENT}
    t0 = time.time()
    transient_errs = 0
    while time.time() - t0 < timeout_s:
        try:
            resp = requests.get(f"{base_url.rstrip('/')}/v1/music/tasks/{task_id}", headers=headers, timeout=30)
            resp.raise_for_status()
            body = resp.json()
            transient_errs = 0
        except Exception as e:
            transient_errs += 1
            if transient_errs >= 5:
                raise RuntimeError(f"Polling {task_id} failed 5 consecutive times: {e}")
            time.sleep(min(15, 3 * transient_errs))
            continue

        d = body.get("data") or {}
        status = str(d.get("status") or "").lower()
        progress = d.get("progress")
        print(f"[POLL] {task_id}: status={status} progress={progress} elapsed={time.time() - t0:.0f}s", flush=True)
        if status == "completed":
            return d
        if status in ("failed", "error", "cancelled"):
            raise RuntimeError(f"Suno task {task_id} failed: {body}")
        time.sleep(5)
    raise TimeoutError(f"Suno task {task_id} timed out after {timeout_s}s")


def download_tracks(task_data: dict, out_dir: Path, prefix: str) -> list[dict]:
    out_dir.mkdir(parents=True, exist_ok=True)
    saved: list[dict] = []
    tracks = (task_data.get("result") or {}).get("music") or []
    for i, tr in enumerate(tracks, start=1):
        url = (tr.get("audio_url") or "").strip()
        if not url:
            continue
        out_path = out_dir / f"{prefix}_track{i}.mp3"
        r = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=120)
        r.raise_for_status()
        out_path.write_bytes(r.content)
        info = {
            "index": i,
            "file": str(out_path),
            "title": tr.get("title"),
            "duration": tr.get("duration"),
            "audio_url": url,
            "size_bytes": out_path.stat().st_size,
        }
        saved.append(info)
        print(f"[SAVED] {out_path} ({info['size_bytes'] / 1048576:.2f} MB, dur={info['duration']}s)", flush=True)
    return saved


def analyze_mp3(mp3_path: Path, fps: int = 30) -> dict:
    """Compute BPM, drop time, onset beat times, per-frame RMS energy and 16-band spectrum via FFmpeg + NumPy."""
    import numpy as np

    sr = 22050
    raw = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(mp3_path), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]
    )
    y = np.frombuffer(raw, dtype=np.float32)
    duration = len(y) / sr

    hop = sr // 100
    win = 1024
    n_frames = max(1, (len(y) - win) // hop)
    hann = np.hanning(win)
    prev_mag = None
    flux = np.zeros(n_frames, dtype=np.float32)
    rms_100 = np.zeros(n_frames, dtype=np.float32)
    for i in range(n_frames):
        seg = y[i * hop: i * hop + win] * hann
        rms_100[i] = float(np.sqrt(np.mean(seg ** 2) + 1e-12))
        mag = np.abs(np.fft.rfft(seg))
        if prev_mag is not None:
            flux[i] = float(np.sum(np.maximum(0.0, mag - prev_mag)))
        prev_mag = mag

    flux_norm = (flux - np.mean(flux)) / (np.std(flux) + 1e-6)
    # Simple local-peak detector (works without scipy)
    peaks = []
    min_dist = 30
    last_p = -min_dist
    for i in range(2, len(flux_norm) - 2):
        if i - last_p >= min_dist and flux_norm[i] > 0.9:
            if flux_norm[i] >= flux_norm[i - 1] and flux_norm[i] >= flux_norm[i + 1]:
                peaks.append(i)
                last_p = i
    beat_times = [round(float(p * hop / sr), 3) for p in peaks]

    if len(beat_times) >= 4:
        diffs = np.diff(beat_times)
        valid = diffs[(diffs >= 0.35) & (diffs <= 0.75)]
        med_ibi = float(np.median(valid)) if len(valid) else 0.48
        bpm = round(60.0 / med_ibi, 1)
    else:
        bpm = 128.0

    # Biggest RMS jump in first 25s
    w15 = 150
    max_jump, drop_t = -1.0, 8.0
    for idx in range(w15, min(len(rms_100) - w15, 2500)):
        before = float(np.mean(rms_100[idx - w15: idx]))
        after = float(np.mean(rms_100[idx: idx + w15]))
        jump = after - before * 1.15
        if jump > max_jump and 4.0 <= (idx / 100.0) <= 22.0:
            max_jump = jump
            drop_t = round(idx / 100.0, 2)

    # Energy timeline every 5s for easy structural inspection
    energy_5s = []
    for s in range(0, int(duration), 5):
        i0, i1 = s * 100, min(len(rms_100), (s + 5) * 100)
        if i1 > i0:
            energy_5s.append({"sec": s, "rms": round(float(np.mean(rms_100[i0:i1])), 4)})

    return {
        "file": str(mp3_path),
        "duration": round(duration, 3),
        "bpm": bpm,
        "drop_time": drop_t,
        "beat_count": len(beat_times),
        "beat_times": beat_times,
        "energy_5s": energy_5s,
    }


def main():
    configure_stdout()
    parser = argparse.ArgumentParser(description="Generate Suno v6 music via https://api.seedance.nz/v1/music/generations")
    parser.add_argument("--title", required=True, help="Track title")
    parser.add_argument("--style", default="", help="Style/genre/BPM/instrumentation tags")
    parser.add_argument("--prompt", default=None, help="Lyrics or section structure prompt")
    parser.add_argument("--prompt-file", type=Path, default=None, help="Read prompt from UTF-8 text file")
    parser.add_argument("--prefix", default="suno_v6", help="Output filename prefix")
    parser.add_argument("--version", default="v6", help="Suno version (default: v6; also v6-wild, v6-mini, v5.5, v5)")
    parser.add_argument("--instrumental", action="store_true", help="Generate instrumental track (no vocals)")
    parser.add_argument("--vocal-gender", default=None, help="Optional vocal gender preference when not instrumental")
    parser.add_argument("--simple", action="store_true", help="Use inspiration mode (custom=false) instead of custom=true")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL, help=f"API base URL (default: {DEFAULT_BASE_URL})")
    parser.add_argument("--out-dir", type=Path, default=Path("./music"), help="Directory to save MP3s and manifest")
    parser.add_argument("--prompt-key", action="store_true", help="Prompt interactively for SEEDANCE_API_KEY without shell history")
    parser.add_argument("--analyze", action="store_true", help="Run FFmpeg/NumPy BPM, drop time, and beat analysis on downloaded MP3s")
    args = parser.parse_args()

    prompt = args.prompt
    if args.prompt_file:
        prompt = args.prompt_file.read_text(encoding="utf-8").strip()
    if not prompt:
        raise SystemExit("ERROR: Provide --prompt or --prompt-file.")

    api_key = (os.environ.get("SEEDANCE_API_KEY") or "").strip()
    if not api_key and args.prompt_key:
        api_key = getpass.getpass("Enter SEEDANCE_API_KEY (api.seedance.nz): ").strip()
    if not api_key:
        raise SystemExit(
            "ERROR: Missing SEEDANCE_API_KEY. Set environment variable `SEEDANCE_API_KEY` "
            "(or pass `--prompt-key`) with your https://api.seedance.nz API key."
        )

    tid = submit_suno(
        base_url=args.base_url,
        api_key=api_key,
        title=args.title,
        style=args.style,
        prompt=prompt,
        version=args.version,
        custom=not args.simple,
        instrumental=args.instrumental,
        vocal_gender=args.vocal_gender,
    )
    tdata = poll_suno(args.base_url, api_key, tid)
    tracks = download_tracks(tdata, args.out_dir, args.prefix)

    analyses = {}
    if args.analyze:
        for tr in tracks:
            p = Path(tr["file"])
            info = analyze_mp3(p)
            analyses[p.stem] = info
            (args.out_dir / f"{p.stem}_analysis.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"[ANALYZE] {p.name}: dur={info['duration']}s bpm={info['bpm']} drop={info['drop_time']}s beats={info['beat_count']}", flush=True)

    manifest = {
        "task_id": tid,
        "version": args.version,
        "title": args.title,
        "style": args.style,
        "cost": tdata.get("cost"),
        "usage": tdata.get("usage"),
        "tracks": tracks,
        "analyses_summary": {k: {kk: vv for kk, vv in v.items() if kk != "beat_times"} for k, v in analyses.items()},
    }
    manifest_path = args.out_dir / f"{args.prefix}_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[DONE] Saved manifest: {manifest_path}")


if __name__ == "__main__":
    main()
