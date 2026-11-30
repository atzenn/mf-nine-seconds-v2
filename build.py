"""Dung video 9:16 hoan chinh tu 11 khung PNG + card chinh thuc make.fun.

Moi khung giu 1 giay. Card 2,5 giay o cuoi, co ma referral.
Chay: /tmp/vid/bin/python /tmp/mfv2/build.py
"""
import os
import subprocess

FF = "/data/home/.hermes/tools/ffmpeg-9.0.1-linux-x64/bin/ffmpeg"
FP = "/data/home/.hermes/tools/ffmpeg-9.0.1-linux-x64/bin/ffprobe"
REPO = "/tmp/mfv2"
CARD = "/tmp/vidbuild/card/card9.webm"
CODE_PNG = "/tmp/vidbuild/code.png"
OUT = "/tmp/mfv2/out"
CODE = "nfz8h4zy"
BOX = {"x": 210, "y": 1232, "w": 510, "h": 78}


def vout():
    return ["-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
            "-ar", "48000", "-ac", "2"]


def dur(p):
    r = subprocess.run([FP, "-v", "error", "-show_entries", "format=duration",
                        "-of", "default=nw=1:nk=1", p],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def make_code_png():
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new("RGBA", (BOX["w"], BOX["h"]), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # che caret hong cua card goc: x=208 y=1230 w=9 h=82 -> to trang
    d.rectangle([208 - BOX["x"], 1230 - BOX["y"],
                 208 - BOX["x"] + 9, 1230 - BOX["y"] + 82], fill="#ffffff")
    f = ImageFont.truetype("/tmp/fonts/Inter%5Bopsz,wght%5D.ttf", 62)
    bb = d.textbbox((0, 0), CODE, font=f)
    d.text(((BOX["w"] - (bb[2] - bb[0])) / 2 - bb[0],
            (BOX["h"] - (bb[3] - bb[1])) / 2 - bb[1]),
           CODE, font=f, fill="#191419")
    img.save(CODE_PNG)


def main():
    os.makedirs(OUT, exist_ok=True)
    make_code_png()

    # 1) moi khung giu 1 giay, thu tu 10 -> 0
    frames = sorted(
        [f for f in os.listdir(REPO) if f.startswith("frame_") and f.endswith(".png")],
        reverse=True)
    lst = os.path.join(OUT, "frames.txt")
    with open(lst, "w") as fh:
        for f in frames:
            fh.write(f"file '{REPO}/{f}'\nduration 1\n")
        fh.write(f"file '{REPO}/{frames[-1]}'\n")
    part1 = os.path.join(OUT, "part1.mp4")
    subprocess.run([FF, "-y", "-v", "error", "-f", "concat", "-safe", "0",
                    "-i", lst, "-f", "lavfi", "-i",
                    "anullsrc=channel_layout=stereo:sample_rate=48000"]
                   + vout() + ["-t", str(len(frames)), "-r", "30", part1],
                   check=True, timeout=240)

    # 2) card + ma
    part2 = os.path.join(OUT, "part2.mp4")
    d2 = dur(CARD)
    subprocess.run([FF, "-y", "-v", "error", "-i", CARD, "-loop", "1", "-i", CODE_PNG,
                    "-f", "lavfi", "-i",
                    "anullsrc=channel_layout=stereo:sample_rate=48000",
                    "-filter_complex",
                    f"[0:v][1:v]overlay={BOX['x']}:{BOX['y']}:shortest=1[v]",
                    "-map", "[v]", "-map", "2:a"]
                   + vout() + ["-t", f"{d2:.3f}", part2],
                   check=True, timeout=240)

    # 3) noi
    lst2 = os.path.join(OUT, "list.txt")
    with open(lst2, "w") as fh:
        fh.write(f"file '{part1}'\nfile '{part2}'\n")
    final = os.path.join(OUT, "nine-seconds.mp4")
    subprocess.run([FF, "-y", "-v", "error", "-f", "concat", "-safe", "0",
                    "-i", lst2, "-c", "copy", final], check=True, timeout=240)

    print(f"xong: {final}")
    print(f"  khung: {len(frames)} x 1s, card {d2:.2f}s, tong {dur(final):.2f}s")
    print(f"  byte: {os.path.getsize(final)}")


if __name__ == "__main__":
    main()
