"""Gera avatar e banners do canal Worst Idea Ever / Pior Ideia da Minha Vida.

Uso: python3 branding/make_branding.py
O mascote é uma lâmpada (a "ideia") rachada e soltando faíscas. Os personagens do banner
mostram a variedade do canal: cada história tem um elenco diferente.
"""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import factory2 as F
from PIL import Image, ImageDraw, ImageFilter

OUT = pathlib.Path(__file__).resolve().parent
INK = (30, 28, 36)

CAST = {
    "hero": dict(shirt="#f5c518", hair="bowl", hair_color="#6b3e1f", skin="#f1c27d"),
    "chef": dict(shirt="#f4f4f4", hair="short", hair_color="#222222", skin="#c68642", belt="#e74c3c", beard="#2b1d14"),
    "boss": dict(shirt="#2f5fb3", hair="spiky", hair_color="#4a3020", skin="#ffdbac", stripe="#c0392b", glasses="sun"),
    "gran": dict(shirt="#9b59b6", hair="bun", hair_color="#c9c9c9", skin="#ffd8b0", glasses="round", belt="#f5c518"),
    "girl": dict(shirt="#2ecc71", hair="long", hair_color="#c0392b", skin="#f1c27d"),
    "kid": dict(shirt="#e67e22", hair="cap", cap="#2980b9", skin="#8d5524", build="kid"),
}


def char(spec, expr, pose="down", item=None, face="right", s=1.0, cid="x"):
    c = dict(id=cid, s=s, expr=expr, pose=pose, face=face)
    if item:
        c["item"] = item
    img, anc, *_ = F.render_char(spec, c, 0.5, 0.5, 0.0, 1.0, 1.0)
    return img, anc


def bulb(size, mood="worried"):
    """Mascote: lâmpada com rosto, rachada, soltando faíscas. Desenhada a 2x e reduzida."""
    S = size * 2
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    u = S / 1000
    cx, cy, r = 500 * u, 380 * u, 290 * u

    def B(x0, y0, x1, y1):
        return [x0 * u, y0 * u, x1 * u, y1 * u]

    # glow
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([cx - r * 1.35, cy - r * 1.35, cx + r * 1.35, cy + r * 1.35], fill=(255, 245, 170, 170))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(40 * u)))
    # neck + base
    d.polygon([(cx - 150 * u, cy + 200 * u), (cx + 150 * u, cy + 200 * u), (cx + 120 * u, cy + 330 * u), (cx - 120 * u, cy + 330 * u)], fill=(245, 205, 90), outline=(200, 150, 40), width=int(8 * u))
    by0 = (cy + 320 * u) / u
    for i, y in enumerate(range(int(by0), int(by0) + 140, 34)):
        w = 120 - i * 6
        d.rounded_rectangle(B(500 - w, y, 500 + w, y + 30), 14 * u, fill=(150, 155, 170) if i % 2 == 0 else (120, 125, 140), outline=(80, 84, 98), width=int(5 * u))
    d.ellipse(B(455, by0 + 136, 545, by0 + 186), fill=(60, 62, 72))
    # glass
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 238, 140), outline=(220, 170, 40), width=int(12 * u))
    d.ellipse([cx - r * 0.62, cy - r * 0.78, cx - r * 0.25, cy - r * 0.38], fill=(255, 252, 225))
    # crack
    pts = [(cx + 60 * u, cy - r + 6 * u), (cx + 30 * u, cy - 170 * u), (cx + 85 * u, cy - 120 * u), (cx + 40 * u, cy - 60 * u)]
    d.line(pts, fill=INK, width=int(11 * u), joint="curve")
    d.line([(cx + 85 * u, cy - 120 * u), (cx + 150 * u, cy - 145 * u)], fill=INK, width=int(9 * u))
    # face
    ey = cy + 10 * u
    for ex in (cx - 95 * u, cx + 95 * u):
        d.ellipse([ex - 48 * u, ey - 58 * u, ex + 48 * u, ey + 58 * u], fill="white", outline=INK, width=int(8 * u))
        d.ellipse([ex - 22 * u, ey - 6 * u, ex + 22 * u, ey + 38 * u], fill=INK)
        d.ellipse([ex - 14 * u, ey + 2 * u, ex - 2 * u, ey + 14 * u], fill="white")
    for side in (-1, 1):  # worried brows
        ex = cx + side * 95 * u
        d.line([(ex - side * 50 * u, ey - 78 * u), (ex + side * 40 * u, ey - 100 * u)], fill=INK, width=int(14 * u))
    my = cy + 140 * u
    d.chord([cx - 70 * u, my - 40 * u, cx + 70 * u, my + 60 * u], 180, 360, fill=(110, 30, 40), outline=INK, width=int(8 * u))
    d.rectangle([cx - 50 * u, my - 32 * u, cx + 50 * u, my - 14 * u], fill="white")
    # sweat drop
    sx, sy = cx + 250 * u, cy - 90 * u
    d.polygon([(sx, sy - 50 * u), (sx - 24 * u, sy + 6 * u), (sx + 24 * u, sy + 6 * u)], fill=(120, 200, 255))
    d.ellipse([sx - 24 * u, sy - 14 * u, sx + 24 * u, sy + 32 * u], fill=(120, 200, 255))
    # sparks
    for ang, L in ((-2.4, 110), (-1.9, 140), (-0.7, 120), (-0.25, 90)):
        x0, y0 = cx + math.cos(ang) * (r + 40 * u), cy + math.sin(ang) * (r + 40 * u)
        x1, y1 = cx + math.cos(ang) * (r + (40 + L) * u), cy + math.sin(ang) * (r + (40 + L) * u)
        d.line([(x0, y0), (x1, y1)], fill=(255, 120, 30), width=int(16 * u))
    return im.resize((size, size), Image.LANCZOS)


def avatar(name):
    S = 1080
    im = Image.new("RGBA", (S, S), F.YELLOW + (255,))
    d = ImageDraw.Draw(im)
    for i in range(16):  # rays
        a0 = i * math.pi / 8
        d.polygon([(S / 2, S / 2), (S / 2 + math.cos(a0) * 900, S / 2 + math.sin(a0) * 900),
                   (S / 2 + math.cos(a0 + 0.2) * 900, S / 2 + math.sin(a0 + 0.2) * 900)], fill=(255, 226, 110))
    b = bulb(980)
    im.alpha_composite(b, (50, 30))
    im.convert("RGB").resize((800, 800), Image.LANCZOS).save(OUT / f"avatar_{name}.png")


def banner(name, title, sub):
    Wb, Hb = 2560, 1440
    im = Image.new("RGBA", (Wb, Hb))
    d = ImageDraw.Draw(im)
    for y in range(Hb):
        d.line([(0, y), (Wb, y)], fill=F.mix((255, 214, 80), (255, 170, 60), y / Hb))
    for i in range(28):
        a0 = i * math.pi / 14
        d.polygon([(Wb / 2, Hb / 2), (Wb / 2 + math.cos(a0) * 2600, Hb / 2 + math.sin(a0) * 2600),
                   (Wb / 2 + math.cos(a0 + 0.11) * 2600, Hb / 2 + math.sin(a0 + 0.11) * 2600)], fill=(255, 230, 130))
    cast = [("gran", "happy", "hold", "hose", "right", 300, 0.58), ("chef", "shock", "up", None, "right", 540, 0.58),
            ("kid", "happy", "hold", "balloon", "right", 760, 0.58), ("boss", "angry", "point", None, "left", 1800, 0.58),
            ("girl", "smug", "hips", None, "left", 2030, 0.58), ("hero", "wide", "hold", "cannon", "left", 2280, 0.58)]
    for cid, ex, po, it, fa, x, s in cast:
        c, anc = char(CAST[cid], ex, po, it, fa, s=s, cid=cid)
        sh = Image.new("RGBA", (220, 40), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([0, 0, 219, 39], fill=(0, 0, 0, 50))
        im.alpha_composite(sh, (int(x - 110), 1360))
        im.alpha_composite(c, (int(x - anc[0]), int(1380 - anc[1])))
    b = bulb(430)
    im.alpha_composite(b, (int(Wb / 2 - 215), 70))
    f1, f2 = F.font(F.FONT, 150), F.font(F.FONT, 54)
    tw = d.textlength(title, font=f1)
    x0, y0 = (Wb - tw) / 2 - 50, 540
    d.rounded_rectangle([x0 + 10, y0 + 12, x0 + tw + 110, y0 + 200], 30, fill=(0, 0, 0, 90))
    d.rounded_rectangle([x0, y0, x0 + tw + 100, y0 + 188], 30, fill=INK + (255,))
    d.text((x0 + 50, y0 + 14), title, font=f1, fill=F.YELLOW)
    sw = d.textlength(sub, font=f2)
    d.text(((Wb - sw) / 2, y0 + 214), sub, font=f2, fill=INK)
    im.convert("RGB").save(OUT / f"banner_{name}.png")


avatar("en")
avatar("pt")
banner("youtube_en", "WORST IDEA EVER", "Animated stories of ideas that went horribly wrong")
banner("pt", "PIOR IDEIA DA VIDA", "Histórias animadas de ideias que deram muito errado")
print("ok")
