"""Estilos visuais do motor v2. Escolha com `"style"` no series.json (ou SF_STYLE=...).

- flat     : vetor chapado (o visual antigo)
- caderno  : rabisco de caneta em folha pautada, traço que "ferve" e cores de marca-texto
- cartoon  : contorno preto grosso, cores saturadas, cara de desenho animado de TV
- papel    : PADRÃO. Recorte de papel com textura, borda branca, sombra e movimento de stop-motion

Os ganchos são chamados pelo factory2: bg_variants (uma vez por cenário), char (cada boneco,
cada frame), frame (cena pronta, antes de legenda e textos) e qtime (tempo da cena).
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps

W, H = 1080, 1920
BOIL_FPS = 8          # quantas vezes por segundo o traço "ferve" (caderno)
STOP_FPS = 12         # quadros por segundo do stop-motion (papel)
CREAM = (250, 246, 234)
INK = (34, 38, 66)


def current():
    return os.environ.get("SF_STYLE", "papel")


# ---------------------------------------------------------------- utilidades
_tex = {}


def grain(w, h, seed=1, amount=0.06, blur=1.0):
    """Textura de papel: campo multiplicativo em torno de 1 (L)."""
    key = (w, h, seed, amount, blur)
    if key not in _tex:
        rng = np.random.default_rng(seed)
        n = rng.normal(0, 1, (h // 2 + 1, w // 2 + 1)).astype(np.float32)
        img = Image.fromarray(np.uint8(np.clip(128 + n * 40, 0, 255))).resize((w, h), Image.BILINEAR)
        img = img.filter(ImageFilter.GaussianBlur(blur))
        a = (np.asarray(img, np.float32) - 128) / 128
        fib = rng.normal(0, 1, (h, 1)).astype(np.float32) * 0.08     # fibras horizontais (leves)
        _tex[key] = Image.fromarray(np.uint8(np.clip(255 * (1 - amount * 0.5 + amount * (a + fib) * 0.5), 0, 255)))
    return _tex[key]


def multiply(img, tex):
    rgb = img.convert("RGB")
    t = Image.merge("RGB", (tex, tex, tex))
    out = ImageChops.multiply(rgb, t)
    if img.mode == "RGBA":
        out = out.convert("RGBA")
        out.putalpha(img.getchannel("A"))
    return out


def edges(rgb, thresh=18, grow=3):
    """Máscara das bordas entre áreas de cor (o desenho é chapado, então fica limpo)."""
    e = rgb.convert("L").filter(ImageFilter.FIND_EDGES)
    m = e.point(lambda v: 255 if v > thresh else 0)
    if grow > 1:
        m = m.filter(ImageFilter.MaxFilter(grow))
    return m


def ring(alpha, r, thr=24):
    """Anel em volta da silhueta (contorno externo) com espessura ~r px."""
    big = alpha.filter(ImageFilter.GaussianBlur(r)).point(lambda v: 255 if v > thr else 0)
    return big


def warp(mask, seed, amp=2.2, cell=48):
    """Desloca a máscara com um campo suave aleatório: o tremido de traço feito à mão."""
    w, h = mask.size
    rng = np.random.default_rng(seed)
    gw, gh = w // cell + 2, h // cell + 2
    dx = Image.fromarray(np.uint8(128 + rng.uniform(-127, 127, (gh, gw)))).resize((w, h), Image.BICUBIC)
    dy = Image.fromarray(np.uint8(128 + rng.uniform(-127, 127, (gh, gw)))).resize((w, h), Image.BICUBIC)
    dx = ((np.asarray(dx, np.float32) - 128) / 128 * amp).astype(np.int32)
    dy = ((np.asarray(dy, np.float32) - 128) / 128 * amp).astype(np.int32)
    yy, xx = np.mgrid[0:h, 0:w]
    src = np.asarray(mask)
    out = src[np.clip(yy + dy, 0, h - 1), np.clip(xx + dx, 0, w - 1)]
    return Image.fromarray(out)


def lighten(rgb, k):
    return Image.blend(rgb, Image.new("RGB", rgb.size, CREAM), k)


def ruled_paper(w, h, s=1.0):
    img = Image.new("RGB", (w, h), CREAM)
    d = ImageDraw.Draw(img)
    step = int(62 * s)
    for y in range(int(150 * s), h, step):
        d.line([(0, y), (w, y)], fill=(178, 205, 232), width=max(1, int(2 * s)))
    d.line([(int(120 * s), 0), (int(120 * s), h)], fill=(236, 150, 150), width=max(1, int(3 * s)))
    return multiply(img, grain(w, h, 7, 0.08, 1.4))


# ---------------------------------------------------------------- cenários
def bg_variants(bg):
    """Devolve a lista de imagens do cenário (mais de uma = traço que ferve) ou None (flat)."""
    st = current()
    img = bg.img.convert("RGB")
    w, h = img.size
    s = w / W
    if st == "caderno":
        fill = lighten(ImageEnhance.Color(ImageOps.posterize(img, 3)).enhance(1.3), 0.68)
        if bg.mood == "night":
            fill = Image.blend(fill, Image.new("RGB", fill.size, (150, 160, 215)), 0.30)
        fill = ImageOps.autocontrast(fill, cutoff=0.5)
        fill = lighten(fill, 0.25)
        base = ImageChops.multiply(ruled_paper(w, h, s), fill)
        e = edges(img, 14, 3)
        out = []
        for k in range(3):
            m = warp(e.filter(ImageFilter.MaxFilter(3)), 100 + k, amp=2.6 * s)
            v = base.copy()
            v.paste(Image.new("RGB", (w, h), INK), (0, 0), m)
            out.append(v.convert("RGBA"))
        return out
    if st == "cartoon":
        v = ImageEnhance.Color(img).enhance(1.45)
        v = ImageEnhance.Contrast(v).enhance(1.08)
        e = edges(img, 22, 5)
        v.paste(Image.new("RGB", (w, h), (22, 18, 28)), (0, 0), e)
        return [v.convert("RGBA")]
    if st == "papel":
        v = ImageOps.posterize(img, 4)
        v = ImageEnhance.Color(v).enhance(1.05)
        e = edges(img, 14, 3)
        sh = ImageChops.offset(e, int(7 * s), int(10 * s)).filter(ImageFilter.GaussianBlur(5 * s))
        v = Image.composite(Image.new("RGB", (w, h), (40, 30, 25)), v, sh.point(lambda a: int(a * 0.45)))
        hl = ImageChops.offset(e, int(-2 * s), int(-2 * s)).filter(ImageFilter.GaussianBlur(1.5 * s))
        v = Image.composite(Image.new("RGB", (w, h), (255, 250, 240)), v, hl.point(lambda a: int(a * 0.35)))
        v = multiply(v, grain(w, h, 3, 0.12, 3.0))
        return [v.convert("RGBA")]
    return None


# ---------------------------------------------------------------- personagens
def char(layer, cid, t):
    """Recebe a camada RGBA de um boneco e devolve a camada estilizada (mesmo tamanho)."""
    st = current()
    if st == "flat":
        return layer
    a = layer.getchannel("A")
    rgb = layer.convert("RGB")
    w, h = layer.size
    if st == "caderno":
        boil = int(t * BOIL_FPS) % 4
        seed = (sum(map(ord, cid)) * 31 + boil) % 10000
        fill = ImageEnhance.Color(lighten(rgb, 0.08)).enhance(1.35)
        fill = multiply(fill, grain(w, h, 9, 0.06, 2.5))
        # o preenchimento "escapa" um pouco do contorno, como marca-texto
        fa = ImageChops.offset(a, 4, 3)
        out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        out.paste(fill, (0, 0), fa)
        ink = ImageChops.lighter(ImageChops.subtract(ring(a, 5), a.point(lambda v: 255 if v > 200 else 0)),
                                 ImageChops.multiply(edges(rgb, 26, 3), a))
        ink = warp(ink.filter(ImageFilter.MaxFilter(3)), seed, amp=2.4, cell=36)
        out.paste(Image.new("RGBA", (w, h), INK + (255,)), (0, 0), ink)
        return out
    if st == "cartoon":
        v = ImageEnhance.Color(rgb).enhance(1.4)
        v = ImageEnhance.Contrast(v).enhance(1.1)
        out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        out.paste(Image.new("RGBA", (w, h), (18, 14, 24, 255)), (0, 0), ring(a, 6))
        inner = ImageChops.multiply(edges(rgb, 40, 3), a)
        v.paste(Image.new("RGB", (w, h), (18, 14, 24)), (0, 0), inner)
        out.paste(v, (0, 0), a)
        return out
    if st == "papel":
        k = int(t * STOP_FPS)
        rnd = random.Random(f"{cid}{k}")
        v = ImageEnhance.Color(ImageOps.posterize(rgb, 4)).enhance(1.2)
        v = multiply(v, grain(w, h, 5, 0.12, 2.5))
        border = ring(a, 5)
        shadow = ImageChops.offset(border, 10, 14).filter(ImageFilter.GaussianBlur(6)).point(lambda x: int(x * 0.5))
        out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        out.paste(Image.new("RGBA", (w, h), (30, 22, 18, 255)), (0, 0), shadow)
        out.paste(Image.new("RGBA", (w, h), (252, 249, 240, 255)), (0, 0), border)
        out.paste(v, (0, 0), a)
        ang = rnd.uniform(-1.2, 1.2)
        return out.rotate(ang, resample=Image.BICUBIC, center=(w / 2, h * 0.9))
    return layer


# ---------------------------------------------------------------- frame inteiro
def frame(img, t):
    st = current()
    if st == "caderno":
        return multiply(img, grain(W, H, 11, 0.05, 0.8))
    if st == "papel":
        k = int(t * STOP_FPS)
        rnd = random.Random(k)
        dx, dy = rnd.randint(-2, 2), rnd.randint(-2, 2)     # câmera de stop-motion
        img = ImageChops.offset(img, dx, dy)
        warm = Image.new("RGBA", (W, H), (255, 214, 160, 12))
        img.alpha_composite(warm)
        return img
    return img


def qtime(t):
    """Tempo usado para desenhar a cena (o papel anda em 12 quadros por segundo)."""
    if current() == "papel":
        return math.floor(t * STOP_FPS) / STOP_FPS
    return t


def boil_index(t):
    return int(t * BOIL_FPS)
