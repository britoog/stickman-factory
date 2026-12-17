# Fórmula de roteiro (retenção)

Todo roteiro de série segue esta estrutura. Cada parte tem de 60 a 75 s, entre 170 e 200 palavras, com velocidade 1.05.

## 1. Gancho (0–3 s): a cena mais absurda primeiro
- Abra com um **flash-forward**: mostre o pior ou mais estranho momento da história ("This is me, losing a water war to a 70-year-old grandma").
- A primeira frase precisa gerar uma **pergunta** na cabeça de quem assiste: como isso aconteceu? por quê?
- Use o card amarelo de título com a promessa ("I LOST A WATER WAR / ...to a grandma").
- Não comece com contexto, nome ou "hoje vou contar". O conflito vem na primeira frase.

## 2. Volta no tempo (3–6 s)
- Uma frase liga o gancho à origem ("And it all started with a two dollar water pistol.") e depois vem o "3 DAYS EARLIER".

## 3. Escalada com re-ganchos (a cada 5–8 s)
- Cada cena **sobe a aposta**: $2 → $400 → a família inteira → o plano.
- Números concretos e detalhes visuais (3 gallons, 40 ft range, forty balloons) seguram mais do que adjetivos.
- Frases curtas. Uma ideia por cena. Uma cena dura de 2 a 4 s.
- Gire o ritmo: frase longa, depois frase curtíssima ("Nothing.").
- Dê a fala pros personagens (`speaker` + `voice`), sem narrar tudo.

## 4. Virada (≈ 70% do vídeo)
- Algo dá errado para o protagonista, a reviravolta cômica ("It needed batteries.").
- Logo depois vem um segundo golpe ("Then I heard a click behind me.").

## 5. Retorno ao gancho (callback)
- Volte à cena do início, para o público sentir que a pergunta foi respondida…

## 6. Cliffhanger com mistério novo (últimos 5 s)
- …e abra uma **pergunta nova e maior** que só a próxima parte responde ("Gary can't even use his phone. So who did it?").
- Fim: "Part two drops tomorrow. Follow, or you'll never find out."
- As partes 2 e 3 abrem com um recap de uma frase e um novo gancho em até 3 s.

## Direção visual por cena (series.json)
- `keys`: troca de expressão/pose sincronizada com a palavra (`{"word": "shot", "expr": "shock"}`), o que gera squash & stretch e um som de "pop".
- `punch`: zoom de impacto na palavra-chave (`{"word": "Nothing"}`).
- `trans`: `whip` (mudança de lugar), `zoom` (tensão), `flash` (choque), `cut` (piada seca), `fade` (padrão).
- `fx`: `spray`, `dud`, `sprinklers`, `impact`, `speedlines`, `stars`, `label`/`bigtext` (com `word` para sincronizar).
- `enter`: personagem entra deslizando (`left`/`right`).
- Toda cena precisa de **movimento**: câmera andando, troca de expressão ou efeito. Cena parada é cena pulada.

## Checklist antes de renderizar
- [ ] A primeira frase gera uma pergunta?
- [ ] Algo novo acontece a cada 5–8 s?
- [ ] Tem pelo menos um número concreto e absurdo?
- [ ] A virada acontece perto de 70%?
- [ ] O final abre uma pergunta que só a próxima parte responde?
- [ ] O vídeo passa de 60 s (mínimo do TikTok Creator Rewards)?
- [ ] A história é original (nada de copiar roteiro de outro canal)?

## Séries com produto (infoproduto + direct)
- **Um produto por série.** O tema da história **é** o problema que o produto resolve: não sabe cozinhar → e-book de receitas fáceis.
- O produto aparece **dentro da história**, como a "solução" do final (na parte 3, a receita que salva o dia é a nº 1 do e-book). Nunca é um comercial solto.
- O CTA entra **depois do cliffhanger**, numa cena separada e curta (fx `cta`): *"Comenta QUERO que eu te mando no direct…"*. A palavra é sempre **QUERO** (é a que o ManyChat escuta; o direct leva para a central de links). Só a primeira série usou RECEITA, que também continua ativa. O cliffhanger vem primeiro, para não matar a retenção.
- No TikTok não existe o direct automático: a versão do TikTok (`factory2.py ... --platform tiktok`) troca essa cena por "me segue pra não perder a parte X" sozinha. Se quiser outra fala, use `"tiktok_text"` na cena.
- Palavra-chave curta, fácil de digitar e ligada ao tema (RECEITA, PLANILHA, TREINO…). Sem acento, porque o worker ignora acentos de qualquer forma.
- Nada de promessas que o produto não cumpre, depoimentos falsos ou escassez falsa.
- Em `series.json`, preencha `"product": {"name", "keyword", "dir"}`. As legendas de post ficam em `posts.md`.

## Variedade (regra do YouTube contra conteúdo repetitivo)
O YouTube corta a monetização de canais **genéricos, repetitivos ou produzidos em massa** e avalia o canal inteiro,
não vídeo a vídeo. Por isso, cada série nova precisa parecer feita à mão, e não saída de um molde.
O registro do que já foi usado fica em `series/HISTORICO.json`.

**Regras**
1. **Gancho:** use um tipo que **não apareceu nas últimas 3 séries** (catálogo abaixo).
2. **Virada:** use um tipo que não apareceu nas últimas 3 séries.
3. **Tema e lugar:** área da vida e cenário principal diferentes da série anterior.
4. **Piadas:** nunca reaproveite uma piada, fala de efeito ou situação listada em `piadas` no histórico
   (nem traduzida, nem com outro nome).
5. **Ritmo:** varie a forma da série: mais diálogo ou mais narração, cenas curtas ou cenas que respiram,
   quantidade de personagens, quem narra (às vezes não é o "eu", mas um amigo, a mãe, o chefe…).
6. **Fala final e CTA:** escreva com palavras diferentes a cada série; não repita a mesma frase de encerramento.
7. **Elenco e visual:** nenhum personagem pode repetir combinação de cabelo, cor de roupa e acessório de séries anteriores.

**Catálogo de ganchos** (gire entre eles)
- `flash-forward`: começa no pior momento ("Esse sou eu, apagando um incêndio…").
- `numero-absurdo`: um número que não faz sentido ("Gastei 900 reais pra economizar 40.").
- `frase-de-alguem`: a fala de outra pessoa que dispara tudo ("'Você que vai organizar, né?' Essa foi a frase.").
- `relogio`: prazo apertado ("Eu tinha 20 minutos pra montar um armário de 74 peças.").
- `confissao`: segredo ("Eu nunca contei isso pra minha família.").
- `regra-quebrada`: "Nunca faça X. Eu fiz."
- `pergunta-direta`: provoca quem assiste ("Você deixaria seu cachorro com o vizinho que você nem conhece?").
- `objeto-misterioso`: começa num objeto estranho e só explica depois ("Essa é a nota fiscal de um pato.").
- `antes-e-depois`: dois quadros lado a lado, o plano e o resultado.

**Catálogo de viradas**
- `ironia`: o plano funciona perfeitamente… e é isso que estraga tudo.
- `aliado-trai`: quem ajudava estava contra.
- `inimigo-salva`: o antagonista é quem resolve.
- `revelacao`: uma informação escondida muda tudo.
- `escala-absurda`: o problema pequeno vira algo enorme (polícia, imprensa, cidade inteira).
- `erro-de-identidade`: alguém foi confundido com outra pessoa.
- `efeito-colateral`: dá certo, mas cria um problema novo e maior.

**Áreas da vida** (para variar o tema): cozinha, trabalho, escola, família, vizinhos, viagem, mudança, dinheiro,
namoro, festa, academia, bichos de estimação, tecnologia, carro, compras, casamento, reforma da casa, burocracia.
