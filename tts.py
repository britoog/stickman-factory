"""Text-to-speech backends.

  google  (default): Google Cloud Text-to-Speech, Chirp 3 HD voices. Natural prosody in pt-BR and
          English. Key is injected by the network proxy (header X-Goog-Api-Key), never in the repo.
  kokoro: local, offline fallback (used automatically if Google fails).

Choose with SF_TTS=google|kokoro or "tts" in series.json. Voices in series.json stay as Kokoro ids
(pm_alex, pf_dora, am_michael...); they are mapped to a Google voice here, or set "gvoice" on the
series/character to pick one explicitly (e.g. "Charon").

synth(text, voice, speed, lang, gvoice=None) -> (float32 mono array, 24000)
"""
import base64
import hashlib
import io
import json
import os
import pathlib
import time
import urllib.request

import numpy as np
import soundfile as sf

ROOT = pathlib.Path(__file__).resolve().parent
SR = 24000
ENDPOINT = "https://texttospeech.googleapis.com/v1/text:synthesize"
CACHE = pathlib.Path.home() / ".cache" / "sf-tts"

# Chirp 3 HD voice names (same names for every language)
MALE = ["Puck", "Charon", "Fenrir", "Orus", "Enceladus", "Iapetus", "Algieba", "Achird", "Umbriel",
        "Sadachbia", "Rasalgethi", "Schedar", "Alnilam", "Algenib", "Zubenelgenubi", "Sadaltager"]
FEMALE = ["Leda", "Aoede", "Kore", "Zephyr", "Callirrhoe", "Autonoe", "Despina", "Erinome", "Laomedeia",
          "Achernar", "Gacrux", "Pulcherrima", "Vindemiatrix", "Sulafat"]
# Fixed picks for the voices the series use most (narrator = Puck: young, energetic, conversational)
FIXED = {"pm_alex": "Puck", "am_michael": "Puck", "pf_dora": "Leda", "af_heart": "Leda",
         "pm_santa": "Iapetus", "am_santa": "Iapetus", "am_puck": "Fenrir", "bf_emma": "Aoede",
         "bf_isabella": "Kore"}

_kokoro = None
_google_ok = True


def backend(series=None):
    return (series or {}).get("tts") or os.environ.get("SF_TTS", "google")


def google_voice(voice, gvoice=None):
    if gvoice:
        return gvoice
    if voice in FIXED:
        return FIXED[voice]
    pool = FEMALE if len(voice) > 1 and voice[1] == "f" else MALE
    return pool[int(hashlib.md5(voice.encode()).hexdigest(), 16) % len(pool)]


def _lang_code(lang):
    return "pt-BR" if lang.lower().startswith("pt") else ("en-GB" if lang.lower() == "en-gb" else "en-US")


def _google(text, voice, speed, lang, gvoice):
    code = _lang_code(lang)
    name = f"{code}-Chirp3-HD-{google_voice(voice, gvoice)}"
    body = {"input": {"text": text}, "voice": {"languageCode": code, "name": name},
            "audioConfig": {"audioEncoding": "LINEAR16", "sampleRateHertz": SR, "speakingRate": speed}}
    key = hashlib.sha1(json.dumps(body, sort_keys=True).encode()).hexdigest()
    CACHE.mkdir(parents=True, exist_ok=True)
    hit = CACHE / f"{key}.wav"
    if not hit.exists():
        req = urllib.request.Request(ENDPOINT, data=json.dumps(body).encode(), method="POST", headers={
            "Content-Type": "application/json",
            "X-Goog-Api-Key": os.environ.get("GOOGLE_TTS_KEY", "proxy-injected")})
        for i in range(4):
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    data = json.load(r)
                break
            except urllib.error.HTTPError as e:
                if e.code in (429, 500, 503) and i < 3:
                    time.sleep(2 ** i * 3)
                    continue
                raise RuntimeError(f"Google TTS {e.code}: {e.read()[:300]!r}") from None
        hit.write_bytes(base64.b64decode(data["audioContent"]))
    audio, sr = sf.read(io.BytesIO(hit.read_bytes()), dtype="float32")
    if audio.ndim > 1:
        audio = audio.mean(axis=1)
    assert sr == SR, sr
    return audio


def _kokoro_synth(text, voice, speed, lang):
    global _kokoro
    if _kokoro is None:
        from kokoro_onnx import Kokoro
        _kokoro = Kokoro(str(ROOT / "models/kokoro-v1.0.onnx"), str(ROOT / "models/voices-v1.0.bin"))
    audio, sr = _kokoro.create(text, voice=voice, speed=speed, lang=lang)
    assert sr == SR, sr
    return audio.astype(np.float32)


def synth(text, voice, speed=1.0, lang="en-us", gvoice=None, series=None):
    global _google_ok
    if backend(series) == "google" and _google_ok:
        try:
            return _google(text, voice, speed, lang, gvoice), SR
        except Exception as e:  # no key, quota, network: fall back for the rest of the run
            _google_ok = False
            print(f"[tts] Google TTS indisponível ({e}); usando Kokoro", flush=True)
    return _kokoro_synth(text, voice, speed, lang), SR


if __name__ == "__main__":
    import sys
    # python3 tts.py "texto" pm_alex pt-br out.wav [speed] [gvoice]
    a = sys.argv[1:]
    audio, sr = synth(a[0], a[1], float(a[4]) if len(a) > 4 else 1.0, a[2], a[5] if len(a) > 5 else None)
    sf.write(a[3], audio, sr)
    print(a[3], f"{len(audio) / sr:.1f}s")
