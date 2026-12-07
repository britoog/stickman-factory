"""Stickman factory: renders one part of a series into a vertical video.

Usage: python3 factory.py series/water-war 1 [--fps 30] [--preview]

Pipeline: narration (Kokoro, CPU) -> per-word timing -> frame rendering (PIL:
AI background + code-drawn stickmen + effects + camera + captions) -> ffmpeg.
"""
import argparse, json, math, pathlib, random, subprocess, sys

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
ROOT = pathlib.Path(__file__).parent
FONT = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
OUTLINE = (20, 20, 20, 255)
SS = 2  # supersampling for characters


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


# ---------------------------------------------------------------- narration
def narrate(series, part, workdir):
    from kokoro_onnx import Kokoro
    k = Kokoro(str(ROOT / "models/kokoro-v1.0.onnx"), str(ROOT / "models/voices-v1.0.bin"))
    sr = 24000
    chunks, timeline, t = [], [], 0.0
    gap = np.zeros(int(0.26 * sr), dtype=np.float32)
    lead = np.zeros(int(0.15 * sr), dtype=np.float32)
    chunks.append(lead); t += len(lead) / sr
    for sc in part["scenes"]:
        audio, sr = k.create(sc["text"], voice=series["voice"], speed=series["speed"], lang="en-us")
        audio = audio.astype(np.float32)
        # trim silence to find real speech span
        env = np.abs(audio) > 0.02
        idx = np.nonzero(env)[0]
        s0, s1 = (idx[0], idx[-1]) if len(idx) else (0, len(audio))
        start = t
        sp0, sp1 = start + s0 / sr, start + s1 / sr
        words = sc["text"].split()
        weights = [len(w.strip(".,!?")) + 2 + (3 if w[-1] in ".,!?" else 0) for w in words]
        tot = sum(weights)
        acc, wt = 0.0, []
        for w, wgt in zip(words, weights):
            ws = sp0 + (sp1 - sp0) * acc / tot
            acc += wgt
            wt.append((w, ws, sp0 + (sp1 - sp0) * acc / tot))
        chunks += [audio, gap]
        t += (len(audio) + len(gap)) / sr
        timeline.append({"scene": sc, "start": start, "end": t, "words": wt})
    voice = np.concatenate(chunks)
    voice = voice / max(1e-6, np.abs(voice).max()) * 0.9
    wav = workdir / f"part{part['part']}_voice.wav"
    sf.write(wav, voice, sr)
    return timeline, wav, t


# ---------------------------------------------------------------- characters
def _line(d, a, b, w):
    d.line([a, b], fill=OUTLINE, width=int(w))
    r = w / 2
    for p in (a, b):
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=OUTLINE)


def _limb(origin, length, ang_deg):
    a = math.radians(ang_deg)
    return (origin[0] + math.sin(a) * length, origin[1] + math.cos(a) * length)


def draw_item(d, item, hand, s, t, anim):
    """Draws a held item at hand (facing right). Returns nozzle tip."""
    x, y = hand
    if item == "pistol":
        d.rounded_rectangle([x - 10 * s, y - 22 * s, x + 70 * s, y + 2 * s], 8 * s, fill="#ff7a1a", outline=OUTLINE, width=int(5 * s))
        d.rectangle([x - 4 * s, y, x + 14 * s, y + 34 * s], fill="#ff7a1a", outline=OUTLINE, width=int(5 * s))
        d.ellipse([x + 15 * s, y - 50 * s, x + 50 * s, y - 18 * s], fill="#2d9cff", outline=OUTLINE, width=int(5 * s))
        return (x + 72 * s, y - 10 * s)
    if item == "cannon":
        pump = math.sin(t * 12) * 18 * s if anim == "pump" else 0
        d.rounded_rectangle([x - 60 * s, y - 40 * s, x + 150 * s, y + 10 * s], 14 * s, fill="#1f6fff", outline=OUTLINE, width=int(6 * s))
        d.rounded_rectangle([x + 150 * s, y - 30 * s, x + 185 * s, y], 6 * s, fill="#ffcc00", outline=OUTLINE, width=int(5 * s))
        d.ellipse([x - 70 * s, y - 110 * s, x + 30 * s, y - 30 * s], fill="#7fd3ff", outline=OUTLINE, width=int(6 * s))
        d.rounded_rectangle([x + 20 * s + pump, y + 8 * s, x + 110 * s + pump, y + 32 * s], 8 * s, fill="#ff7a1a", outline=OUTLINE, width=int(5 * s))
        return (x + 187 * s, y - 15 * s)
    if item == "hose":
        d.line([x, y, x + 40 * s, y + 60 * s, x + 20 * s, y + 160 * s], fill="#1e9e3a", width=int(16 * s), joint="curve")
        d.rounded_rectangle([x - 8 * s, y - 18 * s, x + 60 * s, y + 8 * s], 6 * s, fill="#ffd400", outline=OUTLINE, width=int(5 * s))
        return (x + 62 * s, y - 5 * s)
    if item == "balloon":
        d.ellipse([x - 10 * s, y - 80 * s, x + 60 * s, y], fill="#ff4fa3", outline=OUTLINE, width=int(5 * s))
        return (x + 25 * s, y - 40 * s)
    if item == "bucket":
        d.polygon([(x - 20 * s, y - 70 * s), (x + 80 * s, y - 70 * s), (x + 65 * s, y + 20 * s), (x - 5 * s, y + 20 * s)], fill="#b0b8c0", outline=OUTLINE)
        d.ellipse([x - 20 * s, y - 82 * s, x + 80 * s, y - 58 * s], fill="#4fb3ff", outline=OUTLINE, width=int(5 * s))
        return (x + 30 * s, y - 70 * s)
    return hand


def render_char(spec, c, t, scene_t):
    """Returns (RGBA layer, anchor feet (x,y) in layer, item tip in layer)."""
    s = c.get("s", 1.0) * SS
    lw, lh = int(560 * s), int(820 * s)
    img = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fx, fy = lw / 2 - 40 * s, lh - 30 * s
    anim = c.get("anim", "idle")
    phase = hash(c["id"]) % 100 / 17.0
    lw_ = 11 * s

    bob = math.sin((t + phase) * 2 * math.pi * 1.1) * 5 * s
    leg_a = 10
    swing = 0
    if anim == "walk":
        swing = math.sin(t * 2 * math.pi * 2.0) * 28
        bob = -abs(math.sin(t * 2 * math.pi * 2.0)) * 12 * s
    hip = (fx, fy - 165 * s + bob)
    _line(d, hip, _limb(hip, 168 * s, leg_a + swing), lw_)
    _line(d, hip, _limb(hip, 168 * s, -leg_a - swing), lw_)

    torso_top = hip[1] - 150 * s
    shirt = spec.get("shirt", "#f5c518")
    sh_l, sh_r = (fx - 52 * s, torso_top + 22 * s), (fx + 52 * s, torso_top + 22 * s)

    pose = c.get("pose", "down")
    sway = math.sin((t + phase) * 2 * math.pi * 0.9) * 6
    if pose == "up":
        wob = math.sin(t * 14) * 10 if anim == "shake" else sway
        ra, la = 160 + wob, -160 - wob
    elif pose == "hold":
        ra, la = 90 + sway * 0.3, 50 + sway * 0.3
    elif pose == "point":
        ra, la = 120, -15
    else:
        ra, la = 20 + sway, -20 - sway
    hand_r = _limb(sh_r, 135 * s, ra)
    hand_l = _limb(sh_l, 130 * s, la) if pose != "hold" else _limb(sh_r, 95 * s, la)

    # back arm first (for hold pose), then torso, then front arm
    _line(d, sh_l if pose != "hold" else sh_r, hand_l, lw_)
    d.rounded_rectangle([fx - 58 * s, torso_top, fx + 58 * s, hip[1] + 18 * s], 26 * s, fill=shirt, outline=OUTLINE, width=int(7 * s))
    tip = None
    item = c.get("item")
    _line(d, sh_r, hand_r, lw_)
    if item:
        tip = draw_item(d, item, hand_r, s, t, anim)

    # head
    hr = 118 * s
    hc = (fx + 6 * s, torso_top - hr * 0.78)
    hair, hcol = spec.get("hair", "none"), spec.get("hair_color", "#333")
    if hair == "bun":
        d.ellipse([hc[0] - 55 * s, hc[1] - hr - 60 * s, hc[0] + 25 * s, hc[1] - hr + 20 * s], fill=hcol, outline=OUTLINE, width=int(6 * s))
    d.ellipse([hc[0] - hr, hc[1] - hr, hc[0] + hr, hc[1] + hr], fill="white", outline=OUTLINE, width=int(7 * s))
    if hair == "bowl":
        d.chord([hc[0] - hr, hc[1] - hr, hc[0] + hr, hc[1] + hr * 0.55], 180, 360, fill=hcol, outline=OUTLINE, width=int(6 * s))
    elif hair == "spiky":
        pts = []
        for i in range(9):
            a = math.pi + i * math.pi / 8
            r = hr * (1.22 if i % 2 else 0.92)
            pts.append((hc[0] + math.cos(a) * r, hc[1] - 25 * s + math.sin(a) * r))
        d.polygon(pts, fill=hcol, outline=OUTLINE)
    elif hair == "bun":
        d.chord([hc[0] - hr, hc[1] - hr, hc[0] + hr, hc[1] + hr * 0.3], 190, 350, fill=hcol, outline=OUTLINE, width=int(6 * s))

    # face
    expr = c.get("expr", "normal")
    blink = ((t + phase) % 3.3) < 0.12
    ey = hc[1] + 5 * s
    exs = (hc[0] - 10 * s, hc[0] + 62 * s)
    er = (30 if expr in ("wide", "shock") else 24) * s
    if spec.get("glasses") == "sun":
        for ex in exs:
            d.rounded_rectangle([ex - 34 * s, ey - 22 * s, ex + 34 * s, ey + 24 * s], 12 * s, fill=OUTLINE)
        d.line([exs[0] + 30 * s, ey - 6 * s, exs[1] - 30 * s, ey - 6 * s], fill=OUTLINE, width=int(7 * s))
    elif expr == "happy":
        for ex in exs:
            d.arc([ex - 22 * s, ey - 14 * s, ex + 22 * s, ey + 26 * s], 200, 340, fill=OUTLINE, width=int(7 * s))
    else:
        for ex in exs:
            if blink:
                d.line([ex - er, ey, ex + er, ey], fill=OUTLINE, width=int(6 * s))
                continue
            d.ellipse([ex - er, ey - er, ex + er, ey + er], fill="white", outline=OUTLINE, width=int(5 * s))
            pr = 10 * s
            px = ex + 6 * s
            d.ellipse([px - pr, ey - pr, px + pr, ey + pr], fill=OUTLINE)
            if expr == "smug":
                d.chord([ex - er, ey - er, ex + er, ey + er], 180, 360, fill="white", outline=OUTLINE, width=int(5 * s))
                d.line([ex - er, ey, ex + er, ey], fill=OUTLINE, width=int(6 * s))
    if expr in ("angry",):
        d.line([exs[0] - 30 * s, ey - 46 * s, exs[0] + 22 * s, ey - 28 * s], fill=OUTLINE, width=int(9 * s))
        d.line([exs[1] - 22 * s, ey - 28 * s, exs[1] + 30 * s, ey - 46 * s], fill=OUTLINE, width=int(9 * s))
    if expr == "sad":
        d.line([exs[0] - 26 * s, ey - 32 * s, exs[0] + 22 * s, ey - 46 * s], fill=OUTLINE, width=int(8 * s))
        d.line([exs[1] - 22 * s, ey - 46 * s, exs[1] + 26 * s, ey - 32 * s], fill=OUTLINE, width=int(8 * s))
    mx, my = hc[0] + 26 * s, hc[1] + 62 * s
    if expr == "shock":
        d.ellipse([mx - 16 * s, my - 18 * s, mx + 16 * s, my + 22 * s], fill=OUTLINE)
    elif expr == "happy":
        d.chord([mx - 34 * s, my - 22 * s, mx + 34 * s, my + 26 * s], 0, 180, fill=OUTLINE)
    elif expr == "smug":
        d.arc([mx - 30 * s, my - 30 * s, mx + 34 * s, my + 8 * s], 20, 120, fill=OUTLINE, width=int(7 * s))
    elif expr in ("sad", "angry"):
        d.arc([mx - 24 * s, my - 2 * s, mx + 24 * s, my + 30 * s], 200, 340, fill=OUTLINE, width=int(7 * s))
    elif expr == "wide":
        d.line([mx - 14 * s, my + 4 * s, mx + 14 * s, my + 4 * s], fill=OUTLINE, width=int(7 * s))
    else:
        d.arc([mx - 22 * s, my - 18 * s, mx + 22 * s, my + 10 * s], 30, 150, fill=OUTLINE, width=int(7 * s))

    if c.get("sweat"):
        sx, sy = hc[0] - hr * 0.75, hc[1] - hr * 0.35 + (t * 60 * s) % (30 * s)
        d.polygon([(sx, sy - 26 * s), (sx - 14 * s, sy + 6 * s), (sx + 14 * s, sy + 6 * s)], fill="#7fd3ff")
        d.ellipse([sx - 14 * s, sy - 6 * s, sx + 14 * s, sy + 20 * s], fill="#7fd3ff", outline=OUTLINE, width=int(3 * s))
    if c.get("wet"):
        rnd = random.Random(c["id"])
        for _ in range(14):
            px = fx + rnd.uniform(-130, 150) * s
            py = rnd.uniform(hc[1] - hr, hip[1] + 120 * s) + (t * 160 * s + rnd.uniform(0, 300) * s) % (80 * s)
            d.ellipse([px - 7 * s, py - 10 * s, px + 7 * s, py + 10 * s], fill=(110, 200, 255, 220))

    img = img.resize((lw // SS, lh // SS), Image.LANCZOS)
    anchor = (fx / SS, fy / SS)
    tip = (tip[0] / SS, tip[1] / SS) if tip else None
    if c.get("face", "right") == "left":
        img = img.transpose(Image.FLIP_LEFT_RIGHT)
        anchor = (img.width - anchor[0], anchor[1])
        tip = (img.width - tip[0], tip[1]) if tip else None
    return img, anchor, tip


# ---------------------------------------------------------------- effects
def droplet(d, x, y, r, a=230):
    d.ellipse([x - r, y - r, x + r, y + r], fill=(120, 205, 255, a), outline=(30, 90, 160, a), width=2)


def fx_spray(d, p0, p1, t):
    if not p0 or not p1:
        return
    for i in range(28):
        u = ((t * 1.8) + i / 28) % 1.0
        x = lerp(p0[0], p1[0], u)
        y = lerp(p0[1], p1[1], u) - math.sin(u * math.pi) * 120
        droplet(d, x + random.uniform(-6, 6), y + random.uniform(-6, 6), 9 + 5 * (1 - u))
    if t > 0.25:
        for k in range(10):
            ang = random.uniform(-math.pi, 0)
            r = random.uniform(10, 60)
            droplet(d, p1[0] + math.cos(ang) * r, p1[1] + math.sin(ang) * r, 6)


def fx_dud(d, p0, t):
    if not p0:
        return
    for i in range(3):
        u = ((t * 0.9) + i / 3) % 1.0
        droplet(d, p0[0] + 4, p0[1] + u * 140, 7, int(255 * (1 - u)))


def fx_sprinklers(d, t):
    for k, (sx, sy) in enumerate([(120, 1700), (540, 1760), (960, 1700), (330, 1580), (760, 1580)]):
        ang0 = math.sin(t * 2.2 + k) * 1.0
        for i in range(22):
            u = ((t * 1.4) + i / 22) % 1.0
            dirx = math.sin(ang0)
            x = sx + dirx * u * 600
            y = sy - math.sin(u * math.pi) * 700 * (0.8 + 0.2 * math.cos(k))
            droplet(d, x, y, 8 + 4 * u, int(240 * (1 - u * 0.5)))


def draw_bigtext(img, text, color, size, t):
    pop = min(1.0, t / 0.12)
    size = int(size * (0.6 + 0.4 * ease(pop)) * (1 + 0.05 * math.sin(t * 6)))
    font = ImageFont.truetype(FONT, size)
    d = ImageDraw.Draw(img)
    bb = d.textbbox((0, 0), text, font=font, stroke_width=max(6, size // 12))
    tw = bb[2] - bb[0]
    if tw > W - 80:
        return draw_bigtext(img, text, color, int(size * (W - 80) / tw), t)
    d.text(((W - tw) / 2, 400 - (bb[3] - bb[1]) / 2), text, font=font, fill=color,
           stroke_width=max(6, size // 12), stroke_fill=(15, 15, 15))


def draw_caption(img, word, t_in):
    size = 104
    scale = 0.85 + 0.15 * ease(t_in / 0.08)
    font = ImageFont.truetype(FONT, int(size * scale))
    d = ImageDraw.Draw(img)
    bb = d.textbbox((0, 0), word, font=font, stroke_width=10)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    d.text(((W - tw) / 2, 740 - th / 2), word, font=font, fill="white", stroke_width=10, stroke_fill=(10, 10, 10))


def draw_badge(img, part, total):
    font = ImageFont.truetype(FONT, 46)
    d = ImageDraw.Draw(img)
    text = f"PART {part}/{total}"
    bb = d.textbbox((0, 0), text, font=font)
    x, y = 60, 150
    d.rounded_rectangle([x, y, x + bb[2] + 44, y + bb[3] + 30], 22, fill=(255, 212, 0, 255), outline=(15, 15, 15), width=5)
    d.text((x + 22, y + 12), text, font=font, fill=(15, 15, 15))


# ---------------------------------------------------------------- backgrounds
_bg_cache = {}


def load_bg(series_dir, name):
    if name not in _bg_cache:
        path = series_dir / "bg" / f"{name}.jpg"
        if not path.exists():
            print(f"WARN: bg '{name}' missing, using 'yard'", flush=True)
            path = series_dir / "bg" / "yard.jpg"
        im = Image.open(path).convert("RGB")
        if (series_dir / "bg" / ".watermarked").exists():
            im = im.crop((0, 0, im.width, im.height - 48))  # remove watermark strip
        r = max(W / im.width, H / im.height)
        im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
        left, top = (im.width - W) // 2, (im.height - H) // 2
        im = im.crop((left, top, left + W, top + H))
        _bg_cache[name] = im.filter(ImageFilter.UnsharpMask(2, 60, 2)).convert("RGBA")
    return _bg_cache[name]


# ---------------------------------------------------------------- render
def render(series_dir, part_no, fps, preview):
    series = json.loads((series_dir / "series.json").read_text())
    part = next(p for p in series["parts"] if p["part"] == part_no)
    total = len(series["parts"])
    workdir = series_dir / "out"
    workdir.mkdir(exist_ok=True)
    print("narrating...", flush=True)
    timeline, wav, dur = narrate(series, part, workdir)
    print(f"duration {dur:.1f}s", flush=True)
    out = workdir / f"part{part_no}{'_preview' if preview else ''}.mp4"
    ff = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps),
        "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    nframes = int(dur * fps)
    seg_i = 0
    for f in range(nframes):
        if preview and f % fps:
            continue
        t = f / fps
        while seg_i < len(timeline) - 1 and t >= timeline[seg_i]["end"]:
            seg_i += 1
        seg = timeline[seg_i]
        sc = seg["scene"]
        st = t - seg["start"]
        sd = seg["end"] - seg["start"]
        u = st / sd
        frame = load_bg(series_dir, sc["bg"]).copy()
        tips, anchors = {}, {}
        for c in sorted(sc.get("chars", []), key=lambda c: c.get("s", 1)):
            spec = series["characters"][c["id"]]
            layer, anc, tip = render_char(spec, c, t, st)
            x = c["x"]
            if c.get("anim") == "walk":
                x = lerp(c["x"], c.get("to", c["x"]), ease(u))
            gx, gy = x * W, c["y"] * H
            if c.get("anim") == "shake":
                gx += math.sin(t * 50) * 6
            # contact shadow
            sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            sw = 120 * c.get("s", 1)
            ImageDraw.Draw(sh).ellipse([gx - sw, gy - 18 * c.get("s", 1), gx + sw, gy + 18 * c.get("s", 1)], fill=(0, 0, 0, 70))
            frame.alpha_composite(sh)
            ox, oy = int(gx - anc[0]), int(gy - anc[1])
            frame.alpha_composite(layer, (max(0, ox), max(0, oy)), (max(0, -ox), max(0, -oy)))
            if tip:
                tips[c["id"]] = (ox + tip[0], oy + tip[1])
            anchors[c["id"]] = (gx, gy - 330 * c.get("s", 1))
        fxl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        fd = ImageDraw.Draw(fxl)
        random.seed(f)
        big = None
        for e in sc.get("fx", []):
            if u < e.get("start", 0):
                continue
            et = st - e.get("start", 0) * sd
            if e["type"] == "spray":
                fx_spray(fd, tips.get(e["from"]), anchors.get(e["to"]), et)
            elif e["type"] == "dud":
                fx_dud(fd, tips.get(e["from"]), et)
            elif e["type"] == "sprinklers":
                fx_sprinklers(fd, et)
            elif e["type"] == "box":
                bx, by, bs = e.get("x", 0.35) * W, e.get("y", 0.88) * H, e.get("s", 1.0)
                fd.polygon([(bx - 170 * bs, by), (bx + 170 * bs, by), (bx + 170 * bs, by - 230 * bs), (bx - 170 * bs, by - 230 * bs)], fill="#c8955a", outline=OUTLINE)
                fd.polygon([(bx - 170 * bs, by - 230 * bs), (bx + 170 * bs, by - 230 * bs), (bx + 120 * bs, by - 300 * bs), (bx - 120 * bs, by - 300 * bs)], fill="#dcae78", outline=OUTLINE)
                fd.rectangle([bx - 25 * bs, by - 300 * bs, bx + 25 * bs, by], fill="#e8d3a8")
                fd.text((bx - 120 * bs, by - 150 * bs), "MEGA SOAKER 9000", fill=OUTLINE, font=ImageFont.truetype(FONT, int(26 * bs)))
            elif e["type"] == "bigtext":
                big = (e, et)
        frame.alpha_composite(fxl)
        # camera
        cam = sc.get("cam", {})
        ce = ease(u)
        z = lerp(*cam.get("z", [1, 1]), ce)
        cx = lerp(*cam.get("x", [0.5, 0.5]), ce) * W
        cy = lerp(*cam.get("y", [0.5, 0.5]), ce) * H
        cw, chh = W / z, H / z
        x0 = min(max(cx - cw / 2, 0), W - cw)
        y0 = min(max(cy - chh / 2, 0), H - chh)
        frame = frame.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + chh))
        if big:
            e, et = big
            draw_bigtext(frame, e["text"], e.get("color", "white"), e.get("size", 150), et)
        draw_badge(frame, part_no, total)
        for w, ws, we in seg["words"]:
            if ws <= t < max(we, ws + 0.12):
                draw_caption(frame, w, t - ws)
                break
        ff.stdin.write(frame.convert("RGB").tobytes())
        if f % (fps * 5) == 0:
            print(f"frame {f}/{nframes}", flush=True)
    ff.stdin.close()
    ff.wait()
    print("done", out, flush=True)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("series_dir")
    ap.add_argument("part", type=int)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--preview", action="store_true")
    a = ap.parse_args()
    render(ROOT / a.series_dir, a.part, a.fps, a.preview)
