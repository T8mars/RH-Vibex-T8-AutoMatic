#!/usr/bin/env python3
"""
By T8star，B站：https://space.bilibili.com/385085361，vibex应用地址：https://t8star.apps.vibex.cn/?inviteCode=kol01-rh099

Automated QC helper for VibeX video batches:
1. Audits resolution, fps, duration, and audio presence via ffprobe
2. Extracts a frame at `--time` seconds from each clip and stitches a labeled contact sheet JPG
   for instant visual verification of face consistency, lighting, and artifacts.
"""

import argparse
import io
import math
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def probe_video(path: Path) -> str:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "stream=codec_type,width,height,r_frame_rate",
            "-show_entries", "format=duration",
            "-of", "compact=p=0:nk=1",
            str(path),
        ],
        text=True,
    )
    return " | ".join(line.strip() for line in out.splitlines() if line.strip())


def extract_frame(path: Path, t_sec: float) -> Image.Image:
    raw = subprocess.check_output(
        [
            "ffmpeg", "-v", "error", "-ss", str(t_sec), "-i", str(path),
            "-frames:v", "1", "-f", "image2pipe", "-vcodec", "mjpeg", "-",
        ]
    )
    return Image.open(io.BytesIO(raw)).convert("RGB")


def load_label_font(size: int = 16):
    for candidate in (
        r"C:\Windows\Fonts\msyhbd.ttc",
        r"C:\Windows\Fonts\simhei.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/System/Library/Fonts/PingFang.ttc",
    ):
        if Path(candidate).exists():
            try:
                return ImageFont.truetype(candidate, size)
            except Exception:
                pass
    return ImageFont.load_default()


def main():
    parser = argparse.ArgumentParser(description="Batch ffprobe audit + contact-sheet frame QC")
    parser.add_argument("video_dir", type=Path, help="Folder containing generated MP4/MOV clips")
    parser.add_argument("--glob", default="*.mp4", help="File glob pattern (default: *.mp4)")
    parser.add_argument("--time", type=float, default=2.5, help="Frame extraction timestamp in seconds")
    parser.add_argument("--cols", type=int, default=5, help="Columns in contact sheet")
    parser.add_argument("--tile-width", type=int, default=360, help="Tile width in pixels")
    parser.add_argument("--out", type=Path, default=Path("./qc_contact_sheet.jpg"), help="Output JPG path")
    args = parser.parse_args()

    files = sorted(args.video_dir.glob(args.glob))
    if not files:
        raise SystemExit(f"No files matching {args.glob} in {args.video_dir}")

    tw = args.tile_width
    img_h = int(tw * 9 / 16)
    label_h = 28
    th = img_h + label_h
    cols = max(1, min(args.cols, len(files)))
    rows = math.ceil(len(files) / cols)

    sheet = Image.new("RGB", (cols * tw, rows * th), (16, 16, 20))
    draw = ImageDraw.Draw(sheet)
    font = load_label_font(15)

    for idx, fp in enumerate(files):
        info = probe_video(fp)
        size_mb = fp.stat().st_size / 1048576
        print(f"[{idx + 1:02d}/{len(files):02d}] {fp.name} ({size_mb:.1f} MB) -> {info}")

        frame = extract_frame(fp, args.time)
        frame.thumbnail((tw, img_h), Image.Resampling.LANCZOS)
        r, c = divmod(idx, cols)
        x0, y0 = c * tw, r * th
        sheet.paste(frame, (x0 + (tw - frame.width) // 2, y0 + (img_h - frame.height) // 2))
        draw.rectangle([x0, y0 + img_h, x0 + tw, y0 + th], fill=(10, 10, 14))
        draw.text((x0 + 8, y0 + img_h + 5), fp.stem[:32], fill=(255, 224, 130), font=font)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(args.out, quality=90)
    print(f"\nSaved QC contact sheet ({len(files)} clips): {args.out}")


if __name__ == "__main__":
    main()
