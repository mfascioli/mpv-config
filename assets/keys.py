#!/usr/bin/env python3
"""Generate assets/keys.png, the keyboard map embedded in the README.

The same visual language as assets/banner.py: charcoal gradient, faint grid,
amber #FCBE11 glow, corner brackets and the bundled Fira Sans Condensed (SIL
OFL). Everything is drawn deterministically, so every label is exact and the
image can be regenerated on any system with Pillow.

    python3 assets/keys.py

Pillow is the only dependency. The old PowerShell generator targeted
System.Drawing and only ran on Windows; this port keeps the same 1600x900
layout and palette while making the asset reproducible from Linux and macOS.
"""

from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import banner  # noqa: E402  (same folder, shared palette and helpers)

W, H = 1600, 900

AMBER = (252, 190, 17)
AMBER_SOFT = (255, 216, 107)
AMBER_DIM = (201, 154, 38)
WARM_WHITE = (242, 232, 206)
GREY = (107, 107, 114)
BG_TOP = (11, 11, 12)
BG_BOTTOM = (22, 19, 16)
DIM_FILL_A = (27, 27, 30)
DIM_FILL_B = (18, 18, 21)
DIM_BORDER = (45, 45, 51)
ACT_FILL_A = (43, 35, 10)
ACT_FILL_B = (23, 18, 4)

FONT_DIR = HERE / "banner-fonts"
ARROW_FONT = Path("/usr/share/fonts/TTF/DejaVuSans.ttf")


def fira(weight, size):
    return ImageFont.truetype(str(FONT_DIR / banner.FONT_FILES[weight]), size)


F_KEY = fira("regular", 9)
F_LABEL = fira("semibold", 10)
F_LABEL_S = fira("semibold", 9)
F_LABEL_L = fira("semibold", 14)
F_DIGIT = fira("semibold", 22)
F_ARROW = ImageFont.truetype(str(ARROW_FONT), 16) if ARROW_FONT.exists() else F_LABEL
F_ARROW_L = fira("semibold", 10)
F_TITLE = fira("semibold", 42)
F_SUB = fira("regular", 15)
F_SMALL = fira("regular", 15)
F_TINY = fira("regular", 9)
F_COMBO = fira("semibold", 13)
F_COMBO_L = fira("semibold", 14)

MINUS = "\u2212"
TIMES = "\u00d7"
ENDASH = "\u2013"
DOT = "\u00b7"
ARR_UP = "\u2191"
ARR_DN = "\u2193"
ARR_LF = "\u2190"
ARR_RT = "\u2192"


def rounded_gradient(w, h, radius, top, bottom):
    """A vertical gradient clipped to a rounded rectangle."""
    grad = banner.vertical_gradient(w, h, top, bottom)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, w - 1, h - 1], radius=radius, fill=255
    )
    grad.putalpha(mask)
    return grad


def overlay(img, draw_fn):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer))
    return Image.alpha_composite(img, layer)


def draw_centered(d, box, text, font, fill, spacing=0):
    """Draw text centered inside (x0, y0, x1, y1), honouring newlines."""
    x0, y0, x1, y1 = box
    lines = text.split("\n") if text else [""]
    ascent, descent = font.getmetrics()
    line_h = ascent + descent
    total_h = line_h * len(lines) + spacing * (len(lines) - 1)
    y = (y0 + y1) / 2 - total_h / 2
    for line in lines:
        bb = d.textbbox((0, 0), line, font=font)
        tw = bb[2] - bb[0]
        d.text(
            ((x0 + x1) / 2 - tw / 2 - bb[0], y),
            line,
            font=font,
            fill=fill,
        )
        y += line_h + spacing


def draw_key(img, x, y, w, h, name, label, active, style="normal"):
    radius = 7

    if active:
        for i in (3, 2, 1):
            grow = i * 2.5
            r = 7 + grow
            img = overlay(
                img,
                lambda d, x=x, y=y, w=w, h=h, grow=grow, r=r: d.rounded_rectangle(
                    [x - grow, y - grow, x + w + grow, y + h + grow],
                    radius=r,
                    fill=(252, 190, 17, 8),
                ),
            )

    fill = rounded_gradient(
        w, h, radius, ACT_FILL_A if active else DIM_FILL_A,
        ACT_FILL_B if active else DIM_FILL_B,
    )
    img.alpha_composite(fill, (int(x), int(y)))

    border = AMBER if active else DIM_BORDER
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(
        [x, y, x + w - 1, y + h - 1],
        radius=radius,
        outline=border,
        width=2 if active else 1,
    )

    name_color = AMBER_DIM if active else GREY
    label_color = WARM_WHITE if active else GREY

    if name:
        d.text((x + 7, y + 4), name, font=F_KEY, fill=name_color)

    if not label:
        return img

    if style == "digit":
        draw_centered(d, (x, y + 2, x + w, y + h - 6), label, F_DIGIT, label_color)
    elif style == "arrow":
        draw_centered(d, (x, y + 6, x + w, y + 40), label, F_ARROW, label_color)
        draw_centered(d, (x, y + 40, x + w, y + 62), "", F_ARROW_L, label_color)
    else:
        size = {
            "big": F_LABEL_L,
            "xs": F_LABEL_S,
            "small": F_LABEL_S,
            "normal": F_LABEL,
        }.get(style, F_LABEL)
        draw_centered(d, (x + 3, y + 17, x + w - 3, y + h - 3), label, size, label_color)

    return img


def arrow_key(img, x, y, glyph, label):
    img = draw_key(img, x, y, 60, 60, glyph, "", True, "arrow")
    d = ImageDraw.Draw(img)
    draw_centered(d, (x, y + 6, x + 60, y + 40), glyph, F_ARROW, WARM_WHITE)
    draw_centered(d, (x, y + 40, x + 60, y + 62), label, F_ARROW_L, WARM_WHITE)
    return img


def main():
    img = banner.vertical_gradient(W, H, BG_TOP, BG_BOTTOM)
    img = banner.add_glow(img, 625, 365, 575, 235, 26)
    img = banner.add_grid(img, step=64, alpha=9)

    # HUD frame and corner ticks.
    def frame(d):
        d.rectangle([20, 20, W - 21, H - 21], outline=(252, 190, 17, 40), width=1)
        for x, y, dx, dy in (
            (26, 26, 1, 1),
            (W - 26, 26, -1, 1),
            (26, H - 26, 1, -1),
            (W - 26, H - 26, -1, -1),
        ):
            d.line([(x, y), (x + dx * 40, y)], fill=(252, 190, 17, 255), width=2)
            d.line([(x, y), (x, y + dy * 40)], fill=(252, 190, 17, 255), width=2)

    img = overlay(img, frame)
    d = ImageDraw.Draw(img)

    # Header.
    d.text((40, 30), "MPV KEYBINDINGS", font=F_TITLE, fill=AMBER)
    d.text((44, 92), f"personal mpv config  {DOT}  keybindings", font=F_SUB, fill=GREY)
    d.text((1560, 50), "v1.4.1", font=F_TINY, fill=GREY, anchor="ra")

    def rule(d):
        d.line([(40, 122), (1560, 122)], fill=(252, 190, 17, 70), width=1)

    img = overlay(img, rule)
    d = ImageDraw.Draw(img)

    # Geometry: 15-column ortholinear grid, numpad continues it to the right.
    kw, kh, gap = 60, 60, 5
    u = kw + gap
    x0 = 40
    yf = 148
    y1 = yf + u
    y2 = y1 + u
    y3 = y2 + u
    y4 = y3 + u
    y5 = y4 + u

    def x(n):
        return x0 + n * u

    # Function row.
    img = draw_key(img, x(0), yf, kw, kh, "ESC", "QUIT", True, "big")
    for i in range(1, 13):
        key_name = f"F{i}"
        img = draw_key(
            img, x(i), yf, kw, kh, key_name, "SHOT" if i == 10 else "", i == 10
        )
    img = draw_key(img, x(13), yf, kw, kh, "PRINT", "", False)
    img = draw_key(img, x(14), yf, kw, kh, "SCROLL", "", False)

    # Number row.
    img = draw_key(img, x(0), y1, kw, kh, "`", "", False)
    img = draw_key(img, x(1), y1, kw, kh, "1", f"NO\nPROCESSING", True, "xs")
    img = draw_key(img, x(2), y1, kw, kh, "2", "CINEMATIC", True, "small")
    img = draw_key(img, x(3), y1, kw, kh, "3", "BALANCED", True, "small")
    img = draw_key(img, x(4), y1, kw, kh, "4", f"NIGHT\nMODE", True, "small")
    for i in range(5, 11):
        img = draw_key(img, x(i), y1, kw, kh, str(i % 10) if i < 10 else "0", "", False)
    img = draw_key(img, x(11), y1, kw, kh, "-", "", False)
    img = draw_key(img, x(12), y1, kw, kh, "=", "", False)
    img = draw_key(img, x(13), y1, 2 * u - gap, kh, "BACKSPACE", f"SPEED 1{TIMES}", True)

    # Tab row.
    img = draw_key(img, x(0), y2, 2 * u - gap, kh, "TAB", "", False)
    img = draw_key(img, x(2), y2, kw, kh, "Q", "SUBS UP", True)
    img = draw_key(img, x(3), y2, kw, kh, "W", "SUBS DOWN", True)
    img = draw_key(img, x(4), y2, kw, kh, "E", "", False)
    img = draw_key(img, x(5), y2, kw, kh, "R", "", False)
    img = draw_key(img, x(6), y2, kw, kh, "T", "ON TOP", True)
    img = draw_key(img, x(7), y2, kw, kh, "Y", "", False)
    img = draw_key(img, x(8), y2, kw, kh, "U", "", False)
    img = draw_key(img, x(9), y2, kw, kh, "I", "", False)
    img = draw_key(img, x(10), y2, kw, kh, "O", "", False)
    img = draw_key(img, x(11), y2, kw, kh, "P", "", False)
    img = draw_key(img, x(12), y2, kw, kh, "[", "SLOWER", True)
    img = draw_key(img, x(13), y2, kw, kh, "]", "FASTER", True)
    img = draw_key(img, x(14), y2, kw, kh, "\\", "", False)

    # Caps row.
    img = draw_key(img, x(0), y3, 2 * u - gap, kh, "CAPS", "", False)
    img = draw_key(img, x(2), y3, kw, kh, "A", f"DELAY\n{MINUS}100", True, "small")
    img = draw_key(img, x(3), y3, kw, kh, "S", "DELAY\n+100", True, "small")
    for i, name in enumerate(("D", "F", "G", "H", "J", "K", "L"), start=4):
        img = draw_key(img, x(i), y3, kw, kh, name, "", False)
    img = draw_key(img, x(11), y3, kw, kh, ";", "", False)
    img = draw_key(img, x(12), y3, kw, kh, "'", "", False)
    img = draw_key(img, x(13), y3, 2 * u - gap, kh, "ENTER", "", False)

    # Shift row.
    img = draw_key(img, x(0), y4, 2 * u - gap, kh, "SHIFT", "", False)
    img = draw_key(img, x(2), y4, kw, kh, "Z", "", False)
    img = draw_key(img, x(3), y4, kw, kh, "X", "", False)
    img = draw_key(img, x(4), y4, kw, kh, "C", "AUTOCROP", True, "small")
    img = draw_key(img, x(5), y4, kw, kh, "V", "VISIBLE", True, "small")
    img = draw_key(img, x(6), y4, kw, kh, "B", "DEBAND", True)
    img = draw_key(img, x(7), y4, kw, kh, "N", "", False)
    img = draw_key(img, x(8), y4, kw, kh, "M", "MUTE", True)
    img = draw_key(img, x(9), y4, kw, kh, ",", "", False)
    img = draw_key(img, x(10), y4, kw, kh, ".", "", False)
    img = draw_key(img, x(11), y4, kw, kh, "/", "", False)
    img = draw_key(img, x(12), y4, 3 * u - gap, kh, "SHIFT", "", False)

    # Bottom row.
    img = draw_key(img, x(0), y5, 2 * u - gap, kh, "CTRL", "", False)
    img = draw_key(img, x(2), y5, kw, kh, "WIN", "", False)
    img = draw_key(img, x(3), y5, kw, kh, "ALT", "", False)
    img = draw_key(img, x(4), y5, 6 * u - gap, kh, "SPACE", "PAUSE / RESUME", True)
    img = draw_key(img, x(10), y5, kw, kh, "ALT", "", False)
    img = draw_key(img, x(11), y5, kw, kh, "FN", "", False)
    img = draw_key(img, x(12), y5, kw, kh, "MENU", "", False)
    img = draw_key(img, x(13), y5, 2 * u - gap, kh, "CTRL", "", False)

    # Numpad.
    nx = 1015

    def nx_at(n):
        return nx + n * u

    na, nb, nc, nd, ne = yf, y1, y2, y3, y4
    img = draw_key(img, nx_at(0), na, kw, kh, "NUM", "", False)
    img = draw_key(img, nx_at(1), na, kw, kh, "/", f"VOL {MINUS}2", True)
    img = draw_key(img, nx_at(2), na, kw, kh, "*", "VOL +2", True)
    img = draw_key(img, nx_at(3), na, kw, kh, MINUS, "SUBS\nSIZE", True, "small")

    for i, digit in enumerate(("7", "8", "9")):
        img = draw_key(img, nx_at(i), nb, kw, kh, "", digit, True, "digit")
    img = draw_key(img, nx_at(3), nb, kw, 2 * kh + gap, "+", "SUBS\nSIZE", True, "small")

    for i, digit in enumerate(("4", "5", "6")):
        img = draw_key(img, nx_at(i), nc, kw, kh, "", digit, True, "digit")

    for i, digit in enumerate(("1", "2", "3")):
        img = draw_key(img, nx_at(i), nd, kw, kh, "", digit, True, "digit")
    img = draw_key(img, nx_at(3), nd, kw, 2 * kh + gap, "ENTER", "", False)

    img = draw_key(img, nx_at(0), ne, 2 * u - gap, kh, "", "0", True, "digit")
    img = draw_key(img, nx_at(2), ne, kw, kh, ".", "", False)

    d = ImageDraw.Draw(img)
    draw_centered(
        d,
        (nx, ne + kh + 12, nx + 4 * u - gap, ne + kh + 36),
        f"VOLUME 0{ENDASH}100 %",
        F_LABEL_L,
        AMBER,
    )
    draw_centered(
        d,
        (nx, ne + kh + 38, nx + 4 * u - gap, ne + kh + 58),
        f"11.1 % per step  {DOT}  0 is silent",
        F_SMALL,
        GREY,
    )

    # Arrows.
    ax = nx
    ay = 560
    img = arrow_key(img, nx_at(1), ay, ARR_UP, "SEEK +60")
    img = arrow_key(img, nx_at(0), ay + u, ARR_LF, f"SEEK {MINUS}5")
    img = arrow_key(img, nx_at(1), ay + u, ARR_DN, f"SEEK {MINUS}60")
    img = arrow_key(img, nx_at(2), ay + u, ARR_RT, "SEEK +5")
    d = ImageDraw.Draw(img)
    draw_centered(
        d,
        (ax, ay + 2 * u + 10, ax + 4 * u - gap, ay + 2 * u + 32),
        f"ARROWS  {DOT}  SEEK",
        F_SMALL,
        GREY,
    )

    # Mouse panel.
    mx, my, mw, mh = 1296, 148, 264, 580
    img = overlay(
        img,
        lambda d: d.rounded_rectangle(
            [mx, my, mx + mw, my + mh],
            radius=12,
            fill=(27, 27, 30, 22),
            outline=(252, 190, 17, 55),
            width=1,
        ),
    )
    d = ImageDraw.Draw(img)
    d.text((mx + 18, my + 14), "MOUSE", font=F_LABEL_L, fill=AMBER)

    bx, by, bw, bh = mx + 67, my + 47, 130, 220
    body = rounded_gradient(bw, bh, 52, DIM_FILL_A, DIM_FILL_B)
    img.alpha_composite(body, (bx, by))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(
        [bx, by, bx + bw - 1, by + bh - 1],
        radius=52,
        outline=DIM_BORDER,
        width=2,
    )

    def splits(d):
        d.line([(bx + bw / 2, by + 10), (bx + bw / 2, by + 96)], fill=(107, 107, 114, 110), width=1)
        d.line([(bx + 12, by + 96), (bx + bw - 12, by + 96)], fill=(107, 107, 114, 110), width=1)

    img = overlay(img, splits)

    wx, wy = bx + bw // 2 - 9, by + 30
    img = overlay(
        img,
        lambda d: d.rounded_rectangle(
            [wx, wy, wx + 18, wy + 44], radius=8, fill=AMBER, outline=(31, 31, 31, 255), width=1
        ),
    )

    d = ImageDraw.Draw(img)
    mouse_rows = (
        ("CTRL+WHEEL", "ZOOM"),
        ("ALT+BACKSPACE", "RESET ZOOM"),
        ("CTRL+DRAG", "PAN"),
        ("RIGHT CLICK", "MENU"),
        ("LEFT CLICK", "UI"),
    )
    mry = my + 352
    for combo, action in mouse_rows:
        d.text((mx + 16, mry + 12), combo, font=F_COMBO, fill=AMBER_SOFT, anchor="lm")
        d.text((mx + 150, mry + 12), action, font=F_SMALL, fill=GREY, anchor="lm")
        mry += 32

    # Combos legend.
    lx, ly = 40, 570
    d.text((lx, ly), "COMBOS", font=F_LABEL_L, fill=AMBER)
    combos = (
        ("SHIFT+F10", "screenshot with subtitles"),
        ("CTRL+WHEEL", "zoom in / out"),
        ("ALT+BACKSPACE", "reset zoom and pan"),
        ("CTRL+DRAG", "pan the zoomed image"),
        ("SHIFT+ESC", "quit and save position"),
        ("CTRL+D", "autodeint"),
        ("CTRL+C", "force quit"),
        ("SHIFT+A", f"fine delay {MINUS}10 ms"),
        ("SHIFT+S", "fine delay +10 ms"),
        ("ALT+0", "reset subtitle delay + position"),
    )
    for i, (combo, action) in enumerate(combos):
        cx = lx + (i // 5) * 490
        cy = ly + 34 + (i % 5) * 26
        d.text((cx, cy + 12), combo, font=F_COMBO_L, fill=AMBER_SOFT, anchor="lm")
        d.text((cx + 158, cy + 12), action, font=F_SMALL, fill=GREY, anchor="lm")

    # Footer.
    def footer(d):
        d.line([(40, 812), (1560, 812)], fill=(252, 190, 17, 40), width=1)

    img = overlay(img, footer)
    d = ImageDraw.Draw(img)
    d.text(
        (40, 828),
        f"ESC leaves fullscreen first; the next press quits  {DOT}  q / w move subtitles into the black bars of any letterboxed source",
        font=F_SMALL,
        fill=WARM_WHITE,
    )
    d.text(
        (40, 854),
        f"Ctrl+wheel zooms and Alt+Backspace resets  {DOT}  autocrop runs 10 s after playback starts (C toggles)  {DOT}  numpad + / {MINUS} resize subtitles",
        font=F_SMALL,
        fill=GREY,
    )

    out = HERE / "keys.png"
    img.convert("RGB").save(out, "PNG")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
