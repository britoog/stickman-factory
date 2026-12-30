# -*- coding: utf-8 -*-
"""Gera ebook.html do guia "15 Minutos em Casa" (depois: node render.js gera PDF, capa e mockup).
Reaproveita o visual dos outros e-books (style.css + extras.css)."""
import os
import re

AQUI = os.path.dirname(os.path.abspath(__file__))
TITULO = "15 Minutos em Casa"
SUBTITULO = "o plano de 4 semanas pra sair do sofá com uma cadeira e uma parede"
CANAL = "Era Pra Ser Simples"

EMOJI_RE = re.compile("([\U0001F300-\U0001FAFF☀-➿⭐⬆↔-↪⏰-⏺]️?)")


def em(t):
    return EMOJI_RE.sub(r'<span class="emoji">\1</span>', t)


paginas = []


def rodape(n):
    return f'<div class="rodape"><span>{TITULO} · {CANAL}</span><span class="num">{n}</span></div>'


def add(conteudo, classe="", sumario=None, nivel=1, sem_rodape=False):
    n = len(paginas) + 1
    paginas.append((f'<section class="page {classe}">{em(conteudo)}{"" if sem_rodape else rodape(n)}</section>',
                    sumario, nivel, n))


def passos(lista):
    return '<ol class="passos-lista">' + "".join(f"<li>{x}</li>" for x in lista) + "</ol>"


def itens(lista):
    return '<div class="legenda">' + "".join(
        f'<div class="item"><span class="ic">{e}</span><div><h4>{t}</h4><p>{p}</p></div></div>' for e, t, p in lista
    ) + "</div>"


def erros(lista, inicio=1):
    return '<div class="erros">' + "".join(
        f'<div class="erro-item"><div class="n">{k}</div><div><h4>{t}</h4><p>{p}</p>'
        f'<div class="faca">✅ <b>Faça assim:</b> {f}</div></div></div>'
        for k, (t, p, f) in enumerate(lista, start=inicio)) + "</div>"


def tabela(cab, linhas, classe="medidas"):
    th = "".join(f"<th>{c}</th>" for c in cab)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in l) + "</tr>" for l in linhas)
    return f'<table class="{classe}"><tr>{th}</tr>{tr}</table>'


def divisoria(n, emoji, titulo, texto, lista):
    add(f"""<div class="bigemoji">{emoji}</div><div class="parte">Parte {n}</div><h2>{titulo}</h2><p>{texto}</p>
<div class="lista-div">{''.join(f'<div><b>★</b>{x}</div>' for x in lista)}</div>""",
        classe="divisoria", sumario=titulo, nivel=0)


# ---------------------------------------------------------------- capa
def pagina(kicker, titulo, marca, lead, corpo):
    """Página padrão. Referências a outras páginas: [[título do sumário]] vira o número."""
    add(f'<span class="kicker">{kicker}</span><h2 class="titulo-pagina">{titulo} <span class="marca">{marca}</span></h2>'
        f'<p class="lead">{lead}</p>{corpo}', sumario=f"{titulo} {marca}")


def nota(t):
    return f'<div class="nota" style="margin-top:5mm">{t}</div>'


def alerta(t):
    return f'<div class="alerta" style="margin-top:5mm">⚠️ {t}</div>'


def checklist(lista):
    return '<ul class="checklist">' + "".join(f'<li><span class="box"></span><span>{x}</span></li>' for x in lista) + "</ul>"


add(f"""
<div class="topo"><span>Guia prático</span><span class="selo-canal">{CANAL}</span></div>
<div class="miolo">
  <h1>15 Minutos<br><span class="fundo">em Casa</span></h1>
  <div class="sub">O plano de 4 semanas pra sair do sofá usando uma cadeira, uma parede e nenhuma catraca.</div>
</div>
<div class="prato-wrap">
  <div class="prato"><span class="comida emoji">🪑</span></div>
  <span class="flutua emoji" style="right:118mm;bottom:96mm;transform:rotate(-12deg)">⏱️</span>
  <span class="flutua emoji" style="right:30mm;bottom:150mm;transform:rotate(10deg)">👟</span>
  <span class="flutua emoji" style="right:12mm;bottom:112mm">💧</span>
</div>
<div class="tag"><b>Inclui calendário pra porta da geladeira</b><span>E três versões de cada movimento: leve, normal e com desafio.</span></div>
<div class="autor">do canal {CANAL}</div>
""", classe="capa", sem_rodape=True)
SUMARIO_IDX = len(paginas)
add("", classe="sumario")

add(f"""
<span class="kicker">Antes de tudo</span>
<h2 class="titulo-pagina">Três anos <span class="marca">e duas visitas</span></h2>
<div class="texto">
<p>No canal {CANAL}, o Beto pagou academia por três anos e foi duas vezes. Uma delas, pra buscar o guarda-chuva. Quando tentou cancelar, virou aluno do mês, depois professor por engano, e descobriu que a única aula de que gostou era a de sentar e levantar de uma cadeira.</p>
<p>A história é inventada. O problema, não: muita gente não larga o exercício por preguiça, e sim porque <b>o plano era grande demais</b>. Uma hora, cinco vezes por semana, com deslocamento, roupa e culpa. Na primeira semana ruim, acaba.</p>
<div class="balao">💡 O melhor treino pra quem está parado é aquele que cabe num dia ruim.</div>
<p>Aqui a sessão tem quinze minutos, contando o aquecimento. Você usa uma cadeira firme e uma parede. São <b>oito movimentos</b>, que mudam pouco de uma semana pra outra, pra você não precisar decidir nada.</p>
<p>O que este guia <b>não</b> promete: quilos a menos, barriga nova ou prazo pra resultado. O que ele oferece é um começo pequeno, claro e fácil de repetir.</p>
<p class="assinatura">Pode começar de meia 🧦<br><span style="font-weight:500;font-size:10pt;color:#5B5866">do canal {CANAL}</span></p>
</div>
""", sumario="Três anos e duas visitas")

pagina("Leia primeiro", "É seguro", "pra mim?", "Movimento leve serve pra maioria das pessoas. Mas algumas precisam de uma conversa antes.", '<h3 class="sub3">Fale com um profissional de saúde antes de começar se você</h3>' + checklist([
    "Tem problema de coração, pressão alta sem controle, diabetes ou doença nos pulmões", "Sente dor no peito, falta de ar fora do comum, tontura ou desmaio",
    "Está grávida ou teve bebê há pouco tempo", "Fez cirurgia recente ou tem lesão, hérnia ou dor forte nas articulações", "Tem osteoporose, perde o equilíbrio ou já caiu no último ano",
    "Toma remédio que mexe com pressão, batimento ou equilíbrio", "Está parado há muitos anos e ficou com alguma dúvida"]) +
    alerta("<b>Pare na hora</b> se sentir dor ou aperto no peito, falta de ar intensa, tontura, enjoo forte ou dor aguda. Se não passar logo com o repouso, ou se for no peito, ligue <b>192 (SAMU)</b>.") +
    nota("Este guia é informativo e igual pra todo mundo. Ele não foi feito sob medida pra você e não substitui a avaliação de um médico ou de um profissional de educação física."))

pagina("Como usar", "O método", "em 5 regras", "Poucas regras, pra sobrar energia pro resto.", itens([
    ("⏱️", "1. Quinze minutos, e acabou", "Marque no relógio. Quando tocar, pare, mesmo que esteja animado. Vontade de voltar amanhã vale mais."),
    ("🗓️", "2. Três dias por semana", "Segunda, quarta e sexta, por exemplo. Nos outros dias, caminhe um pouco ou descanse."),
    ("🗣️", "3. O teste da conversa", "Você deve conseguir falar uma frase inteira durante o movimento. Não consegue? Diminua."),
    ("🪜", "4. Três versões", "Todo movimento tem versão leve, normal e com desafio. Trocar pra leve não é falhar, é usar o plano."),
    ("✅", "5. O dia de 2 minutos", "Dia péssimo? Faça só a página [[O dia de 2 minutos]] e marque no calendário. Conta."),
]) + nota("<b>De onde vem a ideia:</b> a Organização Mundial da Saúde recomenda aos adultos de 150 a 300 minutos por semana de atividade moderada, mais fortalecimento em dois dias ou mais. E lembra que alguma atividade é melhor do que nenhuma. Este plano é a rampa de entrada, não a meta final."))

divisoria(1, "🪑", "Preparar", "Cinco minutos hoje economizam cinquenta desculpas depois.", ["O que você precisa", "Quando encaixar", "O aquecimento", "A volta à calma"])
pagina("Preparar", "O que você", "precisa", "Provavelmente já está tudo em casa.", tabela(["Item", "Como deve ser"], [
    ["Cadeira", "Firme, sem rodinhas, sem dobrar e encostada na parede. Banco e sofá macio não servem."], ["Parede", "Livre, sem quadro nem prateleira na altura da cabeça."],
    ["Chão", "Seco e sem tapete solto. Tire brinquedos e fios."], ["Pés", "Tênis ou descalço. Meia lisa em piso liso escorrega."], ["Roupa", "Qualquer uma em que você consiga agachar. Jeans, só na história."],
    ["Relógio", "O cronômetro do celular, longe da mão, pra não virar rede social."], ["Água", "Um copo por perto."],
]) + nota("<b>Teste da cadeira:</b> empurre o encosto com força contra a parede e sente devagar. Se ela andar, ranger ou balançar, escolha outra.")
   + nota("<b>Espaço:</b> abra os braços e dê um passo pra cada lado. Se não bateu em nada, cabe."))
pagina("Preparar", "Quando", "encaixar", "Não procure tempo. Cole o treino em algo que já acontece.", tabela(["Depois de...", "Funciona bem pra quem", "Cuidado"], [
    ["Escovar os dentes de manhã", "acorda e já levanta", "aqueça um pouco mais, o corpo está frio"], ["Passar o café", "trabalha em casa", "deixe o café esperando, não o contrário"], ["Chegar do trabalho", "precisa mudar de assunto", "não sente no sofá antes"],
    ["Pôr as crianças pra dormir", "só tem a noite", "escolha a versão leve se atrapalhar o sono"], ["A novela ou o jogo", "não quer perder nada", "dá pra fazer na frente da TV"],
]) + '<div class="cartao-claro" style="margin-top:6mm"><b>Preencha a sua frase</b><br><br>"Toda ____________, ____________ e ____________, depois de ______________________, eu faço quinze minutos na ______________________."</div>'
   + nota("Espere cerca de uma a duas horas depois de uma refeição grande."))
pagina("Preparar", "O aquecimento", "de 3 minutos", "Sempre igual, antes de toda sessão. Trinta segundos cada.", passos([
    "<b>Marchar no lugar</b>, sem pressa, balançando os braços.", "<b>Círculos com os ombros</b>: quinze segundos pra trás, quinze pra frente.", "<b>Abrir e fechar os braços</b>, como quem abraça e solta.",
    "<b>Girar o tronco de leve</b> pra um lado e pro outro, com os pés no chão.", "<b>Subir na ponta dos pés</b> e descer, com a mão na parede.", "<b>Marchar de novo</b>, agora subindo um pouco mais os joelhos."]) +
    nota("No fim, você deve estar um pouco mais quente e respirando um pouco mais rápido. Se estiver ofegante, foi rápido demais."))
pagina("Preparar", "A volta à calma", "de 2 minutos", "Alongamento sem dor e sem balançar. Respire normalmente.", passos([
    "<b>Caminhe pela sala</b> por trinta segundos.", "<b>Panturrilha:</b> mãos na parede, uma perna atrás com o calcanhar no chão. Quinze segundos de cada lado.",
    "<b>Parte de trás da coxa:</b> sentado na ponta da cadeira, uma perna esticada, incline um pouco o corpo com as costas retas. Quinze segundos de cada lado.",
    "<b>Peito:</b> em pé, mãos juntas atrás do corpo, abra os ombros. Quinze segundos.", "<b>Três respirações lentas</b>, soltando o ar devagar."]) +
    nota("Alongar deve dar uma sensação de esticar, nunca de dor. Se a perna formigar, volte um pouco."))

divisoria(2, "💪", "Os 8 movimentos", "Leia uma vez, experimente sem contar e só depois comece o plano.", ["Sentar e levantar", "Flexão na parede", "Marcha", "Ponta dos pés", "Ponte", "Joelho na cadeira", "Equilíbrio", "Prancha na parede"])
CADEIRA = ["M42 66 V185", "M42 130 H96 V185"]
# (cabeça, traços do corpo, parede em x ou None, cadeira?)
_PE = "M95 108 L99 146 L97 185 H112"
FIGURAS = {
    1: [("Sentado", (80, 58), ["M78 78 L74 126 L116 130 L113 185 H128", "M78 90 L120 92"], None, True), ("Em pé", (105, 30), ["M105 50 V108 L108 146 L106 185 H121", "M105 64 L145 68"], None, True)],
    2: [("Braços esticados", (98, 40), ["M93 59 L82 115 L64 185 H80", "M91 72 L168 74"], 170, False), ("Cotovelos dobrados", (134, 54), ["M126 72 L104 122 L64 185 H80", "M123 82 L134 112 L168 82"], 170, False)],
    3: [("Um joelho", (100, 30), ["M100 50 V108 V185 H115", "M100 108 L136 116 L131 156 H146", "M100 64 L80 86 L70 108", "M100 64 L118 88 L138 74"], None, False), ("O outro", (100, 30), ["M100 50 V108 V185 H85", "M100 108 L64 116 L69 156 H54", "M100 64 L120 86 L130 108", "M100 64 L82 88 L62 74"], None, False)],
    4: [("Calcanhar no chão", (110, 34), ["M110 54 V112 V185 H128", "M110 68 L166 78"], 168, False), ("Na ponta dos pés", (110, 20), ["M110 40 V98 V168 L126 185", "M110 54 L166 70"], 168, False)],
    5: [("Quadril no chão", (30, 172), ["M50 176 H106 L132 136 L140 185 H156", "M56 180 H92"], None, False), ("Quadril no alto", (30, 172), ["M50 176 L104 146 L134 130 L140 185 H156", "M56 180 H92"], None, False)],
    6: [("Tronco inclinado", (70, 60), ["M71 80 L78 126 L118 130 L115 185 H130", "M72 92 L62 126"], None, True), ("Joelho sobe", (70, 60), ["M71 80 L78 126 L118 130 L115 185 H130", "M78 126 L112 96 L126 134 H140", "M72 92 L62 126"], None, True)],
    7: [("Mão no apoio", (105, 30), ["M105 50 V108 V185 H121", "M105 64 L166 84"], 168, False), ("Um pé sai do chão", (105, 30), ["M105 50 V108 V185 H121", "M105 108 L118 142 L90 160 L84 172", "M105 64 L166 84"], 168, False)],
    8: [("Leve: pés perto", (142, 44), ["M138 64 L126 120 L108 185 H124", "M137 76 L166 90 V56"], 168, False), ("Normal: um passo atrás", (136, 52), ["M128 71 L104 122 L62 185 H78", "M126 80 L166 96 V62"], 168, False)],
}


def figura(n):
    out = ""
    for leg, (hx, hy), tr, parede, cad in FIGURAS[n]:
        g = '<path d="M8 189 H192" stroke="#CFCBD9" stroke-width="4"/>'
        if parede:
            g += f'<rect x="{parede + 4}" y="8" width="16" height="179" fill="#E2DECB"/>'
        if cad:
            g += "".join(f'<path d="{c}" stroke="#B98A4E" stroke-width="7"/>' for c in CADEIRA)
        g += "".join(f'<path d="{c}" stroke="#1E1C24" stroke-width="8"/>' for c in tr)
        g += f'<circle cx="{hx}" cy="{hy}" r="18" fill="#FFD23F" stroke="#1E1C24" stroke-width="6"/>'
        out += f'<div><svg viewBox="0 0 200 195" fill="none" stroke-linecap="round" stroke-linejoin="round">{g}</svg><b>{leg}</b></div>'
    return f'<div class="figuras">{out}</div>'


def mov(n, emoji, nome, marca, serve, como, leve, normal, desafio, erro, certo):
    pagina(f"Movimento {n} de 8", nome, marca, f"{emoji} {serve}", figura(n) + passos(como) + tabela(["Versão", "Como fazer"], [["🟢 Leve", leve], ["🟡 Normal", normal], ["🔴 Com desafio", desafio]])
           + '<div style="height:5mm"></div>' + f'<div class="erros"><div class="erro-item"><div class="n">✗</div><div><h4>{erro[0]}</h4><p>{erro[1]}</p><div class="faca">✅ <b>Faça assim:</b> {certo}</div></div></div></div>')
mov(1, "🪑", "Sentar", "e levantar", "Trabalha coxas e glúteos. É o movimento da vida real: cadeira, ônibus, sofá.",
    ["Sente na metade da frente da cadeira, pés na largura do quadril.", "Leve o tronco um pouco pra frente e levante empurrando o chão.", "Fique em pé por um segundo.", "Desça devagar, contando até três, até encostar na cadeira."],
    "Apoie as mãos nas coxas ou nos braços da cadeira.", "Braços esticados pra frente, sem apoio.", "Encoste de leve na cadeira e suba, sem soltar o peso.", ("Despencar na cadeira", "Cair no assento cansa menos e pode machucar as costas."), "desça contando até três. Se não der, use as mãos.")
mov(2, "🧱", "Flexão", "na parede", "Trabalha peito, ombros e braços, sem precisar deitar no chão.",
    ["Fique de frente pra parede, a um braço de distância.", "Mãos na parede, na altura do peito, um pouco mais abertas que os ombros.", "Dobre os cotovelos e leve o corpo inteiro, reto, em direção à parede.", "Empurre de volta soltando o ar."],
    "Pés mais perto da parede.", "Um braço de distância.", "Um passo pra trás, descendo em três segundos.", ("Dobrar o quadril", "Quando só o quadril vai pra frente, o braço quase não trabalha."), "imagine uma tábua da cabeça ao calcanhar.")
mov(3, "🚶", "Marcha", "no lugar", "Acelera a respiração. É a parte que parece caminhada.",
    ["Em pé, costas retas, olhar pra frente.", "Suba um joelho e o braço contrário.", "Pise de leve, com o pé inteiro.", "Mantenha um ritmo em que ainda dá pra conversar."],
    "Sentado na cadeira, subindo um joelho de cada vez.", "Em pé, joelho até uma altura confortável.", "Joelho na altura do quadril, ritmo mais rápido.", ("Prender a respiração", "Acontece quando o ritmo está alto demais."), "cante baixinho uma música. Se faltar ar, diminua.")
mov(4, "🩰", "Ponta", "dos pés", "Trabalha a panturrilha e ajuda no equilíbrio.",
    ["De frente pra parede, com as pontas dos dedos apoiadas nela.", "Suba na ponta dos dois pés.", "Segure um segundo lá em cima.", "Desça devagar até o calcanhar encostar."],
    "Mãos inteiras na parede e subida pequena.", "Só as pontas dos dedos na parede.", "Desça em três segundos.", ("Subir no embalo", "O balanço faz o trabalho no lugar da perna."), "pare um segundo em cima e um embaixo.")
mov(5, "🌉", "Ponte", "no chão", "Trabalha glúteos e a parte de trás das coxas. Bom pra quem passa o dia sentado.",
    ["Deite de costas num tapete firme, joelhos dobrados, pés no chão.", "Aperte os glúteos e suba o quadril até alinhar joelhos, quadril e ombros.", "Segure um segundo.", "Desça devagar."],
    "Suba só metade. Se deitar no chão for difícil, troque por mais um sentar e levantar.", "Subida completa, um segundo em cima.", "Segure três segundos em cima.", ("Subir demais", "Arquear as costas passa o esforço pra lombar."), "pare quando o corpo formar uma linha reta.")
mov(6, "🦵", "Joelho", "na cadeira", "Trabalha a barriga, sentado, sem abdominal no chão.",
    ["Sente na ponta da cadeira, mãos segurando o assento.", "Incline o tronco um pouquinho pra trás, com as costas retas.", "Suba um joelho em direção ao peito.", "Desça devagar e troque de perna."],
    "Suba só o calcanhar, com a ponta do pé no chão.", "Um joelho de cada vez.", "Os dois joelhos juntos, devagar.", ("Afundar as costas", "Curvar a coluna tira o trabalho da barriga."), "cresça a cabeça em direção ao teto antes de cada subida.")
mov(7, "🦩", "Equilíbrio", "num pé só", "Treina o equilíbrio, que quase ninguém lembra de treinar.",
    ["Fique ao lado da parede ou atrás da cadeira encostada nela.", "Apoie a mão e tire um pé do chão, poucos centímetros.", "Olhe pra um ponto fixo.", "Fique o tempo indicado e troque de lado."],
    "Mão inteira apoiada e a ponta do outro pé no chão.", "Um dedo apoiado.", "Mão perto do apoio, sem encostar.", ("Treinar longe do apoio", "Uma queda atrapalha muito mais que um dia parado."), "fique sempre ao alcance da parede, até na versão com desafio.")
mov(8, "📐", "Prancha", "na parede", "Trabalha barriga, costas e ombros ao mesmo tempo.",
    ["Apoie os antebraços na parede, cotovelos na altura dos ombros.", "Dê um passo pra trás, até o corpo ficar inclinado.", "Aperte a barriga e os glúteos.", "Fique parado, respirando."],
    "Pés bem perto da parede.", "Um passo pra trás.", "Dois passos pra trás, corpo mais inclinado.", ("Prender o ar", "É o erro mais comum quando o corpo está parado."), "conte em voz alta. Quem conta, respira.")

divisoria(3, "🗓️", "O plano", "Quatro semanas, três sessões em cada uma. Sempre com aquecimento e volta à calma.", ["Semana 1", "Semana 2", "Semana 3", "Semana 4", "O dia de 2 minutos"])
def semana(n, marca, lead, voltas, linhas, dica):
    pagina(f"Semana {n}", f"Semana {n}:", marca, lead, nota("<b>Em toda sessão:</b> 3 minutos de aquecimento (página [[O aquecimento de 3 minutos]]), cerca de 10 minutos de movimentos e 2 minutos de volta à calma (página [[A volta à calma de 2 minutos]]).")
           + f'<h3 class="sub3">{voltas}</h3>' + tabela(["Dia A e dia C", "Dia B"], linhas) + nota(dica) + '<h3 class="sub3">Marque aqui</h3>' + checklist(["Dia A  ·  como foi? ______________________", "Dia B  ·  como foi? ______________________", "Dia C  ·  como foi? ______________________"]))
semana(1, "só aparecer", "A meta é terminar com a sensação de que dava pra fazer mais.", "Faça 2 voltas. Descanse 30 a 60 segundos entre os movimentos.", [
    ["Sentar e levantar: 6 vezes", "Marcha: 40 segundos"], ["Flexão na parede: 6 vezes", "Ponta dos pés: 8 vezes"], ["Marcha: 30 segundos", "Joelho na cadeira: 6 de cada lado"], ["Equilíbrio: 10 segundos de cada lado", "Prancha na parede: 10 segundos"]],
    "Use a versão <b>leve</b> em tudo, mesmo que pareça fácil. Um pouco de dor muscular no dia seguinte é comum. Dor na articulação, não: troque o movimento.")
semana(2, "pegar o ritmo", "Os mesmos movimentos, com um pouco mais de repetição.", "Faça 2 voltas. Descanse 30 a 45 segundos entre os movimentos.", [
    ["Sentar e levantar: 8 vezes", "Marcha: 60 segundos"], ["Flexão na parede: 8 vezes", "Ponta dos pés: 10 vezes"], ["Marcha: 45 segundos", "Joelho na cadeira: 8 de cada lado"], ["Equilíbrio: 15 segundos de cada lado", "Ponte: 8 vezes"], ["", "Prancha na parede: 15 segundos"]],
    "Escolha <b>um</b> movimento pra passar pra versão normal. Só um. O resto continua leve.")
semana(3, "a semana difícil", "É quando a novidade acaba. Por isso ela quase não muda.", "Faça 2 voltas. Se sobrar tempo, repita o seu movimento preferido.", [
    ["Sentar e levantar: 10 vezes", "Marcha: 60 segundos"], ["Flexão na parede: 10 vezes", "Ponta dos pés: 12 vezes"], ["Marcha: 60 segundos", "Joelho na cadeira: 10 de cada lado"], ["Equilíbrio: 20 segundos de cada lado", "Ponte: 10 vezes"], ["", "Prancha na parede: 20 segundos"]],
    "Perdeu um dia? Não compense fazendo dois. Faça o próximo da lista e siga. Se faltou a semana inteira, volte uma semana e recomece dali.")
semana(4, "do seu jeito", "Agora você escolhe a versão de cada movimento.", "Faça 2 voltas, ou 3 mais curtas, dentro dos 10 minutos.", [
    ["Sentar e levantar: 12 vezes", "Marcha: 75 segundos"], ["Flexão na parede: 12 vezes", "Ponta dos pés: 15 vezes"], ["Marcha: 60 segundos", "Joelho na cadeira: 12 de cada lado"], ["Equilíbrio: 25 segundos de cada lado", "Ponte: 12 vezes"], ["", "Prancha na parede: 25 segundos"]],
    "No último dia, refaça o teste da página [[Antes e depois sem balança]] e compare com o começo.")
pagina("Plano B", "O dia", "de 2 minutos", "Pro dia em que nada deu certo. Vale um X inteiro no calendário.", passos(["<b>30 segundos</b> de marcha no lugar.", "<b>5 vezes</b> sentar e levantar, na versão leve.", "<b>5 flexões</b> na parede.", "<b>30 segundos</b> de respiração lenta, sentado."]) +
    nota("<b>Por que conta:</b> o hábito que você está treinando é o de aparecer. Dois minutos mantêm a porta aberta.") +
    nota("<b>Doente, com febre ou sem dormir?</b> Então é dia de descansar de verdade. Escreva D no calendário e volte quando melhorar.") + '<h3 class="sub3">Troca rápida</h3>' + tabela(["Se hoje incomoda...", "Troque por"], [
    ["o joelho", "ponte e joelho na cadeira, sem dor"], ["o punho", "prancha na parede com os antebraços"], ["as costas", "marcha leve e ponta dos pés"], ["o ombro", "sentar e levantar com as mãos nas coxas"]]) + alerta("Incômodo que volta sempre, piora ou dura mais de alguns dias pede avaliação profissional, não troca de exercício."))

divisoria(4, "🔁", "Não largar", "O segredo não é força de vontade. É deixar fácil.", ["7 desculpas", "Antes e depois sem balança", "Depois da semana 4", "Cancelar sem drama"])
pagina("Não largar", "Sete desculpas", "e uma resposta", "Todas são verdadeiras. Nenhuma precisa ganhar.", tabela(["A desculpa", "O que fazer"], [
    ["Não tenho tempo", "Faça o dia de 2 minutos agora, antes de decidir."], ["Estou cansado", "Comece só o aquecimento. Se depois dele quiser parar, pare."], ["Tenho vergonha", "Feche a porta. Nenhum movimento daqui precisa de plateia."],
    ["Está chovendo", "A sala continua seca."], ["Perdi dois dias", "O plano continua no próximo dia da lista. Não zera."], ["É pouco, não adianta", "É mais do que ontem. E dá pra repetir."], ["Segunda eu começo", "Hoje, 5 vezes sentar e levantar. Segunda, a semana 1."],
]) + '<h3 class="sub3">Três ajudas que não dependem de vontade</h3>' + passos(["<b>Deixe a cadeira no lugar</b> desde a noite anterior.", "<b>Cole o calendário</b> na geladeira, com uma caneta pendurada.", "<b>Combine com alguém:</b> uma mensagem de \"feito\" por dia, sem foto e sem cobrança."]))
pagina("Não largar", "Antes e depois", "sem balança", "Meça o que muda no dia a dia. Faça hoje e no último dia da semana 4, aquecido e perto do apoio.", tabela(["O que medir", "Hoje", "Semana 4"], [
    ["Quantas vezes sento e levanto em 30 segundos", "", ""], ["Quantas flexões na parede faço sem parar", "", ""], ["Segundos num pé só, lado direito", "", ""], ["Segundos num pé só, lado esquerdo", "", ""],
    ["Subir um lance de escada: nota de 0 (fácil) a 10", "", ""], ["Disposição ao acordar: nota de 0 a 10", "", ""], ["Quantas sessões eu fiz (de 12)", "—", ""]], "medidas preencher") +
    nota("Não compare com ninguém. Se um número não mudou, tudo bem: olhe a última linha. É a que mais importa."))
pagina("Não largar", "Depois", "da semana 4", "Escolha um caminho. Só um, por mais quatro semanas.", itens([
    ("🔁", "Repetir", "Gostou? Refaça a semana 4 quantas vezes quiser, trocando uma versão por semana."), ("🚶", "Somar caminhada", "Nos dias livres, dez minutos de rua. Aumente cinco minutos por semana até onde couber."),
    ("➕", "Um quarto dia", "Repita o dia B no fim de semana, se você se recuperou bem."), ("👥", "Achar uma turma", "Praças e unidades de saúde de muitas cidades têm grupos gratuitos. Pergunte na UBS do seu bairro sobre atividade física orientada."),
    ("🏋️", "Ir pra academia", "Pode ser ótimo, se for escolha e não culpa. Peça uma aula avulsa e vá no horário em que você realmente iria."), ("🎓", "Ter orientação", "Um profissional de educação física monta um plano pra você. Confira o registro no CREF.")]) +
    nota("<b>Pra onde a rampa aponta:</b> juntando sessões e caminhadas, dá pra chegar aos poucos perto dos 150 minutos por semana que a OMS recomenda. Sem pressa."))
pagina("Bônus", "Cancelar a academia", "sem drama", "Se você já paga e não vai, resolva hoje. Não precisa virar aluno do mês.", passos([
    "<b>Ache o contrato</b> e procure três coisas: prazo de fidelidade, multa e forma de cancelar.", "<b>Olhe a renovação automática.</b> Anote a data da próxima cobrança.", "<b>Peça por escrito</b>, por e-mail, aplicativo ou mensagem, mesmo que depois precise ir lá.",
    "<b>Guarde o protocolo</b> e um print do pedido, com data.", "<b>Pergunte sobre trancar</b> ou transferir, se você pretende voltar.", "<b>Confira a fatura</b> nos dois meses seguintes."]) +
    '<div class="cartao-claro"><b>Mensagem pronta</b><br>"Olá! Quero cancelar o meu plano, em nome de ___, matrícula ___, a partir de hoje, ___/___. Peço a confirmação por escrito, com protocolo, o valor de eventual multa e a data em que a cobrança para. Obrigado(a)."</div>' +
    nota("<b>Contratou pela internet há até 7 dias?</b> O artigo 49 do Código de Defesa do Consumidor prevê o direito de arrependimento pra compras feitas fora do estabelecimento.") + nota("<b>Dificultaram?</b> Procure o Procon da sua cidade ou registre no consumidor.gov.br, se a empresa for cadastrada."))

divisoria(5, "🖨️", "Pra imprimir", "Porta da geladeira, altura dos olhos.", ["O calendário das 4 semanas", "A cola dos movimentos"])
pagina("Pra imprimir", "O calendário", "das 4 semanas", "X = fiz. 2 = dia de 2 minutos. C = caminhada. D = descanso de verdade.", tabela(["", "Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"], [[f"Semana {k}<br>&nbsp;<br>&nbsp;"] + [""] * 7 for k in range(1, 5)], "medidas preencher") +
    '<div class="cartao-claro" style="margin-top:7mm"><b>Meu horário:</b> depois de ______________________________<br><br><b>Meu lugar:</b> ______________________________<br><br><b>Quem recebe o meu "feito":</b> ______________________________</div>' + nota("Meta: três marcas por semana. Quatro é bônus. Uma também é uma marca."))
pagina("Pra imprimir", "A cola", "dos movimentos", "Pra não precisar abrir o PDF no meio do treino.", tabela(["Movimento", "Lembrete", "Sem. 1", "Sem. 2", "Sem. 3", "Sem. 4"], [
    ["🪑 Sentar e levantar", "desça contando até três", "6", "8", "10", "12"], ["🧱 Flexão na parede", "corpo reto como tábua", "6", "8", "10", "12"], ["🚶 Marcha (dia A e C)", "dá pra conversar", "30 s", "45 s", "60 s", "60 s"], ["🚶 Marcha (dia B)", "dá pra conversar", "40 s", "60 s", "60 s", "75 s"],
    ["🩰 Ponta dos pés", "pare um segundo em cima", "8", "10", "12", "15"], ["🦵 Joelho na cadeira", "costas retas", "6 por lado", "8 por lado", "10 por lado", "12 por lado"], ["🌉 Ponte", "corpo em linha reta", "—", "8", "10", "12"],
    ["🦩 Equilíbrio", "sempre perto do apoio", "10 s", "15 s", "20 s", "25 s"], ["📐 Prancha na parede", "conte em voz alta", "10 s", "15 s", "20 s", "25 s"]]) +
    nota("<b>Dias A e C:</b> sentar e levantar, flexão, marcha, equilíbrio. <b>Dia B:</b> marcha, ponta dos pés, joelho na cadeira, ponte (a partir da semana 2), prancha. Duas voltas.") + alerta("Dor no peito, tontura ou falta de ar intensa: pare. Se não passar logo, ou se for no peito, ligue 192."))
add(f"""
<span class="kicker">Fim</span>
<div class="grande">Pode levantar da cadeira. 🪑</div>
<div class="cartao">
<p>Aliás, faça isso agora: <b>levante e sente cinco vezes</b>, devagar. Pronto, você já começou.</p>
<p style="margin:0">Depois conta pra gente lá no canal <b>{CANAL}</b> há quanto tempo você paga academia. Ninguém vai julgar. O Beto pagou três anos.</p>
</div>
<div class="legal">
© 2026 {CANAL}. Todos os direitos reservados. Este e-book é de uso pessoal: não é permitido revender, compartilhar ou distribuir o arquivo, no todo ou em parte.<br>
Conteúdo informativo e geral, sem promessa de resultado. Não substitui avaliação, prescrição ou acompanhamento de médico, fisioterapeuta ou profissional de educação física. Respeite os seus limites e pare se sentir dor. Informações sobre contratos são gerais e não substituem orientação jurídica.
</div>
""", classe="final")
# ---------------------------------------------------------------- sumário
itens_s = []
for _, titulo, nivel, n in paginas:
    if not titulo:
        continue
    cls = ' class="grupo"' if nivel == 0 else ""
    itens_s.append(f'<li{cls}><span class="t">{titulo}</span><span class="pontos"></span><span class="p">{n}</span></li>')
sum_html = f"""<span class="kicker">Sumário</span>
<h2 class="titulo-pagina" style="margin-bottom:3mm">O que tem <span class="marca">aqui dentro</span></h2>
<ol>{''.join(itens_s)}</ol>"""
pg = paginas[SUMARIO_IDX]
paginas[SUMARIO_IDX] = (f'<section class="page sumario">{em(sum_html)}{rodape(pg[3])}</section>', None, 1, pg[3])

NUM = {t: n for _, t, _, n in paginas if t}
paginas = [(re.sub(r"\[\[(.+?)\]\]", lambda m: str(NUM[m.group(1)]), p[0]),) + p[1:] for p in paginas]

doc = f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><title>{TITULO}: {SUBTITULO}</title>
<link rel="stylesheet" href="style.css"><link rel="stylesheet" href="extras.css"></head>
<body>{''.join(p[0] for p in paginas)}</body></html>"""
with open(os.path.join(AQUI, "ebook.html"), "w", encoding="utf-8") as f:
    f.write(doc)
print(f"ebook.html gerado: {len(paginas)} páginas")
for _, t, _, n in paginas:
    if t:
        print(n, t)
