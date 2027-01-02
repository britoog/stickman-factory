"""Stickman factory v2 - flat vector cartoon style.

Usage: python3 factory2.py series/water-war 1 [--fps 30] [--preview] [--workers 4] [--platform tiktok]

Everything is drawn by code (no GPU needed):
  narration (Kokoro, CPU) -> lip-sync envelope from the voice track ->
  frames (code-drawn illustrated backgrounds + vector characters with
  talking mouths, blinking eyes, brows + effects + camera + crossfades +
  karaoke captions, name tags, title card) -> ffmpeg (parallel segments).
"""
import argparse, json, math, os, pathlib, random, subprocess, sys
from multiprocessing import Pool

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
ROOT = pathlib.Path(__file__).parent
import styles  # noqa: E402
FONTS = ROOT / "fonts"


def _font(name, fallback):
    p = FONTS / name
    return str(p if p.exists() else fallback)


FONT = _font("Inter-ExtraBold.otf", "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf")
MONO = _font("JetBrainsMono-ExtraBold.ttf", "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-ExtraBold.ttf")
SS = 2          # supersampling for characters
K = 1.5         # background cache resolution factor (keeps camera zooms crisp)
UNIT = 1.15     # pixels per character unit at s=1
YELLOW = (255, 210, 63)
_fonts = {}


def font(path, size):
    key = (path, int(size))
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(path, int(size))
    return _fonts[key]


# ---------------------------------------------------------------- helpers
def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def back_out(t):
    t = max(0.0, min(1.0, t))
    c = 1.9
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2


def lerp(a, b, t):
    return a + (b - a) * t


def rgb(c):
    if isinstance(c, tuple):
        return c[:3]
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def shade(c, f):
    r, g, b = rgb(c)
    if f < 1:
        return (int(r * f), int(g * f), int(b * f))
    return tuple(int(v + (255 - v) * (f - 1)) for v in (r, g, b))


def mix(a, b, t):
    a, b = rgb(a), rgb(b)
    return tuple(int(lerp(a[i], b[i], t)) for i in range(3))


# ---------------------------------------------------------------- narration
def mouth_envelope(wav, fps, n):
    audio, sr = sf.read(str(wav))
    if audio.ndim > 1:
        audio = audio.mean(1)
    hop = sr / fps
    env = np.zeros(n)
    for i in range(n):
        a = int(i * hop - hop * 0.6)
        b = int(i * hop + hop * 0.6)
        seg = audio[max(0, a):max(0, b)]
        env[i] = math.sqrt(float(np.mean(seg ** 2))) if len(seg) else 0
    voiced = env[env > 0.01]
    ref = np.percentile(voiced, 90) if len(voiced) else 1
    o = np.clip((env / ref - 0.12) / 0.75, 0, 1)
    # cartoon feel: update mouth at 15 fps and quantize to 4 shapes
    step = max(1, fps // 15)
    for i in range(0, n, step):
        o[i:i + step] = o[i]
    return np.round(o * 3) / 3


# ---------------------------------------------------------------- items
def draw_item(d, item, hx, hy, u, t, anim):
    """Held item at hand (character facing right). Returns nozzle tip."""
    item, _, anim_color = item.partition(":")
    def R(x0, y0, x1, y1, r, fill, ow=4):
        d.rounded_rectangle([hx + x0 * u, hy + y0 * u, hx + x1 * u, hy + y1 * u], r * u,
                            fill=fill, outline=shade(fill, 0.6), width=max(1, int(ow * u)))

    def E(x0, y0, x1, y1, fill, ow=4):
        d.ellipse([hx + x0 * u, hy + y0 * u, hx + x1 * u, hy + y1 * u], fill=fill,
                  outline=shade(fill, 0.6), width=max(1, int(ow * u)))

    if item == "pistol":
        R(-10, -22, 75, 4, 10, (255, 122, 26))
        R(-6, 0, 16, 36, 6, (255, 122, 26))
        E(14, -54, 50, -18, (64, 170, 255))
        d.ellipse([hx + 22 * u, hy - 48 * u, hx + 32 * u, hy - 38 * u], fill=(220, 240, 255))
        return (hx + 76 * u, hy - 9 * u)
    if item == "cannon":
        pump = math.sin(t * 12) * 20 if anim == "pump" else 0
        E(-80, -125, 30, -30, (120, 210, 255))
        d.ellipse([hx - 60 * u, hy - 110 * u, hx - 30 * u, hy - 80 * u], fill=(225, 245, 255))
        R(-70, -42, 160, 12, 18, (40, 110, 255))
        R(158, -32, 196, 2, 8, (255, 204, 0))
        R(20 + pump, 8, 115 + pump, 34, 10, (255, 122, 26))
        d.line([hx - 50 * u, hy - 15 * u, hx + 140 * u, hy - 15 * u], fill=(110, 170, 255), width=int(6 * u))
        return (hx + 198 * u, hy - 15 * u)
    if item == "hose":
        d.line([hx, hy, hx + 40 * u, hy + 70 * u, hx + 10 * u, hy + 190 * u], fill=(40, 160, 70), width=int(18 * u), joint="curve")
        R(-8, -18, 62, 10, 8, (255, 212, 0))
        return (hx + 64 * u, hy - 4 * u)
    if item == "balloon":
        E(-12, -88, 64, 0, (255, 79, 163))
        d.ellipse([hx + 2 * u, hy - 76 * u, hx + 18 * u, hy - 56 * u], fill=(255, 190, 220))
        return (hx + 26 * u, hy - 44 * u)
    if item == "bucket":
        fill = (170, 182, 196)
        d.polygon([(hx - 22 * u, hy - 72 * u), (hx + 82 * u, hy - 72 * u), (hx + 66 * u, hy + 22 * u), (hx - 6 * u, hy + 22 * u)],
                  fill=fill, outline=shade(fill, 0.6), width=int(4 * u))
        E(-22, -84, 82, -60, (80, 180, 255))
        return (hx + 30 * u, hy - 72 * u)
    if item == "pan":
        d.line([hx - 4 * u, hy, hx + 60 * u, hy - 6 * u], fill=(60, 50, 45), width=int(14 * u))
        d.ellipse([hx + 50 * u, hy - 30 * u, hx + 170 * u, hy + 16 * u], fill=(70, 70, 80), outline=(40, 40, 48), width=int(5 * u))
        d.ellipse([hx + 66 * u, hy - 22 * u, hx + 154 * u, hy + 6 * u], fill=(245, 235, 200))
        return (hx + 110 * u, hy - 20 * u)
    if item == "extinguisher":
        R(-30, -10, 30, 120, 22, (220, 40, 40))
        R(-14, -36, 14, -8, 6, (60, 60, 70))
        d.line([hx + 10 * u, hy - 30 * u, hx + 70 * u, hy - 50 * u], fill=(40, 40, 48), width=int(10 * u))
        R(-24, 40, 24, 70, 6, (255, 255, 255))
        return (hx + 74 * u, hy - 52 * u)
    if item == "bag":
        fill = (215, 175, 120)
        d.polygon([(hx - 50 * u, hy + 10 * u), (hx + 70 * u, hy + 10 * u), (hx + 60 * u, hy + 140 * u), (hx - 40 * u, hy + 140 * u)],
                  fill=fill, outline=shade(fill, 0.6), width=int(4 * u))
        E(-30, -30, 20, 20, (110, 190, 80))
        E(10, -40, 60, 14, (240, 90, 70))
        R(-10, -60, 8, 10, 4, (250, 220, 120))
        return (hx + 10 * u, hy - 30 * u)
    if item == "plate":
        E(-20, -26, 170, 22, (250, 250, 250))
        E(10, -40, 140, 6, (245, 200, 90))
        d.ellipse([hx + 50 * u, hy - 44 * u, hx + 80 * u, hy - 30 * u], fill=(120, 190, 80))
        return (hx + 75 * u, hy - 40 * u)
    if item == "towel":
        d.polygon([(hx, hy), (hx + 90 * u, hy - 40 * u), (hx + 110 * u, hy + 40 * u), (hx + 20 * u, hy + 70 * u)],
                  fill=(250, 250, 250), outline=(200, 60, 60), width=int(5 * u))
        return (hx + 60 * u, hy)
    if item == "flowers":
        d.line([hx, hy, hx + 30 * u, hy - 90 * u], fill=(60, 140, 60), width=int(8 * u))
        d.line([hx, hy, hx - 10 * u, hy - 85 * u], fill=(60, 140, 60), width=int(8 * u))
        for fx_, fy_, c_ in ((30, -100, (240, 80, 110)), (-12, -96, (255, 200, 60)), (10, -120, (240, 120, 160))):
            E(fx_ - 20, fy_ - 20, fx_ + 20, fy_ + 20, c_)
        return (hx, hy - 100 * u)
    if item == "phone":
        R(-8, -70, 40, 10, 8, (40, 40, 48))
        d.rectangle([hx - 2 * u, hy - 62 * u, hx + 34 * u, hy - 2 * u], fill=(110, 200, 255))
        return (hx + 16 * u, hy - 30 * u)
    if item == "turkey":       # frozen raw turkey (hard as a rock)
        ice = (170, 215, 255)
        for lx_ in (-30, 120):
            d.line([hx + (lx_ + 40 - 70) * u, hy - 30 * u, hx + (lx_ + 10 - 70) * u, hy - 120 * u], fill=(236, 205, 190), width=int(30 * u))
            E(lx_ - 6 - 70, -150, lx_ + 30 - 70, -112, (250, 250, 250))
        d.ellipse([hx + -110 * u, hy - 70 * u, hx + 120 * u, hy + 70 * u], fill=(238, 210, 196), outline=ice, width=int(8 * u))
        d.ellipse([hx + -80 * u, hy - 50 * u, hx + 20 * u, hy - 10 * u], fill=(250, 232, 222))
        for fx_, fy_ in ((20, 20), (70, -30), (130, 10), (160, -20), (100, 40), (40, -40)):
            d.ellipse([hx + (fx_ - 6 - 70) * u, hy + (fy_ - 6) * u, hx + (fx_ + 6 - 70) * u, hy + (fy_ + 6) * u], fill=(225, 245, 255))
        return (hx + 5 * u, hy - 60 * u)
    if item == "roast":        # golden roasted turkey on a platter
        E(-40 - 50, 20, 210 - 50, 70, (245, 245, 245))
        for lx_ in (-10, 130):
            d.line([hx + (lx_ + 30 - 50) * u, hy + 10 * u, hx + (lx_ + 5 - 50) * u, hy - 70 * u], fill=(170, 95, 40), width=int(28 * u))
            E(lx_ - 10 - 50, -100, lx_ + 22 - 50, -66, (250, 250, 250))
        d.ellipse([hx + -70 * u, hy - 60 * u, hx + 130 * u, hy + 50 * u], fill=(196, 118, 48), outline=(130, 70, 25), width=int(6 * u))
        d.ellipse([hx + -40 * u, hy - 44 * u, hx + 50 * u, hy - 10 * u], fill=(225, 160, 80))
        for gx_ in (-26, 170):
            E(gx_ - 18 - 50, 14, gx_ + 18 - 50, 46, (120, 190, 80))
        return (hx + 30 * u, hy - 60 * u)
    if item == "hairdryer":
        R(-10, -30, 110, 26, 24, (240, 110, 170))
        R(100, -20, 150, 16, 8, (70, 70, 80))
        R(-6, 10, 30, 110, 12, (240, 110, 170))
        E(-26, -26, 18, 22, (255, 170, 210))
        return (hx + 152 * u, hy - 2 * u)
    if item == "bulb":         # smart light bulb (glowing)
        for r_, a_ in ((80, 60), (60, 110)):
            d.ellipse([hx + (30 - r_) * u, hy + (-90 - r_) * u, hx + (30 + r_) * u, hy + (-90 + r_) * u], fill=(255, 240, 150, a_))
        E(-10, -140, 70, -60, (255, 236, 140))
        R(10, -66, 50, -30, 6, (170, 175, 185))
        d.line([hx + 14 * u, hy - 54 * u, hx + 46 * u, hy - 54 * u], fill=(120, 125, 135), width=int(4 * u))
        d.ellipse([hx + 20 * u, hy - 112 * u, hx + 40 * u, hy - 92 * u], fill=(90, 220, 255))
        return (hx + 30 * u, hy - 100 * u)
    if item == "remote":
        R(-10, -80, 34, 20, 10, (50, 50, 60))
        for by_ in (-66, -46, -26):
            d.ellipse([hx + 2 * u, hy + by_ * u, hx + 12 * u, hy + (by_ + 10) * u], fill=(220, 80, 80))
            d.ellipse([hx + 16 * u, hy + by_ * u, hx + 26 * u, hy + (by_ + 10) * u], fill=(200, 200, 210))
        return (hx + 12 * u, hy - 80 * u)
    if item == "clipboard":
        R(-20, -120, 90, 30, 8, (165, 110, 65))
        d.rectangle([hx - 8 * u, hy - 102 * u, hx + 78 * u, hy + 18 * u], fill=(250, 250, 245))
        for k_ in range(5):
            d.line([hx + 4 * u, hy + (-82 + k_ * 20) * u, hx + (66 - (k_ % 2) * 18) * u, hy + (-82 + k_ * 20) * u],
                   fill=(120, 125, 140), width=max(1, int(5 * u)))
        R(12, -134, 58, -108, 6, (180, 185, 195))
        return (hx + 35 * u, hy - 120 * u)
    if item == "carton":       # moving box carried at chest height
        R(-90, -110, 110, 50, 6, (205, 155, 100), 5)
        d.rectangle([hx - 4 * u, hy - 108 * u, hx + 24 * u, hy + 48 * u], fill=(232, 208, 165))
        return (hx + 10 * u, hy - 110 * u)
    if item == "dumbbell":
        d.line([hx - 60 * u, hy, hx + 60 * u, hy], fill=(170, 175, 185), width=int(16 * u))
        for sx in (-1, 1):
            R(sx * 62 - 14, -44, sx * 62 + 14, 44, 8, (60, 62, 74))
            R(sx * 88 - 11, -30, sx * 88 + 11, 30, 6, (235, 80, 70))
        return (hx, hy - 44 * u)
    if item == "pastel":       # fried pastry / slice in a paper napkin
        d.pieslice([hx - 60 * u, hy - 100 * u, hx + 90 * u, hy + 40 * u], 180, 360, fill=(232, 178, 92), outline=(165, 110, 45), width=int(6 * u))
        for k_ in range(6):
            E(-54 + k_ * 24, -38, -38 + k_ * 24, -22, (205, 145, 65), 2)
        d.polygon([(hx - 62 * u, hy - 24 * u), (hx + 92 * u, hy - 24 * u), (hx + 60 * u, hy + 40 * u), (hx - 30 * u, hy + 40 * u)],
                  fill=(250, 250, 245), outline=(200, 200, 200), width=int(3 * u))
        return (hx + 15 * u, hy - 100 * u)
    if item == "paper":
        R(-16, -120, 84, 14, 4, (252, 252, 246))
        for k_ in range(4):
            d.line([hx + 0 * u, hy + (-98 + k_ * 20) * u, hx + (66 - (k_ % 2) * 20) * u, hy + (-98 + k_ * 20) * u],
                   fill=(130, 135, 150), width=max(1, int(5 * u)))
        d.line([hx + 6 * u, hy - 10 * u, hx + 60 * u, hy - 10 * u], fill=(220, 60, 60), width=max(1, int(4 * u)))
        return (hx + 34 * u, hy - 120 * u)
    if item == "paintcan":     # open can; "paintcan:#rrggbb" picks the paint color
        c_ = rgb(anim_color or "#3f9c74")
        d.arc([hx - 52 * u, hy - 30 * u, hx + 72 * u, hy + 90 * u], 180, 360, fill=(120, 125, 135), width=max(1, int(6 * u)))
        R(-50, 30, 70, 160, 10, (214, 218, 226))
        d.rectangle([hx - 48 * u, hy + 66 * u, hx + 68 * u, hy + 126 * u], fill=c_)
        E(-50, 14, 70, 50, c_)
        d.rounded_rectangle([hx + 34 * u, hy + 30 * u, hx + 52 * u, hy + 100 * u], 9 * u, fill=c_, outline=shade(c_, 0.7), width=max(1, int(3 * u)))
        return (hx + 10 * u, hy + 14 * u)
    if item == "roller":       # paint roller
        c_ = rgb(anim_color or "#8fdcb8")
        d.line([hx, hy + 30 * u, hx, hy - 90 * u, hx + 70 * u, hy - 110 * u, hx + 70 * u, hy - 150 * u], fill=(130, 135, 146), width=int(9 * u), joint="curve")
        R(-11, -40, 11, 46, 8, (235, 90, 70))
        R(-20, -206, 130, -146, 22, c_)
        d.rounded_rectangle([hx - 6 * u, hy - 196 * u, hx + 112 * u, hy - 184 * u], 6 * u, fill=shade(c_, 1.2))
        return (hx + 70 * u, hy - 206 * u)
    if item == "sledge":       # sledgehammer held upright
        d.line([hx, hy + 90 * u, hx, hy - 190 * u], fill=(186, 132, 80), width=int(18 * u))
        R(-70, -250, 70, -176, 10, (96, 100, 114), 5)
        d.rectangle([hx - 62 * u, hy - 238 * u, hx + 62 * u, hy - 226 * u], fill=(150, 155, 168))
        return (hx, hy - 250 * u)
    if item == "sock":         # striped sock hanging from the hand
        draw_sock(d, hx + 6 * u, hy + 6 * u, u * 0.62)
        return (hx, hy)
    if item == "ring":         # engagement ring
        draw_ring(d, hx + 14 * u, hy - 46 * u, u * 0.5)
        return (hx + 14 * u, hy - 100 * u)
    if item == "glove":        # rubber glove, held up
        c_ = (120, 205, 235)
        for k_ in range(4):
            R(-30 + k_ * 20, -128 + abs(k_ - 1.4) * 9, -12 + k_ * 20, -50, 9, c_)
        R(-32, -76, 50, 20, 18, c_)
        R(40, -72, 72, -52, 9, c_)
        return (hx + 10 * u, hy - 128 * u)
    if item == "flashlight":
        d.polygon([(hx + 84 * u, hy - 22 * u), (hx + 380 * u, hy - 60 * u), (hx + 380 * u, hy + 210 * u), (hx + 84 * u, hy + 16 * u)], fill=(255, 244, 170, 120))
        R(-20, -18, 60, 12, 8, (70, 74, 90))
        R(56, -30, 88, 24, 8, (235, 180, 60))
        return (hx + 88 * u, hy)
    if item == "poopbag":      # knotted little green bag
        c_ = (110, 200, 120)
        d.polygon([(hx - 20 * u, hy - 4 * u), (hx + 22 * u, hy - 4 * u), (hx + 4 * u, hy + 30 * u)], fill=c_, outline=shade(c_, 0.6), width=max(1, int(4 * u)))
        E(-38, 20, 46, 108, c_)
        d.arc([hx - 22 * u, hy + 36 * u, hx + 10 * u, hy + 76 * u], 150, 260, fill=shade(c_, 1.3), width=max(1, int(6 * u)))
        return (hx, hy + 20 * u)
    if item == "manual":       # thick binder with a paw on the cover
        R(-46, -130, 96, 40, 8, (250, 250, 245))
        R(-56, -138, 84, 34, 8, (226, 84, 110))
        d.rectangle([hx - 50 * u, hy - 134 * u, hx - 34 * u, hy + 30 * u], fill=(170, 50, 78))
        for px_, py_, r_ in ((22, -38, 24), (-8, -70, 10), (12, -84, 11), (34, -84, 11), (54, -68, 10)):
            d.ellipse([hx + (px_ - r_) * u, hy + (py_ - r_) * u, hx + (px_ + r_) * u, hy + (py_ + r_) * u], fill=(255, 244, 226))
        return (hx + 20 * u, hy - 138 * u)
    if item == "wrench":       # open-end wrench held upright
        c_ = (168, 176, 190)
        d.line([hx, hy + 60 * u, hx, hy - 110 * u], fill=shade(c_, 0.6), width=int(30 * u))
        d.line([hx, hy + 60 * u, hx, hy - 110 * u], fill=c_, width=int(21 * u))
        d.arc([hx - 44 * u, hy - 186 * u, hx + 44 * u, hy - 98 * u], -45, 225, fill=shade(c_, 0.6), width=int(30 * u))
        d.arc([hx - 41 * u, hy - 183 * u, hx + 41 * u, hy - 101 * u], -42, 222, fill=c_, width=int(22 * u))
        return (hx, hy - 180 * u)
    if item == "cat":
        draw_cat(d, hx + 10 * u, hy + 50 * u, u * 0.8)
        return (hx + 10 * u, hy - 90 * u)
    return (hx, hy)


def draw_cat(d, x, y, u, t=0.0):
    """Sitting orange cat; (x, y) is the middle of its base."""
    c, o = (240, 160, 70), (165, 95, 30)
    w = max(1, int(5 * u))

    def E(x0, y0, x1, y1, fill, out=o):
        d.ellipse([x + x0 * u, y + y0 * u, x + x1 * u, y + y1 * u], fill=fill, outline=out, width=w)
    tail = math.sin(t * 4) * 14
    d.line([(x + 55 * u, y - 20 * u), (x + 105 * u, y - 40 * u), (x + (112 + tail) * u, y - 110 * u)],
           fill=c, width=int(24 * u), joint="curve")
    E(-65, -120, 65, 0, c)
    E(-36, -92, 36, -6, (255, 232, 200), (255, 232, 200))
    for sx in (-1, 1):
        d.polygon([(x + sx * 66 * u, y - 190 * u), (x + sx * 60 * u, y - 268 * u), (x + sx * 14 * u, y - 222 * u)], fill=c, outline=o, width=w)
        E(sx * 30 - 22, -26, sx * 30 + 22, 4, c)
    E(-78, -236, 78, -104, c)
    for k in (-20, 0, 20):
        d.line([(x + k * u, y - 232 * u), (x + k * 0.8 * u, y - 206 * u)], fill=o, width=int(8 * u))
    for sx in (-1, 1):
        E(sx * 32 - 17, -192, sx * 32 + 17, -154, (255, 255, 255), (60, 45, 40))
        d.ellipse([x + (sx * 32 - 8) * u, y - 186 * u, x + (sx * 32 + 8) * u, y - 160 * u], fill=(30, 25, 25))
        for k in (-8, 6):
            d.line([(x + sx * 44 * u, y - 138 * u), (x + sx * 98 * u, y + (-138 + k) * u)], fill=(90, 70, 60), width=max(1, int(3 * u)))
    d.polygon([(x - 9 * u, y - 150 * u), (x + 9 * u, y - 150 * u), (x, y - 139 * u)], fill=(220, 100, 110))
    d.arc([x - 18 * u, y - 146 * u, x, y - 128 * u], 0, 180, fill=(90, 50, 40), width=max(1, int(4 * u)))
    d.arc([x, y - 146 * u, x + 18 * u, y - 128 * u], 0, 180, fill=(90, 50, 40), width=max(1, int(4 * u)))


def draw_sock(d, x, y, u):
    """Striped sock hanging from (x, y) (top of the cuff)."""
    c, w = (250, 246, 236), max(1, int(6 * u))
    o = (120, 110, 130)
    d.line([(x, y + 20 * u), (x, y + 150 * u), (x + 80 * u, y + 190 * u)], fill=o, width=int(88 * u), joint="curve")
    d.ellipse([x + 36 * u, y + 146 * u, x + 124 * u, y + 234 * u], fill=o)
    d.ellipse([x - 44 * u, y + 106 * u, x + 44 * u, y + 194 * u], fill=o)
    d.line([(x, y + 20 * u), (x, y + 150 * u), (x + 80 * u, y + 190 * u)], fill=c, width=int(76 * u), joint="curve")
    d.ellipse([x - 38 * u, y + 112 * u, x + 38 * u, y + 188 * u], fill=c)
    d.ellipse([x + 42 * u, y + 152 * u, x + 118 * u, y + 228 * u], fill=(226, 84, 110))
    for k in range(3):
        d.rectangle([x - 38 * u, y + (44 + k * 30) * u, x + 38 * u, y + (58 + k * 30) * u], fill=(92, 110, 210) if k % 2 else (226, 84, 110))
    d.rounded_rectangle([x - 46 * u, y, x + 46 * u, y + 32 * u], 8 * u, fill=(226, 84, 110), outline=(150, 46, 70), width=w)


def draw_ring(d, x, y, u, gem=True):
    """Ring centered at (x, y); gem=False is a plain curtain ring."""
    c = (246, 200, 70) if gem else (176, 182, 194)
    for col, ww in ((shade(c, 0.6), 30), (c, 18)):
        d.ellipse([x - 62 * u, y - 62 * u, x + 62 * u, y + 62 * u], outline=col, width=max(2, int(ww * u)))
    if gem:
        d.polygon([(x - 44 * u, y - 96 * u), (x - 22 * u, y - 122 * u), (x + 22 * u, y - 122 * u), (x + 44 * u, y - 96 * u), (x, y - 48 * u)],
                  fill=(170, 236, 255), outline=(70, 150, 190), width=max(1, int(6 * u)))
        d.line([(x - 44 * u, y - 96 * u), (x + 44 * u, y - 96 * u)], fill=(70, 150, 190), width=max(1, int(4 * u)))
    else:
        d.ellipse([x - 13 * u, y - 92 * u, x + 13 * u, y - 62 * u], outline=shade(c, 0.6), width=max(2, int(8 * u)))


def draw_dog(d, x, y, u, t=0.0, expr="normal", look=0.5, item=None, collar=(40, 150, 170), bow=False):
    """Sitting caramel mutt; (x, y) is the middle of its base. look: -1..1 (where head and eyes point)."""
    c, dark, cream = (206, 152, 92), (112, 72, 46), (250, 234, 206)
    o, w = (104, 66, 40), max(1, int(6 * u))

    def E(x0, y0, x1, y1, fill, out=o):
        d.ellipse([x + x0 * u, y + y0 * u, x + x1 * u, y + y1 * u], fill=fill, outline=out, width=w)
    wag = math.sin(t * (16 if expr == "happy" else 5)) * (34 if expr == "happy" else 10)
    if expr in ("guilty", "away"):
        wag = 0
    d.line([(x + 78 * u, y - 40 * u), (x + 138 * u, y - 70 * u), (x + (160 + wag) * u, y - 150 * u)], fill=o, width=int(38 * u), joint="curve")
    d.line([(x + 78 * u, y - 40 * u), (x + 138 * u, y - 70 * u), (x + (160 + wag) * u, y - 148 * u)], fill=c, width=int(28 * u), joint="curve")
    E(-112, -126, 112, 2, c)                                             # haunches
    E(-88, -250, 88, -14, c)
    E(-50, -214, 50, -22, cream, cream)
    for sx in (-1, 1):
        d.rounded_rectangle([x + (sx * 40 - 24) * u, y - 130 * u, x + (sx * 40 + 24) * u, y - 6 * u], 22 * u, fill=c, outline=o, width=w)
        E(sx * 42 - 34, -32, sx * 42 + 34, 6, cream)
        for k in (-10, 8):
            d.line([(x + (sx * 42 + k) * u, y - 16 * u), (x + (sx * 42 + k) * u, y - 2 * u)], fill=o, width=max(1, int(4 * u)))
    hx, hy = x + look * 22 * u, y - 330 * u + math.sin(t * 3) * 3 * u + (14 * u if expr == "guilty" else 0)
    d.rounded_rectangle([x - 74 * u, y - 244 * u, x + 74 * u, y - 212 * u], 16 * u, fill=collar, outline=shade(collar, 0.6), width=w)
    if bow:
        by = y - 212 * u
        for sx in (-1, 1):
            d.polygon([(x, by), (x + sx * 66 * u, by - 34 * u), (x + sx * 66 * u, by + 34 * u)], fill=(190, 40, 60), outline=(110, 20, 36), width=w)
        d.ellipse([x - 16 * u, by - 16 * u, x + 16 * u, by + 16 * u], fill=(190, 40, 60), outline=(110, 20, 36), width=w)
    else:
        E(-20, -222, 20, -182, (250, 206, 80), (170, 125, 30))

    def H(x0, y0, x1, y1, fill, out=o):
        d.ellipse([hx + x0 * u, hy + y0 * u, hx + x1 * u, hy + y1 * u], fill=fill, outline=out, width=w)
    up = expr in ("shock", "happy")
    H(-112, -106, 112, 92, c)
    for sx in (-1, 1):                                                   # one floppy ear, one that never learned
        if sx > 0 and up:
            pts = [(46, -88), (112, -176), (122, -46)]
        elif sx > 0:
            pts = [(50, -92), (120, -128), (160, -30), (112, -30)]
        else:
            pts = [(-50, -92), (-116, -104), (-158, 30), (-112, 44), (-94, -24)]
        d.polygon([(hx + a * u, hy + b * u) for a, b in pts], fill=dark, outline=shade(dark, 0.6), width=w)
    lx = look * 20
    H(-62 + lx, -4, 62 + lx, 88, cream, cream)                            # muzzle
    for sx in (-1, 1):                                                   # eyes
        ex, ey = sx * 46 + lx * 0.7, -26
        if expr == "happy":
            d.arc([hx + (ex - 24) * u, hy + (ey - 16) * u, hx + (ex + 24) * u, hy + (ey + 26) * u], 200, 340, fill=(40, 28, 24), width=int(9 * u))
        elif expr != "away" and (t % 3.3) < 0.13:
            d.arc([hx + (ex - 22) * u, hy + (ey - 20) * u, hx + (ex + 22) * u, hy + (ey + 14) * u], 20, 160, fill=(40, 28, 24), width=int(8 * u))
        else:
            r = 30 if expr == "shock" else 25
            H(ex - r, ey - r, ex + r, ey + r, (255, 255, 255), (70, 48, 40))
            pr = 11 if expr == "shock" else 15
            px = ex + look * (r - pr) * (1.0 if expr == "away" else 0.5)
            py = ey + (-9 if expr == "guilty" else 0)
            d.ellipse([hx + (px - pr) * u, hy + (py - pr) * u, hx + (px + pr) * u, hy + (py + pr) * u], fill=(36, 24, 20))
            d.ellipse([hx + (px - 7) * u, hy + (py - 9) * u, hx + (px - 1) * u, hy + (py - 3) * u], fill=(255, 255, 255))
            if expr == "smug":
                d.chord([hx + (ex - r - 3) * u, hy + (ey - r - 3) * u, hx + (ex + r + 3) * u, hy + (ey + r + 3) * u], 180, 360, fill=c)
                d.line([(hx + (ex - r) * u, hy + ey * u), (hx + (ex + r) * u, hy + ey * u)], fill=(70, 48, 40), width=w)
        lift = {"shock": -26, "guilty": -12}.get(expr, -6)
        tilt = 12 if expr == "guilty" else 0
        d.line([(hx + (ex - 20) * u, hy + (ey - 32 + lift + (tilt if sx < 0 else -tilt)) * u),
                (hx + (ex + 20) * u, hy + (ey - 32 + lift + (-tilt if sx < 0 else tilt)) * u)], fill=dark, width=int(10 * u))
    mx, my = lx * 1.3, 42
    if expr == "happy":
        d.chord([hx + (mx - 34) * u, hy + (my - 20) * u, hx + (mx + 34) * u, hy + (my + 40) * u], 0, 180, fill=(96, 32, 40), outline=(70, 36, 30), width=w)
        d.rounded_rectangle([hx + (mx - 4) * u, hy + (my + 14) * u, hx + (mx + 26) * u, hy + (my + 62 + math.sin(t * 12) * 5) * u], 15 * u, fill=(242, 122, 136), outline=(190, 76, 92), width=max(1, int(4 * u)))
    elif expr == "shock":
        d.ellipse([hx + (mx - 15) * u, hy + (my - 2) * u, hx + (mx + 15) * u, hy + (my + 32) * u], fill=(96, 32, 40), outline=(70, 36, 30), width=w)
    else:
        for sx in (-1, 1):
            d.arc([hx + (mx + sx * 15 - 15) * u, hy + (my - 14) * u, hx + (mx + sx * 15 + 15) * u, hy + (my + 14) * u], 10, 170, fill=(70, 36, 30), width=int(6 * u))
    d.ellipse([hx + (mx - 22) * u, hy - 2 * u, hx + (mx + 22) * u, hy + 30 * u], fill=(44, 32, 34))
    d.ellipse([hx + (mx - 11) * u, hy + 3 * u, hx + (mx + 1) * u, hy + 11 * u], fill=(150, 140, 146))
    if item == "ring":
        draw_ring(d, hx + mx * u, hy + 132 * u, u * 0.62)
    elif item == "sock":
        draw_sock(d, hx + mx * u, hy + 52 * u, u * 0.7)


# ---------------------------------------------------------------- props (scene "props": objects layered with the characters by y)
def render_prop(p, t, z):
    """{"type": "sofa"|"cat"|"boxes", "x", "y", "s"}: returns (layer, base anchor) in screen px."""
    u = p.get("s", 1.0) * z * SS
    lw, lh = int(980 * u), int(1040 * u)
    img = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    ox, oy = lw / 2, lh - 260 * u

    def R(x0, y0, x1, y1, r, fill, ow=6):
        d.rounded_rectangle([ox + x0 * u, oy + y0 * u, ox + x1 * u, oy + y1 * u], r * u, fill=fill,
                            outline=shade(fill, 0.65), width=max(1, int(ow * u)))
    typ = p["type"]
    if typ == "sofa":
        c = rgb(p.get("color", "#e8a628"))
        for x in (-250, 230):
            R(x, -30, x + 24, 14, 6, (110, 75, 50))
        R(-270, -300, 270, -90, 44, c)
        for x in (-215, -70, 75):
            R(x, -170, x + 140, -80, 26, shade(c, 1.18))
        R(-250, -100, 250, -20, 24, shade(c, 0.92))
        for x in (-310, 230):
            R(x, -210, x + 80, -16, 36, shade(c, 1.06))
    elif typ == "cat":
        draw_cat(d, ox, oy, u, t)
    elif typ == "boxes":
        c = (205, 155, 100)
        for bx, by, bw, bh in p.get("layout", [(-230, 0, 220, 170), (0, 0, 240, 190), (-130, -180, 230, 170)]):
            R(bx, by - bh, bx + bw, by, 6, shade(c, 0.94 + 0.05 * ((bx // 10) % 3)))
            d.rectangle([ox + (bx + bw / 2 - 14) * u, oy + (by - bh + 4) * u, ox + (bx + bw / 2 + 14) * u, oy + (by - bh + 46) * u],
                        fill=(232, 208, 165))
            txt = p.get("text", "")
            if txt:
                size = 60
                while size > 14 and d.textlength(txt, font=font(FONT, size * u)) > (bw - 30) * u:
                    size -= 2
                f = font(FONT, size * u)
                d.text((ox + (bx + bw / 2) * u - d.textlength(txt, font=f) / 2, oy + (by - bh * 0.52) * u), txt, font=f, fill=(60, 40, 30))
    elif typ == "treadmill":
        R(-300, -56, 250, -8, 16, (62, 64, 76))
        R(-280, -70, 210, -46, 8, (35, 36, 44))
        for k in range(8):
            bx = -270 + ((k * 60 - t * 220) % 470)
            d.line([ox + bx * u, oy - 66 * u, ox + (bx - 12) * u, oy - 50 * u], fill=(110, 112, 125), width=int(6 * u))
        d.line([ox + 225 * u, oy - 50 * u, ox + 270 * u, oy - 400 * u], fill=(170, 175, 186), width=int(26 * u))
        R(205, -455, 325, -385, 14, (45, 47, 58))
        R(220, -444, 300, -408, 6, (110, 235, 150), 2)
        d.line([ox + 262 * u, oy - 350 * u, ox + 130 * u, oy - 330 * u], fill=(235, 80, 70), width=int(20 * u))
    elif typ == "poster":        # framed portrait ("member of the month"); "face": character colors
        R(-170, -440, 170, 0, 10, (214, 165, 60), 8)
        R(-146, -416, 146, -24, 4, (250, 244, 226), 3)
        fc = p.get("face", {})
        sk, sh, hr = rgb(fc.get("skin", "#e0a878")), rgb(fc.get("shirt", "#ff7f6e")), rgb(fc.get("hair", "#4a2f20"))
        d.chord([ox - 105 * u, oy - 185 * u, ox + 105 * u, oy - 5 * u], 180, 360, fill=sh, outline=shade(sh, 0.6), width=int(4 * u))
        d.ellipse([ox - 78 * u, oy - 330 * u, ox + 78 * u, oy - 170 * u], fill=sk, outline=shade(sk, 0.7), width=int(4 * u))
        d.chord([ox - 84 * u, oy - 342 * u, ox + 84 * u, oy - 200 * u], 180, 360, fill=hr)
        for sx in (-1, 1):
            d.ellipse([ox + (sx * 30 - 21) * u, oy - 268 * u, ox + (sx * 30 + 21) * u, oy - 226 * u], fill="white", outline=(60, 45, 40), width=int(5 * u))
            d.ellipse([ox + (sx * 30 - 7) * u, oy - 252 * u, ox + (sx * 30 + 7) * u, oy - 238 * u], fill=(40, 26, 20))
            d.ellipse([ox + (sx * 62 - 8) * u, oy - 300 * u, ox + (sx * 62 + 8) * u, oy - 278 * u], fill=(140, 210, 255))
        d.ellipse([ox - 14 * u, oy - 212 * u, ox + 14 * u, oy - 186 * u], fill=(95, 30, 40))
        txt, size = p.get("text", ""), 46
        while size > 14 and d.textlength(txt, font=font(FONT, size * u)) > 270 * u:
            size -= 2
        f = font(FONT, size * u)
        d.text((ox - d.textlength(txt, font=f) / 2, oy - (356 + size) * u), txt, font=f, fill=(200, 50, 50))
        R(-146, -76, 146, -24, 4, (214, 165, 60), 2)
        nm = p.get("name", "")
        f = font(FONT, 38 * u)
        d.text((ox - d.textlength(nm, font=f) / 2, oy - 72 * u), nm, font=f, fill=(60, 40, 20))
    elif typ == "sign":          # hanging shop sign; "text": lines split by \n
        for x in (-150, 150):
            d.line([ox + x * u, oy - 250 * u, ox + x * 0.2 * u, oy - 350 * u], fill=(120, 90, 60), width=int(7 * u))
        d.ellipse([ox - 12 * u, oy - 362 * u, ox + 12 * u, oy - 338 * u], fill=(90, 92, 104))
        R(-250, -260, 250, 0, 16, rgb(p.get("color", "#fff3d6")), 9)
        lines = p.get("text", "").split("\n")
        size = 92
        while size > 14 and max(d.textlength(l, font=font(FONT, size * u)) for l in lines) > 440 * u:
            size -= 2
        f = font(FONT, size * u)
        y = oy - (130 + len(lines) * size * 0.62) * u
        for l in lines:
            d.text((ox - d.textlength(l, font=f) / 2, y), l, font=f, fill=rgb(p.get("ink", "#b3261e")))
            y += size * 1.16 * u
    elif typ == "tiles":         # pile of broken tiles and bricks
        rnd = random.Random(7)
        for k in range(26):
            px, py = rnd.gauss(0, 110), rnd.uniform(-90, 0)
            px *= 1 + py / 160
            w_, a_ = rnd.uniform(26, 48), rnd.uniform(0, math.pi)
            c = [(236, 240, 242), (120, 178, 196), (196, 98, 72), (222, 226, 228)][k % 4]
            pts = [(ox + (px + math.cos(a_ + q * math.pi / 2) * w_) * u, oy + (py + math.sin(a_ + q * math.pi / 2) * w_ * 0.7) * u) for q in range(4 if k % 3 else 3)]
            d.polygon(pts, fill=c, outline=shade(c, 0.6), width=max(1, int(4 * u)))
    elif typ == "dog":           # keys: expr normal|happy|smug|guilty|away|shock, look -1..1, item ring|sock, bow
        hop = abs(math.sin(t * 9)) * 60 * u if p.get("anim") == "jump" else 0
        draw_dog(d, ox, oy - hop, u, t, p.get("expr", "normal"), p.get("look", 0.5), p.get("item"), rgb(p.get("collar", "#2896aa")), p.get("bow", False))
    elif typ == "sock":
        draw_sock(d, ox, oy - 250 * u, u)
    elif typ == "ring":
        draw_ring(d, ox, oy - 70 * u, u, p.get("gem", True))
    elif typ == "bags":          # mountain of identical garbage bags
        rnd = random.Random(5)
        for row, n in enumerate((7, 6, 5, 3)):
            for k in range(n):
                bx, by = (k - (n - 1) / 2) * 112 + rnd.uniform(-14, 14), -row * 84
                c = (110, 200, 120) if (k * 3 + row) % 7 == 2 else shade((70, 74, 92), rnd.uniform(0.85, 1.2))
                d.polygon([(ox + (bx - 22) * u, oy + (by - 138) * u), (ox + (bx + 22) * u, oy + (by - 138) * u), (ox + bx * u, oy + (by - 96) * u)], fill=c, outline=shade(c, 0.6), width=int(4 * u))
                d.ellipse([ox + (bx - 72) * u, oy + (by - 116) * u, ox + (bx + 72) * u, oy + by * u], fill=c, outline=shade(c, 0.6), width=int(5 * u))
    elif typ == "xray":          # lit x-ray of the dog's belly: a sock and something round
        R(-330, -440, 330, 0, 14, (222, 228, 236), 8)
        R(-306, -416, 306, -24, 6, (22, 44, 74), 3)
        bone = (196, 224, 240)
        d.line([(ox - 290 * u, oy - 330 * u), (ox - 60 * u, oy - 360 * u), (ox + 290 * u, oy - 320 * u)], fill=bone, width=int(20 * u), joint="curve")
        for k in range(11):
            bx = -280 + k * 56
            d.ellipse([ox + (bx - 15) * u, oy + (-362 + abs(k - 5) * 4) * u, ox + (bx + 15) * u, oy + (-322 + abs(k - 5) * 4) * u], fill=bone)
        for k in range(5):
            d.arc([ox + (-290 + k * 44) * u, oy - 350 * u, ox + (-200 + k * 44) * u, oy - 90 * u], 80, 270, fill=(150, 186, 210), width=int(9 * u))
        gut = [(-40, -250), (60, -280), (190, -260), (230, -190), (130, -170), (20, -180), (-20, -110), (90, -80), (220, -90)]
        d.line([(ox + a * u, oy + b * u) for a, b in gut], fill=(74, 112, 150), width=int(56 * u), joint="curve")
        d.line([(ox + a * u, oy + b * u) for a, b in gut], fill=(50, 84, 120), width=int(36 * u), joint="curve")
        if p.get("sock", True):
            d.line([(ox + 20 * u, oy - 270 * u), (ox + 20 * u, oy - 200 * u), (ox + 66 * u, oy - 180 * u)], fill=(226, 240, 250), width=int(40 * u), joint="curve")
        d.ellipse([ox + 128 * u, oy - 250 * u, ox + 196 * u, oy - 182 * u], outline=(255, 255, 255), width=int(13 * u))
    elif typ == "car":           # small hatchback seen from the side, front to the right; "open": trunk lid up
        c = rgb(p.get("color", "#e9b44c"))
        o, lw_ = shade(c, 0.6), max(1, int(7 * u))
        glass = (184, 224, 240)
        if p.get("open"):
            d.line([(ox - 300 * u, oy - 470 * u), (ox - 450 * u, oy - 610 * u)], fill=o, width=int(40 * u))
            d.line([(ox - 300 * u, oy - 470 * u), (ox - 450 * u, oy - 610 * u)], fill=c, width=int(28 * u))
        cab = [(-370, -280), (-315, -480), (120, -480), (255, -280)]
        d.polygon([(ox + a * u, oy + b * u) for a, b in cab], fill=c, outline=o, width=lw_)
        for w_ in ([(-325, -290), (-285, -445), (-110, -445), (-110, -290)], [(-80, -290), (-80, -445), (105, -445), (205, -290)]):
            d.polygon([(ox + a * u, oy + b * u) for a, b in w_], fill=glass, outline=o, width=lw_)
        R(-430, -300, 440, -70, 62, c, 7)
        d.line([ox - 95 * u, oy - 290 * u, ox - 95 * u, oy - 90 * u], fill=o, width=int(5 * u))
        R(-60, -240, 0, -224, 6, (236, 238, 242), 2)
        R(-450, -130, -380, -90, 14, (120, 126, 140), 4)
        R(390, -130, 462, -90, 14, (120, 126, 140), 4)
        d.ellipse([ox + 380 * u, oy - 240 * u, ox + 436 * u, oy - 176 * u], fill=(255, 244, 190), outline=o, width=int(5 * u))
        R(-434, -240, -402, -176, 8, (230, 70, 60), 4)
        for wx in (-255, 265):
            d.ellipse([ox + (wx - 88) * u, oy - 168 * u, ox + (wx + 88) * u, oy + 8 * u], fill=(46, 46, 54), outline=(26, 26, 32), width=int(6 * u))
            d.ellipse([ox + (wx - 42) * u, oy - 122 * u, ox + (wx + 42) * u, oy - 38 * u], fill=(214, 218, 226), outline=(130, 134, 146), width=int(5 * u))
    elif typ == "dash":          # dashboard + steering wheel, drawn in front of the people in "carin"
        k = (40, 42, 52)
        d.ellipse([ox + 75 * u, oy - 385 * u, ox + 365 * u, oy - 95 * u], outline=k, width=int(32 * u))
        d.line([ox + 90 * u, oy - 235 * u, ox + 350 * u, oy - 235 * u], fill=k, width=int(34 * u))
        R(-484, -215, 484, 256, 54, (92, 98, 118), 8)
        R(-484, -215, 484, -165, 24, (70, 76, 94), 5)
        R(-190, -130, 60, 10, 16, (34, 36, 46), 5)
        R(-168, -108, 38, -52, 8, (110, 235, 150), 2)
        vol = int(p.get("vol", 2))
        for b in range(10):
            on = b < vol
            hh = (12 + b * 3) * u
            d.rectangle([ox + (-158 + b * 19) * u, oy - 60 * u - hh, ox + (-146 + b * 19) * u, oy - 60 * u], fill=(20, 90, 50) if on else (88, 200, 128))
        for bx in (-150, 20):
            d.ellipse([ox + (bx - 20) * u, oy - 40 * u, ox + (bx + 20) * u, oy], fill=(210, 214, 224), outline=(110, 114, 126), width=int(5 * u))
        for bx in (-420, 420):
            d.ellipse([ox + (bx - 42) * u, oy - 130 * u, ox + (bx + 42) * u, oy - 46 * u], fill=(54, 58, 72), outline=(34, 36, 46), width=int(5 * u))
    elif typ == "clock":         # homemade (ugly) cuckoo clock; "out": the bird is out, "tilt" via rot
        wood = (164, 104, 58)
        sw = math.sin(t * math.pi * 2) * 46
        d.line([ox, oy - 110 * u, ox + sw * u, oy - 6 * u], fill=(120, 84, 40), width=int(9 * u))
        d.ellipse([ox + (sw - 26) * u, oy - 30 * u, ox + (sw + 26) * u, oy + 22 * u], fill=(240, 196, 70), outline=(160, 120, 30), width=int(5 * u))
        R(-140, -390, 140, -90, 8, wood, 8)
        for a, b in ((-118, -130), (112, -118), (-112, -250)):
            d.ellipse([ox + (a - 24) * u, oy + (b - 15) * u, ox + (a + 24) * u, oy + (b + 15) * u], fill=(96, 160, 84), outline=(54, 100, 50), width=int(4 * u))
        d.polygon([(ox + a * u, oy + b * u) for a, b in ((-205, -360), (-14, -545), (196, -388), (172, -352), (-14, -486), (-180, -326))],
                  fill=(196, 72, 62), outline=(120, 36, 34), width=int(7 * u))
        d.ellipse([ox - 92 * u, oy - 292 * u, ox + 92 * u, oy - 108 * u], fill=(252, 244, 220), outline=(96, 58, 30), width=int(9 * u))
        for k in range(12):
            a = k * math.pi / 6
            d.ellipse([ox + (math.sin(a) * 74 - 5) * u, oy + (-200 - math.cos(a) * 74 - 5) * u, ox + (math.sin(a) * 74 + 5) * u, oy + (-200 - math.cos(a) * 74 + 5) * u], fill=(96, 58, 30))
        for a, L, w_ in ((math.pi / 2, 44, 12), (0, 66, 9)):
            d.line([ox, oy - 200 * u, ox + math.sin(a) * L * u, oy - (200 + math.cos(a) * L) * u], fill=(50, 32, 22), width=int(w_ * u))
        R(-50, -400, 50, -312, 10, (70, 40, 26), 5)
        if p.get("out"):
            bx, by = 14 + math.sin(t * 9) * 8, -372
            pts = [(-6 + q * 5, -350 - q * 3 + (12 if q % 2 else -12)) for q in range(5)]
            d.line([(ox + a * u, oy + b * u) for a, b in pts], fill=(150, 156, 168), width=int(7 * u))
            d.ellipse([ox + (bx - 70) * u, oy + (by - 66) * u, ox + (bx + 70) * u, oy + (by + 66) * u], fill=(90, 178, 226), outline=(40, 104, 150), width=int(6 * u))
            d.polygon([(ox + (bx - 20) * u, oy + (by + 2) * u), (ox + (bx + 26) * u, oy + (by + 2) * u), (ox + (bx + 4) * u, oy + (by + 46) * u)], fill=(250, 170, 50), outline=(180, 110, 20), width=int(4 * u))
            for sx, px in ((-1, 9), (1, -9)):        # cross-eyed
                d.ellipse([ox + (bx + sx * 29 - 24) * u, oy + (by - 44) * u, ox + (bx + sx * 29 + 24) * u, oy + (by + 4) * u], fill="white", outline=(40, 60, 80), width=int(4 * u))
                d.ellipse([ox + (bx + sx * 29 + px - 9) * u, oy + (by - 28) * u, ox + (bx + sx * 29 + px + 9) * u, oy + (by - 10) * u], fill=(30, 26, 30))
            for q in (-16, 4, 22):
                d.line([ox + (bx + q * 0.5) * u, oy + (by - 62) * u, ox + (bx + q) * u, oy + (by - 92) * u], fill=(40, 104, 150), width=int(7 * u))
        else:
            d.line([ox, oy - 396 * u, ox, oy - 316 * u], fill=(40, 22, 14), width=int(5 * u))
    elif typ == "robot":         # little tracked police robot with a camera head and a gripper
        g = (120, 132, 150)
        R(-150, -90, 150, 0, 44, (52, 56, 68), 7)
        for k in range(4):
            d.ellipse([ox + (-128 + k * 68) * u, oy - 70 * u, ox + (-76 + k * 68) * u, oy - 18 * u], fill=(150, 156, 170), outline=(80, 84, 96), width=int(5 * u))
        R(-120, -180, 110, -84, 16, (240, 176, 50), 7)
        for k in range(4):
            d.polygon([(ox + (-100 + k * 52) * u, oy - 112 * u), (ox + (-76 + k * 52) * u, oy - 112 * u), (ox + (-88 + k * 52) * u, oy - 92 * u), (ox + (-112 + k * 52) * u, oy - 92 * u)], fill=(44, 46, 56))
        d.line([ox - 40 * u, oy - 180 * u, ox - 40 * u, oy - 300 * u], fill=g, width=int(20 * u))
        nod = math.sin(t * 2.4) * 8
        R(-110, -390 + nod, 40, -290 + nod, 24, (226, 230, 238), 7)
        d.ellipse([ox - 72 * u, oy + (-376 + nod) * u, ox + 0 * u, oy + (-304 + nod) * u], fill=(40, 44, 56), outline=(100, 106, 120), width=int(5 * u))
        d.ellipse([ox - 50 * u, oy + (-358 + nod) * u, ox - 24 * u, oy + (-332 + nod) * u], fill=(110, 220, 255))
        sw = math.sin(t * 3) * 14
        d.line([(ox + 60 * u, oy - 170 * u), (ox + 120 * u, oy - 290 * u), (ox + 220 * u, oy + (-250 + sw) * u)], fill=g, width=int(20 * u), joint="curve")
        for q in (-1, 1):
            d.line([(ox + 216 * u, oy + (-250 + sw) * u), (ox + 256 * u, oy + (-250 + sw + q * 34) * u), (ox + 290 * u, oy + (-250 + sw + q * 14) * u)], fill=(70, 76, 90), width=int(13 * u), joint="curve")
    elif typ == "cake":          # birthday cake with candles
        R(-170, -14, 170, 12, 10, (240, 242, 246), 5)
        R(-140, -150, 140, -12, 18, (255, 170, 196), 6)
        R(-140, -160, 140, -104, 22, (255, 248, 240), 5)
        for k in range(5):
            bx = -96 + k * 48
            R(bx - 7, -218, bx + 7, -156, 4, [(110, 190, 240), (250, 210, 80)][k % 2], 3)
            fl = math.sin(t * 11 + k) * 4
            d.ellipse([ox + (bx - 9) * u, oy + (-252 + fl) * u, ox + (bx + 9) * u, oy - 216 * u], fill=(255, 176, 50))
    if p.get("rot"):
        img = img.rotate(p["rot"], resample=Image.BICUBIC, center=(ox, oy - 150 * u))
    img = img.reduce(SS)
    return img, (ox / SS, oy / SS)


# ---------------------------------------------------------------- characters
def render_char(spec, c, t, st, mouth_open, z, pop):
    """Draw a flat vector character. Returns (layer, feet anchor, item tip, head top), all in layer px."""
    s = c.get("s", 1.0) * UNIT * z * pop
    u = s * SS
    kid = spec.get("build") == "kid"
    th = 165 if kid else 225                     # torso height
    lw, lh = int(760 * u), int(900 * u)
    img = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    ox, oy = lw / 2, lh - 40 * u
    anim = c.get("anim", "idle")
    phase = (sum(map(ord, c["id"])) % 97) / 13.0
    skin = rgb(spec.get("skin", "#f1c27d"))
    skin_d = shade(skin, 0.8)
    shirt = rgb(spec.get("shirt", "#f5c518"))
    pants = rgb(spec.get("pants", "#3b4a6b"))
    hair_c = rgb(spec.get("hair_color", "#3a2a1a"))

    def P(x, y):
        return (ox + x * u, oy + y * u)

    def box(x0, y0, x1, y1):
        return [ox + x0 * u, oy + y0 * u, ox + x1 * u, oy + y1 * u]

    def ow(w=5):
        return max(1, int(w * u))

    # ---- body motion
    breathe = math.sin((t + phase) * 2 * math.pi * 0.5) * 3
    bob, step = 0.0, 0.0
    if anim == "walk":
        step = math.sin(t * 2 * math.pi * 2.0)
        bob = -abs(step) * 10
    if anim == "jump":
        bob = -abs(math.sin(t * 2 * math.pi * 1.6)) * 60
    if c.get("kneel"):           # down on the knees: same body, almost no legs
        bob = 84
    talk_nod = -mouth_open * 5

    # ---- legs + shoes
    leg_top = -125 + bob
    for side in (-1, 1):
        lift = max(0, step * side) * 22
        x0 = 18 if side > 0 else -62
        d.rounded_rectangle(box(x0, leg_top, x0 + 44, -22 - lift), 16 * u, fill=pants, outline=shade(pants, 0.65), width=ow())
        d.ellipse(box(x0 - 14 + (8 if side > 0 else -2), -40 - lift, x0 + 58 + (8 if side > 0 else -2), -2 - lift),
                  fill=(55, 50, 60), outline=(30, 28, 34), width=ow(4))

    # ---- torso
    top = -125 - th + bob - breathe
    body = box(-100, top, 100, -100 + bob)
    d.rounded_rectangle(body, 70 * u, fill=shade(shirt, 0.82))
    d.rounded_rectangle(box(-100, top, 62, -100 + bob), 70 * u, fill=shirt)
    if spec.get("belt"):
        bc = rgb(spec["belt"])
        d.rectangle(box(-98, -150 + bob, 98, -128 + bob), fill=bc)
    if spec.get("stripe"):
        sc_ = rgb(spec["stripe"])
        d.rectangle(box(-99, top + th * 0.42, 99, top + th * 0.42 + 26), fill=sc_)
    d.rounded_rectangle(body, 70 * u, outline=shade(shirt, 0.6), width=ow())

    # ---- arms
    pose = c.get("pose", "down")
    sway = math.sin((t + phase) * 2 * math.pi * 0.7) * 5
    sh_y = top + 48
    shR, shL = (84, sh_y), (-84, sh_y)
    wob = math.sin(t * 16) * 12 if anim == "shake" else sway
    talk_gest = mouth_open * 8
    if pose == "up":
        ra, la = 155 + wob, -155 - wob
    elif pose == "open":
        ra, la = 62 + wob * 0.5 + talk_gest, -62 - wob * 0.5 - talk_gest
    elif pose == "hold":
        ra, la = 92 + sway * 0.3, 40
    elif pose == "point":
        ra, la = 112, -12 - sway
    elif pose == "hips":
        ra, la = 35, -35
    elif pose == "face":          # facepalm
        ra, la = 175, -14 - sway
    else:
        ra, la = 14 + sway + talk_gest * 0.5, -14 - sway - talk_gest * 0.5
    arm_len = 140 if kid else 160

    def limb(o, L, a):
        r = math.radians(a)
        return (o[0] + math.sin(r) * L, o[1] + math.cos(r) * L)

    hR = limb(shR, arm_len, ra)
    if pose == "face":
        hR = (14, top - 150)
    if pose == "hold":
        hL = limb(shR, arm_len * 0.55, la) if c.get("item") != "cannon" else (hR[0] + 40, hR[1] + 6)
        hL = (hL[0] - 30, hL[1])
    else:
        hL = limb(shL, arm_len, la)
    if pose == "hips":
        hR, hL = (112, sh_y + 110), (-112, sh_y + 110)

    def arm(a, b):
        d.line([P(*a), P(*b)], fill=shirt, width=int(46 * u))
        for p in (a, b):
            d.ellipse(box(p[0] - 23, p[1] - 23, p[0] + 23, p[1] + 23), fill=shirt)

    def hand(p):
        d.ellipse(box(p[0] - 24, p[1] - 24, p[0] + 24, p[1] + 24), fill=skin, outline=skin_d, width=ow(4))

    tip = None
    item = c.get("item")
    arm(shL if pose != "hold" else (shL[0] + 20, shL[1]), hL)
    hand(hL)

    # ---- head
    hr_x, hr_y = (150, 140) if not kid else (140, 132)
    hc = (0, top - 112 + talk_nod)
    look = c.get("look", 0.55 if c.get("face", "right") == "right" else 0.55)
    lx = look
    if c.get("hair") or spec.get("hair") == "bun":
        pass
    hair = spec.get("hair", "none")
    if hair == "bun":
        d.ellipse(box(-55, hc[1] - hr_y - 70, 55, hc[1] - hr_y + 30), fill=hair_c, outline=shade(hair_c, 0.7), width=ow())
    if hair == "long":
        d.rounded_rectangle(box(-hr_x - 14, hc[1] - hr_y * 0.6, hr_x + 14, hc[1] + hr_y + 60), 60 * u, fill=hair_c)
    for side in (-1, 1):  # ears
        ex = side * (hr_x - 6)
        d.ellipse(box(ex - 26, hc[1] - 10, ex + 26, hc[1] + 40), fill=skin, outline=skin_d, width=ow(4))
    d.ellipse(box(-hr_x, hc[1] - hr_y, hr_x, hc[1] + hr_y), fill=skin, outline=skin_d, width=ow())
    if spec.get("beard"):
        bc = rgb(spec["beard"])
        d.chord(box(-hr_x + 6, hc[1] - hr_y * 0.6, hr_x - 6, hc[1] + hr_y + 18), 15, 165, fill=bc)
    if spec.get("blush", True):
        for side in (-1, 1):
            bx = side * 85 + lx * 10
            d.ellipse(box(bx - 26, hc[1] + 40, bx + 26, hc[1] + 62), fill=mix(skin, (255, 120, 120), 0.35))

    # hair on top
    hcol_o = shade(hair_c, 0.7)
    def cap_shape(bb, a0, a1, fill, outline):
        d.chord(bb, a0, a1, fill=fill)
        d.arc(bb, a0, a1, fill=outline, width=ow())

    if hair == "bowl":
        cap_shape(box(-hr_x - 8, hc[1] - hr_y - 16, hr_x + 8, hc[1] + hr_y * 0.35), 178, 362, hair_c, hcol_o)
        for i in range(5):  # fringe
            fx0 = -hr_x + 40 + i * 52 + lx * 10
            d.chord(box(fx0 - 36, hc[1] - hr_y * 0.62, fx0 + 36, hc[1] - hr_y * 0.28), 0, 180, fill=hair_c)
    elif hair == "spiky":
        pts = []
        for i in range(13):
            a = math.pi + i * math.pi / 12
            r = (hr_x * 1.18) if i % 2 else hr_x * 0.96
            pts.append(P(math.cos(a) * r, hc[1] - 20 + math.sin(a) * r * 0.95))
        d.polygon(pts, fill=hair_c, outline=hcol_o, width=ow(4))
    elif hair in ("bun", "short"):
        cap_shape(box(-hr_x - 4, hc[1] - hr_y - 8, hr_x + 4, hc[1] + hr_y * 0.2), 185, 355, hair_c, hcol_o)
    elif hair == "long":
        cap_shape(box(-hr_x - 10, hc[1] - hr_y - 14, hr_x + 10, hc[1] + hr_y * 0.4), 180, 360, hair_c, hcol_o)
    elif hair == "cap":
        cc = rgb(spec.get("cap", "#e74c3c"))
        cap_shape(box(-hr_x - 4, hc[1] - hr_y - 14, hr_x + 4, hc[1] + hr_y * 0.25), 180, 360, cc, shade(cc, 0.6))
        d.rounded_rectangle(box(20, hc[1] - 52, hr_x + 70, hc[1] - 26), 12 * u, fill=shade(cc, 0.85), outline=shade(cc, 0.6), width=ow(4))

    # ---- face
    expr = c.get("expr", "normal")
    fxo = lx * 14
    ey = hc[1] + 2
    exs = (-52 + fxo, 52 + fxo)
    blink = ((t + phase) % 3.6) < 0.13 and expr not in ("happy", "shock")
    ew, eh = (30, 36) if expr in ("wide", "shock") else (25, 31)
    brow_c = hair_c if hair not in ("none", "cap") else shade(skin, 0.45)
    if spec.get("hair") == "bun":
        brow_c = shade(hair_c, 0.6)
    glasses = spec.get("glasses")
    for i, ex in enumerate(exs):
        side = -1 if i == 0 else 1
        if expr == "happy":
            d.arc(box(ex - 26, ey - 14, ex + 26, ey + 26), 200, 340, fill=(45, 30, 25), width=ow(8))
            continue
        if blink:
            d.arc(box(ex - 26, ey - 18, ex + 26, ey + 16), 20, 160, fill=(45, 30, 25), width=ow(7))
            continue
        d.ellipse(box(ex - ew, ey - eh, ex + ew, ey + eh), fill="white", outline=(60, 45, 40), width=ow(3))
        pr = 15 if expr not in ("shock",) else 11
        px, py = ex + lx * 9, ey + 4
        d.ellipse(box(px - pr, py - pr, px + pr, py + pr), fill=(40, 26, 20))
        d.ellipse(box(px - 9, py - 11, px - 1, py - 3), fill="white")
        if expr == "smug" or (expr == "angry"):
            # heavy lid
            if expr == "smug":
                d.chord(box(ex - ew - 3, ey - eh - 3, ex + ew + 3, ey + eh + 3), 180, 360, fill=skin)
                d.line([P(ex - ew, ey), P(ex + ew, ey)], fill=(60, 45, 40), width=ow(5))
            else:
                inner = ex - side * ew
                outer = ex + side * ew
                d.polygon([P(inner - side * 4, ey - 2), P(outer + side * 4, ey - eh - 6), P(inner - side * 4, ey - eh - 8)], fill=skin)
        if expr == "sad":
            outer = ex + side * ew
            d.polygon([P(outer + side * 4, ey - 4), P(ex - side * ew, ey - eh - 6), P(outer + side * 4, ey - eh - 8)], fill=skin)
    if glasses == "sun":
        for ex in exs:
            d.rounded_rectangle(box(ex - 42, ey - 35, ex + 42, ey + 34), 18 * u, fill=(25, 25, 32))
            d.line([P(ex - 22, ey - 14), P(ex - 6, ey - 20)], fill=(120, 120, 140), width=ow(5))
        d.line([P(exs[0] + 36, ey - 10), P(exs[1] - 36, ey - 10)], fill=(25, 25, 32), width=ow(8))
    elif glasses == "round":
        for ex in exs:
            d.ellipse(box(ex - 36, ey - 36, ex + 36, ey + 36), outline=(70, 50, 40), width=ow(5))
        d.line([P(exs[0] + 36, ey - 4), P(exs[1] - 36, ey - 4)], fill=(70, 50, 40), width=ow(5))
    # brows
    by = ey - eh - 22 - (12 if expr in ("wide", "shock") else 0)
    for i, ex in enumerate(exs):
        side = -1 if i == 0 else 1
        if expr == "angry":
            a, b = (ex - side * 28, by + 14), (ex + side * 26, by - 8)
        elif expr == "sad":
            a, b = (ex - side * 28, by - 10), (ex + side * 26, by + 8)
        elif expr == "smug" and side == 1:
            a, b = (ex - 26, by - 10), (ex + 26, by - 16)
        else:
            a, b = (ex - 26, by), (ex + 26, by - 4)
        d.line([P(*a), P(*b)], fill=brow_c, width=ow(11))
        for p in (a, b):
            d.ellipse(box(p[0] - 5.5, p[1] - 5.5, p[0] + 5.5, p[1] + 5.5), fill=brow_c)
    # nose
    d.ellipse(box(fxo - 12 + lx * 6, ey + 38, fxo + 12 + lx * 6, ey + 56), fill=skin_d)
    # mouth
    mx, my = fxo + lx * 6, ey + 86
    lip = (90, 40, 40) if not spec.get("beard") else (70, 30, 30)
    if mouth_open > 0.05:
        mw = 30 + 10 * mouth_open + (8 if expr == "happy" else 0)
        mh = 8 + 34 * mouth_open
        d.ellipse(box(mx - mw, my - mh * 0.45, mx + mw, my + mh), fill=(95, 30, 40), outline=lip, width=ow(4))
        if mouth_open > 0.4:
            d.chord(box(mx - mw * 0.75, my - mh * 0.4, mx + mw * 0.75, my + mh * 0.35), 180, 360, fill="white")
        d.chord(box(mx - mw * 0.6, my + mh * 0.2, mx + mw * 0.6, my + mh * 1.05), 180, 360, fill=(235, 110, 120))
    elif expr == "shock":
        d.ellipse(box(mx - 18, my - 14, mx + 18, my + 34), fill=(95, 30, 40), outline=lip, width=ow(4))
    elif expr == "happy":
        d.chord(box(mx - 42, my - 30, mx + 42, my + 34), 0, 180, fill=(95, 30, 40), outline=lip, width=ow(4))
        d.chord(box(mx - 34, my - 2, mx + 34, my + 14), 0, 180, fill="white")
    elif expr == "smug":
        d.arc(box(mx - 34, my - 34, mx + 30, my + 8), 25, 115, fill=lip, width=ow(7))
    elif expr == "sad":
        d.arc(box(mx - 26, my + 2, mx + 26, my + 34), 205, 335, fill=lip, width=ow(7))
    elif expr == "angry":
        d.rounded_rectangle(box(mx - 28, my - 2, mx + 28, my + 20), 8 * u, fill="white", outline=lip, width=ow(4))
        d.line([P(mx - 26, my + 9), P(mx + 26, my + 9)], fill=lip, width=ow(3))
    elif expr == "wide":
        d.ellipse(box(mx - 12, my - 4, mx + 12, my + 16), fill=(95, 30, 40))
    else:
        d.arc(box(mx - 26, my - 22, mx + 26, my + 10), 25, 155, fill=lip, width=ow(7))

    # ---- front arm + item
    arm(shR, hR)
    if item:
        tip = draw_item(d, item, *P(*hR), u, t, anim)
    hand(hR)
    if pose == "hold" and item == "cannon":
        hand(hL)

    # ---- extras
    if c.get("sweat"):
        sx, sy = -hr_x * 0.8, hc[1] - hr_y * 0.4 + (t * 50) % 30
        d.polygon([P(sx, sy - 30), P(sx - 15, sy + 4), P(sx + 15, sy + 4)], fill=(140, 210, 255))
        d.ellipse(box(sx - 15, sy - 8, sx + 15, sy + 20), fill=(140, 210, 255))
    if c.get("wet"):
        rnd = random.Random(c["id"])
        for _ in range(12):
            px = rnd.uniform(-130, 130)
            py = rnd.uniform(hc[1] - hr_y, -60) + (t * 140 + rnd.uniform(0, 300)) % 70
            d.ellipse(box(px - 7, py - 11, px + 7, py + 9), fill=(150, 215, 255, 230))
            d.ellipse(box(px - 3, py - 7, px + 1, py - 3), fill=(235, 248, 255, 230))

    img = img.reduce(SS)
    anchor = (ox / SS, oy / SS)
    head_top = (ox / SS, (oy + (hc[1] - hr_y - 30) * u) / SS)
    chin = (oy + (hc[1] + hr_y) * u) / SS
    tip = (tip[0] / SS, tip[1] / SS) if tip else None
    if c.get("face", "right") == "left":
        img = img.transpose(Image.FLIP_LEFT_RIGHT)
        anchor = (img.width - anchor[0], anchor[1])
        head_top = (img.width - head_top[0], head_top[1])
        tip = (img.width - tip[0], tip[1]) if tip else None
    return img, anchor, tip, head_top, chin


# ---------------------------------------------------------------- backgrounds
SKIES = {
    "day": ((96, 180, 245), (205, 236, 255), (255, 244, 200)),
    "sunset": ((120, 92, 170), (250, 170, 130), (255, 220, 150)),
    "night": ((22, 30, 62), (58, 72, 120), (230, 230, 255)),
}


class BG:
    """Static illustrated background drawn once at K x resolution in world coords (W x H)."""

    def __init__(self, name, mood="day", seed=0):
        self.name, self.mood = name, mood
        self.img = Image.new("RGB", (int(W * K), int(H * K)))
        self.d = ImageDraw.Draw(self.img)
        self.rnd = random.Random(f"{name}{seed}")
        self.sun = None
        getattr(self, "bg_" + name, self.bg_yard)()
        self.img = self.img.convert("RGBA")
        self.variants = styles.bg_variants(self)

    # coordinate helpers (world px -> cache px)
    def B(self, x0, y0, x1, y1):
        return [x0 * K, y0 * K, x1 * K, y1 * K]

    def poly(self, pts, fill, outline=None, w=0):
        self.d.polygon([(x * K, y * K) for x, y in pts], fill=fill, outline=outline, width=int(w * K))

    def rr(self, x0, y0, x1, y1, r, fill, outline=None, w=0):
        self.d.rounded_rectangle(self.B(x0, y0, x1, y1), r * K, fill=fill, outline=outline, width=int(w * K))

    def ell(self, x0, y0, x1, y1, fill, outline=None, w=0):
        self.d.ellipse(self.B(x0, y0, x1, y1), fill=fill, outline=outline, width=int(w * K))

    # building blocks
    def sky(self, horizon):
        top, bot, sun = SKIES[self.mood]
        hh = int(horizon * K)
        for y in range(hh):
            self.d.line([(0, y), (self.img.width, y)], fill=mix(top, bot, (y / hh) ** 1.3))
        sx, sy = (790, 330) if self.mood != "sunset" else (700, horizon - 140)
        self.sun = (sx, sy)
        for r, a in ((260, 0.10), (190, 0.18), (130, 0.3)):
            self.ell(sx - r, sy - r, sx + r, sy + r, mix(bot if self.mood != "night" else top, sun, a))
        self.ell(sx - 85, sy - 85, sx + 85, sy + 85, sun)
        if self.mood == "night":
            for _ in range(60):
                x, y = self.rnd.uniform(0, W), self.rnd.uniform(0, horizon * 0.8)
                self.ell(x - 3, y - 3, x + 3, y + 3, (255, 255, 230))
        for _ in range(3):
            self.cloud(self.rnd.uniform(60, W - 60), self.rnd.uniform(140, horizon * 0.55), self.rnd.uniform(0.7, 1.2))

    def cloud(self, x, y, s):
        base = (255, 255, 255) if self.mood == "day" else (255, 225, 215) if self.mood == "sunset" else (80, 92, 140)
        sh = shade(base, 0.9)
        for dx, dy, r in ((-70, 10, 50), (-20, -20, 65), (45, -5, 55), (90, 15, 40)):
            self.ell(x + (dx - r) * s, y + (dy - r + 10) * s, x + (dx + r) * s, y + (dy + r + 10) * s, sh)
        for dx, dy, r in ((-70, 10, 50), (-20, -20, 65), (45, -5, 55), (90, 15, 40)):
            self.ell(x + (dx - r) * s, y + (dy - r) * s, x + (dx + r) * s, y + (dy + r) * s, base)
        self.rr(x - 120 * s, y + 10 * s, x + 130 * s, y + 55 * s, 22 * s, base)

    def hills(self, horizon):
        g1, g2 = (110, 175, 95), (80, 150, 80)
        if self.mood == "sunset":
            g1, g2 = (150, 130, 140), (120, 105, 125)
        if self.mood == "night":
            g1, g2 = (40, 60, 70), (30, 46, 58)
        for i in range(6):
            x = i * 220 - 40 + self.rnd.uniform(-30, 30)
            r = self.rnd.uniform(150, 230)
            self.ell(x - r, horizon - r * 0.55, x + r, horizon + r, g1)
        for i in range(9):
            x = i * 140 + self.rnd.uniform(-20, 20)
            r = self.rnd.uniform(70, 110)
            self.ell(x - r, horizon - r * 0.8, x + r, horizon + r, g2)

    def lawn(self, y0, y1=H):
        base = {"day": (120, 195, 90), "sunset": (140, 165, 90), "night": (50, 80, 60)}[self.mood]
        self.d.rectangle(self.B(0, y0, W, y1), fill=base)
        for i in range(10):  # mowed stripes in perspective
            xa = -400 + i * 200
            xb = -900 + i * 330
            if i % 2:
                self.poly([(xa, y0), (xa + 100, y0), (xb + 165, y1), (xb, y1)], shade(base, 1.08))
        dark = shade(base, 0.78)
        for _ in range(140):
            x, y = self.rnd.uniform(0, W), self.rnd.uniform(y0 + 20, y1)
            s = 0.6 + (y - y0) / (y1 - y0) * 0.9
            self.poly([(x - 8 * s, y), (x - 3 * s, y - 20 * s), (x, y)], dark)
            self.poly([(x, y), (x + 4 * s, y - 26 * s), (x + 8 * s, y)], dark)
        for _ in range(16):
            x, y = self.rnd.uniform(0, W), self.rnd.uniform(y0 + 40, y1)
            c = self.rnd.choice([(255, 255, 255), (255, 220, 80), (255, 140, 180)])
            self.ell(x - 7, y - 7, x + 7, y + 7, c)

    def tree(self, x, y, s=1.0):
        trunk = (125, 85, 55)
        self.rr(x - 26 * s, y - 330 * s, x + 26 * s, y, 12 * s, trunk, shade(trunk, 0.7), 4)
        g = (70, 150, 75) if self.mood == "day" else (85, 120, 90) if self.mood == "sunset" else (35, 60, 55)
        for dx, dy, r in ((-90, -360, 110), (80, -380, 115), (0, -470, 140), (-40, -300, 90), (60, -290, 95)):
            self.ell(x + (dx - r) * s, y + (dy - r) * s, x + (dx + r) * s, y + (dy + r) * s, shade(g, 0.85))
        for dx, dy, r in ((-80, -380, 95), (70, -400, 100), (-5, -490, 120)):
            self.ell(x + (dx - r) * s, y + (dy - r) * s, x + (dx + r) * s, y + (dy + r) * s, g)

    def bush(self, x, y, s=1.0):
        g = (60, 140, 70) if self.mood != "night" else (30, 55, 50)
        for dx, r in ((-60, 55), (0, 75), (60, 55)):
            self.ell(x + (dx - r) * s, y - (r * 1.6) * s, x + (dx + r) * s, y + 10 * s, g)

    def house(self, x0, y1, w, h, wall, roof, door=True):
        self.rr(x0, y1 - h, x0 + w, y1, 6, wall, shade(wall, 0.7), 4)
        for yy in range(int(y1 - h + 30), int(y1), 34):
            self.d.line([(x0 * K, yy * K), ((x0 + w) * K, yy * K)], fill=shade(wall, 0.92), width=int(3 * K))
        self.poly([(x0 - 40, y1 - h + 4), (x0 + w / 2, y1 - h - h * 0.55), (x0 + w + 40, y1 - h + 4)], roof, shade(roof, 0.65), 4)
        ww = w * 0.22
        for wx in (x0 + w * 0.15, x0 + w * 0.63):
            self.rr(wx, y1 - h * 0.78, wx + ww, y1 - h * 0.45, 6, (255, 236, 170) if self.mood == "night" else (170, 215, 245), (255, 255, 255), 6)
        if door:
            self.rr(x0 + w * 0.42, y1 - h * 0.48, x0 + w * 0.58, y1, 6, shade(roof, 0.8), shade(roof, 0.55), 4)

    def fence(self, y0, y1, color=(205, 150, 95)):
        dark = shade(color, 0.72)
        self.rr(-10, y0 + (y1 - y0) * 0.22, W + 10, y0 + (y1 - y0) * 0.32, 4, dark)
        self.rr(-10, y0 + (y1 - y0) * 0.68, W + 10, y0 + (y1 - y0) * 0.78, 4, dark)
        x = -20
        while x < W + 20:
            pw = 74
            self.poly([(x, y1), (x, y0 + 30), (x + pw / 2, y0), (x + pw, y0 + 30), (x + pw, y1)], color, dark, 4)
            self.d.line([((x + 18) * K, (y0 + 60) * K), ((x + 18) * K, (y1 - 20) * K)], fill=shade(color, 1.12), width=int(5 * K))
            x += pw + 10

    # scenes
    def bg_fence(self):
        hz = 1000
        self.sky(hz)
        self.hills(hz)
        self.house(620, 1010, 380, 300, (245, 225, 190), (200, 80, 70))
        self.tree(140, 1030, 0.9)
        self.fence(820, 1240)
        self.lawn(1240)

    def bg_yard(self):
        hz = 1050
        self.sky(hz)
        self.hills(hz)
        self.house(-120, 1260, 520, 520, (120, 170, 225), (90, 95, 120))
        self.tree(880, 1270, 1.0)
        self.lawn(1240)
        self.bush(520, 1265, 0.9)
        self.d.rectangle(self.B(0, 1240, W, 1252), fill=(150, 120, 90))
        self.ell(860, 1290, 960, 1340, (60, 150, 80), (40, 110, 60), 6)  # hose reel
        self.ell(890, 1305, 930, 1325, (40, 110, 60))

    def bg_sprinklers(self):
        self.bg_yard()
        for x, y in ((120, 1700), (540, 1760), (960, 1700), (330, 1580), (760, 1580)):
            self.rr(x - 14, y - 26, x + 14, y, 5, (90, 90, 100), (50, 50, 60), 3)

    def bg_porch(self):
        wall = (236, 220, 186)
        self.d.rectangle(self.B(0, 0, W, 1380), fill=wall)
        for y in range(40, 1380, 46):
            self.d.line([(0, y * K), (W * K, y * K)], fill=shade(wall, 0.9), width=int(4 * K))
        door = (40, 120, 130)
        self.rr(120, 560, 470, 1385, 10, door, shade(door, 0.6), 8)
        self.rr(170, 620, 420, 860, 14, (175, 220, 240), (255, 255, 255), 10)
        for y in (930, 1130):
            self.rr(170, y, 420, y + 160, 10, shade(door, 0.9), shade(door, 0.7), 5)
        self.ell(420, 980, 450, 1010, (230, 190, 80))
        self.rr(620, 520, 1000, 960, 10, (175, 220, 240), (255, 255, 255), 14)
        self.d.line([(810 * K, 520 * K), (810 * K, 960 * K)], fill=(255, 255, 255), width=int(10 * K))
        self.rr(600, 500, 680, 980, 10, (200, 90, 90))   # curtains
        self.rr(940, 500, 1020, 980, 10, (200, 90, 90))
        self.ell(520, 520, 570, 600, (255, 230, 150), (180, 150, 90), 4)  # lamp
        floor = (180, 125, 80)
        self.d.rectangle(self.B(0, 1380, W, H), fill=floor)
        y = 1380
        gap = 40
        while y < H:
            self.d.line([(0, y * K), (W * K, y * K)], fill=shade(floor, 0.8), width=int(4 * K))
            y += gap
            gap *= 1.12
        self.rr(160, 1395, 430, 1440, 10, (190, 70, 60))  # mat
        pot = (200, 110, 70)
        self.poly([(840, 1270), (980, 1270), (960, 1400), (860, 1400)], pot, shade(pot, 0.7), 4)
        self.bush(910, 1280, 0.8)

    def bg_street(self):
        hz = 1100
        self.sky(hz)
        self.hills(hz)
        cols = [((240, 200, 160), (170, 70, 60)), ((190, 220, 240), (70, 90, 130)), ((250, 235, 170), (160, 100, 60)),
                ((210, 240, 200), (80, 120, 90)), ((245, 205, 215), (150, 80, 110))]
        for i, (wall, roof) in enumerate(cols):
            self.house(-60 + i * 235, 1180, 200, 170, wall, roof)
        self.d.rectangle(self.B(0, 1180, W, 1250), fill=(120, 190, 95))
        self.d.rectangle(self.B(0, 1250, W, 1380), fill=(205, 205, 210))
        for x in range(0, W, 120):
            self.d.line([(x * K, 1250 * K), (x * K, 1380 * K)], fill=(175, 175, 182), width=int(4 * K))
        self.d.rectangle(self.B(0, 1380, W, 1410), fill=(160, 160, 168))
        self.d.rectangle(self.B(0, 1410, W, H), fill=(80, 82, 92))
        for x in range(-40, W, 220):
            self.rr(x, 1640, x + 130, 1660, 8, (250, 210, 70))
        self.rr(900, 1100, 916, 1260, 4, (90, 90, 100))  # mailbox
        self.rr(860, 1060, 960, 1110, 20, (60, 110, 200), (40, 70, 140), 4)

    def bg_kitchen(self):
        wall = (250, 238, 214)
        self.d.rectangle(self.B(0, 0, W, H), fill=wall)
        # window
        top, bot, sun = SKIES[self.mood]
        wx0, wy0, wx1, wy1 = 360, 380, 720, 760
        for y in range(wy0, wy1):
            self.d.line([(wx0 * K, y * K), (wx1 * K, y * K)], fill=mix(top, bot, (y - wy0) / (wy1 - wy0)))
        if self.mood == "night":
            self.ell(600, 430, 660, 490, (250, 245, 220))
        self.d.rectangle(self.B(wx0, wy0, wx1, wy1), outline=(255, 255, 255), width=int(18 * K))
        self.d.line([(540 * K, wy0 * K), (540 * K, wy1 * K)], fill=(255, 255, 255), width=int(12 * K))
        # upper cabinets
        cab = (120, 170, 160)
        for x0 in (0, 760):
            self.rr(x0, 160, x0 + 320, 560, 10, cab, shade(cab, 0.7), 5)
            self.rr(x0 + 20, 180, x0 + 150, 540, 8, shade(cab, 1.08))
            self.rr(x0 + 170, 180, x0 + 300, 540, 8, shade(cab, 1.08))
        # hanging pans
        for i, x in enumerate((420, 520, 640)):
            self.d.line([(x * K, 300 * K), (x * K, 330 * K)], fill=(90, 90, 100), width=int(4 * K))
            r = 36 + i * 6
            self.ell(x - r, 330, x + r, 330 + 2 * r, (200, 120, 70), (140, 80, 40), 4)
        # backsplash tiles
        for y in range(800, 1240, 60):
            for x in range(0, W, 90):
                self.rr(x + 3, y + 3, x + 87, y + 57, 4, (245, 248, 250))
        # counter + lower cabinets
        self.rr(-10, 1230, W + 10, 1270, 6, (210, 210, 215), (150, 150, 160), 4)
        self.d.rectangle(self.B(0, 1270, W, 1560), fill=shade(cab, 0.9))
        for x in range(10, W, 180):
            self.rr(x, 1290, x + 160, 1540, 8, cab, shade(cab, 0.7), 4)
            self.rr(x + 60, 1300, x + 100, 1312, 4, (220, 220, 230))
        # stove + pot
        self.rr(640, 1180, 940, 1236, 8, (60, 60, 70))
        for x in (700, 860):
            self.ell(x - 40, 1196, x + 40, 1222, (40, 40, 48))
        self.rr(720, 1080, 880, 1190, 18, (180, 185, 200), (110, 115, 130), 5)
        self.rr(700, 1070, 900, 1094, 10, (150, 155, 170))
        # fridge
        fr = (235, 240, 245)
        self.rr(-20, 640, 230, 1560, 18, fr, (170, 175, 185), 6)
        self.d.line([(0, 980 * K), (230 * K, 980 * K)], fill=(170, 175, 185), width=int(6 * K))
        self.rr(190, 720, 206, 900, 6, (170, 175, 185))
        self.rr(190, 1020, 206, 1200, 6, (170, 175, 185))
        # floor
        for y in range(1560, H, 90):
            for x in range(0, W, 90):
                c = (240, 236, 226) if ((x + y) // 90) % 2 else (200, 120, 90)
                self.d.rectangle(self.B(x, y, x + 90, y + 90), fill=c)

    def bg_market(self):
        self.d.rectangle(self.B(0, 0, W, H), fill=(236, 240, 244))
        for x in range(60, W, 300):  # ceiling lights
            self.rr(x, 60, x + 200, 84, 10, (255, 255, 240))
        self.rr(300, 140, 780, 240, 16, (230, 60, 60))
        self.d.text((345 * K, 150 * K), "OFERTAS", font=font(FONT, int(70 * K)), fill=(255, 255, 255))
        cols = [(230, 80, 70), (250, 190, 60), (80, 160, 220), (110, 190, 90), (240, 140, 60), (170, 100, 200), (255, 255, 255)]
        for shelf_y in (380, 600, 820, 1040):
            self.rr(-10, shelf_y + 170, W + 10, shelf_y + 196, 4, (150, 155, 165))
            x = 0
            while x < W:
                w = self.rnd.choice([50, 60, 70, 80])
                h = self.rnd.choice([90, 110, 130, 150])
                c = self.rnd.choice(cols)
                self.rr(x + 4, shelf_y + 170 - h, x + w - 4, shelf_y + 170, 6, c, shade(c, 0.7), 3)
                self.rr(x + 10, shelf_y + 170 - h * 0.6, x + w - 10, shelf_y + 170 - h * 0.35, 3, (255, 255, 255))
                x += w
        self.d.rectangle(self.B(0, 1236, W, 1260), fill=(150, 155, 165))
        floor = (215, 220, 228)
        self.d.rectangle(self.B(0, 1260, W, H), fill=floor)
        for y in (1330, 1440, 1590, 1780):
            self.d.line([(0, y * K), (W * K, y * K)], fill=shade(floor, 0.92), width=int(4 * K))
        # checkout counter
        self.rr(620, 1180, 1100, 1420, 14, (60, 70, 90), (30, 36, 50), 5)
        self.rr(640, 1150, 1100, 1190, 10, (40, 40, 48))
        self.rr(880, 1020, 1020, 1150, 10, (80, 80, 90))
        self.rr(895, 1035, 1005, 1100, 6, (120, 220, 140))

    def bg_dining(self):
        wall = (120, 92, 130) if self.mood == "night" else (196, 170, 210)
        self.d.rectangle(self.B(0, 0, W, H), fill=wall)
        for x in range(0, W, 120):
            self.d.rectangle(self.B(x, 0, x + 60, 1380), fill=shade(wall, 1.04))
        top, bot, sun = SKIES[self.mood]
        wx0, wy0, wx1, wy1 = 640, 300, 1000, 820
        for y in range(wy0, wy1):
            self.d.line([(wx0 * K, y * K), (wx1 * K, y * K)], fill=mix(top, bot, (y - wy0) / (wy1 - wy0)))
        self.d.rectangle(self.B(wx0, wy0, wx1, wy1), outline=(250, 240, 230), width=int(18 * K))
        self.rr(600, 270, 690, 880, 10, (200, 70, 80))
        self.rr(950, 270, 1040, 880, 10, (200, 70, 80))
        self.rr(120, 380, 420, 640, 8, (250, 245, 230), (150, 110, 70), 12)
        self.ell(200, 440, 340, 580, (250, 180, 80))
        self.ell(440, 120, 640, 200, (255, 240, 190))  # pendant lamp
        self.d.line([(540 * K, 0), (540 * K, 120 * K)], fill=(60, 60, 60), width=int(4 * K))
        floor = (150, 105, 75)
        self.d.rectangle(self.B(0, 1380, W, H), fill=floor)
        for y in (1460, 1570, 1720, 1890):
            self.d.line([(0, y * K), (W * K, y * K)], fill=shade(floor, 0.85), width=int(4 * K))
        # table with cloth, candles and plates
        self.rr(160, 1180, 920, 1230, 10, (250, 250, 250), (200, 200, 210), 4)
        self.poly([(160, 1230), (920, 1230), (950, 1330), (130, 1330)], (245, 245, 250), (200, 200, 210), 3)
        for x in (300, 780):
            self.ell(x - 70, 1188, x + 70, 1222, (255, 255, 255), (190, 190, 200), 3)
        for x in (500, 580):
            self.rr(x - 10, 1100, x + 10, 1190, 4, (250, 240, 220))
            self.ell(x - 10, 1076, x + 10, 1104, (255, 190, 60))

    def bg_window(self):
        wall = (246, 226, 196)
        self.d.rectangle(self.B(0, 0, W, H), fill=wall)
        for x in range(0, W, 90):
            self.d.rectangle(self.B(x, 0, x + 40, 1450), fill=shade(wall, 0.97))
        # window with outside view
        wx0, wy0, wx1, wy1 = 90, 260, 640, 960
        top, bot, sun = SKIES[self.mood]
        for y in range(wy0, wy1):
            self.d.line([(wx0 * K, y * K), (wx1 * K, y * K)], fill=mix(top, bot, (y - wy0) / (wy1 - wy0)))
        self.ell(470, 330, 580, 440, sun)
        self.ell(wx0 - 60, 800, wx0 + 260, 1060, (90, 165, 85))
        self.ell(wx0 + 200, 820, wx1 + 80, 1080, (110, 180, 95))
        self.d.rectangle(self.B(wx0, wy0, wx1, wy1), outline=(255, 255, 255), width=int(22 * K))
        self.d.line([((wx0 + wx1) / 2 * K, wy0 * K), ((wx0 + wx1) / 2 * K, wy1 * K)], fill=(255, 255, 255), width=int(14 * K))
        self.d.line([(wx0 * K, (wy0 + wy1) / 2 * K), (wx1 * K, (wy0 + wy1) / 2 * K)], fill=(255, 255, 255), width=int(14 * K))
        self.rr(wx0 - 30, wy1, wx1 + 30, wy1 + 30, 8, (235, 235, 240))
        # shelf + frames
        self.rr(720, 520, 1020, 545, 6, (170, 120, 80))
        for i, c in enumerate([(230, 90, 80), (80, 140, 220), (250, 200, 70)]):
            self.rr(740 + i * 90, 400 + (i % 2) * 20, 810 + i * 90, 520, 6, c, shade(c, 0.7), 4)
        self.rr(760, 640, 980, 820, 8, (255, 255, 255), (170, 120, 80), 12)
        self.ell(830, 690, 910, 770, (250, 180, 80))
        # floor + desk
        floor = (200, 150, 105)
        self.d.rectangle(self.B(0, 1450, W, H), fill=floor)
        for y in (1520, 1610, 1720, 1850):
            self.d.line([(0, y * K), (W * K, y * K)], fill=shade(floor, 0.85), width=int(4 * K))
        desk = (150, 100, 65)
        self.rr(560, 1260, 1100, 1300, 10, desk, shade(desk, 0.7), 4)
        self.rr(600, 1300, 630, 1480, 6, shade(desk, 0.8))
        self.rr(1040, 1300, 1070, 1480, 6, shade(desk, 0.8))
        self.poly([(700, 1258), (980, 1258), (1000, 1272), (680, 1272)], (70, 70, 80))
        self.rr(720, 1080, 960, 1258, 10, (45, 45, 55))
        self.rr(734, 1094, 946, 1244, 6, (120, 205, 255))
        self.rr(780, 1140, 900, 1180, 10, (255, 210, 63))

    def floor_boards(self, y0, floor):
        self.d.rectangle(self.B(0, y0, W, H), fill=floor)
        y, gap = y0, 40
        while y < H:
            self.d.line([(0, y * K), (W * K, y * K)], fill=shade(floor, 0.82), width=int(4 * K))
            y += gap
            gap *= 1.14

    def xmas_tree(self, x, y, s=1.0):
        for i, (w, top, bot) in enumerate(((300, 300, 560), (240, 160, 420), (170, 40, 270))):
            c = (40, 140, 80) if i % 2 == 0 else (50, 160, 90)
            self.poly([(x - w * s, y - (560 - bot) * s - 0), (x + w * s, y - (560 - bot) * s), (x, y - (600 - top) * s - 340 * s)],
                      c, shade(c, 0.7), 4)
        self.rr(x - 40 * s, y, x + 40 * s, y + 90 * s, 6, (140, 90, 50))
        cols = [(240, 70, 70), (255, 210, 63), (90, 170, 255), (255, 255, 255), (240, 120, 200)]
        for j in range(26):
            yy = y - self.rnd.uniform(20, 520) * s
            half = (yy - (y - 640 * s)) / (640 * s) * 280 * s
            xx = x + self.rnd.uniform(-half * 0.85, half * 0.85)
            c = cols[j % len(cols)]
            self.ell(xx - 14, yy - 14, xx + 14, yy + 14, c, shade(c, 0.7), 2)
        sx, sy = x, y - 650 * s
        self.poly([(sx + 48 * math.cos(a) * (1 if k % 2 == 0 else 0.45), sy + 48 * math.sin(a) * (1 if k % 2 == 0 else 0.45))
                   for k, a in enumerate([-math.pi / 2 + k * math.pi / 5 for k in range(10)])], (255, 210, 63), (200, 150, 30), 3)

    def bg_bakery(self):
        wall = (250, 232, 200)
        self.d.rectangle(self.B(0, 0, W, H), fill=wall)
        for x in range(0, W, 140):
            self.d.rectangle(self.B(x, 0, x + 70, 1150), fill=shade(wall, 1.03))
        for x in range(80, W, 320):   # pendant lamps
            self.d.line([((x + 80) * K, 0), ((x + 80) * K, 90 * K)], fill=(70, 60, 60), width=int(4 * K))
            self.poly([(x + 30, 150), (x + 130, 150), (x + 105, 90), (x + 55, 90)], (60, 120, 110), (40, 80, 70), 3)
            self.ell(x + 62, 140, x + 98, 170, (255, 240, 180))
        wood = (170, 115, 70)
        for sy in (330, 560, 790):     # bread shelves
            self.rr(40, sy + 120, 760, sy + 142, 4, wood, shade(wood, 0.7), 3)
            x = 60
            while x < 720:
                w = self.rnd.choice([90, 110, 130])
                c = self.rnd.choice([(214, 150, 80), (196, 128, 60), (230, 175, 100), (180, 110, 55)])
                self.ell(x, sy + 120 - w * 0.55, x + w, sy + 122, c, shade(c, 0.7), 3)
                for k in range(3):
                    cx = x + w * (0.3 + 0.2 * k)
                    self.d.line([(cx * K, (sy + 120 - w * 0.45) * K), ((cx + 10) * K, (sy + 115 - w * 0.25) * K)], fill=shade(c, 1.2), width=int(4 * K))
                x += w + 14
        # ticket display (number only, works in any language)
        self.rr(800, 280, 1040, 440, 16, (40, 36, 44), (20, 18, 24), 5)
        self.d.text((842 * K, 300 * K), "87", font=font(MONO, int(110 * K)), fill=(255, 70, 60))
        # glass display counter
        self.rr(-10, 1120, W + 10, 1150, 6, (200, 205, 215))
        self.d.rectangle(self.B(0, 1150, W, 1330), fill=(214, 236, 245))
        for x, c in ((80, (240, 190, 200)), (300, (120, 80, 50)), (520, (250, 230, 170)), (740, (230, 120, 90)), (930, (250, 240, 230))):
            self.rr(x, 1230, x + 140, 1310, 14, c, shade(c, 0.7), 3)
            self.rr(x + 10, 1218, x + 130, 1236, 8, shade(c, 1.2))
        self.d.line([(0, 1190 * K), (W * K, 1170 * K)], fill=(255, 255, 255), width=int(6 * K))
        self.d.rectangle(self.B(0, 1330, W, 1500), fill=wood)
        for x in range(0, W, 120):
            self.d.line([(x * K, 1330 * K), (x * K, 1500 * K)], fill=shade(wood, 0.85), width=int(4 * K))
        for y in range(1500, H, 90):
            for x in range(0, W, 90):
                c = (245, 240, 230) if ((x + y) // 90) % 2 else (60, 110, 100)
                self.d.rectangle(self.B(x, y, x + 90, y + 90), fill=c)

    def bg_bathroom(self):
        tile = (190, 225, 235)
        self.d.rectangle(self.B(0, 0, W, H), fill=tile)
        for y in range(0, 1560, 80):
            self.d.line([(0, y * K), (W * K, y * K)], fill=shade(tile, 0.9), width=int(3 * K))
        for x in range(0, W, 80):
            self.d.line([(x * K, 0), (x * K, 1560 * K)], fill=shade(tile, 0.9), width=int(3 * K))
        self.rr(660, 260, 1000, 720, 30, (225, 245, 250), (150, 160, 170), 12)   # mirror
        self.d.line([(720 * K, 330 * K), (800 * K, 420 * K)], fill=(255, 255, 255), width=int(10 * K))
        self.rr(700, 760, 960, 800, 8, (240, 240, 245))                               # sink
        self.rr(780, 800, 880, 1120, 10, (240, 240, 245), (180, 185, 190), 4)
        self.rr(120, 520, 420, 545, 8, (170, 170, 180))                              # towel bar + towel
        self.rr(160, 545, 380, 820, 12, (240, 120, 110), (190, 80, 75), 4)
        self.d.rectangle(self.B(160, 760, 380, 790), fill=(255, 255, 255))
        # bathtub
        self.rr(40, 1080, 640, 1110, 12, (250, 250, 252), (180, 185, 195), 4)
        self.rr(60, 1100, 620, 1420, 60, (250, 250, 252), (180, 185, 195), 6)
        self.rr(80, 1096, 600, 1130, 10, (120, 195, 240))
        self.rr(520, 980, 560, 1090, 10, (180, 185, 195))
        self.rr(520, 980, 610, 1010, 10, (180, 185, 195))
        for x in (120, 560):
            self.rr(x - 20, 1410, x + 20, 1450, 8, (200, 170, 70))
        for _ in range(9):
            bx, by = self.rnd.uniform(110, 580), self.rnd.uniform(1050, 1110)
            r = self.rnd.uniform(14, 28)
            self.ell(bx - r, by - r, bx + r, by + r, (245, 252, 255), (200, 225, 240), 2)
        for y in range(1560, H, 100):
            for x in range(0, W, 100):
                c = (250, 250, 250) if ((x + y) // 100) % 2 else (70, 90, 120)
                self.d.rectangle(self.B(x, y, x + 100, y + 100), fill=c)
        self.d.rectangle(self.B(0, 1540, W, 1560), fill=(160, 175, 190))

    def bg_livingroom(self):
        wall = (150, 120, 160) if self.mood == "night" else (206, 222, 196)
        self.d.rectangle(self.B(0, 0, W, H), fill=wall)
        for x in range(0, W, 110):
            self.d.rectangle(self.B(x, 0, x + 8, 1400), fill=shade(wall, 0.95))
        top, bot, sun = SKIES[self.mood]
        wx0, wy0, wx1, wy1 = 620, 250, 1000, 760
        for y in range(wy0, wy1):
            self.d.line([(wx0 * K, y * K), (wx1 * K, y * K)], fill=mix(top, bot, (y - wy0) / (wy1 - wy0)))
        if self.mood == "night":
            self.ell(880, 300, 940, 360, (250, 245, 220))
        self.d.rectangle(self.B(wx0, wy0, wx1, wy1), outline=(255, 255, 255), width=int(18 * K))
        self.d.line([(810 * K, wy0 * K), (810 * K, wy1 * K)], fill=(255, 255, 255), width=int(12 * K))
        self.rr(590, 220, 650, 820, 10, (190, 70, 70))
        self.rr(970, 220, 1030, 820, 10, (190, 70, 70))
        # string lights along the top
        for i, x in enumerate(range(20, W, 70)):
            yy = 120 + 30 * math.sin(i * 0.9)
            c = [(240, 70, 70), (255, 210, 63), (90, 200, 120), (90, 170, 255)][i % 4]
            self.ell(x - 12, yy - 12, x + 12, yy + 16, c)
        # frame
        self.rr(220, 360, 480, 600, 8, (250, 245, 230), (140, 100, 60), 12)
        self.ell(270, 410, 430, 560, (120, 180, 230))
        self.floor_boards(1400, (170, 120, 80))
        self.ell(150, 1560, 950, 1800, (190, 60, 70), (150, 40, 50), 6)          # rug
        # sofa
        sofa = (70, 110, 160)
        self.rr(260, 1000, 860, 1220, 40, sofa, shade(sofa, 0.7), 6)
        self.rr(220, 1150, 900, 1380, 40, shade(sofa, 1.1), shade(sofa, 0.7), 6)
        for x in (220, 830):
            self.rr(x, 1100, x + 70, 1380, 30, shade(sofa, 0.9), shade(sofa, 0.7), 5)
        self.rr(320, 1060, 460, 1170, 24, (250, 200, 80))
        # side table + smart speaker
        self.rr(920, 1180, 1060, 1210, 6, (130, 90, 60))
        self.rr(970, 1210, 1010, 1400, 6, (110, 75, 50))
        self.rr(950, 1060, 1030, 1184, 30, (60, 60, 70), (35, 35, 42), 4)
        self.ell(950, 1046, 1030, 1076, (90, 220, 255))
        self.xmas_tree(110, 1330, 0.75)

    def bg_frontdoor(self):
        hz = 900
        self.sky(hz)
        wall = (230, 200, 160) if self.mood != "night" else (170, 140, 120)
        self.d.rectangle(self.B(0, 180, W, 1440), fill=wall)
        for y in range(200, 1440, 50):
            self.d.line([(0, y * K), (W * K, y * K)], fill=shade(wall, 0.9), width=int(4 * K))
        self.poly([(-40, 230), (W + 40, 230), (W + 40, 140), (-40, 140)], (140, 60, 50), (100, 40, 35), 4)
        for i, x in enumerate(range(20, W, 70)):
            yy = 260 + 22 * math.sin(i * 0.9)
            c = [(240, 70, 70), (255, 210, 63), (90, 200, 120), (90, 170, 255)][i % 4]
            self.ell(x - 12, yy - 12, x + 12, yy + 16, c)
        door = (150, 40, 45)
        self.rr(560, 640, 880, 1445, 10, door, shade(door, 0.6), 8)
        for y in (700, 1050):
            self.rr(600, y, 840, y + 300, 10, shade(door, 0.9), shade(door, 0.7), 5)
        self.ell(830, 1060, 860, 1090, (230, 190, 80))
        self.rr(890, 980, 950, 1100, 10, (50, 50, 60), (30, 30, 36), 3)        # smart lock keypad
        self.ell(905, 995, 935, 1025, (90, 220, 255))
        for k in range(3):
            self.rr(902, 1040 + k * 18, 938, 1050 + k * 18, 3, (140, 140, 150))
        self.ell(630, 760, 810, 940, (40, 130, 70), (30, 90, 50), 6)            # wreath
        self.ell(675, 805, 765, 895, door)
        self.poly([(700, 920), (740, 920), (760, 980), (720, 950), (680, 980)], (230, 50, 50))
        self.rr(90, 600, 430, 980, 10, (255, 230, 150) if self.mood == "night" else (175, 220, 240), (255, 255, 255), 14)
        self.d.line([(260 * K, 600 * K), (260 * K, 980 * K)], fill=(255, 255, 255), width=int(10 * K))
        self.rr(520, 1440, 920, 1490, 6, (190, 190, 195))
        self.rr(480, 1490, 960, 1540, 6, (170, 170, 178))
        self.d.rectangle(self.B(0, 1540, W, H), fill=(120, 185, 95))
        self.d.rectangle(self.B(0, 1440, 480, 1540), fill=(205, 205, 210))
        self.d.rectangle(self.B(960, 1440, W, 1540), fill=(205, 205, 210))
        pot = (200, 110, 70)
        self.poly([(950, 1330), (1060, 1330), (1045, 1440), (965, 1440)], pot, shade(pot, 0.7), 4)
        self.bush(1005, 1340, 0.7)

    def palm(self, x, y, s=1.0):
        trunk = (150, 105, 65) if self.mood != "night" else (90, 70, 55)
        for i in range(9):
            yy = y - i * 70 * s
            xx = x + math.sin(i * 0.35) * 26 * s
            self.rr(xx - 26 * s, yy - 74 * s, xx + 26 * s, yy, 12, trunk, shade(trunk, 0.7), 3)
        tx, ty = x + math.sin(8 * 0.35) * 26 * s, y - 640 * s
        leaf = (60, 160, 80) if self.mood != "night" else (30, 75, 55)
        for a in (-160, -125, -85, -50, -15, 20):
            r = math.radians(a)
            ex, ey = tx + math.cos(r) * 240 * s, ty + math.sin(r) * 120 * s + 60 * s
            mx, my = tx + math.cos(r) * 120 * s, ty + math.sin(r) * 60 * s - 40 * s
            self.poly([(tx, ty), (mx, my - 22 * s), (ex, ey), (mx, my + 22 * s)], leaf, shade(leaf, 0.7), 3)
        self.palm_top = (tx, ty)

    def bg_beach(self):
        hz = 880
        self.sky(hz)
        sea = {"day": (40, 150, 200), "sunset": (110, 90, 150), "night": (20, 40, 80)}[self.mood]
        self.d.rectangle(self.B(0, hz, W, 1180), fill=sea)
        for i, y in enumerate(range(hz + 40, 1180, 55)):
            for x in range(-60 + (i % 2) * 70, W, 140):
                self.d.arc(self.B(x, y, x + 90, y + 26), 200, 340, fill=shade(sea, 1.25), width=int(5 * K))
        sand = {"day": (240, 215, 160), "sunset": (225, 185, 140), "night": (120, 110, 105)}[self.mood]
        self.poly([(-20, 1200), (300, 1170), (700, 1190), (W + 20, 1165), (W + 20, H + 20), (-20, H + 20)], sand)
        self.poly([(-20, 1200), (300, 1170), (700, 1190), (W + 20, 1165), (W + 20, 1195), (700, 1222), (300, 1202), (-20, 1232)],
                  (250, 250, 250) if self.mood != "night" else (170, 180, 200))
        for _ in range(70):
            x, y = self.rnd.uniform(0, W), self.rnd.uniform(1260, H)
            self.ell(x - 4, y - 3, x + 4, y + 3, shade(sand, 0.85))
        self.house(40, 1210, 400, 300, (250, 245, 235) if self.mood != "night" else (150, 140, 150), (60, 140, 170))
        self.palm(760, 1290, 0.95)
        self.palm(1010, 1270, 0.9)
        a, b = self.palm_top, (790, 820)
        # hammock between the palms
        self.d.line([((785) * K, 870 * K), ((1015) * K, 850 * K)], fill=(120, 90, 60), width=int(5 * K))
        self.poly([(790, 880), (900, 990), (1010, 862), (995, 900), (900, 1020), (805, 915)], (230, 80, 70), (160, 50, 45), 4)
        for k in range(4):
            x = 830 + k * 50
            self.d.line([(x * K, (930 + abs(900 - x) * -0.2) * K), (x * K, (990 - abs(900 - x) * 0.6) * K)], fill=(255, 210, 63), width=int(5 * K))
        if self.mood == "night":
            for fx_, fy_, c in ((260, 300, (255, 210, 63)), (620, 210, (255, 90, 120)), (930, 380, (110, 220, 255)), (420, 520, (150, 255, 140))):
                for k in range(14):
                    r = math.radians(k * 360 / 14)
                    self.d.line([((fx_ + math.cos(r) * 30) * K, (fy_ + math.sin(r) * 30) * K),
                                 ((fx_ + math.cos(r) * 95) * K, (fy_ + math.sin(r) * 95) * K)], fill=c, width=int(6 * K))
                self.ell(fx_ - 12, fy_ - 12, fx_ + 12, fy_ + 12, (255, 255, 255))

    def lobby_base(self):
        wall = (222, 214, 200)
        self.d.rectangle(self.B(0, 0, W, H), fill=wall)
        self.d.rectangle(self.B(0, 980, W, 1400), fill=(120, 150, 140))      # wainscot
        for x in range(0, W, 135):
            self.rr(x + 10, 1010, x + 125, 1370, 6, (132, 163, 152), (100, 128, 118), 3)
        self.d.rectangle(self.B(0, 966, W, 986), fill=(95, 120, 112))
        for x in (170, 910):                                                 # wall lamps
            self.ell(x - 110, 330, x + 110, 550, mix(wall, (255, 240, 190), 0.6))
            self.poly([(x - 40, 480), (x + 40, 480), (x + 26, 400), (x - 26, 400)], (255, 240, 180), (170, 130, 70), 4)
        for y in range(1400, H, 104):                                        # floor
            for x in range(0, W, 108):
                c = (238, 234, 226) if (x // 108 + (y - 1400) // 104) % 2 else (176, 120, 96)
                self.d.rectangle(self.B(x, y, x + 108, y + 104), fill=c)
        self.d.rectangle(self.B(0, 1388, W, 1408), fill=(90, 80, 74))

    def elevator(self, opened, level):
        steel = (176, 184, 194)
        self.rr(270, 560, 810, 1404, 8, (110, 116, 128), (70, 74, 84), 6)
        if opened:
            self.d.rectangle(self.B(310, 600, 770, 1404), fill=(196, 170, 130))
            self.d.rectangle(self.B(310, 600, 770, 660), fill=(255, 246, 210))
            self.rr(350, 720, 730, 1080, 6, (214, 230, 236), (150, 130, 100), 5)
            self.poly([(310, 1404), (770, 1404), (730, 1340), (350, 1340)], (110, 90, 76))
            self.rr(296, 600, 326, 1404, 2, steel, shade(steel, 0.7), 3)
            self.rr(754, 600, 784, 1404, 2, steel, shade(steel, 0.7), 3)
        else:
            for x0, x1 in ((310, 538), (542, 770)):
                self.rr(x0, 600, x1, 1404, 2, steel, shade(steel, 0.65), 4)
                self.d.line([((x0 + 40) * K, 660 * K), ((x0 + 40) * K, 1340 * K)], fill=shade(steel, 1.3), width=int(14 * K))
        self.rr(450, 440, 630, 540, 12, (36, 32, 40), (15, 14, 18), 5)
        f = font(MONO, int(74 * K))
        self.d.text((540 * K - self.d.textlength(level, font=f) / 2, 444 * K), level, font=f, fill=(255, 80, 60))
        self.rr(840, 960, 890, 1060, 8, (200, 204, 210), (120, 124, 130), 3)
        self.ell(852, 974, 878, 1000, (255, 190, 60))
        self.ell(852, 1018, 878, 1044, (240, 240, 240))

    def bg_lobby(self):            # building lobby, elevator closed
        self.lobby_base()
        self.elevator(False, "0")

    def bg_lobbyopen(self):        # elevator open (put the sofa prop at x=.5 y=.75)
        self.lobby_base()
        self.elevator(True, "0")

    def bg_lobbystuck(self):       # elevator gone, stuck between two floors
        self.lobby_base()
        self.elevator(False, "3-4")

    def bg_carstuck(self):         # inside view while stuck between floors
        self.lobby_base()
        self.elevator(True, "3-4")

    def bg_frontdesk(self):        # other side of the lobby: glass entrance, mailboxes, desk
        self.lobby_base()
        top, bot, _ = SKIES[self.mood]
        for y in range(560, 1390):
            self.d.line([(90 * K, y * K), (520 * K, y * K)], fill=mix(top, bot, (y - 560) / 830))
        self.ell(60, 1010, 330, 1330, (95, 165, 90))
        self.ell(260, 1060, 560, 1360, (120, 185, 100))
        self.d.rectangle(self.B(520, 990, 640, 1388), fill=(120, 150, 140))
        self.d.rectangle(self.B(90, 1290, 520, 1390), fill=(205, 205, 210))
        self.d.rectangle(self.B(90, 560, 520, 1396), outline=(110, 84, 64), width=int(22 * K))
        self.d.line([(305 * K, 560 * K), (305 * K, 1396 * K)], fill=(110, 84, 64), width=int(18 * K))
        for x in (278, 320):
            self.rr(x, 930, x + 14, 1090, 6, (215, 180, 90))
        self.rr(600, 560, 1000, 900, 10, (150, 112, 78), (105, 76, 50), 6)     # mailboxes
        for r in range(4):
            for c in range(5):
                x, y = 616 + c * 75, 576 + r * 80
                self.rr(x, y, x + 66, y + 68, 5, (214, 190, 140), (150, 120, 80), 3)
                self.rr(x + 14, y + 16, x + 52, y + 24, 3, (70, 55, 45))
        self.rr(640, 1080, 1100, 1110, 8, (150, 100, 65), (105, 70, 45), 4)     # desk
        self.rr(660, 1110, 1100, 1400, 8, (176, 122, 80), (120, 80, 50), 4)
        self.rr(880, 960, 1010, 1080, 10, (50, 52, 62), (30, 30, 36), 4)
        self.rr(700, 1040, 790, 1080, 8, (225, 225, 230), (150, 150, 160), 3)   # intercom

    def bg_garage(self):           # building garage with an old van
        self.d.rectangle(self.B(0, 0, W, H), fill=(178, 180, 186))
        for y in (120, 300):
            self.d.rectangle(self.B(0, y, W, y + 50), fill=(150, 152, 160))
        for x in (120, 620):
            self.rr(x, 210, x + 340, 240, 8, (255, 252, 225))
        self.d.rectangle(self.B(0, 1200, W, 1400), fill=(158, 160, 168))
        for i, x in enumerate(range(-40, W + 80, 80)):
            self.poly([(x, 1200), (x + 40, 1200), (x + 20, 1240), (x - 20, 1240)], (250, 205, 60) if i % 2 else (50, 50, 58))
        self.d.rectangle(self.B(0, 1400, W, H), fill=(112, 114, 124))
        for x in (40, 980):
            self.poly([(x, 1420), (x + 24, 1420), (x + (60 if x > 500 else -20), H), (x + (20 if x > 500 else -70), H)], (240, 240, 235))
        for x in (0, 960):                                                   # pillars
            self.rr(x, 0, x + 120, 1420, 4, (200, 202, 208), (140, 142, 150), 5)
            self.d.rectangle(self.B(x, 1080, x + 120, 1260), fill=(230, 90, 70))
        body, top = (70, 165, 160), (248, 244, 230)
        self.rr(170, 800, 910, 1330, 90, top, shade(top, 0.7), 6)
        self.rr(160, 1040, 920, 1350, 50, body, shade(body, 0.65), 6)
        self.rr(160, 1030, 920, 1056, 6, top, shade(top, 0.7), 3)
        for x0, x1 in ((215, 385), (415, 625), (655, 865)):
            self.rr(x0, 870, x1, 1010, 24, (178, 220, 236), (90, 100, 110), 6)
        self.d.line([(400 * K, 1060 * K), (400 * K, 1340 * K)], fill=shade(body, 0.65), width=int(5 * K))
        self.d.line([(640 * K, 1060 * K), (640 * K, 1340 * K)], fill=shade(body, 0.65), width=int(5 * K))
        self.rr(585, 1130, 625, 1146, 6, (230, 230, 235))
        self.ell(180, 1110, 230, 1170, (255, 240, 170), (120, 120, 120), 4)
        for x in (310, 770):
            self.ell(x - 80, 1270, x + 80, 1430, (45, 45, 52), (25, 25, 30), 5)
            self.ell(x - 38, 1312, x + 38, 1388, (215, 218, 224), (130, 130, 140), 4)
        for bx, bw, bh in ((250, 170, 110), (430, 200, 150), (650, 160, 100)):  # load on the roof
            self.rr(bx, 800 - bh, bx + bw, 802, 6, (205, 155, 100), (140, 100, 60), 4)
        self.d.line([(230 * K, 810 * K), (420 * K, 640 * K), (640 * K, 640 * K), (850 * K, 810 * K)], fill=(230, 80, 80), width=int(7 * K))

    def bg_newapt(self):           # empty new apartment
        wall = (240, 226, 206)
        self.d.rectangle(self.B(0, 0, W, H), fill=wall)
        top, bot, sun = SKIES[self.mood]
        for y in range(320, 900):
            self.d.line([(330 * K, y * K), (900 * K, y * K)], fill=mix(top, bot, (y - 320) / 580))
        for i, (x, h) in enumerate(((340, 240), (430, 330), (540, 200), (640, 290), (760, 370), (840, 220))):
            c = [(150, 160, 190), (175, 150, 170), (130, 150, 170)][i % 3]
            if self.mood == "night":
                c = shade(c, 0.4)
            self.d.rectangle(self.B(x, 900 - h, min(900, x + 95), 900), fill=c)
            for wy in range(int(900 - h + 24), 880, 44):
                for wx in (x + 16, x + 56):
                    if wx + 20 < 900:
                        self.d.rectangle(self.B(wx, wy, wx + 20, wy + 22), fill=(255, 230, 150) if self.rnd.random() < 0.5 else shade(c, 0.8))
        self.d.rectangle(self.B(330, 320, 900, 900), outline=(255, 255, 255), width=int(20 * K))
        self.d.line([(615 * K, 320 * K), (615 * K, 900 * K)], fill=(255, 255, 255), width=int(14 * K))
        self.d.line([(540 * K, 0), (540 * K, 170 * K)], fill=(70, 66, 66), width=int(5 * K))   # bare bulb
        self.ell(505, 165, 575, 245, (255, 238, 160), (190, 150, 70), 4)
        for x, y in ((90, 480), (190, 480), (90, 620)):                      # marks of old frames
            self.rr(x, y, x + 80, y + 110, 4, shade(wall, 0.94))
        self.d.rectangle(self.B(0, 1370, W, 1400), fill=(255, 255, 255))
        self.floor_boards(1400, (196, 142, 96))

    def bg_gym(self):              # gym floor: mirror wall, dumbbell rack, wall bars
        wall = (226, 228, 236)
        self.d.rectangle(self.B(0, 0, W, H), fill=wall)
        self.d.rectangle(self.B(0, 0, W, 170), fill=(58, 60, 74))
        for x in (90, 430, 770):
            self.rr(x, 110, x + 220, 138, 10, (255, 250, 220))
        self.poly([(0, 250), (W, 330), (W, 420), (0, 340)], (255, 122, 60))
        self.poly([(0, 360), (W, 440), (W, 470), (0, 390)], (90, 70, 190))
        for x in (60, 400, 740):                                             # mirrors
            self.rr(x, 520, x + 300, 1120, 6, (190, 216, 228), (140, 148, 162), 8)
            self.poly([(x + 40, 1110), (x + 110, 1110), (x + 250, 530), (x + 180, 530)], (212, 232, 240))
            self.poly([(x + 140, 1110), (x + 160, 1110), (x + 290, 570), (x + 290, 530), (x + 280, 530)], (212, 232, 240))
        self.rr(40, 1180, 1040, 1206, 6, (80, 84, 98), (50, 52, 64), 4)       # rack
        self.rr(40, 1290, 1040, 1316, 6, (80, 84, 98), (50, 52, 64), 4)
        for x in (60, 520, 990):
            self.rr(x, 1160, x + 28, 1400, 4, (62, 64, 78))
        cols = [(235, 80, 70), (250, 190, 60), (70, 165, 215), (110, 190, 100)]
        for r, y in enumerate((1180, 1290)):
            for i in range(9):
                x = 100 + i * 100 + (r * 14)
                c = cols[(i + r) % 4]
                self.rr(x, y - 40, x + 66, y - 26, 5, (150, 154, 166))
                for dx in (0, 48):
                    self.rr(x + dx - 4, y - 62, x + dx + 20, y - 2, 6, c, shade(c, 0.6), 3)
        self.d.rectangle(self.B(0, 1390, W, H), fill=(72, 76, 92))
        for y in (1500, 1640, 1800):
            self.d.line([(0, y * K), (W * K, y * K)], fill=(60, 63, 78), width=int(5 * K))
        for x in range(-300, W + 400, 200):
            self.d.line([((x * 0.6 + 216) * K, 1390 * K), (x * K, H * K)], fill=(60, 63, 78), width=int(5 * K))

    def bg_gymdesk(self):          # gym reception: counter, turnstile, dumbbell sign
        wall = (74, 60, 128)
        self.d.rectangle(self.B(0, 0, W, H), fill=wall)
        for x in range(0, W, 180):
            self.d.rectangle(self.B(x, 0, x + 90, 1390), fill=shade(wall, 1.06))
        self.rr(290, 210, 790, 420, 40, (255, 122, 60), (200, 80, 30), 8)     # sign
        self.rr(420, 300, 660, 330, 8, (255, 255, 255))
        for x in (372, 402, 652, 682):
            h = 52 if x in (402, 652) else 34
            self.rr(x, 315 - h, x + 26, 315 + h, 8, (255, 255, 255))
        self.rr(40, 560, 330, 1390, 8, (188, 216, 230), (240, 240, 245), 14)  # way in
        self.d.rectangle(self.B(54, 1200, 316, 1386), fill=(72, 76, 92))
        self.rr(90, 1060, 280, 1200, 8, (110, 115, 132))
        self.rr(700, 600, 1040, 640, 6, (250, 244, 230))                     # shelf with bottles and towels
        for i, x in enumerate((720, 780, 840)):
            c = [(110, 190, 100), (70, 165, 215), (250, 190, 60)][i]
            self.rr(x, 510, x + 42, 600, 12, c, shade(c, 0.6), 3)
            self.rr(x + 10, 490, x + 32, 512, 4, (60, 60, 70))
        for i in range(3):
            self.rr(910, 570 - i * 28, 1020, 598 - i * 28, 12, (250, 250, 250), (200, 200, 210), 3)
        self.rr(560, 1090, 1100, 1130, 10, (250, 244, 230), (190, 180, 165), 4)  # counter
        self.rr(585, 1130, 1100, 1400, 6, (255, 122, 60), (200, 80, 30), 4)
        self.d.rectangle(self.B(590, 1220, 1100, 1250), fill=(250, 244, 230))
        self.rr(860, 950, 1020, 1070, 10, (50, 52, 62), (30, 30, 36), 4)
        self.rr(925, 1070, 955, 1092, 4, (50, 52, 62))
        self.d.rectangle(self.B(0, 1390, W, H), fill=(205, 208, 218))
        for y in (1490, 1630, 1800):
            self.d.line([(0, y * K), (W * K, y * K)], fill=(182, 186, 198), width=int(4 * K))
        self.rr(350, 1130, 450, 1430, 16, (170, 175, 186), (110, 115, 128), 5)   # turnstile
        self.ell(376, 1150, 424, 1198, (235, 80, 70), (150, 40, 40), 4)
        for x1, y1 in ((230, 1270), (270, 1370)):
            self.d.line([(372 * K, 1260 * K), (x1 * K, y1 * K)], fill=(120, 125, 140), width=int(18 * K))

    def bg_den(self):              # small living room: TV rack, armchair, lamp
        wall = (92, 98, 140) if self.mood == "night" else (246, 214, 176)
        self.d.rectangle(self.B(0, 0, W, H), fill=wall)
        self.d.rectangle(self.B(0, 1010, W, 1390), fill=shade(wall, 0.9))
        self.d.rectangle(self.B(0, 1000, W, 1022), fill=(255, 250, 240))
        top, bot, _ = SKIES[self.mood]
        for y in range(300, 820):
            self.d.line([(90 * K, y * K), (430 * K, y * K)], fill=mix(top, bot, (y - 300) / 520))
        if self.mood != "night":
            self.d.rectangle(self.B(90, 300, 430, 820), fill=(140, 206, 246))
            for x, y in ((150, 420), (300, 640)):
                for dx, r in ((0, 26), (34, 36), (74, 28)):
                    self.ell(x + dx - r, y - r, x + dx + r, y + r, (255, 255, 255))
        self.ell(60, 700, 300, 900, (110, 175, 100))
        self.d.rectangle(self.B(60, 820, 460, 1000), fill=wall)
        self.d.rectangle(self.B(90, 300, 430, 820), outline=(255, 250, 240), width=int(20 * K))
        self.d.line([(90 * K, 560 * K), (430 * K, 560 * K)], fill=(255, 250, 240), width=int(12 * K))
        self.rr(640, 420, 830, 640, 6, (90, 150, 140), (255, 250, 240), 12)
        self.ell(690, 480, 780, 580, (250, 200, 90))
        self.rr(870, 480, 1000, 600, 6, (214, 110, 90), (255, 250, 240), 10)
        self.floor_boards(1390, (150, 104, 76))
        self.ell(60, 1530, 1020, 1840, (70, 130, 140), (48, 98, 108), 6)
        c = (112, 142, 84)                                                   # big couch
        self.rr(330, 960, 1010, 1250, 50, c, shade(c, 0.65), 6)
        self.rr(350, 1160, 990, 1370, 34, shade(c, 1.12), shade(c, 0.65), 6)
        self.d.line([(670 * K, 990 * K), (670 * K, 1350 * K)], fill=shade(c, 0.65), width=int(5 * K))
        for x in (290, 950):
            self.rr(x, 1080, x + 95, 1385, 36, shade(c, 0.92), shade(c, 0.65), 6)
        self.rr(410, 1050, 540, 1170, 24, (250, 190, 60), (190, 135, 30), 4)
        self.d.line([(190 * K, 760 * K), (190 * K, 1400 * K)], fill=(80, 60, 50), width=int(12 * K))
        self.poly([(120, 1000), (260, 1000), (232, 870), (148, 870)], (255, 226, 150), (190, 150, 80), 4)
        self.rr(130, 1390, 250, 1412, 8, (80, 60, 50))


    def bg_paintshop(self):        # paint store: shelves of cans, color chart, tinting machine, counter
        wall = (250, 236, 214)
        self.d.rectangle(self.B(0, 0, W, H), fill=wall)
        self.d.rectangle(self.B(0, 0, W, 150), fill=(196, 62, 58))
        for i, x in enumerate(range(0, W, 120)):
            self.d.pieslice(self.B(x, 90, x + 120, 210), 0, 180, fill=(196, 62, 58) if i % 2 else (255, 250, 240))
        cols = [(232, 92, 80), (246, 168, 60), (250, 214, 90), (120, 190, 110), (63, 156, 116), (86, 170, 210), (92, 110, 190), (170, 110, 190), (236, 130, 170)]
        for r, y in enumerate((520, 720, 920)):                              # shelves
            self.rr(30, y, 640, y + 26, 6, (176, 124, 82), (120, 82, 52), 4)
            for i in range(6):
                x, c = 50 + i * 98, cols[(i * 2 + r * 3) % 9]
                self.rr(x, y - 112, x + 80, y, 8, (222, 226, 232), (150, 155, 166), 4)
                self.d.rectangle(self.B(x + 3, y - 80, x + 77, y - 28), fill=c)
                self.rr(x - 3, y - 122, x + 83, y - 106, 5, (190, 195, 205), (140, 145, 156), 3)
        self.rr(700, 330, 1040, 820, 12, (255, 255, 255), (170, 160, 150), 6)  # color chart
        for r in range(6):
            for c in range(4):
                base = cols[(r + c * 2) % 9]
                self.rr(722 + c * 76, 352 + r * 76, 788 + c * 76, 418 + r * 76, 8, mix(base, (255, 255, 255), 0.12 * c))
        self.d.rectangle(self.B(0, 1390, W, H), fill=(214, 206, 196))
        for y in (1500, 1640, 1810):
            self.d.line([(0, y * K), (W * K, y * K)], fill=(192, 184, 174), width=int(4 * K))
        for x in range(-300, W + 400, 220):
            self.d.line([((x * 0.6 + 216) * K, 1390 * K), (x * K, H * K)], fill=(192, 184, 174), width=int(4 * K))
        self.rr(800, 900, 1010, 1130, 16, (86, 100, 130), (54, 62, 84), 5)      # tinting machine
        self.rr(824, 926, 986, 980, 8, (130, 230, 190))
        for i in range(4):
            self.ell(828 + i * 40, 1000, 858 + i * 40, 1030, cols[i * 2])
        self.rr(600, 1120, 1100, 1156, 10, (255, 250, 240), (180, 165, 145), 4)  # counter
        self.rr(622, 1156, 1100, 1410, 6, (196, 62, 58), (140, 40, 38), 4)
        self.d.rectangle(self.B(626, 1250, 1100, 1284), fill=(255, 250, 240))
        for i, (x, c) in enumerate(((40, cols[4]), (130, cols[1]), (85, cols[5]))):  # stacked buckets
            y = 1400 if i < 2 else 1270
            self.rr(x, y - 130, x + 96, y, 10, (240, 240, 244), (160, 164, 174), 4)
            self.d.rectangle(self.B(x + 4, y - 90, x + 92, y - 36), fill=c)

    def flat(self, back, side, ceil, dirty, extra=None):
        """Rented living room in one-point perspective, so a single wall can have its own color."""
        x0, x1, y0, y1 = 170, 910, 300, 1300
        self.poly([(0, 0), (W, 0), (x1, y0), (x0, y0)], ceil)
        self.poly([(0, 0), (x0, y0), (x0, y1), (0, 1500)], shade(side, 0.93))
        self.poly([(W, 0), (x1, y0), (x1, y1), (W, 1500)], shade(side, 0.88))
        self.d.rectangle(self.B(x0, y0, x1, y1), fill=back)
        self.floor_boards(y1, (186, 138, 98))
        self.poly([(0, y1), (x0, y1), (0, 1500)], shade(side, 0.93))
        self.poly([(W, y1), (x1, y1), (W, 1500)], shade(side, 0.88))
        trim = (212, 200, 172) if dirty else (255, 255, 255)
        self.poly([(0, 1460), (x0, y1 - 26), (x0, y1), (0, 1500)], trim)
        self.poly([(W, 1460), (x1, y1 - 26), (x1, y1), (W, 1500)], trim)
        self.d.rectangle(self.B(x0, y1 - 26, x1, y1), fill=trim)
        for a, b in (((x0, y0), (x0, y1)), ((x1, y0), (x1, y1)), ((x0, y0), (x1, y0)), ((0, 0), (x0, y0)), ((W, 0), (x1, y0))):
            self.d.line([(a[0] * K, a[1] * K), (b[0] * K, b[1] * K)], fill=shade(side, 0.72), width=int(5 * K))
        if dirty:                                                            # stains and cracks on the old walls
            for x, y, r in ((40, 620, 34), (95, 980, 26), (1030, 560, 30), (985, 1010, 36), (60, 1240, 30)):
                self.ell(x - r, y - r * 1.3, x + r, y + r * 1.3, shade(side, 0.8))
            for pts in (((110, 330), (90, 420), (120, 480), (100, 560)), ((960, 380), (985, 460), (965, 540))):
                self.d.line([(x * K, y * K) for x, y in pts], fill=shade(side, 0.6), width=int(4 * K))
        self.d.line([(540 * K, 0), (540 * K, 150 * K)], fill=(90, 80, 74), width=int(6 * K))
        self.poly([(440, 240), (640, 240), (590, 150), (490, 150)], (250, 214, 120), (190, 150, 70), 4)
        door = (196, 178, 142) if dirty else (250, 250, 246)                 # door on the right wall
        self.poly([(950, 700), (1040, 660), (1040, 1424), (950, 1346)], door, shade(door, 0.65), 5)
        self.ell(964, 1030, 984, 1054, (200, 160, 60))

    DINGY, GREEN = (226, 214, 184), (63, 156, 116)

    def bg_flatold(self):          # everything a tired white
        self.flat(self.DINGY, self.DINGY, (232, 224, 200), True)
        for x, y, r in ((300, 520, 46), (760, 700, 38), (420, 1120, 40)):
            self.ell(x - r, y - r, x + r, y + r, shade(self.DINGY, 0.9))

    def bg_flatgreen(self):        # one perfect green wall, everything else dingy
        self.flat(self.GREEN, self.DINGY, (232, 224, 200), True)
        self.rr(290, 480, 450, 680, 6, (255, 246, 220), (214, 165, 60), 8)
        self.rr(620, 520, 760, 660, 6, (255, 246, 220), (214, 165, 60), 8)
        self.ell(325, 535, 415, 625, (246, 168, 60))

    def bg_flatnew(self):          # whole room redone
        self.flat(self.GREEN, (252, 246, 232), (255, 253, 246), False)
        self.rr(290, 480, 450, 680, 6, (255, 246, 220), (214, 165, 60), 8)
        self.rr(620, 520, 760, 660, 6, (255, 246, 220), (214, 165, 60), 8)
        self.ell(325, 535, 415, 625, (246, 168, 60))

    def bg_flatsheet(self):        # dingy again, kitchen doorway hidden by a bed sheet
        self.bg_flatold()
        self.rr(560, 500, 860, 1300, 4, (70, 56, 50))
        self.d.line([(530 * K, 520 * K), (890 * K, 520 * K)], fill=(150, 110, 70), width=int(14 * K))
        pts = [(545, 524)] + [(545 + i * 41, 1270 + (22 if i % 2 else 0)) for i in range(9)] + [(873, 524)]
        self.poly(pts, (198, 214, 244), (140, 158, 200), 5)
        for i in range(1, 8):
            self.d.line([((545 + i * 41) * K, 530 * K), ((545 + i * 41) * K, 1268 * K)], fill=(178, 196, 232), width=int(6 * K))
        for r in range(6):
            for c in range(3):
                x, y = 600 + c * 100 + (r % 2) * 36, 600 + r * 112
                if x < 850:
                    for a in range(5):
                        dx, dy = math.cos(a * 1.257) * 15, math.sin(a * 1.257) * 15
                        self.ell(x + dx - 11, y + dy - 11, x + dx + 11, y + dy + 11, (240, 130, 150))
                    self.ell(x - 8, y - 8, x + 8, y + 8, (255, 220, 100))

    def bg_oldkitchen(self, wreck=False):
        wall = self.DINGY
        self.d.rectangle(self.B(0, 0, W, H), fill=wall)
        tile = (150, 198, 210)
        for r in range(8):
            for c in range(11):
                x, y = c * 100 - 10, 620 + r * 98
                hole = wreck and ((x - 560) / 360) ** 2 + ((y - 900) / 330) ** 2 < 1 + self.rnd.uniform(-0.15, 0.25)
                if hole:
                    for k in range(2):                                       # bricks behind the tiles
                        o = -50 if (r + k) % 2 else 0
                        self.d.rectangle(self.B(x, y + k * 49, x + 100, y + k * 49 + 49), fill=(214, 190, 170))
                        self.rr(x + 4 + max(0, o), y + k * 49 + 4, x + 98, y + k * 49 + 45, 4, shade((196, 98, 72), self.rnd.uniform(0.88, 1.08)))
                else:
                    self.rr(x + 3, y + 3, x + 97, y + 95, 6, shade(tile, self.rnd.uniform(0.96, 1.05)), (232, 238, 240), 4)
        cab = (206, 160, 108)
        if wreck:                                                            # cabinet hanging by one screw
            self.poly([(90, 330), (400, 440), (330, 660), (20, 550)], cab, shade(cab, 0.6), 7)
            self.d.line([(245 * K, 385 * K), (175 * K, 605 * K)], fill=shade(cab, 0.6), width=int(6 * K))
            self.d.line([(700 * K, 330 * K), (760 * K, 420 * K), (720 * K, 520 * K), (780 * K, 610 * K)], fill=shade(wall, 0.55), width=int(7 * K))
            self.d.line([(840 * K, 700 * K), (870 * K, 820 * K), (850 * K, 900 * K)], fill=(230, 80, 70), width=int(9 * K))
        else:
            for x in (90, 300, 510):
                self.rr(x, 290, x + 205, 540, 8, cab, shade(cab, 0.6), 6)
                self.ell(x + 165, 480, x + 187, 502, (110, 80, 50))
            self.rr(700, 600, 1040, 626, 6, cab, shade(cab, 0.6), 5)           # the shelf
            for i, c in enumerate(((236, 130, 90), (120, 190, 110), (250, 214, 90))):
                self.rr(730 + i * 100, 520, 800 + i * 100, 600, 12, c, shade(c, 0.6), 4)
            self.rr(-20, 1090, W + 20, 1130, 6, (240, 236, 228), (170, 160, 150), 4)
            for x in range(0, W, 270):
                self.rr(x + 6, 1130, x + 264, 1400, 6, cab, shade(cab, 0.6), 5)
        self.d.rectangle(self.B(0, 1400, W, H), fill=(196, 186, 172))
        for y in (1500, 1630, 1790):
            self.d.line([(0, y * K), (W * K, y * K)], fill=(172, 162, 148), width=int(4 * K))

    def bg_nokitchen(self):        # after the sledgehammer
        self.bg_oldkitchen(True)


    def bg_petroom(self):          # apartment living room: curtain missing one ring, teal sofa, dog bed
        wall = (214, 226, 206)
        self.d.rectangle(self.B(0, 0, W, H), fill=wall)
        for y in range(60, 1360, 110):
            for x in range(-20 + (y // 110 % 2) * 60, W, 120):
                self.ell(x - 7, y - 7, x + 7, y + 7, shade(wall, 0.93))
        top, bot, sun = SKIES[self.mood]
        for y in range(330, 900):
            self.d.line([(90 * K, y * K), (560 * K, y * K)], fill=mix(top, bot, (y - 330) / 570))
        self.ell(420, 380, 510, 470, sun)
        for x, h in ((100, 190), (200, 280), (310, 150), (410, 240)):
            self.d.rectangle(self.B(x, 900 - h, x + 96, 900), fill=shade((150, 166, 190), 0.45 if self.mood == "night" else 1))
        self.d.rectangle(self.B(90, 330, 560, 900), outline=(255, 255, 255), width=int(18 * K))
        self.d.line([(40 * K, 280 * K), (620 * K, 280 * K)], fill=(140, 96, 62), width=int(16 * K))
        cur = (240, 176, 84)
        self.poly([(50, 300), (190, 300), (150, 620), (176, 960), (40, 960)], cur, shade(cur, 0.7), 5)
        self.poly([(470, 300), (560, 300), (612, 372), (624, 960), (496, 960), (512, 620)], cur, shade(cur, 0.7), 5)  # drooping corner
        for x in (62, 104, 146, 184, 480, 520, 556):
            self.ell(x - 15, 264, x + 15, 306, None, (120, 124, 136), 6)
        for x in (84, 126, 540, 578):
            self.d.line([(x * K, 400 * K), ((x - 4) * K, 950 * K)], fill=shade(cur, 0.85), width=int(6 * K))
        self.rr(700, 400, 1000, 620, 8, (255, 252, 240), (150, 104, 66), 12)   # framed bone
        self.d.line([(790 * K, 510 * K), (910 * K, 510 * K)], fill=(226, 84, 110), width=int(30 * K))
        for x in (785, 915):
            for y in (494, 526):
                self.ell(x - 22, y - 22, x + 22, y + 22, (226, 84, 110))
        self.d.rectangle(self.B(0, 1350, W, 1380), fill=(255, 255, 255))
        self.floor_boards(1380, (198, 156, 116))
        self.ell(120, 1560, 960, 1850, (236, 222, 200), (206, 184, 156), 8)
        sofa = (58, 128, 140)
        self.rr(470, 960, 1060, 1260, 44, sofa, shade(sofa, 0.65), 6)
        for x in (500, 770):
            self.rr(x, 1130, x + 262, 1250, 26, shade(sofa, 1.18), shade(sofa, 0.7), 5)
        self.rr(440, 1080, 530, 1400, 36, shade(sofa, 1.08), shade(sofa, 0.65), 6)
        self.rr(1000, 1080, 1100, 1400, 36, shade(sofa, 1.08), shade(sofa, 0.65), 6)
        self.rr(500, 1240, 1030, 1380, 22, shade(sofa, 0.92), shade(sofa, 0.65), 6)
        bed = (226, 84, 110)                                                  # dog bed
        self.ell(20, 1330, 400, 1470, bed, shade(bed, 0.65), 6)
        self.ell(60, 1340, 360, 1430, (255, 236, 214), shade(bed, 0.75), 4)

    def bg_vet(self):              # exam room: table, scale poster, shelves
        wall = (208, 236, 238)
        self.d.rectangle(self.B(0, 0, W, H), fill=wall)
        self.d.rectangle(self.B(0, 1000, W, 1380), fill=(150, 206, 210))
        self.d.rectangle(self.B(0, 984, W, 1006), fill=(255, 255, 255))
        for x in (200, 700):
            self.rr(x, 90, x + 240, 126, 10, (255, 255, 240), (190, 206, 210), 4)
        self.rr(790, 360, 1030, 700, 10, (255, 255, 255), (90, 160, 170), 7)    # poster: bones per day
        for r in range(4):
            y = 430 + r * 66
            self.d.line([(840 * K, y * K), ((900 + r * 24) * K, y * K)], fill=(240, 150, 90), width=int(16 * K))
            for bx in (838, 902 + r * 24):
                self.ell(bx - 13, y - 16, bx + 13, y + 16, (240, 150, 90))
        self.rr(780, 800, 1060, 824, 6, (255, 255, 255), (150, 180, 190), 4)    # shelf
        for i, c in enumerate(((240, 130, 120), (120, 180, 240), (250, 214, 90), (140, 200, 130))):
            self.rr(796 + i * 64, 724 - i % 2 * 20, 846 + i * 64, 800, 8, c, shade(c, 0.65), 4)
            self.rr(804 + i * 64, 706 - i % 2 * 20, 838 + i * 64, 728 - i % 2 * 20, 4, (255, 255, 255), (170, 180, 190), 3)
        self.d.rectangle(self.B(0, 1380, W, H), fill=(226, 232, 230))
        for y in (1480, 1610, 1780):
            self.d.line([(0, y * K), (W * K, y * K)], fill=(200, 210, 210), width=int(4 * K))
        for x in range(-300, W + 400, 200):
            self.d.line([((x * 0.6 + 216) * K, 1380 * K), (x * K, H * K)], fill=(200, 210, 210), width=int(4 * K))
        for x in (560, 960):
            self.rr(x, 1340, x + 34, 1660, 8, (150, 160, 172), (100, 110, 122), 4)
        self.rr(500, 1290, 1060, 1350, 20, (236, 242, 246), (130, 142, 156), 6)  # steel table

    def bg_park(self):             # small square: path, bench, lamp, dog sign and trash can
        hz = 1040
        self.sky(hz)
        for i, (x, h) in enumerate(((-20, 420), (150, 300), (330, 380), (720, 340), (900, 460))):
            c = [(226, 190, 170), (190, 204, 226), (236, 214, 160)][i % 3]
            self.d.rectangle(self.B(x, hz - h, x + 160, hz + 20), fill=c)
            for wy in range(hz - h + 30, hz - 30, 64):
                for wx in (x + 24, x + 92):
                    self.rr(wx, wy, wx + 40, wy + 36, 4, shade(c, 0.75))
        self.lawn(hz)
        self.tree(170, 1180, 1.05)
        self.tree(930, 1150, 0.85)
        self.poly([(380, hz + 30), (560, hz + 30), (1000, H), (60, H)], (232, 212, 176), (206, 180, 140), 6)
        self.rr(690, 1180, 1010, 1210, 8, (176, 116, 70), (120, 76, 44), 4)      # bench
        self.rr(690, 1100, 1010, 1130, 8, (176, 116, 70), (120, 76, 44), 4)
        self.rr(690, 1050, 1010, 1080, 8, (176, 116, 70), (120, 76, 44), 4)
        for x in (720, 966):
            self.rr(x, 1040, x + 16, 1290, 4, (70, 76, 90))
        self.rr(40, 1230, 170, 1420, 14, (70, 140, 200), (40, 90, 140), 6)       # trash can
        self.rr(26, 1206, 184, 1242, 12, (50, 110, 166), (40, 90, 140), 5)
        self.rr(560, 560, 578, 1120, 6, (70, 76, 90))                            # lamp post
        self.ell(526, 480, 612, 572, (255, 240, 180), (70, 76, 90), 6)

    def bg_trashtruck(self):       # street with the back of a garbage truck
        self.bg_street()
        g = (52, 140, 96)
        self.rr(380, 620, 1040, 1420, 40, g, shade(g, 0.6), 8)
        self.rr(440, 690, 980, 860, 20, shade(g, 1.15), shade(g, 0.7), 5)
        for k in range(6):
            self.poly([(440 + k * 92, 890), (486 + k * 92, 890), (466 + k * 92, 930), (420 + k * 92, 930)], (250, 210, 70))
        self.rr(440, 950, 980, 1330, 20, (40, 44, 52), (24, 26, 32), 8)          # hopper
        for i in range(13):
            x, y = 470 + (i % 5) * 96 + (i // 5) * 30, 1290 - (i // 5) * 78
            c = (110, 200, 120) if i in (3, 8) else shade((84, 88, 108), 0.9 + 0.08 * (i % 4))
            self.ell(x, y - 84, x + 112, y + 24, c, shade(c, 0.6), 4)
        for x in (400, 990):
            self.ell(x, 1346, x + 34, 1380, (236, 70, 60), (150, 30, 30), 4)
        for x in (440, 840):
            self.rr(x, 1400, x + 140, 1520, 20, (36, 36, 42), (20, 20, 24), 5)
        self.rr(370, 1380, 1050, 1420, 10, (90, 96, 108), (50, 54, 64), 5)

    def bg_wedding(self):          # garden wedding: flower arch, aisle, chairs, string lights
        hz = 1060
        self.sky(hz)
        self.hills(hz)
        self.lawn(hz + 60)
        self.tree(40, 1160, 1.0)
        self.tree(1050, 1160, 1.0)
        self.poly([(430, hz + 110), (650, hz + 110), (860, H), (220, H)], (252, 244, 236), (224, 206, 196), 5)
        self.d.arc(self.B(290, 430, 790, 1130), 180, 360, fill=(250, 248, 240), width=int(30 * K))
        for x in (290, 760):
            self.rr(x, 770, x + 30, 1200, 6, (250, 248, 240), (206, 200, 188), 4)
        cols = [(240, 130, 150), (255, 255, 255), (250, 200, 110), (220, 90, 120)]
        for k in range(46):
            a = math.pi + (k % 23) * math.pi / 22
            x, y = 540 + math.cos(a) * 236 + self.rnd.uniform(-18, 18), 780 + math.sin(a) * 336 + self.rnd.uniform(-18, 18)
            self.ell(x - 30, y - 22, x + 30, y + 22, (90, 160, 90))
            self.ell(x - 20, y - 20, x + 20, y + 20, cols[k % 4], shade(cols[k % 4], 0.75), 3)
        for k in range(15):
            x = k * 78
            y = 250 + math.sin(k / 14 * math.pi) * 110
            self.ell(x - 15, y - 15, x + 15, y + 15, (255, 226, 130), (200, 160, 70), 3)
        for r in range(3):
            for sx in (-1, 1):
                cx, cy, q = 540 + sx * (330 + r * 70), 1330 + r * 170, 1 + r * 0.2
                self.rr(cx - 50 * q, cy - 150 * q, cx + 50 * q, cy, 10, (255, 255, 255), (190, 180, 170), 5)
                self.rr(cx - 56 * q, cy - 20 * q, cx + 56 * q, cy + 6 * q, 6, (236, 226, 214), (190, 180, 170), 4)


    def bg_carin(self):            # inside a car, seen from the windshield (add the "dash" prop in front)
        self.d.rectangle(self.B(0, 0, W, H), fill=(196, 188, 176))
        self.rr(-60, 250, W + 60, 1010, 90, (150, 142, 132), (116, 108, 100), 8)
        self.rr(150, 380, 930, 800, 70, (178, 220, 240), (84, 80, 82), 16)       # rear window
        self.d.rectangle(self.B(180, 690, 900, 785), fill=(140, 196, 116))
        for x, c, r in ((230, (244, 214, 170), (176, 84, 70)), (460, (200, 222, 236), (84, 100, 136)), (700, (246, 226, 160), (150, 104, 70))):
            self.rr(x, 590, x + 150, 740, 4, c, shade(c, 0.7), 4)
            self.poly([(x - 16, 594), (x + 75, 510), (x + 166, 594)], r, shade(r, 0.65), 4)
        self.poly([(470, 790), (610, 790), (690, 800), (390, 800)], (110, 112, 124))
        for x0, x1 in ((-90, 100), (980, 1170)):                                 # side windows
            self.rr(x0, 420, x1, 900, 40, (178, 220, 240), (84, 80, 82), 12)
        self.rr(380, 170, 700, 262, 30, (84, 86, 98), (54, 56, 66), 6)           # mirror
        self.rr(402, 190, 678, 244, 20, (176, 204, 220))
        seat = (176, 92, 74)
        self.rr(-40, 850, W + 40, 1500, 80, shade(seat, 0.8), shade(seat, 0.55), 8)
        for x in (290, 790):
            self.rr(x - 90, 760, x + 90, 900, 40, seat, shade(seat, 0.6), 7)
            self.rr(x - 200, 890, x + 200, H, 70, seat, shade(seat, 0.6), 8)
            self.d.line([((x - 90) * K, 960 * K), ((x - 90) * K, H * K)], fill=shade(seat, 0.78), width=int(7 * K))
            self.d.line([((x + 90) * K, 960 * K), ((x + 90) * K, H * K)], fill=shade(seat, 0.78), width=int(7 * K))

    def bg_workshop(self):         # repair shop: tool board, tires, lift posts, oil cans
        wall = (214, 222, 214)
        self.d.rectangle(self.B(0, 0, W, H), fill=wall)
        self.d.rectangle(self.B(0, 980, W, 1380), fill=(70, 124, 140))
        self.d.rectangle(self.B(0, 966, W, 990), fill=(250, 206, 80))
        for x in (140, 660):
            self.rr(x, 110, x + 300, 146, 10, (255, 255, 236), (180, 190, 184), 4)
        self.rr(70, 380, 620, 850, 12, (206, 164, 112), (140, 102, 62), 8)       # tool board
        for i in range(9):
            for j in range(7):
                self.ell(104 + i * 58, 416 + j * 62, 112 + i * 58, 424 + j * 62, (160, 120, 76))
        g, r = (150, 158, 172), (222, 80, 66)
        for i, h in enumerate((150, 190, 230)):
            x = 130 + i * 62
            self.rr(x, 440, x + 20, 440 + h, 6, g, shade(g, 0.6), 4)
            self.ell(x - 14, 424, x + 34, 472, g, shade(g, 0.6), 4)
        self.rr(350, 450, 520, 490, 8, g, shade(g, 0.6), 4)                       # hammer
        self.rr(420, 490, 448, 680, 6, r, shade(r, 0.6), 4)
        self.rr(540, 440, 572, 560, 10, r, shade(r, 0.6), 4)
        self.rr(550, 560, 562, 690, 3, g, shade(g, 0.6), 3)
        self.rr(120, 740, 560, 766, 6, (150, 104, 60))
        for i, c in enumerate(((60, 130, 200), (250, 206, 80), (222, 80, 66), (90, 170, 110))):
            self.rr(140 + i * 104, 690, 200 + i * 104, 742, 6, c, shade(c, 0.6), 4)
        for x in (700, 1000):                                                     # lift
            self.rr(x, 300, x + 60, 1400, 8, (236, 130, 50), (160, 80, 26), 6)
        self.rr(690, 270, 1070, 320, 8, (236, 130, 50), (160, 80, 26), 6)
        for k in range(4):                                                        # tires
            y = 1390 - k * 78
            self.rr(776, y - 74, 984, y, 34, (54, 56, 64), (30, 32, 38), 6)
            self.rr(800, y - 46, 960, y - 30, 6, (84, 88, 98))
        self.d.rectangle(self.B(0, 1380, W, H), fill=(168, 172, 176))
        for y in (1480, 1610, 1780):
            self.d.line([(0, y * K), (W * K, y * K)], fill=(146, 150, 156), width=int(5 * K))
        for x in range(-300, W + 400, 220):
            self.d.line([((x * 0.6 + 216) * K, 1380 * K), (x * K, H * K)], fill=(146, 150, 156), width=int(5 * K))
        self.ell(120, 1560, 420, 1640, (112, 116, 124))                          # oil stain
        self.ell(330, 1610, 480, 1660, (112, 116, 124))

    def bg_trunk(self):            # the back of the car with the trunk open and the spare wheel out of its place
        self.bg_street()
        c = (233, 180, 76)
        self.poly([(150, 250), (930, 250), (1010, 640), (70, 640)], c, shade(c, 0.6), 9)      # lid
        self.poly([(250, 310), (830, 310), (880, 540), (200, 540)], (184, 224, 240), shade(c, 0.6), 7)
        self.rr(40, 620, 1040, 1480, 70, c, shade(c, 0.6), 9)
        self.rr(130, 660, 950, 1180, 40, (62, 58, 66), (38, 36, 42), 9)
        self.poly([(150, 1010), (930, 1010), (950, 1170), (130, 1170)], (104, 96, 104))
        self.ell(620, 860, 930, 1150, (44, 44, 52), (24, 24, 30), 8)             # spare wheel
        self.ell(706, 940, 846, 1072, (210, 214, 222), (130, 134, 146), 6)
        for x in (56, 964):
            self.rr(x, 760, x + 60, 1000, 18, (230, 70, 60), (150, 30, 30), 5)
        self.rr(20, 1300, 1060, 1440, 40, (120, 126, 140), (80, 84, 98), 7)
        self.rr(400, 1210, 680, 1288, 10, (250, 250, 246), (90, 94, 108), 6)
        for x in (110, 810):
            self.rr(x, 1440, x + 160, 1600, 24, (44, 44, 52), (24, 24, 30), 6)

    def bg_closedstreet(self):     # the same street, closed: police car, cones and tape
        self.bg_street()
        b = (236, 240, 246)
        self.poly([(640, 1130), (720, 1010), (930, 1010), (1010, 1130)], b, (130, 138, 156), 6)
        self.poly([(672, 1124), (738, 1034), (812, 1034), (812, 1124)], (160, 206, 230))
        self.poly([(836, 1124), (836, 1034), (914, 1034), (976, 1124)], (160, 206, 230))
        self.rr(560, 1120, 1100, 1270, 40, b, (130, 138, 156), 6)
        self.d.rectangle(self.B(566, 1180, 1100, 1220), fill=(44, 76, 160))
        self.rr(760, 976, 822, 1012, 10, (226, 60, 56), (140, 30, 30), 4)
        self.rr(826, 976, 888, 1012, 10, (60, 120, 230), (30, 60, 140), 4)
        for x in (680, 980):
            self.ell(x - 56, 1214, x + 56, 1326, (46, 46, 54), (26, 26, 32), 5)
            self.ell(x - 26, 1244, x + 26, 1296, (214, 218, 226))
        for y, dy in ((1340, 22), (1420, -14)):                                   # tape
            for i in range(-1, 19):
                x, q = i * 62, y + dy * i / 9
                self.poly([(x, q), (x + 62, q + dy / 9), (x + 62, q + 40 + dy / 9), (x, q + 40)], (250, 206, 50))
                self.poly([(x + 8, q), (x + 34, q), (x + 18, q + 40), (x - 8, q + 40)], (44, 44, 52))
        for x in (70, 1010):
            self.poly([(x - 14, 1330), (x + 14, 1330), (x + 56, 1530), (x - 56, 1530)], (244, 110, 50), (170, 66, 20), 5)
            self.poly([(x - 30, 1410), (x + 30, 1410), (x + 40, 1456), (x - 40, 1456)], (255, 255, 250))
            self.rr(x - 76, 1520, x + 76, 1548, 8, (220, 90, 36), (150, 56, 16), 4)


_bg_cache = {}


def get_bg(name, mood):
    key = (name, mood)
    if key not in _bg_cache:
        _bg_cache[key] = BG(name, mood)
    return _bg_cache[key]


# ---------------------------------------------------------------- effects (screen space)
def droplet(d, x, y, r, a=235):
    d.ellipse([x - r, y - r * 1.2, x + r, y + r], fill=(140, 210, 255, a))
    d.ellipse([x - r * 0.45, y - r * 0.8, x - r * 0.05, y - r * 0.35], fill=(240, 250, 255, a))


def bubble(d, x, y, r, a=230):
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, a), outline=(200, 230, 250, a), width=3)


def fx_spray(d, p0, p1, t, z):
    if not p0 or not p1:
        return
    for i in range(30):
        u = ((t * 1.8) + i / 30) % 1.0
        x = lerp(p0[0], p1[0], u)
        y = lerp(p0[1], p1[1], u) - math.sin(u * math.pi) * 110 * z
        droplet(d, x + random.uniform(-5, 5), y + random.uniform(-5, 5), (8 + 5 * (1 - u)) * z)
    if t > 0.25:
        for _ in range(9):
            ang = random.uniform(-math.pi, 0)
            r = random.uniform(10, 70) * z
            bubble(d, p1[0] + math.cos(ang) * r, p1[1] + math.sin(ang) * r, random.uniform(6, 16) * z)


def fx_dud(d, p0, t, z):
    if not p0:
        return
    for i in range(3):
        u = ((t * 0.9) + i / 3) % 1.0
        droplet(d, p0[0] + 4, p0[1] + u * 140 * z, 7 * z, int(255 * (1 - u)))
    if t < 0.6:  # puff
        for k in range(6):
            a = k * math.pi / 3 + t
            r = (20 + t * 80) * z
            bubble(d, p0[0] + math.cos(a) * r, p0[1] + math.sin(a) * r, (14 - t * 10) * z, int(200 * (1 - t / 0.6)))


def fx_sprinklers(d, t, to_screen, z):
    for k, (sx, sy) in enumerate([(120, 1690), (540, 1750), (960, 1690), (330, 1570), (760, 1570)]):
        ang0 = math.sin(t * 2.2 + k) * 1.0
        for i in range(22):
            u = ((t * 1.4) + i / 22) % 1.0
            x = sx + math.sin(ang0) * u * 600
            y = sy - math.sin(u * math.pi) * 700 * (0.8 + 0.2 * math.cos(k))
            px, py = to_screen(x, y)
            droplet(d, px, py, (8 + 4 * u) * z, int(240 * (1 - u * 0.5)))


def fx_box(d, e, to_screen, z):
    bx, by = to_screen(e.get("x", 0.35) * W, e.get("y", 0.88) * H)
    s = e.get("s", 1.0) * z
    c = (200, 150, 95)
    d.polygon([(bx - 170 * s, by), (bx + 170 * s, by), (bx + 170 * s, by - 230 * s), (bx - 170 * s, by - 230 * s)], fill=c, outline=shade(c, 0.65), width=int(5 * s))
    d.polygon([(bx - 170 * s, by - 230 * s), (bx + 170 * s, by - 230 * s), (bx + 125 * s, by - 295 * s), (bx - 125 * s, by - 295 * s)], fill=shade(c, 1.15), outline=shade(c, 0.65), width=int(5 * s))
    d.rectangle([bx - 26 * s, by - 295 * s, bx + 26 * s, by], fill=(232, 212, 170))
    f = font(FONT, 30 * s)
    d.rounded_rectangle([bx - 150 * s, by - 170 * s, bx + 150 * s, by - 110 * s], 10 * s, fill=(40, 110, 255))
    tw = d.textlength("MEGA SOAKER 9000", font=f)
    d.text((bx - tw / 2, by - 158 * s), "MEGA SOAKER 9000", font=f, fill="white")


def fx_smoke(d, t, to_screen, z, x=780, y=1080, n=14):
    for i in range(n):
        u_ = ((t * 0.35) + i / n) % 1.0
        px = x + math.sin(i * 1.7 + t) * 60 * u_ + (i % 3 - 1) * 30
        py = y - u_ * 900
        r = (40 + 120 * u_)
        sx, sy = to_screen(px, py)
        g = int(120 + 60 * u_)
        d.ellipse([sx - r * z, sy - r * z, sx + r * z, sy + r * z], fill=(g, g, g + 8, int(170 * (1 - u_))))


def fx_fire(d, t, to_screen, z, x=800, y=1080):
    for k_, (col, sc_) in enumerate((((255, 120, 30), 1.0), ((255, 200, 50), 0.65), ((255, 250, 200), 0.3))):
        pts = []
        for i in range(9):
            a = math.pi + i * math.pi / 8
            fl = 1 + 0.35 * math.sin(t * 18 + i * 1.3 + k_)
            r = 120 * sc_ * (1.6 * fl if i % 2 else 0.8)
            pts.append(to_screen(x + math.cos(a) * 110 * sc_, y + math.sin(a) * r))
        pts.append(to_screen(x + 110 * sc_, y))
        d.polygon(pts, fill=col + (235,))


def fx_alarm(d, t):
    on = (t * 3) % 1.0 < 0.5
    d.rounded_rectangle([W / 2 - 70, 40, W / 2 + 70, 100], 20, fill=(250, 250, 250, 255), outline=(120, 120, 130, 255), width=4)
    d.ellipse([W / 2 - 22, 52, W / 2 + 22, 96], fill=(255, 40, 40, 255) if on else (120, 20, 20, 255))


def draw_cta(img, keyword, t, y=560, head="COMENTE", sub="que eu te mando no direct", icon="chat"):
    """'COMENTE <KEYWORD>' call-to-action card with a pulsing keyword box.
    The follow variant (TikTok) passes head="ME SEGUE", keyword="PARTE 2", icon="plus"."""
    k = back_out(t / 0.3)
    if k <= 0:
        return
    f1, f2, f3 = font(FONT, 66), font(FONT, 150), font(FONT, 46)
    tmp = Image.new("RGBA", (W, 500), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    kw = keyword.upper()
    kwlen = d.textlength(kw, font=f2)
    bw = max(kwlen + 110, 780)
    x0 = (W - bw) / 2
    d.rounded_rectangle([x0 + 8, 18, x0 + bw + 8, 468], 34, fill=(0, 0, 0, 100))
    d.rounded_rectangle([x0, 10, x0 + bw, 460], 34, fill=(255, 255, 255, 255))
    if icon == "plus":  # follow button: round badge with a plus
        d.ellipse([x0 + 38, 32, x0 + 104, 98], fill=(254, 44, 85, 255))
        d.rectangle([x0 + 66, 46, x0 + 76, 84], fill=(255, 255, 255, 255))
        d.rectangle([x0 + 52, 60, x0 + 90, 70], fill=(255, 255, 255, 255))
    else:  # chat bubble
        d.rounded_rectangle([x0 + 34, 36, x0 + 104, 92], 16, fill=(30, 28, 36, 255))
        d.polygon([(x0 + 50, 90), (x0 + 50, 112), (x0 + 72, 90)], fill=(30, 28, 36, 255))
        for i in range(3):
            d.ellipse([x0 + 48 + i * 18, 58, x0 + 58 + i * 18, 68], fill=(255, 255, 255, 255))
    d.text((x0 + 124, 34), head, font=f1, fill=(30, 28, 36))
    pulse = 1 + 0.04 * math.sin(t * 7)
    kb = [W / 2 - (kwlen / 2 + 44) * pulse, 130, W / 2 + (kwlen / 2 + 44) * pulse, 130 + 190 * pulse]
    d.rounded_rectangle(kb, 24, fill=YELLOW + (255,), outline=(30, 28, 36, 255), width=6)
    d.text((W / 2 - kwlen / 2, 140 + 8 * pulse), kw, font=f2, fill=(30, 28, 36))
    sw = d.textlength(sub, font=f3)
    d.text(((W - sw) / 2, 368), sub, font=f3, fill=(90, 90, 100))
    if k != 1:
        tmp = tmp.resize((max(1, int(W * k)), max(1, int(500 * k))), Image.BILINEAR)
    img.alpha_composite(tmp, (int((W - tmp.width) / 2), int(y - tmp.height / 2)))


def fx_rain(d, t):
    rnd = random.Random(7)
    for _ in range(90):
        x, y0, sp = rnd.uniform(-100, W), rnd.uniform(0, H), rnd.uniform(1400, 2000)
        y = (y0 + t * sp) % (H + 200) - 100
        d.line([(x, y), (x + 12, y + 46)], fill=(220, 235, 255, 120), width=3)


def sun_rays(d, sx, sy, t, z, alpha=26):
    n = 14
    rot = t * 0.12
    R = 2600
    for i in range(n):
        a0 = rot + i * 2 * math.pi / n
        a1 = a0 + math.pi / n * 0.55
        d.polygon([(sx, sy), (sx + math.cos(a0) * R, sy + math.sin(a0) * R), (sx + math.cos(a1) * R, sy + math.sin(a1) * R)],
                  fill=(255, 250, 225, alpha))


# ---------------------------------------------------------------- overlays
def draw_caption(img, words, cur, t_in, faces=()):
    """Karaoke caption: group of words, current word yellow, earlier words white."""
    if not words:
        return
    words = [w.upper() for w in words]
    f = font(FONT, 80)
    d = ImageDraw.Draw(img)
    space = d.textlength(" ", font=f)
    lines, line, lw_ = [], [], 0
    for i, w in enumerate(words):
        wl = d.textlength(w, font=f)
        if line and lw_ + space + wl > 900:
            lines.append((line, lw_))
            line, lw_ = [], 0
        line.append((i, w, wl))
        lw_ += (space if lw_ else 0) + wl
    lines.append((line, lw_))
    band = len(lines) * 98
    def overlap(y):
        return sum(max(0, min(y + band, fb) - max(y, ft)) for ft, fb in faces)
    cands = [1430 - band / 2] + [fb + 25 for _, fb in faces] + [ft - 25 - band for ft, _ in faces] + [1690 - band]
    cands = [c for c in cands if 300 <= c and c + band <= 1690]
    y = min(cands, key=lambda c: (overlap(c), abs(c - (1430 - band / 2))))
    for line, lw_ in lines:
        x = (W - lw_) / 2
        for i, w, wl in line:
            col = YELLOW if i == cur else (255, 255, 255)
            dy = -6 * (1 - ease(t_in / 0.1)) if i == cur else 0
            d.text((x + 4, y + 7 + dy), w, font=f, fill=(0, 0, 0, 120), stroke_width=9, stroke_fill=(0, 0, 0, 120))
            d.text((x, y + dy), w, font=f, fill=col, stroke_width=9, stroke_fill=(12, 12, 16))
            x += wl + space
        y += 98


def caption_groups(words, max_words=4):
    """Split a scene's words into display groups (break on punctuation)."""
    groups, g = [], []
    for w in words:
        g.append(w)
        if len(g) >= max_words or w[0][-1] in ".,!?;:":
            groups.append(g)
            g = []
    if g:
        groups.append(g)
    return groups


def draw_badge(img, part, total, word="PART"):
    f = font(FONT, 42)
    d = ImageDraw.Draw(img)
    text = f"{word} {part}/{total}"
    tw = d.textlength(text, font=f)
    x, y = 56, 200
    d.rounded_rectangle([x + 5, y + 7, x + tw + 49, y + 79], 20, fill=(0, 0, 0, 90))
    d.rounded_rectangle([x, y, x + tw + 44, y + 72], 20, fill=YELLOW + (255,))
    d.text((x + 22, y + 12), text, font=f, fill=(20, 20, 24))


def draw_title_card(img, title, sub, t):
    k = back_out(t / 0.35)
    if k <= 0:
        return
    f1, f2 = font(FONT, 92), font(FONT, 44)
    tmp = Image.new("RGBA", (W, 420), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    lines = title.split("\n")
    widths = [d.textlength(l, font=f1) for l in lines]
    bw = max(max(widths), d.textlength(sub, font=f2) if sub else 0) + 90
    bh = len(lines) * 100 + (64 if sub else 0) + 50
    x0, y0 = (W - bw) / 2, 30
    d.rounded_rectangle([x0 + 8, y0 + 10, x0 + bw + 8, y0 + bh + 10], 22, fill=(0, 0, 0, 90))
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], 22, fill=YELLOW + (255,))
    y = y0 + 22
    for l, lw_ in zip(lines, widths):
        d.text(((W - lw_) / 2, y), l, font=f1, fill=(25, 25, 30))
        y += 100
    if sub:
        sw = d.textlength(sub, font=f2)
        d.text(((W - sw) / 2, y + 4), sub, font=f2, fill=(110, 60, 20))
    tmp = tmp.rotate(-2.5, resample=Image.BICUBIC, center=(W / 2, 200))
    if k != 1:
        nw, nh = max(1, int(W * k)), max(1, int(420 * k))
        tmp = tmp.resize((nw, nh), Image.BILINEAR)
        img.alpha_composite(tmp, (int((W - nw) / 2), int(300 + 200 - nh / 2)))
    else:
        img.alpha_composite(tmp, (0, 300))


def draw_label(img, text, color, size, t, y=470):
    """Big callout label (e.g. '$400', 'FANTASMA?!'): dark box, colored border + text, pop-in."""
    k = back_out(t / 0.3)
    if k <= 0:
        return
    color = rgb(color)
    f = font(MONO, size)
    d0 = ImageDraw.Draw(img)
    tw = d0.textlength(text, font=f)
    if tw > W - 160:
        size = int(size * (W - 160) / tw)
        f = font(MONO, size)
        tw = d0.textlength(text, font=f)
    bw, bh = tw + 70, size * 1.35 + 30
    tmp = Image.new("RGBA", (int(bw + 30), int(bh + 30)), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    d.rounded_rectangle([8, 10, bw + 8, bh + 10], 18, fill=(0, 0, 0, 100))
    d.rounded_rectangle([0, 0, bw, bh], 18, fill=(28, 26, 34, 240), outline=color, width=6)
    d.text((35, 12), text, font=f, fill=color)
    wob = math.sin(t * 5) * 1.5
    tmp = tmp.rotate(-3 + wob, resample=Image.BICUBIC, expand=True)
    if k != 1:
        tmp = tmp.resize((max(1, int(tmp.width * k)), max(1, int(tmp.height * k))), Image.BILINEAR)
    img.alpha_composite(tmp, (int((W - tmp.width) / 2), int(y - tmp.height / 2)))


def draw_name_tag(img, name, role, x, y, t, dur=2.2):
    if t < 0 or t > dur:
        return
    a = min(1, t / 0.15, (dur - t) / 0.25)
    k = back_out(t / 0.25)
    f1, f2 = font(MONO, 44), font(MONO, 26)
    d0 = ImageDraw.Draw(img)
    w = max(d0.textlength(name, font=f1), d0.textlength(role, font=f2) if role else 0) + 44
    h = 64 + (36 if role else 0)
    tmp = Image.new("RGBA", (int(w), int(h)), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 12, fill=(24, 24, 30, int(235 * a)))
    d.text(((w - d.textlength(name, font=f1)) / 2, 8), name, font=f1, fill=(255, 255, 255, int(255 * a)))
    if role:
        d.text(((w - d.textlength(role, font=f2)) / 2, 62), role, font=f2, fill=(200, 200, 210, int(255 * a)))
    tmp = tmp.resize((max(1, int(w * k)), max(1, int(h * k))), Image.BILINEAR)
    px = min(max(20, x - tmp.width / 2), W - tmp.width - 20)
    py = max(300, y - tmp.height)
    img.alpha_composite(tmp, (int(px), int(py)))


_vig = None


def vignette():
    global _vig
    if _vig is None:
        yy, xx = np.mgrid[0:H, 0:W]
        r = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2)
        a = np.clip((r - 0.55) * 160, 0, 90).astype(np.uint8)
        arr = np.zeros((H, W, 4), np.uint8)
        arr[..., 3] = a
        _vig = Image.fromarray(arr, "RGBA")
    return _vig


# ---------------------------------------------------------------- timing helpers
def _norm(w):
    return "".join(ch for ch in w.lower() if ch.isalnum() or ch in "$'")


def resolve_at(e, seg, default=0.0):
    """Seconds from scene start for an event: {"word": "batteries"} (synced to narration) or {"at"/"start": fraction}."""
    sd = seg["end"] - seg["start"]
    if isinstance(e, (int, float)):
        return e * sd
    if e.get("word"):
        target = _norm(e["word"])
        n = e.get("nth", 1)
        for w, ws, we in seg["words"]:
            if _norm(w) == target:
                n -= 1
                if n == 0:
                    return ws - seg["start"] + e.get("offset", 0.0)
    return e.get("at", e.get("start", default)) * sd


def apply_keys(c, seg, st):
    """Merge keyframed overrides (expression/pose/item/anim...) that already happened. Returns (char, secs since last key)."""
    keys = c.get("keys")
    if not keys:
        return c, None
    out, since = dict(c), None
    for k in sorted(keys, key=lambda k: resolve_at(k, seg)):
        kt = resolve_at(k, seg)
        if st >= kt:
            out.update({a: b for a, b in k.items() if a not in ("at", "word", "nth", "offset")})
            since = st - kt
    return out, since


# ---------------------------------------------------------------- extra effects
def fx_impact(d, x, y, et, z, color=(255, 255, 255)):
    if et > 0.45:
        return
    k = et / 0.45
    a = int(255 * (1 - k))
    r0, r1 = (30 + 160 * k) * z, (90 + 260 * k) * z
    for i in range(12):
        ang = i * math.pi / 6 + 0.2
        d.line([(x + math.cos(ang) * r0, y + math.sin(ang) * r0), (x + math.cos(ang) * r1, y + math.sin(ang) * r1)],
               fill=color + (a,), width=max(2, int(12 * z * (1 - k))))
    pts = []
    for i in range(16):
        ang = i * math.pi / 8
        r = (60 if i % 2 else 25) * z * (0.6 + k)
        pts.append((x + math.cos(ang) * r, y + math.sin(ang) * r))
    d.polygon(pts, fill=(255, 235, 120, a))


def fx_speedlines(d, t, cx=W / 2, cy=H * 0.45):
    rnd = random.Random(int(t * 15))
    for _ in range(70):
        ang = rnd.uniform(0, 2 * math.pi)
        r0 = rnd.uniform(520, 700)
        r1 = r0 + rnd.uniform(400, 900)
        w = rnd.uniform(3, 11)
        d.line([(cx + math.cos(ang) * r0, cy + math.sin(ang) * r0), (cx + math.cos(ang) * r1, cy + math.sin(ang) * r1)],
               fill=(255, 255, 255, 150), width=int(w))


def fx_birds(d, t, to_screen, z, seed):
    rnd = random.Random(seed)
    for i in range(3):
        y = rnd.uniform(250, 600)
        speed = rnd.uniform(40, 70)
        x = (rnd.uniform(0, W) + t * speed) % (W + 300) - 150
        flap = math.sin(t * 9 + i * 2) * 14
        sx, sy = to_screen(x, y + math.sin(t * 1.3 + i) * 12)
        s = rnd.uniform(0.8, 1.2) * z
        d.line([(sx - 22 * s, sy - flap * s), (sx, sy), (sx + 22 * s, sy - flap * s)], fill=(50, 55, 70, 220), width=max(2, int(5 * s)), joint="curve")


def fx_hearts_or_stars(d, x, y, et, z, kind="stars"):
    for i in range(5):
        ang = et * 3 + i * 2 * math.pi / 5
        px, py = x + math.cos(ang) * 110 * z, y - 40 * z + math.sin(ang) * 36 * z
        r = 16 * z
        pts = []
        for j in range(10):
            a = j * math.pi / 5 - math.pi / 2
            rr = r if j % 2 == 0 else r * 0.45
            pts.append((px + math.cos(a) * rr, py + math.sin(a) * rr))
        d.polygon(pts, fill=(255, 220, 60, 255), outline=(200, 150, 20, 255))


# ---------------------------------------------------------------- scene frame
OUTDOOR = {"fence", "yard", "street", "sprinklers", "frontdoor", "park", "trashtruck", "wedding", "trunk", "closedstreet"}


def scene_frame(series, timeline, seg_i, st, t, env, fps, first_seen):
    seg = timeline[seg_i]
    sc = seg["scene"]
    sd = seg["end"] - seg["start"]
    u = min(1.0, st / sd)
    mood = sc.get("mood", series.get("mood", "day"))
    bg = get_bg(sc["bg"], mood)
    cam = sc.get("cam", {})
    ce = ease(u)
    z = lerp(*cam.get("z", [1, 1]), ce)
    cx = lerp(*cam.get("x", [0.5, 0.5]), ce) * W
    cy = lerp(*cam.get("y", [0.5, 0.5]), ce) * H
    # punch-in zooms (snap and hold) and camera shakes, synced to words
    for p in sc.get("punch", []):
        pt = resolve_at(p, seg)
        if st >= pt:
            amt = p.get("z", 0.12) if isinstance(p, dict) else 0.12
            z *= 1 + amt * ease((st - pt) / 0.12)
            if isinstance(p, dict) and "x" in p:
                cx = lerp(cx, p["x"] * W, ease((st - pt) / 0.12))
                cy = lerp(cy, p.get("y", 0.5) * H, ease((st - pt) / 0.12))
    shakes = list(sc.get("shake", []))
    if sc.get("shake_cam"):
        shakes.append(0.0)
    for e in sc.get("fx", []):
        if e["type"] in ("dud", "impact") or (e["type"] == "spray" and e.get("hit", True)):
            shakes.append(dict(e, offset=e.get("offset", 0) + (0.35 if e["type"] == "spray" else 0)))
    for sh_ in shakes:
        dt = st - resolve_at(sh_, seg)
        if 0 <= dt < 0.4:
            amp = (1 - dt / 0.4) * 16
            cx += math.sin(t * 70) * amp
            cy += math.cos(t * 53) * amp * 0.6
    cw, chh = W / z, H / z
    x0 = min(max(cx - cw / 2, 0), W - cw)
    y0 = min(max(cy - chh / 2, 0), H - chh)
    src = bg.variants[styles.boil_index(t) % len(bg.variants)] if bg.variants else bg.img
    frame = src.resize((W, H), Image.BILINEAR, box=(x0 * K, y0 * K, (x0 + cw) * K, (y0 + chh) * K))

    def to_screen(x, y):
        return ((x - x0) * z, (y - y0) * z)

    dyn = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dyn)
    if bg.sun and mood != "night":
        sun_rays(dd, *to_screen(*bg.sun), t, z)
    if sc["bg"] in OUTDOOR and mood != "night":
        fx_birds(dd, t, to_screen, z, seg_i)
    if any(e["type"] == "speedlines" and st >= resolve_at(e, seg) for e in sc.get("fx", [])):
        fx_speedlines(dd, t)
    frame.alpha_composite(dyn)

    prev_ids = {c["id"] for c in timeline[seg_i - 1]["scene"].get("chars", [])} if seg_i > 0 else set()
    speaker = sc.get("speaker", "me" if any(c["id"] == "me" for c in sc.get("chars", [])) else None)
    fi = min(len(env) - 1, int(t * fps))
    tips, heads, tags, faces = {}, {}, [], []
    layered = sc.get("chars", []) + [{"_prop": p, "y": p.get("y", 0.86), "s": p.get("s", 1)} for p in sc.get("props", [])]
    for c0 in sorted(layered, key=lambda c: (c.get("y", 0.86), c.get("s", 1))):
        if "_prop" in c0:
            p = c0["_prop"]
            if st < resolve_at(p, seg):
                continue
            layer, anc = render_prop(p, t, z)
            layer = styles.char(layer, p["type"], t)
            gx, gy = to_screen(p["x"] * W, p.get("y", 0.86) * H)
            if p.get("anim") == "shake":
                gx += math.sin(t * 50) * 8
            if p["type"] == "cat":   # keep captions off its face
                faces.append((gy - 240 * p.get("s", 1) * z, gy - 95 * p.get("s", 1) * z))
            if p["type"] == "dog":
                faces.append((gy - 450 * p.get("s", 1) * z, gy - 225 * p.get("s", 1) * z))
            if p.get("tag"):             # [name, role]: same tag the characters get
                tags.append((p["tag"][0], p["tag"][1], gx, gy - p.get("tag_h", 490) * p.get("s", 1) * z))
            ox, oy = int(gx - anc[0]), int(gy - anc[1])
            if ox < W and oy < H and ox + layer.width > 0 and oy + layer.height > 0:
                frame.alpha_composite(layer, (max(0, ox), max(0, oy)), (max(0, -ox), max(0, -oy)))
            continue
        c, since = apply_keys(c0, seg, st)
        spec = series["characters"][c["id"]]
        entering = c.get("enter")
        pop = 1.0 if (c["id"] in prev_ids or entering) else (0.55 + 0.45 * back_out(st / 0.28))
        mo = float(env[fi]) if c["id"] == speaker else 0.0
        layer, anc, tip, htop, chin = render_char(spec, c, t, st, mo, z, pop)
        x = c["x"]
        if c.get("anim") == "walk":
            x = lerp(c0["x"], c.get("to", c0["x"]), ease(u))
        if entering:
            k = ease(st / 0.45)
            x = lerp(-0.35 if entering == "left" else 1.35, c0["x"], k)
        gx, gy = to_screen(x * W, c["y"] * H)
        if c.get("anim") == "shake":
            gx += math.sin(t * 50) * 6
        # squash & stretch on key changes, lean while talking/walking
        sq = 0.0
        if since is not None and since < 0.4:
            sq = math.sin(since * 26) * math.exp(-since * 9) * 0.14
        ang = 0.0
        if mo > 0:
            ang += math.sin(t * 2.3 + 1) * 2.2
        if c.get("anim") == "walk" or (entering and st < 0.45):
            ang += -4 if (c.get("to", 0) > c0["x"] or entering == "left") else 4
        if c.get("anim") == "shake":
            ang += math.sin(t * 38) * 3
        if c.get("lean"):
            ang += c["lean"]
        if sq or ang:
            if sq:
                nw, nh = int(layer.width * (1 - sq * 0.6)), int(layer.height * (1 + sq))
                anc = (anc[0] * nw / layer.width, anc[1] * nh / layer.height)
                htop = (htop[0] * nw / layer.width, htop[1] * nh / layer.height)
                chin = chin * nh / layer.height
                tip = (tip[0] * nw / layer.width, tip[1] * nh / layer.height) if tip else None
                layer = layer.resize((nw, nh), Image.BILINEAR)
            if ang:
                layer = layer.rotate(ang, resample=Image.BICUBIC, center=anc)
        layer = styles.char(layer, c["id"], t)
        s = c.get("s", 1) * z * UNIT * pop
        sh = Image.new("RGBA", (int(260 * s) + 2, int(44 * s) + 2), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([0, 0, sh.width - 1, sh.height - 1], fill=(0, 0, 0, 60))
        frame.alpha_composite(sh, (int(gx - sh.width / 2), int(gy - sh.height / 2)))
        ox, oy = int(gx - anc[0]), int(gy - anc[1])
        if ox < W and oy < H and ox + layer.width > 0:
            frame.alpha_composite(layer, (max(0, ox), max(0, oy)), (max(0, -ox), max(0, -oy)))
        if tip:
            tips[c["id"]] = (ox + tip[0], oy + tip[1])
        heads[c["id"]] = (ox + htop[0], oy + htop[1] + 180 * s)
        faces.append((oy + htop[1] + 30 * s, oy + chin))
        if first_seen.get(c["id"]) == seg_i and spec.get("name"):
            tags.append((spec["name"], spec.get("role", ""), ox + htop[0], oy + htop[1]))

    fxl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fxl)
    random.seed(int(t * 1000))
    labels = []
    for e in sc.get("fx", []):
        e_at = resolve_at(e, seg)
        if st < e_at:
            continue
        et = st - e_at
        typ = e["type"]
        if typ == "spray":
            if et < e.get("dur", 99):
                fx_spray(fd, tips.get(e["from"]), heads.get(e["to"]), et, z)
        elif typ == "dud":
            fx_dud(fd, tips.get(e["from"]), et, z)
        elif typ == "sprinklers":
            fx_sprinklers(fd, et, to_screen, z)
        elif typ == "box":
            fx_box(fd, e, to_screen, z)
        elif typ == "rain":
            fx_rain(fd, t)
        elif typ == "smoke":
            fx_smoke(fd, t, to_screen, z, e.get("x", 780), e.get("y", 1080))
        elif typ == "fire":
            fx_fire(fd, t, to_screen, z, e.get("x", 800), e.get("y", 1080))
        elif typ == "alarm":
            fx_alarm(fd, et)
        elif typ == "cta":
            labels.append((e, et))
        elif typ == "impact":
            px, py = heads.get(e.get("on"), to_screen(e.get("x", 0.5) * W, e.get("y", 0.5) * H))
            fx_impact(fd, px, py, et, z)
        elif typ == "stars":
            px, py = heads.get(e.get("on"), (W / 2, H / 2))
            fx_hearts_or_stars(fd, px, py, et, z)
        elif typ in ("bigtext", "label"):
            labels.append((e, et))
    for e in sc.get("fx", []):
        if e["type"] == "alarm" and st >= resolve_at(e, seg) and ((st - resolve_at(e, seg)) * 3) % 1.0 < 0.5:
            frame.alpha_composite(Image.new("RGBA", (W, H), (255, 30, 30, 55)))
    frame.alpha_composite(fxl)
    return frame, labels, tags, faces


# ---------------------------------------------------------------- transitions
def motion_blur_x(img, amount):
    if amount < 2:
        return img
    small = img.resize((max(1, int(W / amount)), H), Image.BILINEAR)
    return small.resize((W, H), Image.BILINEAR)


def transition(kind, prev, cur, p):
    """p in [0,1]: progress of the transition."""
    if kind == "cut":
        return cur
    if kind == "whip":
        e = ease(p)
        out = Image.new("RGBA", (W, H))
        off = int(e * W)
        out.paste(prev, (-off, 0))
        out.paste(cur, (W - off, 0))
        return motion_blur_x(out, 1 + 14 * math.sin(p * math.pi))
    if kind == "zoom":
        e = ease(p)
        zz = 1 + e * 0.6
        cw, ch = W / zz, H / zz
        pz = prev.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
        return Image.blend(pz, cur, e)
    if kind == "flash":
        if p < 0.5:
            return Image.blend(prev, Image.new("RGBA", (W, H), (255, 255, 255, 255)), p * 2)
        return Image.blend(Image.new("RGBA", (W, H), (255, 255, 255, 255)), cur, (p - 0.5) * 2)
    return Image.blend(prev, cur, ease(p))


TRANS_DUR = {"fade": 0.16, "whip": 0.24, "zoom": 0.22, "flash": 0.2, "cut": 0}


# ---------------------------------------------------------------- composer
def make_composer(series_dir, part_no, fps, timeline, env):
    series = json.loads((pathlib.Path(series_dir) / "series.json").read_text(encoding="utf-8"))
    part = next(p for p in series["parts"] if p["part"] == part_no)
    total = len(series["parts"])
    first_seen = {}
    for i, seg in enumerate(timeline):
        for c in seg["scene"].get("chars", []):
            first_seen.setdefault(c["id"], i)
    groups = [caption_groups(seg["words"]) for seg in timeline]

    def compose(t_real):
        t = styles.qtime(t_real)          # tempo do desenho (stop-motion no estilo papel)
        seg_i = 0
        while seg_i < len(timeline) - 1 and t >= timeline[seg_i]["end"]:
            seg_i += 1
        seg = timeline[seg_i]
        st = t - seg["start"]
        frame, labels, tags, faces = scene_frame(series, timeline, seg_i, st, t, env, fps, first_seen)
        kind = seg["scene"].get("trans", "fade")
        td = TRANS_DUR.get(kind, 0.16)
        if seg_i > 0 and st < td:
            pseg = timeline[seg_i - 1]
            pf, _, _, _ = scene_frame(series, timeline, seg_i - 1, pseg["end"] - pseg["start"] + st, t, env, fps, {})
            frame = transition(kind, pf, frame, st / td)
        frame = styles.frame(frame, t)
        t, st = t_real, t_real - seg["start"]
        frame.alpha_composite(vignette())
        card = seg["scene"].get("card") or (part.get("card") if seg_i == 0 else None)
        if card:
            draw_title_card(frame, card["title"], card.get("sub", ""), st)
        for e, et in labels:
            if e["type"] == "cta":
                extra = {a: e[a] for a in ("head", "sub", "icon") if a in e}
                draw_cta(frame, e["keyword"], et, e.get("y", 560), **extra)
            elif et < e.get("dur", 99):
                draw_label(frame, e["text"], e.get("color", "#ffffff"), int(e.get("size", 120) * 0.8), et, e.get("y", 560))
        for name, role, x, y in tags:
            draw_name_tag(frame, name, role, x, y - 10, st - 0.2)
        draw_badge(frame, part_no, total, "PARTE" if series.get("lang", "en").startswith("pt") else "PART")
        for g in groups[seg_i]:
            if g[0][1] <= t < (g[-1][2] + 0.25):
                cur, t_in = len(g) - 1, 0
                for j, (w, ws, we) in enumerate(g):
                    if t >= ws:
                        cur, t_in = j, t - ws
                draw_caption(frame, [w for w, _, _ in g[:cur + 1]], cur, t_in, faces)
                break
        return frame.convert("RGB")
    return compose


# ---------------------------------------------------------------- narration (per-scene voices)
def narrate(series, part, workdir, tag=""):
    """TTS per scene (tts.py: Google Chirp 3 HD, Kokoro fallback). A scene can set "voice" (e.g. a
    character quote), else the speaker's character voice, else the series narrator voice."""
    import tts
    sr = tts.SR
    chunks, timeline, t = [], [], 0.0
    lead = np.zeros(int(0.12 * sr), dtype=np.float32)
    chunks.append(lead)
    t += len(lead) / sr
    for sc in part["scenes"]:
        spk = sc.get("speaker")
        voice = sc.get("voice") or (series["characters"].get(spk, {}).get("voice") if spk else None) or series["voice"]
        cfg = series["characters"].get(spk, {}) if spk else {}
        gvoice = sc.get("gvoice") or cfg.get("gvoice") or (None if (sc.get("voice") or cfg.get("voice")) else series.get("gvoice"))
        pvoice = sc.get("pvoice") or cfg.get("pvoice") or (None if (sc.get("voice") or cfg.get("voice")) else series.get("pvoice"))
        lang = series.get("lang", "en-us")
        if tts.uses_piper(voice, lang, series, pvoice):
            speed = sc.get("pspeed", series.get("pspeed", 1.0))
        elif tts.backend(series) == "google":
            speed = sc.get("gspeed", series.get("gspeed", 1.05))
        else:
            speed = sc.get("speed", series.get("speed", 1.0))
        audio, sr = tts.synth(sc["text"], voice, speed, lang, gvoice, series, pvoice)
        # same loudness for every line (peak-normalizing made some lines jump in volume)
        voiced = audio[np.abs(audio) > 0.02]
        rms = float(np.sqrt(np.mean(voiced ** 2))) if len(voiced) else 1.0
        audio = np.clip(audio * (0.16 / max(rms, 1e-4)), -0.95, 0.95)
        env = np.abs(audio) > 0.02
        idx = np.nonzero(env)[0]
        s0, s1 = (idx[0], idx[-1]) if len(idx) else (0, len(audio))
        audio = audio[max(0, s0 - int(0.03 * sr)):s1 + int(0.08 * sr)]
        start = t
        sp0, sp1 = start + 0.03, start + len(audio) / sr - 0.08
        words = sc["text"].split()
        weights = [len(w.strip(".,!?\"")) + 2 + (3 if w[-1] in ".,!?" else 0) for w in words]
        tot = sum(weights)
        acc, wt = 0.0, []
        for w, wgt in zip(words, weights):
            ws = sp0 + (sp1 - sp0) * acc / tot
            acc += wgt
            wt.append((w, ws, sp0 + (sp1 - sp0) * acc / tot))
        gap = np.zeros(int(sc.get("pause", 0.32) * sr), dtype=np.float32)
        chunks += [audio, gap]
        t += (len(audio) + len(gap)) / sr
        timeline.append({"scene": sc, "start": start, "end": t, "words": wt})
    voice = np.concatenate(chunks)
    wav = workdir / f"part{part['part']}{tag}_voice.wav"
    sf.write(wav, voice, sr)
    return timeline, wav, t


# ---------------------------------------------------------------- sound effects (synthesized, free)
SR = 24000


def _env(n, attack=0.005, decay=0.2):
    tt = np.arange(n) / SR
    return np.minimum(1, tt / max(attack, 1e-4)) * np.exp(-tt / decay)


def sfx(kind, rng):
    if kind == "whoosh":
        n = int(0.32 * SR)
        noise = rng.standard_normal(n)
        tt = np.linspace(0, 1, n)
        out = np.zeros(n)
        cut = 0.02 + 0.25 * np.sin(tt * np.pi)  # sweeping low-pass
        acc = 0.0
        for i in range(n):
            acc += cut[i] * (noise[i] - acc)
            out[i] = acc
        return out * np.sin(tt * np.pi) ** 2 * 2.2
    if kind == "pop":
        n = int(0.12 * SR)
        tt = np.arange(n) / SR
        f = 900 - 5000 * tt
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.002, 0.04) * 0.8
    if kind == "click":
        n = int(0.09 * SR)
        tt = np.arange(n) / SR
        return (np.sin(2 * np.pi * 2400 * tt) + 0.5 * rng.standard_normal(n)) * _env(n, 0.0005, 0.012) * 0.9
    if kind == "splash":
        n = int(0.7 * SR)
        noise = rng.standard_normal(n)
        out = np.zeros(n)
        acc = 0.0
        for i in range(n):
            acc += 0.35 * (noise[i] - acc)
            out[i] = noise[i] - acc  # high-passed noise
        bub = np.zeros(n)
        for _ in range(10):
            st = rng.integers(0, n - 2000)
            m = 1500
            tt = np.arange(m) / SR
            f = rng.uniform(500, 1400) * (1 + 4 * tt)
            bub[st:st + m] += np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(m, 0.001, 0.02) * 0.4
        return (out * _env(n, 0.01, 0.25) * 0.5 + bub)
    if kind == "spray":
        n = int(1.2 * SR)
        noise = rng.standard_normal(n)
        out = np.zeros(n)
        acc = 0.0
        for i in range(n):
            acc += 0.5 * (noise[i] - acc)
            out[i] = noise[i] - acc
        tt = np.linspace(0, 1, n)
        return out * np.minimum(1, tt * 20) * np.minimum(1, (1 - tt) * 6) * 0.22
    if kind == "boom":
        n = int(0.6 * SR)
        tt = np.arange(n) / SR
        f = 120 * np.exp(-tt * 6) + 40
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.2 * rng.standard_normal(n)) * _env(n, 0.002, 0.18)
    if kind == "bark":
        n = int(0.42 * SR)
        out = np.zeros(n)
        for st in (0, int(0.2 * SR)):
            m = int(0.15 * SR)
            tt = np.arange(m) / SR
            ph = 2 * np.pi * np.cumsum(620 * np.exp(-tt * 7) + 180) / SR
            out[st:st + m] += (np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.35 * np.sin(3 * ph) + 0.25 * rng.standard_normal(m)) * _env(m, 0.006, 0.045)
        return out * 0.9
    if kind == "tick":          # four clock ticks
        n = int(1.9 * SR)
        out = np.zeros(n)
        for j in range(4):
            m, st = int(0.05 * SR), int(j * 0.45 * SR)
            tt = np.arange(m) / SR
            out[st:st + m] += (np.sin(2 * np.pi * (2300 if j % 2 else 1800) * tt) + 0.5 * rng.standard_normal(m)) * _env(m, 0.001, 0.009)
        return out * 1.5
    if kind == "cuckoo":        # two-note call, three times
        n = int(2.5 * SR)
        out = np.zeros(n)
        for j in range(3):
            for f_, off, du in ((740, 0.0, 0.2), (587, 0.26, 0.34)):
                m, st = int(du * SR), int((j * 0.8 + off) * SR)
                tt = np.arange(m) / SR
                w_ = np.minimum(1, tt / 0.02) * np.minimum(1, (du - tt) / 0.06)
                out[st:st + m] += (np.sin(2 * np.pi * f_ * tt) + 0.25 * np.sin(4 * np.pi * f_ * tt)) * w_
        return out * 0.9
    if kind == "ding":
        n = int(0.8 * SR)
        tt = np.arange(n) / SR
        return (np.sin(2 * np.pi * 1320 * tt) + 0.4 * np.sin(2 * np.pi * 2640 * tt)) * _env(n, 0.002, 0.25) * 0.4
    return np.zeros(1)


def build_sfx_track(timeline, n_samples, series):
    rng = np.random.default_rng(1)
    track = np.zeros(n_samples + SR)
    vol = series.get("sfx_volume", 0.32)

    def add(kind, at, gain=1.0):
        s = sfx(kind, rng) * gain * vol
        i = int(at * SR)
        if 0 <= i < len(track):
            m = min(len(s), len(track) - i)
            track[i:i + m] += s[:m]

    seen = set()
    for i, seg in enumerate(timeline):
        sc = seg["scene"]
        st0 = seg["start"]
        kind = sc.get("trans", "fade")
        if i > 0 and kind in ("whip", "zoom"):
            add("whoosh", st0 - 0.08)
        if kind == "flash":
            add("boom", st0, 0.8)
        for c in sc.get("chars", []):
            if c["id"] not in seen and series["characters"][c["id"]].get("name"):
                add("pop", st0 + 0.2, 0.6)
            seen.add(c["id"])
            for k in c.get("keys", []):
                add("pop", st0 + resolve_at(k, seg), 0.35)
        for p in sc.get("punch", []):
            add("whoosh", st0 + resolve_at(p, seg) - 0.05, 0.5)
        for e in sc.get("fx", []):
            at = st0 + resolve_at(e, seg)
            typ = e["type"]
            if typ == "spray":
                add("spray", at)
                if e.get("hit", True):
                    add("splash", at + 0.35)
            elif typ == "dud":
                add("click", at)
                add("click", at + 0.25)
            elif typ == "sprinklers":
                add("spray", at, 1.2)
                add("spray", at + 1.0, 1.2)
            elif typ == "impact":
                add("boom", at)
            elif typ in ("bigtext", "label"):
                add(e.get("sfx", "pop"), at, 0.8)
            elif typ == "box":
                add("boom", at, 0.6)
            elif typ == "stars":
                add("ding", at)
            elif typ == "alarm":
                for j in range(int(e.get("beeps", 6))):
                    add("pop", at + j * 0.33, 1.2)
            elif typ == "cta":
                add("ding", at, 0.9)
            elif typ == "fire":
                add("whoosh", at, 1.0)
    return track[:n_samples]


def mix_audio(voice_wav, timeline, series, out_wav):
    voice, sr = sf.read(str(voice_wav))
    track = build_sfx_track(timeline, len(voice), series)
    mix_ = voice + track
    music = series.get("music")
    if music and (ROOT / music).exists():
        m, msr = sf.read(str(ROOT / music))
        if m.ndim > 1:
            m = m.mean(1)
        if msr != sr:
            idx = np.arange(0, len(m), msr / sr)
            m = np.interp(idx, np.arange(len(m)), m)
        m = np.resize(m, len(voice)) * series.get("music_volume", 0.12)
        mix_ = mix_ + m
    mix_ = mix_ / max(1.0, np.abs(mix_).max() / 0.95)
    sf.write(str(out_wav), mix_.astype(np.float32), sr)
    return out_wav


# ---------------------------------------------------------------- worker / main
def render_range(args):
    series_dir, part_no, fps, f0, f1, timeline, env_path, out = args
    compose = make_composer(series_dir, part_no, fps, timeline, np.load(env_path))
    ff = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
        "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
        str(out)], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        ff.stdin.write(compose(f / fps).tobytes())
    ff.stdin.close()
    ff.wait()
    return str(out)


def total_ram_gb():
    try:
        if os.name == "nt":
            import ctypes

            class MS(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                            ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                            ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                            ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
            m = MS()
            m.dwLength = ctypes.sizeof(MS)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            return m.ullTotalPhys / 2 ** 30
        return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 2 ** 30
    except Exception:
        return 12.0


def default_workers():
    """One process per core used to exhaust RAM on 12-core PCs: cap at ~3 GB per worker."""
    if os.environ.get("SF_WORKERS"):
        return int(os.environ["SF_WORKERS"])
    return max(1, min(os.cpu_count() or 4, int(total_ram_gb() // 3)))


PLATFORMS = ("instagram", "tiktok")
_NUM = {"pt": {2: "dois", 3: "três", 4: "quatro", 5: "cinco", 6: "seis"},
        "en": {2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}}


def adapt_for_platform(series, part, platform):
    """TikTok has no comment->DM automation (ManyChat only runs on Instagram), so the
    'comenta PALAVRA que eu te mando no direct' scene becomes a follow call-to-action:
    'me segue pra não perder a parte N' (or 'tem história nova todo dia' on the last part).
    A scene can set its own line with "tiktok_text". Returns a modified copy of the part."""
    if platform != "tiktok":
        return part
    pt = series.get("lang", "en").startswith("pt")
    lang = "pt" if pt else "en"
    total = len(series["parts"])
    nxt = part["part"] + 1 if part["part"] < total else None
    part = json.loads(json.dumps(part))
    for sc in part["scenes"]:
        ctas = [e for e in sc.get("fx", []) if e.get("type") == "cta"]
        if not ctas:
            continue
        if nxt:
            num = _NUM[lang].get(nxt, str(nxt))
            line = (f"E se você quer ver o que acontece, me segue pra não perder a parte {num}." if pt
                    else f"And if you want to see what happens, follow so you don't miss part {num}.")
            card = {"head": "ME SEGUE" if pt else "FOLLOW", "keyword": f"{'PARTE' if pt else 'PART'} {nxt}",
                    "sub": "pra não perder" if pt else "so you don't miss it"}
        else:
            line = ("Gostou? Me segue, que tem história nova todo dia." if pt
                    else "Liked it? Follow, there's a new story every day.")
            card = {"head": "ME SEGUE" if pt else "FOLLOW", "keyword": "TEM MAIS" if pt else "MORE",
                    "sub": "história nova todo dia" if pt else "new story every day"}
        sc["text"] = sc.get("tiktok_text", line)
        anchor = "segue" if pt else "follow"
        for e in ctas:
            e.update(card, icon="plus")
            e.pop("word", None)
            if anchor in sc["text"].lower():
                e["word"] = anchor
            else:
                e["at"] = 0.35
    return part


def render(series_dir, part_no, fps, preview, workers, platform=None):
    series = json.loads((series_dir / "series.json").read_text(encoding="utf-8"))
    part = next(p for p in series["parts"] if p["part"] == part_no)
    part = adapt_for_platform(series, part, platform)
    tag = f"_{platform}" if platform == "tiktok" else ""
    if series.get("style") and "SF_STYLE" not in os.environ:
        os.environ["SF_STYLE"] = series["style"]
    workdir = series_dir / "out"
    workdir.mkdir(exist_ok=True)
    print("narrating...", flush=True)
    timeline, wav, dur = narrate(series, part, workdir, tag)
    print(f"duration {dur:.1f}s", flush=True)
    nframes = int(dur * fps)
    env = mouth_envelope(wav, fps, nframes + 2)
    env_path = workdir / f"part{part_no}{tag}_mouth.npy"
    np.save(env_path, env)
    audio = mix_audio(wav, timeline, series, workdir / f"part{part_no}{tag}_mix.wav")
    if preview:
        nframes = min(nframes, int(preview * fps))
    chunk = math.ceil(nframes / workers)
    jobs = []
    for i in range(workers):
        f0, f1 = i * chunk, min(nframes, (i + 1) * chunk)
        if f0 < f1:
            jobs.append((str(series_dir), part_no, fps, f0, f1, timeline, str(env_path), str(workdir / f"seg{part_no}{tag}_{i}.mp4")))
    with Pool(len(jobs)) as pool:
        segs = pool.map(render_range, jobs)
    lst = workdir / f"segs{part_no}{tag}.txt"
    lst.write_text("".join(f"file '{pathlib.Path(s).name}'\n" for s in segs), encoding="utf-8")
    out = workdir / f"part{part_no}_v2{tag}{'_preview' if preview else ''}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(audio),
                    "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
    for s in segs:
        os.remove(s)
    lst.unlink()
    print("done", out, flush=True)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("series_dir")
    ap.add_argument("part", type=int)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--preview", type=float, default=0, help="render only the first N seconds")
    ap.add_argument("--workers", type=int, default=default_workers(),
                    help="processos de render (padrão: limitado pela RAM, ~3 GB cada; ou SF_WORKERS)")
    ap.add_argument("--platform", choices=PLATFORMS, default=None,
                    help="tiktok: troca o CTA \"comenta PALAVRA\" por \"me segue pra ver a parte N\" e salva partN_v2_tiktok.mp4")
    a = ap.parse_args()
    render(ROOT / a.series_dir, a.part, a.fps, a.preview, a.workers, a.platform)
