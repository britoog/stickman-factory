# Rotina diária automática

Uma tarefa agendada do Claude abre uma sessão nova na nuvem uma vez por dia e segue este arquivo
do começo ao fim. Para mudar o comportamento, edite este arquivo (não precisa mexer na tarefa).

Visão geral: **escrever séries novas → renderizar → conferir → publicar no branch `midia` →
agendar no Buffer → commitar → resumir.**

## 0. Preparação
- Trabalhe no branch `main` do repositório e comece com `git pull`.
- Confira se `models/kokoro-v1.0.onnx` existe (o script de preparação do ambiente baixa).
  Se não existir, baixe de `https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/`.
- Leia `automacao/postagem/config.json` e rode `python3 automacao/postagem/agendar.py` para ver a fila.

## 1. Decidir quanto produzir (economia de cota: no máximo 1 história por execução)
Cada execução gasta a cota semanal do plano do dono do canal; já estourou o limite (18/12). Por isso:
- **Estoque** = séries em `ordem_series` que ainda têm alguma parte fora de `automacao/postagem/fila.json`.
  Conte PT (lang `pt-br`) e EN (lang `en-us`) separadamente.
- Se o estoque de algum idioma tiver **menos de 2 séries**, crie **1 história nova** (versão PT + versão EN).
  **Nunca mais de 1 por execução**, mesmo com estoque zerado.
- Com estoque de 2 ou mais nos dois idiomas, **não escreva nem renderize nada**: só rode o passo 4
  (agendar o que couber), o `perfectpay.py status` e o resumo. Execução curta.
- Seja econômico: uma folha de contato por parte, sem renders de teste repetidos, sem reescrever o que
  já está bom.

## 2. Escrever a série
O estilo visual padrão é **papel** (recorte de papel, ver `styles.py`); não troque sem o dono do canal pedir.

Siga `docs/ROTEIRO.md` à risca: gancho, volta no tempo, escalada, virada em ~70%, callback, cliffhanger.

- **Antes de escrever, leia `series/HISTORICO.json`** e siga a seção *Variedade* de `docs/ROTEIRO.md`:
  tipo de gancho e tipo de virada que não apareceram nas últimas 3 séries, área da vida e cenário diferentes da
  série anterior, nenhuma piada repetida, ritmo e narrador variados, fala final nova.
  Depois de renderizar, **acrescente a série no fim do histórico** (gancho, virada, área, cenário, narrador,
  piadas principais, elenco) e commite junto.

- **História nova de verdade:** personagens novos (nomes, roupas, cabelos, cores diferentes) e
  ambientes novos. Veja as séries que já existem em `series/` para não repetir tema, cenário ou piada.
  Tema geral do canal ("Era Pra Ser Simples" / "It Was Supposed To Be Easy"): uma coisa do dia a dia que era pra ser
  simples e sai do controle. Pode ser qualquer área (cozinha, trabalho, viagem, família, dinheiro, namoro, mudança…).
- **3 partes**, cada uma com **mais de 60 s** (≈ 180–200 palavras com `speed` 1.05–1.08).
- Crie as pastas `series/<slug-pt>/` e `series/<slug-en>/`, cada uma com `series.json` e `posts.json`
  (copie o formato de `series/primeiro-encontro/` e `series/first-date-en/`).
  - PT: `"lang": "pt-br"`, vozes `pm_alex`/`pf_dora`/`pm_santa`, `targets: ["instagram", "tiktok"]`.
    Narrador sempre `pm_alex` (vira a voz Piper **jeff**, escolhida pelo dono do canal). Homens: `pm_santa`
    (faber) ou outro `pm_*`/`"pvoice": "cadu"`. Mulheres: `pf_dora` (Kokoro; o Piper não tem voz feminina
    em PT). Não mude `"tts"` nem o narrador sem pedido.
  - EN: `"lang": "en-us"`, vozes `am_michael`/`af_heart`/`bf_emma`/`am_puck`/`am_santa`, `targets: ["youtube"]`,
    legenda com `title` (até 100 caracteres) e `text`; termina pedindo pra seguir/inscrever, sem CTA de produto.
  - Toda âncora `{"word": ...}` precisa existir no texto da cena (confira com um script antes de renderizar).
- **Produto (só PT):** se o tema combinar com um produto que já existe em `produtos/` (hoje:
  `receitas-faceis`, palavra **RECEITA**), use o produto: `product` no `series.json`, cena final com fx `cta`
  e "Comenta PALAVRA que eu te mando no direct" na legenda do Instagram. O TikTok não tem o ManyChat, então
  recebe uma versão própria do vídeo (`--platform tiktok`, abaixo) em que essa cena vira "me segue pra não
  perder a parte X" (na última parte, "tem história nova todo dia"); para escrever outra fala, ponha
  `"tiktok_text"` na cena do CTA (com a palavra "segue", que posiciona o cartão).
  Se não combinar, **não force**: termine com "segue pra ver a parte X" e, no resumo final,
  sugira um produto novo que combinaria (criar produto, Kiwify e ManyChat é com o dono do canal).
- Cenários: use os que o `factory2.py` já tem ou **acrescente um novo** na classe `BG` quando a história pedir
  (é o jeito de manter a variedade). Mesma coisa para itens e efeitos.

## 3. Renderizar e conferir
```bash
python3 factory2.py series/<slug> 1      # repita para as partes 2 e 3, PT e EN
python3 factory2.py series/<slug> 1 --platform tiktok   # só PT com fx cta: gera partN_v2_tiktok.mp4
SERIES=series/<slug> PART=1 python3 tools/sheet.py
```
- Abra a folha de contato (`series/<slug>/out/sheet_partN.png`) e confira: rostos visíveis, legenda sem cobrir
  rosto, personagem certo em cada cena, nada cortado, cenário coerente. Corrija e renderize de novo se precisar.
- Confira a duração com `ffprobe` (todas as partes > 60 s). Se faltar, acrescente uma cena que faça sentido.

## 4. Publicar e agendar
- Acrescente os slugs novos ao final de `ordem_series` em `automacao/postagem/config.json`
  (alterne: história nova PT e EN entram juntas).
- Rode `python3 automacao/postagem/agendar.py --enviar`. Ele:
  1. publica no branch `midia` todo vídeo ainda não postado (e tira os antigos);
  2. agenda no Buffer o que couber no Instagram e no TikTok (limite de 10 por canal, 2 horários por dia, partes em dias seguidos);
     **o YouTube é `"manual"` em config.json**: o plano Free do Buffer não publica mais no YouTube, então a rotina
     só renderiza e deixa os vídeos EN no branch `midia`; a sessão do PC agenda no YouTube Studio
     (`docs/YOUTUBE_STUDIO.md`). Não tente o YouTube pelo Buffer nem troque o plano. No resumo, diga quantos
     vídeos EN estão esperando (`python3 automacao/postagem/youtube_manual.py lista 30`);
     antes de agendar, o `--enviar` devolve pra fila os posts que o Buffer não conseguiu publicar;
  3. grava o que foi agendado em `automacao/postagem/fila.json`.
- Se a chamada ao Buffer falhar com erro de campo/tipo, rode `python3 automacao/postagem/buffer.py schema`
  (e `schema <NomeDoTipo>`) e ajuste `montar_input` em `buffer.py` ao formato real. Se o erro for de
  autenticação (401/403), não tente contornar: anote no resumo que a chave do Buffer precisa ser refeita.

## 4b. Produto da série (só séries em português)
**Toda série PT nova promove um infoproduto, sem exceção** (é o que paga a operação). Reaproveite um
produto que combine com o tema; se nenhum servir, crie um novo **na mesma execução**: o produto faz parte
da entrega, não é opcional (como só sai 1 história por execução, sai no máximo 1 produto novo por dia).
Prefira escolher o tema da história já pensando num produto útil e vendável. O CTA da série PT usa
QUERO e o vídeo é renderizado com o produto definido em `"product"` no `series.json`.
Se faltar tempo para terminar o produto, termine o roteiro e os vídeos, deixe o produto pendente e
diga no resumo; a execução seguinte (curta, com estoque) termina o produto antes de qualquer outra coisa.
- Produto novo: pasta `produtos/<slug>/` com `produto.json` (mesmos campos de `produtos/receitas-faceis/`,
  com `criado_em` = data de hoje), `pagina.md` (copy de vendas com `{{BOTAO:texto}}` e `{{PRECO}}`),
  o PDF, a capa (`imagem`, PNG até 5 MB) e o mockup (`imagem_site`). Conteúdo real e útil, sem depoimento
  inventado, sem preço "de/por" falso, sem promessa de resultado. Preço entre R$ 17 e R$ 47.
- Publique o site (`python3 automacao/produtos/site.py`): a página do produto precisa estar no ar antes do
  cadastro, porque a PerfectPay exige `url_sell` público.
- Cadastre: `python3 automacao/produtos/perfectpay.py cadastrar <slug>` (cria produto, imagem, plano e
  arquivo; é idempotente, pode repetir). Se der 401/403, não contorne: avise no resumo que a chave
  PerfectPay precisa ser refeita.
- Todo dia rode `python3 automacao/produtos/perfectpay.py status` e depois `site.py` de novo: quando um
  produto é aprovado o link de checkout entra no botão da página automaticamente.
- Produto em status "configuração" ou "rejeitado": avise no resumo que o dono do canal precisa abrir o
  painel da PerfectPay e clicar em enviar para análise (ou corrigir o motivo da recusa). Isso não tem API.
- O CTA do vídeo pede sempre **QUERO** (ver `docs/ROTEIRO.md`); o ManyChat responde com a central de
  links `https://britoog.github.io/stickman-factory/`, que lista os produtos do mais novo ao mais antigo.
  Nada no ManyChat precisa mudar por produto.
- ManyChat no plano Free: cada gatilho cobre um único Reel (a opção "qualquer post" é do Pro), e
  não há API para criar gatilho. No resumo diário, liste os Reels do Instagram publicados desde a
  última execução e lembre o dono do canal de adicioná-los na automação "Link da central
  (QUERO/RECEITA)" com "+ Novo Gatilho". Se o resumo mostrar mais de 20 pessoas por mês, sugira o Pro.

## 5. Commitar e resumir
- Não commite vídeos nem arquivos de `out/` (o `.gitignore` já cuida). Commite as séries novas,
  `config.json`, `fila.json`, `produtos/<slug>/` (exceto o que o `.gitignore` exclui), `perfectpay.json` e qualquer melhoria no motor, e dê `git push origin main`.
- Termine com um resumo curto em português: séries criadas (título PT/EN e o gancho), posts agendados
  (plataforma, dia e hora), problemas encontrados e o que precisa do dono do canal.

## Regras
- Nunca interaja com contas (curtir, comentar, seguir): só publicar o que foi produzido.
- Nada de conteúdo que imite outro canal, marca ou pessoa real. Histórias originais.
- Nada de promessa falsa sobre os produtos.
