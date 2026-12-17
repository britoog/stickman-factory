"""Text-to-speech backends.

  auto   (default): Portuguese male voices -> Piper (pt_BR jeff/cadu/faber, CC0, local, fast);
          everything else (English, Portuguese female voices: Piper has none) -> Kokoro.
  piper  : same as auto.
  google : Google Cloud Text-to-Speech, Chirp 3 HD (needs a key with billing; X-Goog-Api-Key).
  kokoro : Kokoro only (local). Every backend falls back to Kokoro if it fails.

Choose with SF_TTS=auto|google|kokoro or "tts" in series.json. Voices in series.json stay as Kokoro ids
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
_piper = {}
PIPER_DIR = ROOT / "models" / "piper"
PIPER_URL = "https://huggingface.co/rhasspy/piper-voices/resolve/main/pt/pt_BR/{v}/medium/pt_BR-{v}-medium.{e}"
# Kokoro Portuguese male ids -> Piper voice (narrator pm_alex = jeff, the one chosen by ear)
PIPER_MAP = {"pm_alex": "jeff", "pm_santa": "faber"}
PIPER_OTHER = ["cadu", "faber", "jeff"]


def backend(series=None):
    return (series or {}).get("tts") or os.environ.get("SF_TTS", "auto")


def piper_voice(voice, pvoice=None):
    if pvoice:
        return pvoice
    return PIPER_MAP.get(voice) or PIPER_OTHER[int(hashlib.md5(voice.encode()).hexdigest(), 16) % 3]


def _piper_model(name):
    if name not in _piper:
        import urllib.request as u
        PIPER_DIR.mkdir(parents=True, exist_ok=True)
        for e in ("onnx", "onnx.json"):
            f = PIPER_DIR / f"pt_BR-{name}-medium.{e}"
            if not f.exists() or f.stat().st_size == 0:
                tmp = f.with_suffix(f.suffix + ".part")
                u.urlretrieve(PIPER_URL.format(v=name, e=e), tmp)
                tmp.rename(f)
        try:
            from piper_tts import PiperVoice
        except ImportError:
            from piper import PiperVoice
        _piper[name] = PiperVoice.load(str(PIPER_DIR / f"pt_BR-{name}-medium.onnx"))
    return _piper[name]


def _piper_synth(text, voice, speed, pvoice=None):
    try:
        from piper_tts import SynthesisConfig
    except ImportError:
        from piper import SynthesisConfig
    v = _piper_model(piper_voice(voice, pvoice))
    cfg = SynthesisConfig(length_scale=1.0 / max(speed, 0.5), noise_scale=0.6, noise_w_scale=0.8,
                          sentence_silence=0.18)
    audio = np.concatenate([c.audio_float_array for c in v.synthesize(text, cfg)]).astype(np.float32)
    sr = v.config.sample_rate
    if sr != SR:  # 22050 -> 24000
        n = int(round(len(audio) * SR / sr))
        audio = np.interp(np.linspace(0, len(audio) - 1, n), np.arange(len(audio)), audio).astype(np.float32)
    return audio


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


def uses_piper(voice, lang, series=None, pvoice=None):
    return (backend(series) in ("auto", "piper") and lang.lower().startswith("pt")
            and (bool(pvoice) or voice.startswith("pm_")))


def synth(text, voice, speed=1.0, lang="en-us", gvoice=None, series=None, pvoice=None):
    global _google_ok
    if uses_piper(voice, lang, series, pvoice):
        try:
            return _piper_synth(text, voice, speed, pvoice), SR
        except Exception as e:
            print(f"[tts] Piper falhou ({e}); usando Kokoro", flush=True)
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
