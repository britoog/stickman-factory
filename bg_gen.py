"""Gera cenarios (sem personagens) via Pollinations. Uso: python3 bg_gen.py <pasta> nome="prompt" ..."""
import sys, time, urllib.parse, urllib.request, pathlib
STYLE = ", stylized 3D render, video game environment, unreal engine, vibrant saturated colors, soft sunlight, no people, no characters, empty scene"
out = pathlib.Path(sys.argv[1])
for arg in sys.argv[2:]:
    name, prompt = arg.split("=", 1)
    dest = out / f"{name}.jpg"
    if dest.exists(): continue
    url = "https://image.pollinations.ai/prompt/" + urllib.parse.quote(prompt + STYLE) + "?width=768&height=1344&nologo=true&model=flux&seed=42"
    for i in range(10):
        try:
            with urllib.request.urlopen(url, timeout=180) as r:
                data = r.read()
            if data[:3] == b"\xff\xd8\xff":
                dest.write_bytes(data); print("ok", name, flush=True); break
        except Exception as e:
            print("retry", name, i, e, flush=True)
        time.sleep(15)
    else:
        print("FAIL", name, flush=True)
