# -*- coding: utf-8 -*-
"""Gera ebook.html a partir de receitas.py (depois: node render.js gera o PDF)."""
import html
import os
import re

from receitas import DESTAQUE, SECOES

AQUI = os.path.dirname(os.path.abspath(__file__))
TITULO = "Jantar Pra Impressionar"
SUBTITULO = "25 receitas fáceis pra quem não sabe cozinhar"
CANAL = "Pior Ideia da Minha Vida"

EMOJI_RE = re.compile(
    "([\U0001F300-\U0001FAFF☀-➿⭐⬆↔-↪⏰-⏺]️?)"
)


def em(texto):
    """Envolve emojis em <span class=emoji> para usar a fonte de emoji."""
    return EMOJI_RE.sub(r'<span class="emoji">\1</span>', texto)


paginas = []  # lista de (html, titulo_para_sumario_ou_None, nivel)


def rodape(n, escuro=False):
    return (
        f'<div class="rodape"><span>{TITULO} · {CANAL}</span>'
        f'<span class="num">{n}</span></div>'
    )


def add(conteudo, classe="", sumario=None, nivel=1, sem_rodape=False):
    n = len(paginas) + 1
    rod = "" if sem_rodape else rodape(n)
    paginas.append((f'<section class="page {classe}">{conteudo}{rod}</section>', sumario, nivel, n))
    return n


def dots(n):
    return '<span class="dots">' + "".join(
        f'<i class="{"on" if i < n else ""}"></i>' for i in range(3)
    ) + "</span>"


NIVEL_TXT = {1: "Fácil", 2: "Médio", 3: "Caprichado"}


def receita_html(r, num, secao_nome, destaque=False):
    ingr = "".join(f"<li>{x}</li>" for x in r["ingredientes"])
    passos = "".join(f"<li>{x}</li>" for x in r["passos"])
    faixa = '<div class="faixa">★ A receita que salvou meu encontro ★</div>' if destaque else ""
    return f"""
{faixa}
<div class="cab">
  <div class="disco"><span class="emoji">{r['emoji']}</span></div>
  <div>
    <div class="rotulo"><span class="n">Nº {num:02d}</span>{secao_nome} · {r['sub']}</div>
    <h2>{r['titulo']}</h2>
    <div class="chamada">{r['chamada']}</div>
  </div>
</div>
<div class="meta">
  <div class="pill"><small>Tempo</small><strong>{em('⏱️')} {r['tempo']}</strong></div>
  <div class="pill"><small>Rende</small><strong>{em('🍽️')} {r['porcoes']}</strong></div>
  <div class="pill"><small>Dificuldade</small><strong>{dots(r['dificuldade'])}{NIVEL_TXT[r['dificuldade']]}</strong></div>
</div>
<div class="corpo">
  <div class="ingredientes"><h3>Ingredientes</h3><ul>{ingr}</ul></div>
  <div class="passos"><h3>Modo de preparo</h3><ol>{passos}</ol></div>
</div>
<div class="dicas">
  <div class="dica erro"><h4>{em('⚠️')} Não erre nisso</h4>{r['erro']}</div>
  <div class="dica wow"><h4>{em('✨')} Pra impressionar</h4>{r['impressionar']}</div>
</div>
"""


# ---------------------------------------------------------------- capa
add(f"""
<div class="topo"><span>E-book de receitas</span><span class="selo-canal">{CANAL}</span></div>
<div class="miolo">
  <h1>Jantar<br>Pra<br><span class="fundo">Impressionar</span></h1>
  <div class="sub">25 receitas fáceis pra quem não sabe cozinhar (e quer parecer que sabe)</div>
</div>
<div class="prato-wrap">
  <div class="prato"><span class="comida emoji">🍝</span></div>
  <span class="flutua emoji" style="right:118mm;bottom:96mm;transform:rotate(-12deg)">🍋</span>
  <span class="flutua emoji" style="right:30mm;bottom:150mm;transform:rotate(10deg)">🧀</span>
  <span class="flutua emoji" style="right:12mm;bottom:112mm">🌿</span>
</div>
<div class="tag"><b>Inclui a receita do vídeo</b><span>Macarrão cremoso de limão em 15 minutos: a que salvou o meu primeiro encontro.</span></div>
<div class="autor">por Leo, do canal {CANAL}</div>
""", classe="capa", sem_rodape=True)

# ---------------------------------------------------------------- sumário (placeholder, preenchido depois)
SUMARIO_IDX = len(paginas)
add("", classe="sumario")

# ---------------------------------------------------------------- intro
add(em("""
<span class="kicker">Antes de tudo</span>
<h2 class="titulo-pagina">Eu também não sabia <span class="marca">fritar um ovo…</span></h2>
<div class="texto">
<p>Sério. Até pouco tempo atrás, meu cardápio era miojo, pão com alguma coisa e delivery. Aí eu conheci a Júlia e, num momento de confiança totalmente injustificada, falei: <b>"vem jantar lá em casa, eu cozinho"</b>.</p>
<p>Escolhi um risoto de camarão. Porque, na minha cabeça, quem faz risoto de camarão é adulto e resolvido. Resultado: arroz grudado no fundo da panela, fumaça na cozinha inteira, alarme de incêndio apitando e eu abanando o detector com uma tábua de cortar carne.</p>
<p>Foi aí que a campainha tocou. <b>Quarenta minutos adiantada.</b> E a Júlia não veio sozinha: veio com a mãe dela. Que, descobri naquele exato segundo, é <b>chef de cozinha profissional</b>.</p>
<div class="balao">🍋 Spoiler: a noite foi salva por um macarrão de limão com seis ingredientes, que ficou pronto em 15 minutos. A sogra pediu a receita. Eu quase chorei.</div>
<p>Esse episódio me ensinou uma coisa: <b>impressionar alguém com comida não tem nada a ver com receita difícil</b>. Tem a ver com fazer o simples direito, servir bonito e não colocar fogo em nada.</p>
<p>Por isso juntei aqui as 25 receitas que eu gostaria de ter tido naquela noite. Todas com ingrediente de supermercado comum, passo a passo sem termo de chef e duas dicas em cada uma: o erro que você não pode cometer e o truque pra deixar o prato com cara de restaurante.</p>
<p>Se eu consegui, você consegue. E provavelmente sem chamar os bombeiros.</p>
<p class="assinatura">Leo 🍝<br><span style="font-weight:500;font-size:10pt;color:#5B5866">do canal """ + CANAL + """ (que, como o nome diz, é especialista em ideias ruins; essa aqui é uma das boas)</span></p>
</div>
"""), sumario="Eu também não sabia fritar um ovo…")

# ---------------------------------------------------------------- como usar
add(em("""
<span class="kicker">Manual rápido</span>
<h2 class="titulo-pagina">Como usar este <span class="marca">livro</span></h2>
<p class="lead">Cada receita ocupa uma página só, pra você imprimir, colar na geladeira ou deixar o celular apoiado no pote de açúcar.</p>
<div class="legenda">
  <div class="item"><span class="ic">⏱️</span><div><h4>Tempo</h4><p>Tempo total, do primeiro corte até o prato na mesa. Quando tem geladeira ou tempero no meio, está escrito.</p></div></div>
  <div class="item"><span class="ic">🍽️</span><div><h4>Rende</h4><p>Quantas porções de prato principal (ou quantos copos, palitos, fatias). Para dobrar, é só dobrar tudo.</p></div></div>
  <div class="item"><span class="ic">⚫</span><div><h4>Dificuldade</h4><p>1 bolinha = fácil de verdade. 2 = exige atenção em algum passo. Nenhuma receita aqui passa disso.</p></div></div>
  <div class="item"><span class="ic">⚠️</span><div><h4>Não erre nisso</h4><p>O erro mais comum daquela receita (geralmente o que eu cometi primeiro).</p></div></div>
  <div class="item"><span class="ic">✨</span><div><h4>Pra impressionar</h4><p>Como servir pra parecer que saiu de um restaurante. É aqui que a mágica acontece.</p></div></div>
  <div class="item"><span class="ic">🌡️</span><div><h4>Ponto seguro</h4><p>Frango: 74 °C no centro. Peixe: 63 °C (opaco e lascando). Ovos: clara firme. Na dúvida, cozinhe mais um pouco.</p></div></div>
</div>
<h3 style="font-size:13pt;margin-bottom:3mm">Medidas usadas no livro</h3>
<table class="medidas">
  <tr><th>Medida</th><th>Equivale a</th><th>Dica</th></tr>
  <tr><td>1 xícara</td><td>240 ml</td><td>Use uma xícara de chá comum, sem encher até a boca</td></tr>
  <tr><td>1 colher (sopa)</td><td>15 ml</td><td>Rasa, salvo quando estiver escrito "cheia"</td></tr>
  <tr><td>1 colher (chá)</td><td>5 ml</td><td>A colherzinha de café grande</td></tr>
  <tr><td>1 dente de alho</td><td>cerca de 5 g</td><td>Um "gomo" da cabeça de alho</td></tr>
  <tr><td>Sal "a gosto"</td><td>prove!</td><td>Comece com pouco: dá pra pôr mais, não dá pra tirar</td></tr>
</table>
<div class="nota" style="margin-top:6mm"><b>Regra de ouro:</b> leia a receita inteira antes de começar e deixe tudo picado e separado na bancada. Cozinhar com tudo à mão é 80% do caminho pra não queimar nada.</div>
"""), sumario="Como usar este livro")

# ---------------------------------------------------------------- história + destaque
add(em(f"""
<span class="kicker">Receita nº 01</span>
<h2 class="titulo-pagina" style="font-size:34pt">A receita que<br>salvou meu encontro</h2>
<div class="cartao">
<p>A cozinha cheirava a arroz queimado. A mãe da Júlia, chef profissional, olhou a panela do risoto, olhou pra mim e só falou: <b>"tem macarrão aí?"</b>.</p>
<p>Tinha. Tinha também manteiga, um limão meio esquecido na fruteira e um pedaço de parmesão. Eu esperava um sermão. Ganhei uma aula de 15 minutos.</p>
<p>O segredo, ela explicou, é a <b>água do cozimento</b>: o amido que o macarrão solta transforma manteiga e queijo num molho cremoso, sem creme de leite, sem nada complicado. O limão deixa tudo fresco. A pimenta-do-reino dá a cara de restaurante.</p>
<p>Comemos os três na mesa da sala, com a janela aberta pra fumaça sair. No fim, ela disse que o risoto "tinha potencial". A Júlia riu. Eu considero isso uma vitória.</p>
<p style="margin:0"><b>Essa é a primeira receita que eu te recomendo aprender.</b> Faça duas vezes sozinho antes do grande dia e você vai ter um prato coringa pra vida inteira.</p>
</div>
<div class="linha-tempo">
  <div><b>0 min</b>Água no fogo. Rale o limão e o queijo.</div>
  <div><b>3 min</b>Macarrão na panela. Separe a frigideira.</div>
  <div><b>12 min</b>Reserve a água e escorra.</div>
  <div><b>15 min</b>Molho cremoso, prato na mesa.</div>
</div>
"""), classe="historia", sumario="A receita que salvou meu encontro")

add(em(receita_html(DESTAQUE, 1, "Destaque", destaque=True)), classe="receita destaque",
    sumario=f"01 · {DESTAQUE['titulo']}", nivel=2)

# ---------------------------------------------------------------- seções de receitas
num = 1
for i, sec in enumerate(SECOES, start=1):
    itens = ""
    n0 = num
    for r in sec["receitas"]:
        n0 += 1
        itens += f'<div><b>{n0:02d}</b>{r["titulo"]}</div>'
    add(em(f"""
<div class="bigemoji">{sec['emoji']}</div>
<div class="parte">Parte {i}</div>
<h2>{sec['titulo']}</h2>
<p>{sec['texto']}</p>
<div class="lista-div">{itens}</div>
"""), classe="divisoria", sumario=sec["titulo"], nivel=0)
    for r in sec["receitas"]:
        num += 1
        add(em(receita_html(r, num, sec["titulo"])), classe="receita",
            sumario=f"{num:02d} · {r['titulo']}", nivel=2)

# ---------------------------------------------------------------- bônus
add(em("""
<div class="bigemoji">🎁</div>
<div class="parte">Parte 4</div>
<h2>Bônus</h2>
<p>Tudo o que eu queria que alguém tivesse me falado antes de ligar o fogão: o kit mínimo, cardápios com cronograma, lista de compras e os erros que quase queimaram a minha cozinha.</p>
<div class="lista-div">
  <div><b>★</b>Kit básico de cozinha (o mínimo)</div>
  <div><b>★</b>Cardápio: primeiro encontro</div>
  <div><b>★</b>Cardápio: almoço de família</div>
  <div><b>★</b>Cardápio: jantar com amigos</div>
  <div><b>★</b>Lista de compras pra imprimir</div>
  <div><b>★</b>10 erros que quase queimaram minha cozinha</div>
</div>
"""), classe="divisoria", sumario="Bônus", nivel=0)

KIT = [
    ("🍲", "Panela grande (4 a 5 litros)", "Para macarrão. Panela pequena = água que para de ferver e massa grudada."),
    ("🍳", "Frigideira antiaderente grande + tampa", "De 26 a 28 cm. A tampa também serve pra abafar fogo (veja os 10 erros)."),
    ("🥘", "Panela média com tampa", "Molhos, strogonoff, curry, brigadeiro."),
    ("🔪", "Faca do chef (20 cm) afiada", "Faca cega escorrega e corta você, não a cebola. Uma faquinha de legumes completa."),
    ("🪵", "Duas tábuas de corte", "Uma só para carnes cruas, outra para o resto. Pano úmido embaixo pra não escorregar."),
    ("🥄", "Espátula de silicone + pegador", "A espátula raspa o fundo; o pegador (pinça) vira, serve e enrola macarrão."),
    ("🫗", "Escorredor", "E uma caneca pra separar a água do macarrão antes de escorrer."),
    ("🧀", "Ralador de 4 faces", "Queijo, raspas de limão, alho, gengibre. Item mais subestimado da cozinha."),
    ("🍽️", "Assadeira média + papel-manteiga", "Sobrecoxa, salmão, legumes. O papel economiza meia hora de louça."),
    ("📏", "Xícara e colheres medidoras", "Kit barato. Acaba com o \"mais ou menos\" que deu errado."),
    ("🌡️", "Termômetro culinário (opcional)", "Barato e acaba com a dúvida do \"será que o frango está cozido?\"."),
    ("🧤", "Luva térmica e pano de prato", "A luva na mão, o pano longe do fogão. Sempre."),
]
kit_html = "".join(
    f'<div class="item"><span class="ic">{e}</span><div><h4>{t}</h4><p>{d}</p></div></div>' for e, t, d in KIT
)
add(em(f"""
<span class="kicker">Bônus 1</span>
<h2 class="titulo-pagina">Kit básico de cozinha <span class="marca">(o mínimo)</span></h2>
<p class="lead">Você não precisa de batedeira planetária nem de faca japonesa. Com estes 12 itens dá pra fazer todas as receitas do livro.</p>
<div class="kit">{kit_html}</div>
<div class="nota"><b>Não tem liquidificador?</b> O pesto (nº 10) pode ser feito picando tudo bem fininho na faca, e a mousse (nº 21) pode ser batida com fouet ou garfo por uns 5 minutos. Fica um pouco mais rústico, mas fica ótimo.</div>
"""), sumario="Kit básico de cozinha (o mínimo)")

CARDAPIOS = [
    {
        "titulo": "Primeiro encontro",
        "emoji": "💛",
        "info": [("Pessoas", "2"), ("Custo", "baixo a médio"), ("Mão na massa", "cerca de 45 min no total")],
        "lead": "O cardápio da noite do alarme, só que sem o alarme. A sobremesa fica pronta antes, a entrada é rápida e o macarrão é feito na hora, enquanto vocês conversam na cozinha.",
        "pratos": [("Entrada", "🍅", "Bruschetta de tomate e manjericão", "receita 02"),
                   ("Principal", "🍋", "Macarrão cremoso de limão", "receita 01 (+ camarão, receita 17, se quiser)"),
                   ("Sobremesa", "💛", "Mousse de maracujá", "receita 21 (ou morangos com chocolate, 25)")],
        "crono": [
            ("De manhã", "ou pelo menos 4 h antes", ["Faça a mousse e a calda e leve à geladeira. Compre o pão.", "Lave a louça que estiver na pia. Sério."]),
            ("60 min", "antes", ["Arrume a mesa: guardanapo, copos, uma vela sem cheiro forte (longe de qualquer pano).", "Corte o tomate da bruschetta, tempere e deixe na geladeira.", "Rale o parmesão e a casca do limão, esprema o suco. Deixe tudo em potinhos.", "Tome banho. Ninguém quer um cozinheiro cheirando a alho antes da hora."]),
            ("30 min", "antes", ["Fatie o pão e deixe pincelado com azeite.", "Encha a panela grande com água e sal e deixe tampada no fogão (ainda desligado).", "Separe frigideira, pegador, caneca e escorredor."]),
            ("10 min", "antes", ["Toste o pão e esfregue o alho. Desligue o fogo.", "Coloque uma música, abra a janela da cozinha e ligue o fogo da água."]),
            ("Chegou!", "", ["Monte a bruschetta e sirva.", "Macarrão na água. Em 15 minutos, jantar na mesa: termine o molho na frente da pessoa (é charmoso).", "Mousse direto da geladeira, com a calda por cima."]),
        ],
    },
    {
        "titulo": "Almoço de família",
        "emoji": "🏡",
        "info": [("Pessoas", "6"), ("Custo", "médio"), ("Mão na massa", "cerca de 1 h no total")],
        "lead": "Feito pra impressionar sogra, avó e tia exigente. O forno trabalha sozinho e você fica livre pra conversar.",
        "pratos": [("Entrada", "🥣", "Pastinha de ricota com ervas", "receita 06"),
                   ("Principal", "🥔", "Sobrecoxa assada com batatas", "receita 14 (faça 1,5×: 12 sobrecoxas em 2 assadeiras)"),
                   ("Sobremesa", "🥧", "Torta de limão no copo", "receita 24")],
        "crono": [
            ("Véspera", "", ["Faça a torta de limão nos copos e guarde na geladeira.", "Confira se as assadeiras cabem juntas no forno."]),
            ("60 min", "antes", ["Preaqueça o forno a 220 °C.", "Corte batatas e cebolas, tempere e monte as assadeiras com as sobrecoxas.", "Assadeiras no forno uns 55 minutos antes de servir. Coloque um timer!"]),
            ("30 min", "antes", ["Faça a pastinha de ricota e leve à geladeira.", "Arrume a mesa e lave o que sujou.", "Gire as assadeiras de posição no forno (a de cima vai pra baixo), para dourarem por igual."]),
            ("10 min", "antes", ["Monte uma salada verde simples: folhas, tomate, azeite, limão e sal.", "Confira o ponto do frango: 74 °C perto do osso, caldo claro.", "Tire do forno e deixe descansar 5 minutos."]),
            ("Na mesa", "", ["Leve as assadeiras direto pra mesa, sobre um descanso de panela.", "Sobremesa: tire os copos da geladeira só na hora."]),
        ],
    },
    {
        "titulo": "Jantar com amigos",
        "emoji": "🎉",
        "info": [("Pessoas", "4 a 6"), ("Custo", "baixo"), ("Mão na massa", "cerca de 1 h no total")],
        "lead": "Comida pra beliscar, conversar e repetir. Tudo dobra fácil se aparecer mais gente (sempre aparece).",
        "pratos": [("Petiscos", "🥑", "Guacamole + queijo coalho com mel", "receitas 05 e 03"),
                   ("Principal", "🍲", "Strogonoff de frango", "receita 12 (com arroz e batata palha)"),
                   ("Sobremesa", "🍫", "Brigadeiro de colher", "receita 22")],
        "crono": [
            ("2 h antes", "", ["Faça o brigadeiro e distribua nos potinhos (serve frio ou em temperatura ambiente).", "Corte o frango, a cebola e o alho do strogonoff e guarde na geladeira."]),
            ("60 min", "antes", ["Faça o arroz e deixe tampado.", "Pique tomate, cebola roxa e coentro do guacamole (o abacate fica pra depois)."]),
            ("30 min", "antes", ["Faça o strogonoff até antes do creme de leite. Desligue e deixe tampado.", "Separe tigelas, chips e batata palha."]),
            ("10 min", "antes", ["Amasse o abacate e finalize o guacamole.", "Doure o queijo coalho e regue com mel na hora de servir."]),
            ("Hora do jantar", "", ["Reaqueça o strogonoff em fogo baixo, junte o creme de leite sem ferver.", "Monte uma \"mesa de self-service\": cada um se serve."]),
        ],
    },
]

for i, c in enumerate(CARDAPIOS, start=2):
    pratos = "".join(
        f'<div class="prato"><small>{t}</small><span class="e">{e}</span><b>{n}</b><span>{ref}</span></div>'
        for t, e, n, ref in c["pratos"])
    crono = "".join(
        f'<div class="bloco"><h4><span>{a}</span>{b}</h4><ul>' + "".join(f"<li>{x}</li>" for x in itens) + "</ul></div>"
        for a, b, itens in c["crono"])
    info = "".join(f"<div>{k}: <b>{v}</b></div>" for k, v in c["info"])
    add(em(f"""
<span class="kicker">Bônus {i} · Cardápio pronto</span>
<h2 class="titulo-pagina">{c['emoji']} {c['titulo']}</h2>
<div class="cardapio"><div class="info">{info}</div></div>
<p class="lead" style="margin-bottom:5mm">{c['lead']}</p>
<div class="menu-cartao">{pratos}</div>
<h3 style="font-size:12pt;margin-bottom:4mm">Cronograma</h3>
<div class="cronograma">{crono}</div>
"""), classe="cardapio", sumario=f"Cardápio: {c['titulo'].lower()}")

LISTA = [
    ("Hortifrúti", ["2 limões-sicilianos (ou taiti grandes)", "3 tomates maduros", "1 maço de manjericão", "1 cabeça de alho", "1 maracujá (para a calda)", "Hortelã (opcional, para decorar)"]),
    ("Padaria", ["1 pão italiano ou baguete"]),
    ("Frios e laticínios", ["Manteiga (200 g)", "Parmesão (100 g, em pedaço)", "1 caixinha de creme de leite (200 g)"]),
    ("Mercearia", ["500 g de espaguete", "1 lata de leite condensado", "Suco de maracujá concentrado (sem açúcar)", "Azeite de oliva", "Pimenta-do-reino em grão ou moída", "Sal e açúcar"]),
    ("Opcional: camarão", ["400 g de camarão médio limpo (congelado)", "1 maço de salsinha"]),
    ("Não esqueça", ["Papel-toalha", "Guardanapos", "Gelo e água com gás", "Algo pra ouvir (playlist pronta)"]),
]
lista_html = "".join(
    f"<div><h4>{t}</h4><ul>" + "".join(f'<li><span class="caixa"></span>{x}</li>' for x in itens) + "</ul></div>"
    for t, itens in LISTA)
add(em(f"""
<span class="kicker">Bônus 5 · Pra imprimir</span>
<h2 class="titulo-pagina">Lista de compras: <span class="marca">primeiro encontro</span></h2>
<p class="lead">Tudo do cardápio da página do primeiro encontro (bruschetta, macarrão de limão e mousse) para 2 pessoas, com folga. Imprima, marque o que já tem em casa e leve o resto.</p>
<div class="recorte"><div class="lista-grid">{lista_html}</div></div>
"""), sumario="Lista de compras pra imprimir")

DESPENSA = ["Sal", "Pimenta-do-reino", "Azeite", "Óleo", "Alho", "Cebola", "Limão", "Manteiga",
            "Açúcar", "Farinha de trigo", "Amido de milho", "Páprica doce", "Orégano", "Shoyu",
            "Tomate pelado (lata)", "Macarrão (2 tipos)", "Arroz", "Leite condensado",
            "Creme de leite", "Parmesão"]
desp = "".join(f'<li><span class="caixa"></span>{x}</li>' for x in DESPENSA)
linhas = "".join('<li><span class="caixa"></span></li>' for _ in range(20))
add(em(f"""
<span class="kicker">Bônus 5 · Pra imprimir</span>
<h2 class="titulo-pagina">Minha lista + <span class="marca">despensa básica</span></h2>
<p class="lead">À esquerda, o que vale a pena ter sempre em casa (com isso, metade das receitas do livro sai sem ir ao mercado). À direita, sua lista em branco.</p>
<div class="recorte"><div class="lista-grid">
  <div><h4>Despensa básica</h4><ul>{desp}</ul></div>
  <div><h4>Minha lista</h4><ul class="linhas">{linhas}</ul></div>
</div></div>
"""), sumario="Minha lista + despensa básica")

ERROS = [
    ("Jogar água em óleo pegando fogo", "A água afunda, vira vapor na hora e espalha óleo em chamas pela cozinha. É o erro mais perigoso desta lista.",
     "<b>Desligue o fogo</b>, cubra a panela com a tampa ou uma assadeira e deixe tampada até esfriar. Não carregue a panela. Se o fogo sair do controle, saia de casa e ligue <b>193</b> (Bombeiros)."),
    ("Deixar a panela \"só um minutinho\"", "Foi assim que o meu risoto virou carvão. O minutinho vira dez, sempre.",
     "Coloque um <b>timer no celular</b> pra tudo e, com óleo quente ou frigideira no fogo alto, não saia da cozinha."),
    ("Cabo da panela virado pra fora", "Um esbarrão e a panela de água fervendo vai pro chão (ou pra sua perna).",
     "Vire sempre os cabos <b>pra dentro do fogão</b>, longe da beirada e de outra boca acesa."),
    ("Pano de prato do lado da chama", "Pano, papel-toalha, embalagem e manga larga pegam fogo muito rápido.",
     "Deixe tudo isso <b>longe das bocas</b>. Se for usar vela na mesa, nunca perto de guardanapo e nunca sozinha."),
    ("Faca cega e dedos esticados", "Faca cega exige força e escorrega. Dedo esticado é alvo.",
     "Faca afiada, <b>dedos dobrados em \"garra\"</b> segurando o alimento e um pano úmido embaixo da tábua pra ela não deslizar."),
]
ERROS2 = [
    ("Comida molhada no óleo quente", "Água + óleo quente = respingo. Foi assim que conheci a pomada de queimadura.",
     "<b>Seque bem</b> peixe, frango e camarão e coloque na frigideira afastando o alimento de você, nunca jogando."),
    ("Mesma tábua pro frango cru e pra salada", "Bactérias do frango cru passam pra comida que não vai ao fogo.",
     "Tábuas separadas, ou lave muito bem com água quente e sabão antes de reutilizar. <b>Não lave frango cru na pia</b>."),
    ("Descongelar carne em cima da pia", "Fora da geladeira, a parte de fora esquenta enquanto o meio ainda está congelado.",
     "Descongele <b>na geladeira</b> (de véspera) ou em saco fechado dentro de água fria, trocando a água a cada 30 minutos."),
    ("Provar caramelo e brigadeiro quentes", "Açúcar derretido passa dos 150 °C e gruda na pele.",
     "Espere esfriar num pratinho antes de provar. Nada de dedo na panela, por mais tentador que seja."),
    ("Atender a porta com o fogo aceso", "A visita chegou 40 minutos adiantada e eu abandonei uma panela no fogo alto. Você já sabe como terminou.",
     "<b>Desligue o fogo antes</b> de sair da cozinha. Sentiu cheiro de gás? Não acenda luz nem fósforo, feche o registro, abra as janelas, saia e ligue para a distribuidora ou para o <b>193</b>."),
]


def erros_html(lista, inicio):
    out = ""
    for k, (t, p, f) in enumerate(lista, start=inicio):
        out += f'<div class="erro-item"><div class="n">{k}</div><div><h4>{t}</h4><p>{p}</p><div class="faca">{em("✅")} <b>Faça assim:</b> {f}</div></div></div>'
    return out


add(em(f"""
<span class="kicker">Bônus 6</span>
<h2 class="titulo-pagina">10 erros que quase <span class="marca">queimaram minha cozinha</span></h2>
<div class="alerta">🔥 <b>Detector de fumaça não é timer.</b> Ri de mim à vontade, mas leia esta parte com atenção: são erros reais e todos têm solução simples.</div>
<div class="erros">{erros_html(ERROS, 1)}</div>
"""), sumario="10 erros que quase queimaram minha cozinha")
add(em(f"""
<span class="kicker">Bônus 6 · continuação</span>
<div class="erros" style="margin-top:2mm">{erros_html(ERROS2, 6)}</div>
<div class="nota" style="margin-top:7mm"><b>Queimadura leve?</b> Água corrente fria (não gelada) por 20 minutos. Nada de pasta de dente, manteiga ou gelo direto. Se for grande, fizer bolha extensa ou atingir rosto, mãos ou articulações, procure atendimento médico.</div>
"""))

# ---------------------------------------------------------------- final
add(em(f"""
<span class="kicker">Fim (do livro, não da sua carreira na cozinha)</span>
<div class="grande">Agora é com você. 🍝</div>
<div class="cartao">
<p>Minha sugestão: escolha <b>uma receita desta semana</b> e faça duas vezes. Na primeira você aprende, na segunda você faz bonito. Depois, monte um dos cardápios e chame alguém.</p>
<p>E se der errado? Abra a janela, ria, e faça o macarrão de limão. Funcionou comigo, na frente de uma chef profissional.</p>
<p style="margin:0">Me conta como foi lá no canal <b>{CANAL}</b>. Se a sua história for pior que a minha, quem sabe ela não vira vídeo? 😅</p>
</div>
<div class="cartao" style="background:#1E1C24;color:#fff">
<p style="margin:0"><b style="color:#FFD23F">Fez uma receita?</b> Tira foto do prato montado com a dica "pra impressionar" e me marca. Eu adoro ver.</p>
</div>
<div class="legal">
© 2026 {CANAL}. Todos os direitos reservados. Este e-book é de uso pessoal: não é permitido revender, compartilhar ou distribuir o arquivo, no todo ou em parte.<br>
As receitas são orientações caseiras para iniciantes. Confira sempre alergias e restrições de quem vai comer, siga as indicações de cozimento seguro e as instruções dos fabricantes dos seus equipamentos. Este material não substitui orientação de nutricionista ou médico.
</div>
"""), classe="final")

# ---------------------------------------------------------------- sumário
itens = []
for html_pg, titulo, nivel, n in paginas:
    if not titulo:
        continue
    if nivel == 0:
        itens.append(f'<li class="grupo"><span class="t">{titulo}</span><span class="pontos"></span><span class="p">{n}</span></li>')
    elif nivel == 2:
        num_txt, nome = titulo.split(" · ", 1)
        itens.append(f'<li><span class="n">{num_txt}</span><span class="t">{nome}</span><span class="pontos"></span><span class="p">{n}</span></li>')
    else:
        itens.append(f'<li><span class="t">{titulo}</span><span class="pontos"></span><span class="p">{n}</span></li>')

sumario_html = f"""
<span class="kicker">Sumário</span>
<h2 class="titulo-pagina" style="margin-bottom:3mm">O que tem <span class="marca">aqui dentro</span></h2>
<ol>{''.join(itens)}</ol>
"""
pg = paginas[SUMARIO_IDX]
paginas[SUMARIO_IDX] = (
    f'<section class="page sumario">{em(sumario_html)}{rodape(pg[3])}</section>', None, 1, pg[3])

doc = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>{TITULO}: {SUBTITULO}</title>
<link rel="stylesheet" href="style.css">
</head>
<body>
{''.join(p[0] for p in paginas)}
</body>
</html>
"""
with open(os.path.join(AQUI, "ebook.html"), "w", encoding="utf-8") as f:
    f.write(doc)
print(f"ebook.html gerado: {len(paginas)} páginas")
