"""Folha de contato: um quadro por cena, para conferir o visual sem assistir o vídeo.

  SERIES=series/<nome> PART=1 python3 tools/sheet.py            # todas as cenas
  SERIES=series/<nome> PART=1 python3 tools/sheet.py 0,3,5 0.4  # cenas e ponto da cena (0..1)

Saída: series/<nome>/out/sheet_partN.png
"""
import sys, json, pathlib, pickle, os
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import factory2 as F
from PIL import Image
sd = F.ROOT / os.environ.get("SERIES", "series/water-war")
PART = int(os.environ.get("PART", "1"))
series = json.loads((sd / "series.json").read_text())
part = next(p for p in series["parts"] if p["part"] == PART)
(sd / "out").mkdir(exist_ok=True)
cache = sd / "out" / f"timeline_part{PART}.pkl"
if cache.exists():
    timeline, wav, dur = pickle.loads(cache.read_bytes())
else:
    timeline, wav, dur = F.narrate(series, part, sd / "out")
    cache.write_bytes(pickle.dumps((timeline, wav, dur)))
for seg, sc in zip(timeline, part["scenes"]):
    seg["scene"] = sc
print("dur", round(dur, 1))
env = F.mouth_envelope(wav, 30, int(dur * 30) + 2)
comp = F.make_composer(sd, PART, 30, timeline, env)
which = [int(x) for x in sys.argv[1].split(",")] if len(sys.argv) > 1 and sys.argv[1] else range(len(timeline))
frac = float(sys.argv[2]) if len(sys.argv) > 2 else 0.6
ims = [comp(timeline[i]["start"] + (timeline[i]["end"] - timeline[i]["start"]) * frac).resize((300, 533)) for i in which]
cols = 7
sheet = Image.new("RGB", (cols * 300, ((len(ims) + cols - 1) // cols) * 533), "black")
for k, im in enumerate(ims):
    sheet.paste(im, ((k % cols) * 300, (k // cols) * 533))
out = sd / "out" / f"sheet_part{PART}.png"
sheet.save(out)
print(out)
