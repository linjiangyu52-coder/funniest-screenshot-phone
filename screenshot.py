#!/usr/bin/env python3
"""Draw a funny phone screenshot: a wrong-number text exchange.

The joke: a stranger is convinced the reader is his best man.
Output: screenshot.png, 780 x 1024, a plain iMessage-style chat that reads
as a genuine captured phone screen. Pillow only; no network.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 780, 1024
BG = (255, 255, 255)
GREY_BUBBLE = (233, 233, 235)
BLUE_BUBBLE = (0, 122, 255)
GREY_TEXT = (0, 0, 0)
BLUE_TEXT = (255, 255, 255)
DIM = (142, 142, 147)
HEADER_LINE = (210, 210, 214)

FONT = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"

MESSAGES = [
    ("in", "Hey man, are you ready for Saturday?"),
    ("out", "Who is this?"),
    ("in", "It's Dave. You're my best man, remember?"),
    ("out", "I think you have the wrong number"),
    ("in", "No I don't. You're literally in the wedding photos I sent last week"),
    ("out", "Dave, I have never met you in my life"),
    ("in", "Ok fine. Can you still be best man? The other guy cancelled"),
]

# The last outgoing bubble (index 5) gets a "Delivered" receipt underneath.
DELIVERED_AFTER = 5


def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT, size)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_bubble(draw, side, text, y):
    fnt = font(27)
    max_w = 520
    lines = wrap(draw, text, fnt, max_w)
    line_h = 37
    text_w = max(draw.textlength(line, font=fnt) for line in lines)
    pad_x, pad_y = 20, 12
    bw = int(text_w + pad_x * 2)
    bh = len(lines) * line_h + pad_y * 2
    x = 16 if side == "in" else W - 16 - bw
    draw.rounded_rectangle([x, y, x + bw, y + bh], radius=22,
                           fill=GREY_BUBBLE if side == "in" else BLUE_BUBBLE)
    tx = x + pad_x
    ty = y + pad_y
    for line in lines:
        draw.text((tx, ty), line, font=fnt,
                  fill=GREY_TEXT if side == "in" else BLUE_TEXT)
        ty += line_h
    return y + bh, (x, bw)


def draw_receipt(draw, bubble_x, bubble_w, y):
    draw.text((bubble_x + bubble_w, y), "Delivered", font=font(20),
              fill=DIM, anchor="ra")


def draw_status_bar(draw):
    draw.text((28, 14), "9:41", font=font(26, bold=True), fill=(0, 0, 0))
    # signal bars
    bx = W - 170
    for i, h in enumerate((8, 12, 16, 20)):
        draw.rectangle([bx + i * 9, 34 - h, bx + i * 9 + 6, 34], fill=(0, 0, 0))
    draw.text((bx + 44, 12), "5G", font=font(24, bold=True), fill=(0, 0, 0))
    # battery
    draw.rounded_rectangle([W - 62, 14, W - 30, 34], radius=5,
                           outline=(0, 0, 0), width=2)
    draw.rectangle([W - 60, 16, W - 35, 32], fill=(0, 0, 0))
    draw.rectangle([W - 28, 19, W - 25, 29], fill=(0, 0, 0))


def draw_header(draw):
    # back chevron
    draw.line([(28, 78), (16, 92), (28, 106)], fill=(0, 122, 255), width=4)
    # avatar: grey circle with a person glyph
    cx, cy, r = W // 2, 92, 26
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(200, 200, 205))
    draw.ellipse([cx - 8, cy - 14, cx + 8, cy + 2], fill=(255, 255, 255))
    draw.pieslice([cx - 17, cy - 2, cx + 17, cy + 26], 180, 360, fill=(255, 255, 255))
    draw.text((W // 2, 122), "+1 (415) 555-0132", font=font(24, bold=True),
              fill=(0, 0, 0), anchor="ma")
    draw.text((W // 2, 150), "iMessage", font=font(22), fill=DIM, anchor="ma")
    draw.line([(0, 182), (W, 182)], fill=HEADER_LINE, width=1)


def draw_input_bar(draw):
    y = H - 108
    # "+" button left of the field
    draw.ellipse([14, y + 8, 46, y + 40], outline=(180, 180, 185), width=2)
    draw.line([(30, y + 16), (30, y + 32)], fill=(180, 180, 185), width=3)
    draw.line([(22, y + 24), (38, y + 24)], fill=(180, 180, 185), width=3)
    draw.rounded_rectangle([56, y, W - 70, y + 52], radius=26,
                           outline=(200, 200, 205), width=2)
    draw.text((76, y + 11), "iMessage", font=font(26), fill=(180, 180, 185))
    draw.ellipse([W - 56, y + 6, W - 16, y + 46], fill=(0, 122, 255))
    draw.line([(W - 36, y + 34), (W - 36, y + 18)], fill=(255, 255, 255), width=4)
    draw.line([(W - 44, y + 26), (W - 36, y + 18), (W - 28, y + 26)],
              fill=(255, 255, 255), width=4)
    # home indicator
    draw.rounded_rectangle([W // 2 - 70, H - 22, W // 2 + 70, H - 15],
                           radius=4, fill=(0, 0, 0))


def main():
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    draw_status_bar(draw)
    draw_header(draw)
    draw.text((W // 2, 196), "Today 9:41 AM", font=font(22), fill=DIM, anchor="ma")
    y = 232
    for i, (side, text) in enumerate(MESSAGES):
        y, (bx, bw) = draw_bubble(draw, side, text, y)
        if i == DELIVERED_AFTER:
            draw_receipt(draw, bx, bw, y + 4)
            y += 30
        y += 12
    draw_input_bar(draw)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "screenshot.png")
    img.save(out, "PNG")
    print("wrote", out, img.size, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
