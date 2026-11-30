#!/usr/bin/env python3
"""Assemble the final 9:16 make.fun video: frames -> part1 -> part2 -> out/nine-seconds.mp4."""
import subprocess
from pathlib import Path

FFMPEG = "/data/home/.hermes/tools/ffmpeg-9.0.1-linux-x64/bin/ffmpeg"
FFPROBE = "/data/home/.hermes/tools/ffmpeg-9.0.1-linux-x64/bin/ffprobe"

ROOT = Path(__file__).resolve().parent
CARD = Path("/tmp/vidbuild/card/card9.webm")
CARD_DUR = 2.5
CODE = Path("/tmp/vidbuild/code.png")
OUT_DIR = ROOT / "out"
OUT = OUT_DIR / "nine-seconds.mp4"


def run(cmd):
    print("+", " ".join(str(c) for c in cmd))
    subprocess.run(cmd, check=True)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    frames = sorted(ROOT.glob("frame_*.png"), key=lambda p: p.name, reverse=True)
    if len(frames) < 2:
        raise SystemExit(f"FATAL: need at least 2 frame_*.png files in {ROOT}, found {len(frames)}")

    list1 = ROOT / "parts1.txt"
    lines = []
    for f in frames:
        lines.append(f"file '{f}'")
        lines.append("duration 1")
    list1.write_text("\n".join(lines) + "\n")

    part1 = ROOT / "part1.mp4"
    run([
        FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(list1),
        "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
        "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,fps=30,format=yuv420p",
        "-r", "30",
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-shortest", str(part1),
    ])

    part2 = ROOT / "part2.mp4"
    run([
        FFMPEG, "-y", "-i", str(CARD), "-loop", "1", "-i", str(CODE),
        "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
        "-filter_complex", "[0:v][1:v]overlay=210:1232:format=auto:shortest=1[ov];[ov]scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,fps=30,format=yuv420p[out]",
        "-map", "[out]", "-map", "2:a",
        "-r", "30", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-t", str(CARD_DUR), "-shortest", str(part2),
    ])

    list2 = ROOT / "parts2.txt"
    list2.write_text(f"file '{part1}'\nfile '{part2}'\n")

    run([FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", str(list2), "-c", "copy", str(OUT)])

    dur = subprocess.check_output([FFPROBE, "-v", "error", "-show_entries", "format=duration",
                                   "-of", "default=noprint_wrappers=1:nokey=1", str(OUT)],
                                  text=True).strip()
    size = OUT.stat().st_size
    print(f"duration: {dur} s")
    print(f"size: {size} bytes")


if __name__ == "__main__":
    main()
