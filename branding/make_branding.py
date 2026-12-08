"""Gera avatar e banner dos canais a partir dos personagens da série (python3 branding/make_branding.py)."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import factory2 as F
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "branding"
series = json.loads((ROOT / "series/water-war/series.json").read_text())
CH = series["characters"]


def char(cid, expr, pose="down", item=None, face="right", s=1.0):
    c = dict(id=cid, s=s, expr=expr, pose=pose, face=face)
    if item:
        c["item"] = item
    img, anc, *_ = F.render_char(CH[cid], c, 0.5, 0.5, 0.0, 1.0, 1.0)
    return img, anc


def avatar(name, title_lines):
    S = 1080
    im = Image.new("RGBA", (S, S), F.YELLOW + (255,))
    d = ImageDraw.Draw(im)
    for r, a in ((520, 40), (400, 60)):
        d.ellipse([S / 2 - r, S / 2 - r, S / 2 + r, S / 2 + r], fill=(255, 255, 255, a))
    c, anc = char("me", "happy", "up", s=1.25)
    im.alpha_composite(c, (int(S / 2 - anc[0]), int(S * 1.2 - anc[1])))
    im.convert("RGB").resize((800, 800), Image.LANCZOS).save(OUT / f"avatar_{name}.png")


def banner(name, title, sub):
    Wb, Hb = 2560, 1440
    world = F.get_bg("fence", "day").img
    k = F.K
    crop = world.crop((0, int(560 * k), world.width, world.height))
    crop = crop.resize((int(crop.width * Hb / crop.height), Hb), Image.BILINEAR)
    from PIL import ImageOps
    strip = Image.new("RGBA", (crop.width * 3, Hb))
    strip.paste(ImageOps.mirror(crop), (0, 0)); strip.paste(crop, (crop.width, 0)); strip.paste(ImageOps.mirror(crop), (crop.width * 2, 0))
    im = strip.crop(((strip.width - Wb) // 2, 0, (strip.width - Wb) // 2 + Wb, Hb))
    cast = [("grandma", "happy", "hold", "hose", "right", 560), ("me", "wide", "hold", "cannon", "right", 860),
            ("gary", "smug", "hold", "pistol", "left", 1730), ("kid1", "happy", "up", None, "left", 2010)]
    for cid, ex, po, it, fa, x in cast:
        c, anc = char(cid, ex, po, it, fa, s=0.72)
        im.alpha_composite(c, (int(x - anc[0]), int(1390 - anc[1])))
    d = ImageDraw.Draw(im)
    f1, f2 = F.font(F.FONT, 120), F.font(F.FONT, 52)
    tw = d.textlength(title, font=f1)
    x0, y0 = (Wb - tw) / 2 - 40, 515
    d.rounded_rectangle([x0 + 8, y0 + 10, x0 + tw + 88, y0 + 160], 26, fill=(0, 0, 0, 90))
    d.rounded_rectangle([x0, y0, x0 + tw + 80, y0 + 150], 26, fill=F.YELLOW + (255,))
    d.text((x0 + 40, y0 + 10), title, font=f1, fill=(25, 25, 30))
    sw = d.textlength(sub, font=f2)
    d.text(((Wb - sw) / 2, y0 + 168), sub, font=f2, fill="white", stroke_width=7, stroke_fill=(15, 15, 20))
    im.convert("RGB").save(OUT / f"banner_{name}.png")


avatar("en", None)
avatar("pt", None)
banner("youtube_en", "NEIGHBORHOOD CHAOS", "Animated stories from the craziest street in America")
banner("pt", "CAOS NA VIZINHANÇA", "Histórias animadas da rua mais doida do Brasil")
print("ok")
