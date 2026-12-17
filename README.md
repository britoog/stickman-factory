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
- `pip install kokoro-onnx soundfile pillow numpy markdown piper-tts`
- ffmpeg
- Modelos de voz em `models/` (release `model-files-v1.0` do repositório thewh1teagle/kokoro-onnx no GitHub)
- Voz (`tts.py`): em português, as vozes masculinas usam o Piper (narrador = jeff; os modelos baixam
  sozinhos do Hugging Face para `models/piper/`); vozes femininas e inglês usam o Kokoro.
  `SF_TTS=kokoro` força só o Kokoro; `SF_TTS=google` usa o Google TTS (exige chave com faturamento).
- Processos de render: o padrão já é limitado pela RAM (~3 GB por processo); `--workers N` ou
  `SF_WORKERS=N` para escolher.
- No Windows, veja `docs/LOCAL.md` (caminhos longos, venv fora do projeto, chaves como variáveis de usuário).

## Formato de série (engajamento)
- Parte 1 termina em gancho + "PART 2 →" e selo "PART 1/3" fixo no canto.
- Partes 2 e 3 abrem com recap de 1 frase ("Last time, ...").
- Cada parte tem mais de 60 s (requisito do TikTok Creator Rewards).

## Motor v2 (`factory2.py`) — estilo flat vector

```
python3 factory2.py series/water-war 1              # vídeo completo (usa todos os núcleos)
python3 factory2.py series/water-war 1 --preview 8  # só os primeiros 8 s
```

Tudo é desenhado por código, então não precisa de GPU (cerca de 2–3 min por vídeo de 1 min em 4 núcleos). O motor faz:
- personagens vetoriais com a **boca sincronizada à voz**, olhos que piscam, sobrancelhas e expressões;
- cenários ilustrados (`fence`, `yard`, `porch`, `street`, `window`, `sprinklers`), com `mood` `day`, `sunset` ou `night`;
- legenda karaokê com a palavra atual em amarelo, que desvia dos rostos;
- placa de nome na primeira aparição, card de título (`card` na parte), callouts (`bigtext`) e transições.

Campos novos nos personagens: `name`, `role`, `skin`, `pants`, `build: kid`, `hair` (`bowl`/`spiky`/`bun`/`short`/`long`/`cap`/`none`), `beard`, `glasses` (`sun`/`round`), `belt`, `stripe`.

Campos novos nas cenas: `speaker`, `mood`, `shake_cam`, poses `open`/`hips`/`face`, `anim: jump` e fx `rain`.

As fontes em `fonts/` (Inter e JetBrains Mono) têm licença SIL Open Font License.
