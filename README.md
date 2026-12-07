# Stickman Factory

Gera vídeos verticais (1080x1920, ~60 s) de bonecos-palito em cenários 3D estilizados, em séries de até 3 partes.

## Como funciona
1. `series/<nome>/series.json`: personagens fixos + roteiro de cada parte, cena por cena (texto, cenário, câmera, bonecos, efeitos).
2. `bg_gen.py`: gera os cenários (sem personagens) via Pollinations.
3. `factory.py`: narração (Kokoro, roda em CPU), legenda palavra por palavra, bonecos desenhados por código (sempre consistentes), efeitos (água, sprinklers, textos), câmera e montagem (FFmpeg).

```bash
python3 bg_gen.py series/water-war/bg "yard=sunny suburban backyard ..."
python3 factory.py series/water-war 1
```

Saída: `series/<nome>/out/partN.mp4`

## Dependências
- `pip install kokoro-onnx soundfile pillow numpy`
- ffmpeg
- Modelos de voz em `models/` (release `model-files-v1.0` do repositório thewh1teagle/kokoro-onnx no GitHub)

## Formato de série (engajamento)
- Parte 1 termina em gancho + "PART 2 →" e selo "PART 1/3" fixo no canto.
- Partes 2 e 3 abrem com recap de 1 frase ("Last time, ...").
- Cada parte tem mais de 60 s (requisito do TikTok Creator Rewards).
