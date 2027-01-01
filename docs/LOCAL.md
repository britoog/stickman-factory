# Rodar no PC (Windows)

A produção diária roda na nuvem (tarefa agendada, `docs/AUTOMACAO.md`). O PC serve para o que precisa de
navegador (ManyChat, painel da PerfectPay, Google Cloud) e para renderizar mais rápido quando quiser.

## Instalação (uma vez)
1. Git com caminhos longos (o caminho da pasta passa do limite do Windows):
   `git -c core.longpaths=true clone https://github.com/britoog/stickman-factory` e depois
   `git config core.longpaths true` dentro da pasta.
2. Python 3.11+ e um venv **fora do projeto**: dentro dele o `onnxruntime` não carrega a DLL por
   causa do tamanho do caminho.
   ```
   py -m venv "$env:USERPROFILE\.venvs\stickman-factory"
   & "$env:USERPROFILE\.venvs\stickman-factory\Scripts\Activate.ps1"
   pip install kokoro-onnx soundfile pillow numpy markdown piper-tts
   ```
3. ffmpeg: `winget install Gyan.FFmpeg` e **abra um terminal novo** (o PATH só vale nos novos).
4. Modelos: `kokoro-v1.0.onnx` e `voices-v1.0.bin` da release `model-files-v1.0` de
   thewh1teagle/kokoro-onnx, em `models/`.

## Chaves (nunca no git)
Na nuvem o proxy injeta as chaves. No PC, defina como variáveis de usuário do Windows e abra um
terminal novo:
```
[Environment]::SetEnvironmentVariable("BUFFER_API_KEY", "<chave>", "User")
[Environment]::SetEnvironmentVariable("PERFECTPAY_API_KEY", "<chave ppk_>", "User")
[Environment]::SetEnvironmentVariable("PP_SUPPORT_EMAIL", "<email de suporte>", "User")
[Environment]::SetEnvironmentVariable("PP_SUPPORT_PHONE", "<telefone>", "User")
```
A voz em português usa o Piper (narrador jeff), sem chave nenhuma.

## Uso
Em cada terminal novo, na pasta do projeto:
```
& "$env:USERPROFILE\.venvs\stickman-factory\Scripts\Activate.ps1"
python factory2.py series/water-war 1 --preview 4     # prévia de 4 s
python factory2.py series/water-war 1                 # parte completa
python factory2.py series/<slug> 1 --platform tiktok  # versão TikTok (CTA "me segue" no lugar de "comenta")
```
O número de processos já é limitado pela RAM (~3 GB cada). Se faltar memória, use `--workers 2`.

**Não rode a produção diária no PC ao mesmo tempo que a da nuvem**: as duas agendariam no Buffer em
dobro. No PC, renderize e teste; quem agenda é a nuvem.

## Tarefas de navegador (Claude no Chrome)
- **ManyChat (plano Free):** para cada Reel novo, abrir a automação "Link da central (QUERO/RECEITA)",
  "+ Novo Gatilho", escolher o Reel, palavras QUERO e RECEITA, salvar. Não iniciar teste nem assinatura.
- **YouTube Studio (todo dia):** o plano Free do Buffer não publica mais no YouTube, então o PC agenda.
  Passo a passo em `docs/YOUTUBE_STUDIO.md`.
- **PerfectPay:** produto novo em "configuração" → abrir pela busca (código em
  `produtos/<slug>/perfectpay.json`) e clicar em enviar para análise.
