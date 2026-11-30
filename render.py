from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1080, 1920
BG_NORMAL = "#0A0A0F"
BG_ZERO = "#1E0C16"
PINK = "#FF2D6F"
TRACK_COLOR = "#3A3A50"
OUTLINE_COLOR = "#60607C"
BAR_HEIGHT = 48
BRAND_TEXT = "make.fun bounty"
BRAND_Y = 1480


def find_font(candidates, size):
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except (OSError, IOError):
            continue
    return ImageFont.load_default()


def draw_progress_bar(draw, x, y, width, height, progress, track, outline):
    radius = height // 2
    draw.rounded_rectangle([x, y, x + width, y + height], radius=radius, fill=track)
    fill_width = int(width * progress)
    if fill_width > 0:
        draw.rounded_rectangle([x, y, x + fill_width, y + height], radius=radius, fill=PINK)
    draw.rounded_rectangle([x, y, x + width, y + height], radius=radius, outline=outline, width=2)


def generate_frame(seconds, total_seconds=10):
    bg = BG_ZERO if seconds <= 0 else BG_NORMAL
    img = Image.new("RGB", (WIDTH, HEIGHT), bg)
    draw = ImageDraw.Draw(img)

    numeral_font = find_font(["/tmp/fonts/Oswald%5Bwght%5D.ttf", "Oswald-Bold.ttf", "Oswald.ttf"], 470)
    text_font = find_font(["/tmp/fonts/Inter%5Bopsz,wght%5D.ttf", "Inter-Regular.ttf", "Inter.ttf"], 56)
    brand_font = find_font(["/tmp/fonts/Inter%5Bopsz,wght%5D.ttf", "Inter-Regular.ttf", "Inter.ttf"], 40)

    if seconds <= 0:
        big_text = "the board is locked"
        bbox = draw.textbbox((0, 0), big_text, font=text_font)
        tw = bbox[2] - bbox[0]
        draw.text(((WIDTH - tw) // 2, HEIGHT // 2), big_text, font=text_font, fill=PINK)
    else:
        big_text = str(seconds)
        bbox = draw.textbbox((0, 0), big_text, font=numeral_font)
        tw = bbox[2] - bbox[0]
        draw.text(((WIDTH - tw) // 2 - bbox[0], 620 - bbox[1]), big_text, font=numeral_font, fill=PINK)
        sub_text = "seconds remaining"
        bbox2 = draw.textbbox((0, 0), sub_text, font=text_font)
        tw2 = bbox2[2] - bbox2[0]
        draw.text(((WIDTH - tw2) // 2, 1280), sub_text, font=text_font, fill="#FFFFFF")

    bar_width = 864
    bar_x = (WIDTH - bar_width) // 2
    bar_y = 1420
    progress = seconds / total_seconds if seconds > 0 else 0
    draw_progress_bar(draw, bar_x, bar_y, bar_width, BAR_HEIGHT, progress, TRACK_COLOR, OUTLINE_COLOR)

    bbox3 = draw.textbbox((0, 0), BRAND_TEXT, font=brand_font)
    tw3 = bbox3[2] - bbox3[0]
    draw.text(((WIDTH - tw3) // 2, BRAND_Y), BRAND_TEXT, font=brand_font, fill="#FFFFFF")

    return img


if __name__ == "__main__":
    for s in range(10, -1, -1):
        frame = generate_frame(s)
        frame.save(f"frame_{s:02d}.png")
    print("rendered frames 10..0")
