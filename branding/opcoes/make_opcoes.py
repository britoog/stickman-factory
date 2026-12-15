"""Gera 3 opções de identidade do canal no estilo papel (recorte).

Uso: python3 branding/opcoes/make_opcoes.py
Saída em branding/opcoes/<opcao>/: avatar.png, banner_youtube.png, capa_pt.png
e branding/opcoes/comparacao.png com tudo lado a lado.
"""
import math
import os
import pathlib
import random
import sys

os.environ.setdefault("SF_STYLE", "papel")
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import factory2 as F  # noqa: E402
import styles as S  # noqa: E402
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parent
INK = (34, 28, 36)
WHITE = (252, 249, 240)


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ---------------------------------------------------------------- acabamento de papel
def paper(layer, border=6, shadow=(10, 14), blur=7, strength=0.5, white=True, grain_amt=0.14, seed=5):
    """Transforma uma camada RGBA em recorte de papel: textura, borda branca e sombra."""
    w, h = layer.size
    pad = border * 3 + max(abs(shadow[0]), abs(shadow[1])) + blur * 2
    big = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    big.alpha_composite(layer, (pad, pad))
    a = big.getchannel("A")
    rgb = ImageEnhance.Color(ImageOps.posterize(big.convert("RGB"), 5)).enhance(1.1)
    rgb = S.multiply(rgb, S.grain(big.width, big.height, seed, grain_amt, 2.5))
    edge = S.ring(a, border) if white else a.point(lambda v: 255 if v > 128 else 0)
    sh = ImageChops.offset(edge, *shadow).filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * strength))
    out = Image.new("RGBA", big.size, (0, 0, 0, 0))
    out.paste(Image.new("RGBA", big.size, (28, 20, 16, 255)), (0, 0), sh)
    if white:
        out.paste(Image.new("RGBA", big.size, WHITE + (255,)), (0, 0), edge)
    out.paste(rgb.convert("RGBA"), (0, 0), a)
    return out, pad


def place(canvas, layer, x, y, anchor="c", **kw):
    """Cola a camada já com acabamento de papel; (x, y) é o centro (ou o pé, anchor='b')."""
    p, pad = paper(layer, **kw)
    if anchor == "c":
        canvas.alpha_composite(p, (int(x - p.width / 2), int(y - p.height / 2)))
    else:
        canvas.alpha_composite(p, (int(x - p.width / 2), int(y - (p.height - pad))))


def cardstock(w, h, color, seed=1):
    img = Image.new("RGB", (w, h), color)
    return S.multiply(img, S.grain(w, h, seed, 0.10, 3.0)).convert("RGBA")


def torn(w, h, color, seed, rough=18, top=0):
    """Faixa de papel rasgado (borda de cima irregular)."""
    rnd = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pts, x = [(0, h)], 0
    y = top + rough
    while x <= w:
        y = min(max(top, y + rnd.uniform(-rough, rough)), top + rough * 3)
        pts.append((x, y))
        x += rnd.randint(14, 40)
    pts += [(w, h)]
    ImageDraw.Draw(im).polygon(pts, fill=color + (255,))
    return im


def hill(w, h, color, seed, amp=60, waves=2.0, phase=0.0):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pts = [(0, h)]
    for x in range(0, w + 20, 20):
        y = amp + math.sin(x / w * math.pi * waves + phase) * amp
        pts.append((x, y))
    pts.append((w, h))
    ImageDraw.Draw(im).polygon(pts, fill=color + (255,))
    return im


def strip(text, size, fg, bg, padx=0.45, pady=0.18, rot=0.0):
    """Palavra recortada numa tira de papel colorida."""
    f = F.font(F.FONT, size)
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    x0, y0, x1, y1 = tmp.textbbox((0, 0), text, font=f)
    tw, th = x1 - x0, y1 - y0
    px, py = int(size * padx), int(size * pady)
    im = Image.new("RGBA", (tw + px * 2, th + py * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], int(size * 0.12), fill=bg + (255,))
    d.text((px - x0, py - y0), text, font=f, fill=fg)
    return im.rotate(rot, resample=Image.BICUBIC, expand=True)


def title_block(words, size, palette, seed=3, gap=0.12, max_w=None):
    """Monta o nome do canal com tiras de papel, quebrando linhas se passar de max_w."""
    rnd = random.Random(seed)
    tiles = []
    for i, wd in enumerate(words):
        fg, bg = palette[i % len(palette)]
        tiles.append(strip(wd, size, fg, bg, rot=rnd.uniform(-3.5, 3.5)))
    lines, cur, cw = [], [], 0
    for t in tiles:
        if max_w and cur and cw + t.width > max_w:
            lines.append(cur)
            cur, cw = [], 0
        cur.append(t)
        cw += t.width + int(size * gap)
    lines.append(cur)
    lw = [sum(t.width for t in ln) + int(size * gap) * (len(ln) - 1) for ln in lines]
    lh = [max(t.height for t in ln) for ln in lines]
    W_, H_ = max(lw), sum(lh) + int(size * 0.05) * (len(lines) - 1)
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    y = 0
    for ln, w_, h_ in zip(lines, lw, lh):
        x = (W_ - w_) // 2
        for t in ln:
            im.alpha_composite(t, (x, y + (h_ - t.height) // 2))
            x += t.width + int(size * gap)
        y += h_ + int(size * 0.05)
    return im


# ---------------------------------------------------------------- rostos e mascotes
def face(d, cx, cy, u, expr="nervous", eye_gap=95, eye=1.0):
    for side in (-1, 1):
        ex = cx + side * eye_gap * u
        d.ellipse([ex - 46 * u * eye, cy - 56 * u * eye, ex + 46 * u * eye, cy + 56 * u * eye], fill="white", outline=INK, width=int(8 * u))
        d.ellipse([ex - 21 * u, cy - 4 * u, ex + 21 * u, cy + 38 * u], fill=INK)
        d.ellipse([ex - 13 * u, cy + 4 * u, ex - 2 * u, cy + 15 * u], fill="white")
        if expr in ("nervous", "dizzy"):
            d.line([(ex - side * 52 * u, cy - 100 * u), (ex + side * 38 * u, cy - 78 * u)], fill=INK, width=int(13 * u))
        else:  # confiante
            d.line([(ex - 46 * u, cy - 88 * u), (ex + 46 * u, cy - 92 * u)], fill=INK, width=int(13 * u))
    my = cy + 120 * u
    if expr == "confident":
        d.chord([cx - 80 * u, my - 50 * u, cx + 80 * u, my + 60 * u], 0, 180, fill=(120, 30, 40), outline=INK, width=int(8 * u))
        d.rectangle([cx - 58 * u, my + 2 * u, cx + 58 * u, my + 16 * u], fill="white")
    elif expr == "nervous":  # sorriso amarelo com dentes
        d.rounded_rectangle([cx - 78 * u, my - 22 * u, cx + 78 * u, my + 30 * u], 20 * u, fill="white", outline=INK, width=int(8 * u))
        for k in range(-2, 3):
            d.line([(cx + k * 26 * u, my - 20 * u), (cx + k * 26 * u, my + 28 * u)], fill=INK, width=int(5 * u))
    else:  # tonto: boca ondulada
        pts = [(cx + (i - 6) * 13 * u, my + math.sin(i * 1.2) * 12 * u) for i in range(13)]
        d.line(pts, fill=INK, width=int(10 * u), joint="curve")


def sweat(d, x, y, u, s=1.0):
    d.polygon([(x, y - 50 * u * s), (x - 24 * u * s, y + 6 * u * s), (x + 24 * u * s, y + 6 * u * s)], fill=(120, 200, 255))
    d.ellipse([x - 24 * u * s, y - 14 * u * s, x + 24 * u * s, y + 32 * u * s], fill=(120, 200, 255))


def mascot_bulb(size):
    """A: lâmpada confiante… com uma rachadinha e fumaça (a ideia que parecia boa)."""
    Sz = size * 2
    im = Image.new("RGBA", (Sz, Sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    u = Sz / 1000
    cx, cy, r = 500 * u, 430 * u, 270 * u
    d.polygon([(cx - 140 * u, cy + 190 * u), (cx + 140 * u, cy + 190 * u), (cx + 115 * u, cy + 320 * u), (cx - 115 * u, cy + 320 * u)], fill=(245, 200, 80))
    for i in range(4):
        y = cy + 315 * u + i * 34 * u
        w = (118 - i * 7) * u
        d.rounded_rectangle([cx - w, y, cx + w, y + 30 * u], 14 * u, fill=(160, 166, 180) if i % 2 == 0 else (126, 132, 148))
    d.ellipse([cx - 40 * u, cy + 450 * u, cx + 40 * u, cy + 492 * u], fill=(60, 62, 72))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 222, 80))
    d.ellipse([cx - r * 0.66, cy - r * 0.8, cx - r * 0.28, cy - r * 0.42], fill=(255, 248, 200))
    pts = [(cx + 120 * u, cy - r + 30 * u), (cx + 95 * u, cy - 160 * u), (cx + 140 * u, cy - 120 * u), (cx + 110 * u, cy - 75 * u)]
    d.line(pts, fill=INK, width=int(10 * u), joint="curve")
    face(d, cx, cy + 20 * u, u, "confident")
    sweat(d, cx + 245 * u, cy - 40 * u, u)
    for sx, sy, sr in [(650, 95, 30), (712, 40, 40), (790, -10, 52)]:   # fumacinha saindo da rachadura
        d.ellipse([sx * u - sr * u, sy * u - sr * u + 60 * u, sx * u + sr * u, sy * u + sr * u + 60 * u], fill=(205, 205, 212))
    return im.resize((size, size), Image.LANCZOS)


def mascot_ball(size):
    """B: bolinha de papel amassado, com curativo e tontinha (o desastre)."""
    Sz = size * 2
    im = Image.new("RGBA", (Sz, Sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    u = Sz / 1000
    cx, cy = 500 * u, 520 * u
    rnd = random.Random(4)
    pts = []
    n = 28
    for i in range(n):
        a = i / n * 2 * math.pi
        rr = (330 + rnd.uniform(-38, 30)) * u
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.94))
    d.polygon(pts, fill=(246, 242, 228))
    for _ in range(9):  # dobras
        a = rnd.uniform(0, 2 * math.pi)
        x0, y0 = cx + math.cos(a) * rnd.uniform(60, 300) * u, cy + math.sin(a) * rnd.uniform(60, 280) * u
        seg = [(x0, y0)]
        for _k in range(3):
            seg.append((seg[-1][0] + rnd.uniform(-70, 70) * u, seg[-1][1] + rnd.uniform(-70, 70) * u))
        d.line(seg, fill=(200, 194, 176), width=int(7 * u), joint="curve")
    for i in range(5):  # pauta do papel
        y = cy - 180 * u + i * 80 * u
        d.line([(cx - 260 * u, y + rnd.uniform(-8, 8) * u), (cx + 260 * u, y + rnd.uniform(-8, 8) * u)], fill=(170, 200, 230), width=int(5 * u))
    # curativo
    band = Image.new("RGBA", (int(300 * u), int(90 * u)), (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    bd.rounded_rectangle([0, 0, band.width - 1, band.height - 1], int(40 * u), fill=(240, 180, 140))
    bd.rounded_rectangle([band.width * 0.35, 8 * u, band.width * 0.65, band.height - 8 * u], int(12 * u), fill=(250, 215, 185))
    band = band.rotate(28, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(band, (int(cx + 40 * u), int(cy - 330 * u)))
    face(d, cx, cy + 10 * u, u, "dizzy")
    for k, (sx, sy) in enumerate([(230, 170), (300, 110), (380, 80)]):  # estrelinhas de tontura
        x, y, r = sx * u, sy * u, 26 * u
        star = [(x + math.cos(j * math.pi / 5 - math.pi / 2) * (r if j % 2 == 0 else r * 0.45),
                 y + math.sin(j * math.pi / 5 - math.pi / 2) * (r if j % 2 == 0 else r * 0.45)) for j in range(10)]
        d.polygon(star, fill=(255, 210, 63))
    return im.resize((size, size), Image.LANCZOS)


def mascot_note(size):
    """C: post-it de tarefa 'simples', com a ponta queimada e sorriso amarelo."""
    Sz = size * 2
    im = Image.new("RGBA", (Sz, Sz), (0, 0, 0, 0))
    u = Sz / 1000
    note = Image.new("RGBA", (int(640 * u), int(640 * u)), (0, 0, 0, 0))
    d = ImageDraw.Draw(note)
    nw = note.width
    d.rectangle([0, 0, nw, nw], fill=(255, 214, 74))
    d.rectangle([0, 0, nw, 90 * u], fill=(240, 192, 50))
    # ponta queimada (canto inferior direito)
    burn = [(nw, nw - 230 * u), (nw - 60 * u, nw - 170 * u), (nw - 110 * u, nw - 120 * u), (nw - 170 * u, nw - 70 * u), (nw - 230 * u, nw)]
    d.polygon(burn + [(nw, nw)], fill=(0, 0, 0, 0))
    d.line(burn, fill=(70, 40, 25), width=int(26 * u), joint="curve")
    d.line(burn, fill=(255, 120, 30), width=int(8 * u), joint="curve")
    # checkbox marcada
    bx, by = 70 * u, 140 * u
    d.rounded_rectangle([bx, by, bx + 80 * u, by + 80 * u], 10 * u, outline=INK, width=int(9 * u))
    d.line([(bx + 14 * u, by + 40 * u), (bx + 36 * u, by + 64 * u), (bx + 92 * u, by - 10 * u)], fill=(40, 160, 90), width=int(14 * u), joint="curve")
    d.line([(bx + 110 * u, by + 40 * u), (bx + 420 * u, by + 40 * u)], fill=INK, width=int(10 * u))
    face(d, nw / 2, 400 * u, u * 0.9, "nervous", eye_gap=110)
    note = note.rotate(-6, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(note, (int(500 * u - note.width / 2), int(540 * u - note.height / 2)))
    d2 = ImageDraw.Draw(im)
    # foguinho na ponta
    fx, fy = 735 * u, 800 * u
    for k, (c, s_) in enumerate([((255, 120, 30), 1.0), ((255, 200, 60), 0.6)]):
        r = 70 * u * s_
        d2.polygon([(fx, fy - r * 2.0), (fx - r, fy), (fx, fy + r * 0.6), (fx + r, fy)], fill=c)
    sweat(d2, 215 * u, 250 * u, u, 1.1)
    return im.resize((size, size), Image.LANCZOS)


# ---------------------------------------------------------------- elenco (bonecos do motor, em papel)
CAST = {
    "hero": dict(shirt="#f5c518", hair="bowl", hair_color="#6b3e1f", skin="#f1c27d"),
    "chef": dict(shirt="#f4f4f4", hair="short", hair_color="#222222", skin="#c68642", belt="#e74c3c", beard="#2b1d14"),
    "boss": dict(shirt="#2f5fb3", hair="spiky", hair_color="#4a3020", skin="#ffdbac", stripe="#c0392b", glasses="sun"),
    "gran": dict(shirt="#9b59b6", hair="bun", hair_color="#c9c9c9", skin="#ffd8b0", glasses="round", belt="#f5c518"),
    "girl": dict(shirt="#2ecc71", hair="long", hair_color="#c0392b", skin="#f1c27d"),
    "kid": dict(shirt="#e67e22", hair="cap", cap="#2980b9", skin="#8d5524", build="kid"),
}
POSES = [("gran", "happy", "hold", "hose", "right"), ("chef", "shock", "up", None, "right"),
         ("kid", "happy", "hold", "balloon", "right"), ("boss", "angry", "point", None, "left"),
         ("girl", "smug", "hips", None, "left"), ("hero", "wide", "hold", "cannon", "left")]


def person(i, s):
    cid, ex, po, it, fa = POSES[i]
    c = dict(id=cid, s=s, expr=ex, pose=po, face=fa)
    if it:
        c["item"] = it
    img, anc, *_ = F.render_char(CAST[cid], c, 0.5, 0.5, 0.0, 1.0, 1.0)
    bb = img.getchannel("A").getbbox()
    return img.crop(bb), (anc[0] - bb[0], anc[1] - bb[1])


def put_person(canvas, i, x, foot_y, s):
    img, anc = person(i, s)
    p, pad = paper(img, border=5, shadow=(8, 10), blur=6)
    canvas.alpha_composite(p, (int(x - anc[0] - pad), int(foot_y - anc[1] - pad)))


# ---------------------------------------------------------------- opções
OPCOES = {
    "A_parecia_boa_ideia": dict(
        en="SEEMED LIKE A GOOD IDEA", pt="PARECIA UMA BOA IDEIA",
        en_handle="@SeemedLikeAGoodIdea", pt_handle="@pareciaumaboaideia",
        mascot=mascot_bulb, bg="#2EC4B6", bg2="#1F9E93", hills=["#FFE8A3", "#F6C443"],
        pal=[((34, 28, 36), (255, 214, 74)), ((255, 255, 255), (34, 28, 36))],
        tag_en="Animated stories of ideas that went horribly wrong",
        tag_pt="Histórias animadas de ideias que deram muito errado"),
    "B_desastres_de_papel": dict(
        en="PAPER DISASTERS", pt="DESASTRES DE PAPEL",
        en_handle="@PaperDisasters", pt_handle="@desastresdepapel",
        mascot=mascot_ball, bg="#FF6B3D", bg2="#E04E22", hills=["#FFF2DA", "#FFD0B0"],
        pal=[((255, 255, 255), (34, 28, 36)), ((34, 28, 36), (255, 255, 255))],
        tag_en="Real-life chaos, cut out of paper",
        tag_pt="O caos da vida real, recortado em papel"),
    "C_era_pra_ser_simples": dict(
        en="IT WAS SUPPOSED TO BE EASY", pt="ERA PRA SER SIMPLES",
        en_handle="@SupposedToBeEasy", pt_handle="@eraprasersimples",
        mascot=mascot_note, bg="#26346B", bg2="#1A2450", hills=["#F28FB0", "#FF5D8F"],
        pal=[((34, 28, 36), (255, 214, 74)), ((255, 255, 255), (255, 93, 143))],
        tag_en="Simple plans. Terrible results. Animated.",
        tag_pt="Planos simples. Resultados péssimos. Animado."),
}


def sunburst(canvas, cx, cy, color, n=18, R=2000):
    d = ImageDraw.Draw(canvas)
    for i in range(n):
        a0 = i * 2 * math.pi / n
        d.polygon([(cx, cy), (cx + math.cos(a0) * R, cy + math.sin(a0) * R),
                   (cx + math.cos(a0 + math.pi / n) * R, cy + math.sin(a0 + math.pi / n) * R)], fill=color)


def make_avatar(o, path):
    Sz = 1080
    im = cardstock(Sz, Sz, hexc(o["bg"]), 11)
    sun = Image.new("RGBA", (Sz, Sz), (0, 0, 0, 0))
    sunburst(sun, Sz / 2, Sz / 2, hexc(o["bg2"]) + (255,))
    im.alpha_composite(sun)
    m = o["mascot"](860)
    place(im, m.crop(m.getchannel("A").getbbox()), Sz / 2, Sz / 2 + 10, border=10, shadow=(14, 18), blur=10)
    im.convert("RGB").resize((800, 800), Image.LANCZOS).save(path)


def ground(canvas, o, w, h, y, seed=1):
    c1, c2 = hexc(o["hills"][0]), hexc(o["hills"][1])
    p1, _ = paper(hill(w + 40, h - y + 120, c1, seed, amp=50, waves=2.4), border=0, white=False, shadow=(0, -8), blur=10, strength=0.35)
    canvas.alpha_composite(p1, (-20 - (p1.width - w - 40) // 2, y - 140 - (p1.height - (h - y + 120)) // 2))
    p2, _ = paper(torn(w + 40, h - y + 60, c2, seed + 1, rough=14), border=0, white=False, shadow=(0, -8), blur=10, strength=0.35)
    canvas.alpha_composite(p2, (-20 - (p2.width - w - 40) // 2, y - 20 - (p2.height - (h - y + 60)) // 2))


def make_banner(o, path):
    Wb, Hb = 2560, 1440
    im = cardstock(Wb, Hb, hexc(o["bg"]), 21)
    sun = Image.new("RGBA", (Wb, Hb), (0, 0, 0, 0))
    sunburst(sun, Wb / 2, Hb / 2, hexc(o["bg2"]) + (255,), n=24, R=3000)
    im.alpha_composite(sun)
    ground(im, o, Wb, Hb, 1130, 5)
    for i, x in enumerate([260, 500, 730]):
        put_person(im, i, x, 1380, 0.55)
    for i, x in zip((3, 4, 5), [1830, 2070, 2310]):
        put_person(im, i, x, 1380, 0.55)
    # área segura (todas as telas): 1546 x 423 no centro
    # tudo que importa cabe em 1546 x 423 (com folga para a sombra e a borda do papel)
    SAFE_W, SAFE_H = 1480, 370
    m = o["mascot"](360)
    m = m.crop(m.getchannel("A").getbbox())
    if m.height > SAFE_H:
        m = m.resize((int(m.width * SAFE_H / m.height), SAFE_H), Image.LANCZOS)
    gap = 40
    avail = SAFE_W - m.width - gap
    best = None
    for mw in range(700, 2600, 50):      # escolhe a quebra de linha que deixa o título maior
        t = title_block(o["en"].split(), 118, o["pal"], max_w=mw)
        k = min(avail / t.width, SAFE_H / t.height, 1.25)
        if best is None or k > best[0]:
            best = (k, t)
    k, t = best
    t = t.resize((int(t.width * k), int(t.height * k)), Image.LANCZOS)
    total = m.width + gap + t.width
    x0 = (Wb - total) / 2
    place(im, m, x0 + m.width / 2, Hb / 2, border=8)
    place(im, t, x0 + m.width + gap + t.width / 2, Hb / 2, border=7)
    sub = strip(o["tag_en"], 44, WHITE, INK, padx=0.5, pady=0.3)   # só aparece no computador e na TV
    place(im, sub, Wb / 2, Hb / 2 + SAFE_H / 2 + 75, border=5)
    im.convert("RGB").save(path)


def make_cover(o, path):
    Wc, Hc = 1080, 1920
    im = cardstock(Wc, Hc, hexc(o["bg"]), 31)
    sun = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0))
    sunburst(sun, Wc / 2, 620, hexc(o["bg2"]) + (255,), n=20)
    im.alpha_composite(sun)
    m = o["mascot"](640)
    place(im, m.crop(m.getchannel("A").getbbox()), Wc / 2, 560, border=10, shadow=(14, 18), blur=10)
    t = title_block(o["pt"].split(), 112, o["pal"], max_w=900, seed=8)
    place(im, t, Wc / 2, 1060, border=8)
    sub = strip(o["tag_pt"], 40, WHITE, INK, padx=0.45, pady=0.3)
    if sub.width > 980:
        sub = sub.resize((980, int(sub.height * 980 / sub.width)), Image.LANCZOS)
    place(im, sub, Wc / 2, 1060 + t.height / 2 + 70, border=5)
    ground(im, o, Wc, Hc, 1560, 9)
    for i, x in zip((1, 2, 4), [210, 540, 870]):
        put_person(im, i, x, 1860, 0.62)
    im.convert("RGB").save(path)


def comparison():
    cols = []
    for key, o in OPCOES.items():
        d = OUT / key
        av = Image.open(d / "avatar.png").resize((360, 360))
        mask = Image.new("L", (360, 360), 0)
        ImageDraw.Draw(mask).ellipse([0, 0, 359, 359], fill=255)
        ban = Image.open(d / "banner_youtube.png").resize((720, 405))
        cov = Image.open(d / "capa_pt.png").resize((405, 720))
        col = Image.new("RGB", (760, 1640), (240, 236, 226))
        dd = ImageDraw.Draw(col)
        dd.text((20, 14), key.split("_")[0] + ")", font=F.font(F.FONT, 54), fill=INK)
        col.paste(av, (200, 90), mask)
        col.paste(ban, (20, 470))
        col.paste(cov, (177, 900))
        cols.append(col)
    out = Image.new("RGB", (760 * len(cols), 1640), (240, 236, 226))
    for i, c in enumerate(cols):
        out.paste(c, (i * 760, 0))
    out.save(OUT / "comparacao.png")


if __name__ == "__main__":
    for key, o in OPCOES.items():
        d = OUT / key
        d.mkdir(exist_ok=True)
        make_avatar(o, d / "avatar.png")
        make_banner(o, d / "banner_youtube.png")
        make_cover(o, d / "capa_pt.png")
        print("ok", key)
    comparison()
