# Postagem automática (Buffer, grátis)

```
series/<serie>/out/partN_v2.mp4 (+ partN_v2_tiktok.mp4) ──► branch `midia` (link público raw.githubusercontent.com)
                                       │
series/<serie>/posts.json (legendas) ──┴─► Buffer API (createPost agendado) ──► YouTube EN / TikTok PT / Instagram PT
```

| Arquivo | O que faz |
|---|---|
| `config.json` | IDs dos canais no Buffer, horários e fusos, limite da fila, ordem das séries |
| `agendar.py` | monta o plano (`python3 agendar.py`), envia (`--enviar`), mostra a fila (`--status`) |
| `hospedagem.py` | mantém os vídeos pendentes no branch `midia` (um commit só, refeito a cada vez) |
| `buffer.py` | cliente GraphQL; `python3 buffer.py canais` lista os canais, `schema` mostra os campos |
| `fila.json` | o que já foi agendado (criado na primeira execução) |

## Configurar (uma vez)
1. Crie uma conta grátis no Buffer e conecte: canal do YouTube (EN), TikTok PT (conta Business) e
   Instagram PT (conta Profissional).
2. Gere a chave em Settings → API do Buffer e salve **pelo formulário seguro** que o Claude abre
   (segredo de rede do ambiente, host `api.buffer.com`). Nunca cole a chave no chat nem no repositório.
3. `python3 buffer.py canais` → copie os IDs para `config.json`.
4. `python3 agendar.py` (simulação) e depois `python3 agendar.py --enviar`.

## Versão do TikTok
O canal `tiktok` em `config.json` tem `"variante": "tiktok"`: ele recebe `partN_v2_tiktok.mp4`
(`python3 factory2.py series/<serie> N --platform tiktok`), em que o CTA "comenta PALAVRA" vira
"me segue pra não perder a parte X", porque o TikTok não tem o ManyChat. Se esse arquivo não existir,
a parte do TikTok não é agendada e o `agendar.py` avisa qual comando rodar.

## Horários padrão
- Instagram: 12h e 19h (Brasília) · TikTok: 12h30 e 19h30 (Brasília) · YouTube: 12h e 19h (Nova York).
- Partes da mesma série saem com no mínimo 20 h de intervalo (o vídeo diz "parte 2 amanhã").
- Plano grátis do Buffer: até 10 posts agendados por canal; a rotina diária repõe a fila.

As séries em `series_postadas_manualmente` foram postadas à mão e ficam de fora.
