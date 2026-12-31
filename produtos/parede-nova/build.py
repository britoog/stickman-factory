# -*- coding: utf-8 -*-
"""Gera ebook.html do guia "Parede Nova" (depois: node render.js gera PDF, capa e mockup).
Reaproveita o visual dos outros e-books (style.css + extras.css)."""
import os
import re

AQUI = os.path.dirname(os.path.abspath(__file__))
TITULO = "Parede Nova"
SUBTITULO = "o guia pra pintar a sua casa sem ser pintor"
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


def tab2(linhas, a="Item", b="O que saber"):
    return tabela([a, b], linhas)


add(f"""
<div class="topo"><span>Guia prático</span><span class="selo-canal">{CANAL}</span></div>
<div class="miolo">
  <h1>Parede<br><span class="fundo">Nova</span></h1>
  <div class="sub">O guia pra pintar a sua casa sem ser pintor. E pra saber a hora de parar.</div>
</div>
<div class="prato-wrap">
  <div class="prato"><span class="comida emoji">🎨</span></div>
  <span class="flutua emoji" style="right:118mm;bottom:96mm;transform:rotate(-12deg)">🖌️</span>
  <span class="flutua emoji" style="right:30mm;bottom:150mm;transform:rotate(10deg)">🪣</span>
  <span class="flutua emoji" style="right:12mm;bottom:112mm">🪜</span>
</div>
<div class="tag"><b>Inclui planilha de medidas e lista de compras</b><span>E um capítulo só pra quem mora de aluguel.</span></div>
<div class="autor">do canal {CANAL}</div>
""", classe="capa", sem_rodape=True)
SUMARIO_IDX = len(paginas)
add("", classe="sumario")

add(f"""
<span class="kicker">Antes de tudo</span>
<h2 class="titulo-pagina">Era só <span class="marca">uma parede</span></h2>
<div class="texto">
<p>No canal {CANAL}, a Lívia comprou uma latinha de tinta verde. A parede ficou tão bonita que as outras três pareceram encardidas. Depois foi o teto, o rodapé, as portas, o sofá. E a cozinha, com uma marreta. Num apartamento alugado.</p>
<p>A história é inventada. A tentação, não. Pintar é uma das poucas reformas que dá pra fazer sozinho, num fim de semana, sem quebrar nada. Só que quase tudo que dá errado acontece <b>antes de abrir a lata</b>: parede úmida, poeira, tinta errada, conta malfeita.</p>
<div class="balao">💡 Pintura boa é três quartos preparo e um quarto tinta.</div>
<p>Este guia segue a ordem do trabalho: decidir, comprar, preparar, pintar, corrigir e parar. Leia a primeira parte inteira antes de comprar qualquer coisa. O resto você consulta com o rolo na mão.</p>
<p>O que ele <b>não</b> faz: transformar você em pintor profissional, consertar infiltração ou garantir resultado. Marcas e tintas variam, então, quando o rótulo disser uma coisa e o guia outra, <b>vale o rótulo</b>.</p>
<p class="assinatura">Larga essa marreta 🔨<br><span style="font-weight:500;font-size:10pt;color:#5B5866">do canal {CANAL}</span></p>
</div>
""", sumario="Era só uma parede")

pagina("Leia primeiro", "Segurança", "sem drama", "Pintar é tranquilo, mas tem escada, eletricidade e pó.", checklist([
    "<span><b>Energia:</b> desligue o disjuntor antes de tirar espelhos de tomada e interruptor</span>",
    "<span><b>Escada:</b> aberta por completo, em piso firme, sem subir no último degrau</span>",
    "<span><b>Ar:</b> janelas abertas durante a pintura e enquanto a tinta seca</span>",
    "<span><b>Olhos e pulmão:</b> óculos e máscara PFF2 pra lixar e pra pintar o teto</span>",
    "<span><b>Crianças e bichos:</b> fora do cômodo até a tinta secar e o cheiro sair</span>",
    "<span><b>Água sanitária:</b> nunca misture com vinagre, álcool, desinfetante ou amoníaco</span>"]) +
    alerta("<b>Casa antiga?</b> Tinta velha pode ter chumbo: a lei que limita o metal nas tintas brasileiras é de 2008. Se houver camadas antigas descascando, não lixe a seco nem raspe com gente em casa, principalmente crianças e grávidas. Procure um profissional.") +
    nota("<b>Chame alguém</b> se a parede tiver rachadura larga ou que cresce, infiltração ativa, fio exposto, ou se o trabalho pedir andaime. Isso não é pintura."))

divisoria(1, "🤔", "Decidir", "Meia hora de papel economiza uma lata inteira.", ["Uma parede ou o cômodo?", "Escolher a cor", "Qual tinta usar", "Quanta tinta comprar", "Casa alugada"])

pagina("Decidir", "Uma parede", "ou o cômodo?", "Uma parede só funciona. Desde que seja uma escolha, e não um começo.", tab2([
    ["As outras estão limpas e inteiras", "Uma parede de destaque resolve."],
    ["As outras estão amareladas ou manchadas", "A parede nova vai denunciar as velhas. Lave as outras antes de decidir. Se não adiantar, planeje o cômodo todo."],
    ["O teto está amarelado", "Pinte o teto primeiro, ou não pinte nada. Teto depois da parede é retrabalho."],
    ["Você só tem um dia", "Uma parede. Cômodo inteiro pede um fim de semana."],
    ["Você quer vender ou devolver a casa", "Cor clara e neutra no cômodo inteiro costuma ser o caminho mais simples."]], "Se...", "Então...") +
    '<div class="cartao-claro" style="margin-top:6mm"><b>O contrato com você mesmo</b><br><br>"Eu vou pintar ______________________ e mais nada.<br><br>Vou gastar até R$ __________. Termino no dia ____/____."</div>' +
    nota("<b>Qual parede?</b> Em geral, a que você vê ao entrar, sem muita porta ou janela: atrás do sofá, da cama ou da mesa."))

pagina("Decidir", "Escolher", "a cor", "A cor da cartela e a cor da sua parede são parentes, não gêmeas.", passos([
    "<b>Escolha três cores</b>, não dez. De preferência, da mesma família.",
    "<b>Compre a amostra</b> ou a menor embalagem de cada uma.",
    "<b>Pinte uma folha grande</b> de cartolina ou papelão, com duas demãos. Assim você muda de parede sem manchar nada.",
    "<b>Olhe em três horários:</b> manhã, tarde e noite, com a luz acesa.",
    "<b>Encoste no que fica:</b> sofá, piso, porta. São eles que mandam.",
    "<b>Espere dois dias.</b> A que ainda agrada é a sua."]) + tab2([
    ["Cor escura", "Deixa a parede mais próxima e costuma pedir mais demãos."], ["Cor clara", "Reflete mais luz. Ajuda em cômodo pequeno ou escuro."],
    ["Lâmpada amarela", "Esquenta a cor. O cinza pode puxar pro bege."], ["Lâmpada branca", "Esfria a cor. O verde e o azul ficam mais fortes."]], "Situação", "Efeito comum") +
    nota("<b>Anote o código da cor</b> e tire uma foto da tampa. Se faltar tinta, ou se o sofá for a única amostra que sobrou, você vai agradecer."))

pagina("Decidir", "Qual tinta", "usar", "Pra parede de dentro de casa, quase sempre a resposta é acrílica à base de água.", tabela(["Onde", "Tinta comum", "Observação"], [
    ["Sala e quarto", "Acrílica fosca", "Disfarça defeitos. Marca mais fácil com a mão."],
    ["Corredor, quarto de criança", "Acrílica acetinada ou fosca lavável", "Limpa melhor. Mostra um pouco mais os defeitos."],
    ["Teto", "Acrílica ou látex fosco, próprio pra teto", "Fosco pra não refletir as ondas."],
    ["Banheiro e cozinha (fora do azulejo)", "Acrílica com proteção contra mofo", "Não resolve infiltração nem falta de ventilação."],
    ["Porta, rodapé, madeira", "Esmalte à base de água", "Pede lixa fina e fundo próprio pra madeira."],
    ["Azulejo", "Epóxi à base de água, próprio pra azulejo", "O preparo é rigoroso. Leia o rótulo até o fim."]]) +
    nota("<b>Brilho:</b> quanto mais brilho, mais fácil de limpar e mais o defeito aparece. Parede torta pede fosco.") +
    nota("<b>Econômica, standard ou premium?</b> A diferença costuma aparecer na cobertura e na resistência. A mais barata pode sair mais cara se pedir uma demão extra. Compare o preço por metro quadrado pintado, não por lata.") +
    alerta("Tinta de parede não é feita pra tecido. O sofá da Lívia só ficou bonito porque era desenho."))

pagina("Decidir", "Quanta tinta", "comprar", "Uma conta de quatro linhas. Leve pra loja.", passos([
    "<b>Área das paredes:</b> some a largura de todas e multiplique pela altura.",
    "<b>Desconte</b> portas e janelas. Uma porta comum tem perto de 1,7 m².",
    "<b>Multiplique pelas demãos.</b> Conte duas. Três, se for clarear uma cor escura.",
    "<b>Divida pelo rendimento</b> do rótulo, em m² por litro, por demão. Some 10% de folga."]) +
    '<div class="cartao-claro"><b>Exemplo: quarto de 3 m por 3 m, com 2,6 m de altura</b><br><br>Paredes: 12 m × 2,6 m = 31,2 m²<br>Menos porta (1,7) e janela (1,5): 28 m²<br>Duas demãos: 56 m²<br>Rótulo diz 10 m² por litro: 5,6 litros<br>Mais 10%: <b>cerca de 6,2 litros</b></div>' +
    nota("<b>Cuidado com o rótulo:</b> alguns trazem o rendimento da lata inteira, por demão, em condição ideal. Divida pelo número de litros antes de usar na conta. Parede áspera ou sem fundo consome mais.") +
    nota("<b>Compre tudo de uma vez</b> e confira se o número do lote é igual nas latas. Se não for, misture todas num balde grande antes de começar: evita diferença de tom no meio da parede."))

pagina("Decidir", "Casa alugada:", "antes da lata", "Cinco minutos de conversa valem mais que uma madrugada pintando de feio.", tab2([
    ["O que a lei diz", "A Lei do Inquilinato (8.245/1991, artigo 23) pede que o inquilino devolva o imóvel no estado em que recebeu, salvo o desgaste do uso normal, e que não mude a forma interna ou externa sem consentimento prévio e por escrito."],
    ["O que o contrato diz", "Procure as palavras pintura, cor, benfeitoria, vistoria e devolução."],
    ["O laudo de vistoria", "Guarde com as fotos da entrada. Ele mostra a cor e o estado originais."],
    ["O combinado", "Peça autorização por escrito, com a cor, e pergunte se precisa voltar ao original na saída."],
    ["A volta", "Anote a marca e a cor antiga antes de cobrir. Guarde uma foto."]], "Ponto", "O que saber") +
    '<div class="cartao-claro" style="margin-top:5mm"><b>Mensagem pronta</b><br>"Olá! Gostaria de pintar ______ (parede/cômodo) do imóvel na cor ______, por minha conta. O(a) senhor(a) autoriza? Na devolução, posso deixar assim ou prefere que eu volte à cor original? Se puder responder por aqui, guardo como registro. Obrigado(a)."</div>' +
    nota("Informação geral, não é orientação jurídica. Em caso de conflito, procure a Defensoria Pública, o Procon ou um advogado."))

divisoria(2, "🧰", "Preparar", "A parte que ninguém filma e todo mundo nota.", ["O que comprar", "Diagnóstico da parede", "Mofo, umidade e manchas", "Furos e trincas", "Lixar e limpar", "Fundo", "Proteger o cômodo"])

pagina("Preparar", "O que", "comprar", "O kit básico serve pra casa inteira. Lave e guarde.", tabela(["Item", "Pra quê", "Dica"], [
    ["Rolo de lã de pelo baixo, 23 cm", "paredes lisas", "pelo mais alto pra parede com textura"], ["Rolinho de espuma ou lã, 9 cm", "portas e cantos", "espuma própria pra esmalte à base de água"],
    ["Pincel ou trincha de 2 polegadas", "recortes", "pelo macio, próprio pra tinta à base de água"], ["Bandeja ou caçamba", "carregar o rolo", "forre com saco plástico e lave menos"],
    ["Cabo extensor", "teto e parte alta", "menos escada, menos dor"], ["Fita crepe própria pra pintura", "rodapé e batente", "a comum pode arrancar tinta"],
    ["Lona ou papelão", "piso", "plástico fino escorrega"], ["Massa corrida e espátula", "furos", "massa acrílica em área úmida"],
    ["Lixas 150 e 220", "massa e acabamento", "número maior, lixa mais fina"], ["Fundo adequado", "parede nova, porosa ou manchada", "veja a página [[Fundo: quando precisa]]"]]) +
    nota("<b>Onde não economizar:</b> no rolo. Rolo ruim solta pelo, respinga e deixa marca em qualquer tinta."))

pagina("Preparar", "Diagnóstico", "da parede", "Quatro testes, dez minutos, nenhuma ferramenta especial.", itens([
    ("🖐️", "1. Teste da mão", "Passe a mão seca. Saiu pó branco? A superfície está solta: precisa de limpeza e fundo preparador."),
    ("🩹", "2. Teste da fita", "Faça um X leve com estilete, cole fita crepe em cima e puxe rápido. Veio tinta junto? Raspe as partes soltas antes de pintar."),
    ("💧", "3. Teste do pingo", "Encoste uma esponja úmida. A água sumiu na hora? A parede é muito porosa e pede fundo."),
    ("🌫️", "4. Teste do plástico", "Cole um pedaço de plástico transparente, vedado com fita nos quatro lados, por 24 horas. Gotas no lado da parede sugerem umidade vindo de dentro.")]) +
    tab2([["Lisa, firme e limpa", "Lixa leve e tinta."], ["Com pó ou descascando", "Raspar, lixar, limpar e fundo preparador."], ["Úmida", "Parar. Resolver a causa primeiro."], ["Reboco novo", "Esperar a cura, em geral perto de 30 dias, e usar selador."]], "Resultado", "Próximo passo"))

pagina("Preparar", "Mofo, umidade", "e manchas", "Tinta não conserta parede molhada. Só esconde por algumas semanas.", '<h3 class="sub3">Mofo na superfície</h3>' + passos([
    "Abra a janela. Use luvas, óculos e máscara.", "Misture água sanitária e água em partes iguais, só isso.", "Aplique com esponja, sem encharcar, e deixe agir cerca de 15 minutos.",
    "Enxágue com pano úmido e espere secar por completo.", "Descubra por que apareceu: falta de vento, móvel encostado, vazamento."]) +
    tabela(["Sinal", "Suspeita", "Quem resolve"], [
    ["Mancha na parte de baixo da parede", "umidade que sobe do chão", "impermeabilização"], ["Mancha que cresce depois da chuva", "telhado, laje ou fachada", "pedreiro ou condomínio"],
    ["Mancha perto do banheiro ou da pia", "vazamento", "encanador"], ["Pontinhos no canto do teto do banheiro", "vapor sem saída", "ventilação e limpeza"]]) +
    nota("<b>Mancha de gordura:</b> água morna e detergente neutro. <b>Mancha seca de água ou nicotina:</b> costuma atravessar a tinta comum. Depois de resolver a causa, use um fundo bloqueador de manchas.") +
    alerta("Mofo em área grande, ou que volta sempre, é problema de umidade. Quem tem asma ou alergia não deve fazer essa limpeza."))

pagina("Preparar", "Furos", "e trincas", "Duas camadas finas vencem uma grossa.", '<h3 class="sub3">Furo de prego ou parafuso</h3>' + passos([
    "Tire a bucha ou empurre pra dentro. Remova o pó.", "Encha com massa, usando a espátula inclinada.", "Raspe o excesso na mesma hora.", "Espere secar pelo tempo do rótulo.", "Se afundou, passe uma segunda camada fina.", "Lixe com 150, depois com 220."]) +
    '<h3 class="sub3">Trinca fina e parada</h3>' + passos(["Abra um pouco a trinca com a ponta da espátula e limpe.", "Preencha com massa ou selante acrílico que aceite pintura.", "Alise, espere secar e lixe se o produto permitir."]) +
    alerta("Trinca na diagonal, saindo de porta ou janela, mais larga que uma moeda de perfil ou que aumenta com o tempo: chame um engenheiro ou o responsável pelo prédio antes de tapar.") +
    nota("<b>Truque da lanterna:</b> no escuro, encoste a luz de lado na parede. Todo defeito vira sombra. Melhor ver agora do que depois da tinta."))

pagina("Preparar", "Lixar", "e limpar", "Dez minutos por parede. Sem isso, a tinta gruda no pó, não na parede.", passos([
    "<b>Proteja-se:</b> máscara PFF2 e óculos.", "<b>Lixe a parede toda de leve</b>, com 220, em movimentos circulares. É só pra tirar o brilho e os grãos.", "<b>Capriche nos remendos</b> até a mão não sentir degrau.",
    "<b>Tire o pó</b> com vassoura de pelo ou aspirador, de cima pra baixo.", "<b>Passe um pano levemente úmido</b> e bem torcido.", "<b>Espere secar.</b> A mão tem que sair limpa."]) +
    tab2([["Parede já fosca e boa", "Lixa 220, bem leve."], ["Parede com brilho", "Lixa 150 ou 180 até ficar fosca."], ["Cozinha", "Desengordure antes de lixar, senão você espalha a gordura."], ["Textura", "Não lixe tudo. Limpe bem e use rolo de pelo alto."]], "Situação", "O que fazer") +
    nota("Feche a porta e vede a fresta com um pano molhado. Pó de massa viaja a casa inteira."))

pagina("Preparar", "Fundo:", "quando precisa", "Nem sempre. Mas, quando precisa, ele economiza tinta.", tabela(["Parede", "Produto", "Por quê"], [
    ["Reboco ou massa nova", "selador acrílico", "iguala a absorção"], ["Pintura velha soltando pó", "fundo preparador de paredes", "prende as partículas"], ["Gesso", "fundo próprio pra gesso", "a tinta comum pode descolar"],
    ["Mancha já resolvida", "fundo bloqueador", "a mancha não volta pela tinta"], ["Cor escura indo pra clara", "fundo branco", "menos demãos da tinta cara"], ["Só alguns remendos", "fundo ou tinta diluída em cima deles", "evita marca opaca no lugar da massa"],
    ["Pintura boa, cor parecida", "nenhum", "lixa leve e limpeza bastam"]]) +
    nota("<b>Na dúvida,</b> mostre uma foto da parede e conte o resultado dos testes da página [[Diagnóstico da parede]] pra quem vende a tinta. O vendedor já viu pior.") + nota("Fundo também tem tempo de secagem. Siga o rótulo antes da primeira demão."))

pagina("Preparar", "Proteger", "o cômodo", "Meia hora de fita ou três horas esfregando o piso.", checklist([
    "Tirar quadros, cortinas, pregos e tudo que sair", "Juntar os móveis no meio e cobrir", "Forrar o piso, com fita prendendo a borda", "Desligar o disjuntor e tirar os espelhos das tomadas",
    "Guardar parafusos num saquinho com etiqueta", "Passar fita no rodapé, batentes e janelas", "Pressionar a borda da fita com o dedo ou espátula", "Separar pano úmido, saco de lixo e água pra beber"]) +
    nota("<b>Linha reta com duas cores:</b> passe a fita, pinte a borda dela com a cor que já está embaixo, espere secar e só então aplique a cor nova. A primeira camada veda a fresta.") + nota("<b>Sem luz no disjuntor?</b> Trabalhe de dia. Extensão no chão molhado de tinta não combina."))

divisoria(3, "🖌️", "Pintar", "Teto, paredes, madeira. Sempre nessa ordem.", ["O roteiro do fim de semana", "Recorte e rolo", "Teto, portas e rodapés", "Segunda demão", "A hora de parar"])

pagina("Pintar", "O roteiro", "do fim de semana", "Pra um quarto comum, com parede em bom estado, uma ou duas pessoas.", tabela(["Quando", "O quê"], [
    ["Sexta, à noite", "Esvaziar, tapar furos, deixar a massa secar"], ["Sábado, 8h", "Lixar, limpar o pó, proteger piso e rodapé"], ["Sábado, 10h", "Teto, se for pintar"], ["Sábado, 14h", "Paredes: recorte e primeira demão"],
    ["Sábado, 18h", "Segunda demão, se o rótulo permitir. Se não, fica pra domingo"], ["Domingo, 9h", "Olhar com luz do dia. Retoques ou última demão"], ["Domingo, 11h", "Tirar a fita, limpar as ferramentas"], ["Domingo, 16h", "Recolocar espelhos e móveis, sem encostar na parede"]]) +
    nota("<b>Precisa de fundo?</b> Some meio dia. <b>Muita massa?</b> Some um dia. Parede não seca porque você tem pressa.") + nota("<b>Clima:</b> evite dia de chuva forte ou muito úmido. A tinta demora mais e pode manchar. Sol batendo direto na parede também atrapalha: seca rápido demais e marca."))

pagina("Pintar", "Recorte", "e rolo", "Pincel nas bordas, rolo no meio. Uma parede por vez, do começo ao fim.", passos([
    "<b>Mexa a tinta</b> até o fundo da lata e dilua só o que o rótulo mandar.", "<b>Recorte:</b> com o pincel, pinte uma faixa de uns 5 cm nos cantos, junto ao teto e ao rodapé.", "<b>Molhe o rolo</b> e tire o excesso na rampa da bandeja. Ele não pode pingar.",
    "<b>Faça um W</b> de mais ou menos um metro na parede.", "<b>Preencha o W</b> sem tirar o rolo e sem apertar.", "<b>Alinhe:</b> passe de cima a baixo, bem leve, sempre no mesmo sentido.", "<b>Avance</b> pro lado encostando na borda ainda molhada."]) +
    erros([("Parar no meio da parede", "A borda seca e vira uma faixa visível.", "só pare no canto. Almoço, depois."), ("Apertar o rolo pra render", "Ele deixa linhas nas laterais.", "acabou a tinta do rolo, molhe de novo."), ("Voltar onde já está secando", "A tinta enruga e mancha.", "deixe o defeito quieto e corrija na próxima demão.")]))

pagina("Pintar", "Teto, portas", "e rodapés", "As partes que fazem a parede parecer profissional.", itens([
    ("⬆️", "Teto", "Sempre antes das paredes. Use cabo extensor, óculos e rolo pouco carregado. Comece perto da janela e siga na direção contrária, em faixas."),
    ("🚪", "Portas", "Lixe com 220, tire o pó, aplique fundo se a madeira estiver crua. Pinte com rolinho, demãos finas. Tire ou cubra a maçaneta."),
    ("📏", "Rodapés", "Por último. Espere a parede secar bem, proteja a parede e o piso com fita, use pincel pequeno."), ("🪟", "Batentes", "Pinte com a porta aberta e deixe aberta até secar. Porta fechada em tinta fresca gruda.")]) +
    nota("<b>Esmalte antigo à base de solvente?</b> Lixe até tirar todo o brilho e pergunte na loja qual fundo faz a ponte pra tinta à base de água. Sem isso, ela sai na unha.") + nota("<b>Só pintar a parede e manter o teto?</b> Encoste uma espátula larga no canto, com um pano pra limpar a borda a cada passada."))

pagina("Pintar", "Segunda", "demão", "A primeira demão sempre parece um erro. Não entre em pânico.", tabela(["Fase", "Tempo comum*", "Pode fazer"], [
    ["Seca ao toque", "de 30 minutos a 2 horas", "nada ainda"], ["Entre demãos", "cerca de 4 horas", "aplicar a próxima"], ["Seca final", "cerca de 12 horas", "usar o cômodo com cuidado"], ["Cura", "de 2 a 4 semanas", "só depois disso lavar ou esfregar"]]) +
    '<p style="font-size:9pt">*Valores comuns em tinta acrílica à base de água. Mudam com a marca, a temperatura e a umidade. Vale o rótulo.</p>' + passos([
    "Olhe a parede de lado, com luz do dia.", "Lixe de leve os grãos e os escorridos, já secos. Tire o pó.", "Repita: recorte, W, alinhar.", "Tire a fita com a última demão ainda <b>levemente úmida</b>, puxando devagar, dobrada sobre ela mesma, em ângulo.", "Se a tinta já secou, passe um estilete de leve na borda antes de puxar."]) +
    nota("<b>Pausa entre demãos:</b> enrole o rolo e o pincel em saco plástico bem fechado. Aguentam algumas horas sem lavar."))

pagina("Pintar", "A hora", "de parar", "A página que faltou pra Lívia.", checklist([
    "A cor está uniforme a dois metros de distância", "Não dá pra ver a cor antiga na luz do dia", "Os cantos estão cobertos", "O que me incomoda só aparece com lanterna", "Eu terminei o que escrevi no contrato da página [[Uma parede ou o cômodo?]]"]) +
    '<p style="margin-top:5mm">Marcou tudo? <b>Acabou.</b> Feche a lata, tire a foto, sente no sofá sem pintar o sofá.</p>' +
    '<div class="cartao-claro"><b>A regra dos sete dias</b><br><br>Bateu vontade de mudar mais alguma coisa? Escreva aqui e espere uma semana. Se ainda fizer sentido, vira um projeto novo, com orçamento e data.<br><br>1. __________________________________________<br><br>2. __________________________________________<br><br>3. __________________________________________</div>' +
    nota("<b>Por que funciona:</b> logo depois de renovar uma coisa, tudo em volta parece mais velho do que ontem. A parede do lado não piorou. O seu olho é que ganhou uma comparação."))

divisoria(4, "🛟", "Corrigir e cuidar", "Quase todo defeito de pintura tem conserto.", ["Deu errado: e agora?", "Limpar, guardar e descartar", "Manter a parede bonita", "Quando chamar um pintor"])

pagina("Corrigir", "Deu errado:", "e agora?", "Espere secar antes de mexer. Sempre.", tabela(["O que apareceu", "Causa provável", "Conserto"], [
    ["Manchas claras e escuras", "demão fina ou parede porosa", "mais uma demão na parede inteira"], ["Faixas verticais", "borda seca ou rolo apertado", "lixar de leve e refazer de canto a canto"], ["Bolhas", "umidade, pó ou calor", "raspar, achar a causa, fundo e tinta"],
    ["Descascou com a fita", "tinta velha solta ou fita forte", "raspar a borda, massa fina, lixa, retoque"], ["Escorrido", "tinta demais", "deixar secar, lixar e retocar"], ["Pelinhos presos", "rolo ruim ou novo", "lixar. Antes de usar, passe fita no rolo novo e puxe"],
    ["Mancha antiga voltou", "umidade ou falta de bloqueador", "resolver a causa, bloqueador, duas demãos"], ["Retoque aparece", "outro lote, outra ferramenta ou tinta já envelhecida", "pintar a parede inteira, de canto a canto"], ["Cor diferente da cartela", "luz e tinta molhada", "esperar secar um dia antes de julgar"]]) +
    nota("<b>Regra do canto:</b> retoque pequeno, só com a mesma lata e a mesma ferramenta. Se aparecer, pinte aquela parede inteira. Nunca precisa ser o cômodo todo."))

pagina("Cuidar", "Limpar, guardar", "e descartar", "Os últimos vinte minutos valem o próximo projeto.", '<h3 class="sub3">Ferramentas (tinta à base de água)</h3>' + passos(["Raspe o excesso de volta pra lata.", "Tire o resto com jornal ou papelão.", "Lave com água e detergente neutro até sair limpa.", "Seque o rolo em pé e o pincel com as cerdas retas."]) +
    '<h3 class="sub3">Sobra de tinta</h3>' + passos(["Limpe a borda da lata e feche bem a tampa.", "Escreva: <b>cômodo, cor, código e data</b>.", "Guarde em lugar fresco, longe de crianças e de fogo.", "Guarde também um pouco num pote de vidro pequeno, pra retoque."]) +
    alerta("Não jogue tinta na pia, no ralo ou no quintal. Pergunte na prefeitura ou na loja onde entregar sobras e latas. Tinta boa também pode ir pra um vizinho, uma escola ou um projeto do bairro.") +
    nota("<b>Usou produto com solvente?</b> Pano sujo amontoado pode esquentar sozinho e pegar fogo. Abra o pano, seque ao ar livre e siga o rótulo no descarte."))

pagina("Cuidar", "Manter", "a parede bonita", "Uma parede bem cuidada adia a próxima lata.", tab2([
    ["Primeiras semanas", "Não lave nem cole nada até a cura. Se sujar, pano macio quase seco."], ["Marca de mão", "Esponja macia, água e detergente neutro, sem esfregar forte."], ["Caneta e lápis", "Teste num canto escondido antes. Se o brilho mudar, pare e retoque."],
    ["Móvel encostado", "Deixe uns 5 cm de folga. A parede respira e o mofo não se esconde."], ["Banheiro", "Porta ou janela aberta depois do banho."], ["Quadros", "Fita dupla face pode arrancar a tinta. Aqueça de leve com secador antes de puxar."]], "Situação", "O que fazer") +
    '<h3 class="sub3">Uma vez por ano</h3>' + checklist(["Passar pano seco nas paredes e nos cantos do teto", "Olhar atrás dos móveis grandes", "Conferir manchas depois da época de chuva", "Retocar batidas pequenas com a tinta guardada"]))

pagina("Cuidar", "Quando chamar", "um pintor", "Saber a hora também é economia.", checklist(["Pé-direito alto, escadaria ou fachada", "Infiltração, trinca grande ou reboco solto", "Tinta muito antiga descascando", "Casa inteira com prazo curto", "Você tem alergia, asma ou problema de coluna"]) +
    '<h3 class="sub3">O que pedir no orçamento</h3>' + passos(["Visita antes do preço. Orçamento por foto costuma mudar.", "Preparo descrito: lixa, massa, fundo e número de demãos.", "Quem compra o material, com marca e linha.", "Prazo, limpeza e proteção dos móveis.", "Pagamento em etapas, com a última depois da vistoria.", "Tudo por escrito, mesmo que por mensagem."]) +
    tabela(["", "Pintor 1", "Pintor 2", "Pintor 3"], [["Preço", "", "", ""], ["Demãos e fundo", "", "", ""], ["Material incluso?", "", "", ""], ["Prazo", "", "", ""], ["Indicação de quem?", "", "", ""]], "medidas preencher"))

divisoria(5, "🖨️", "Pra imprimir", "Leve pra loja e cole na parede. Antes de pintar, claro.", ["Planilha de medidas", "Lista de compras", "A cola do dia"])
pagina("Pra imprimir", "Planilha", "de medidas", "Uma linha por parede. A conta está na página [[Quanta tinta comprar]].", tabela(["Parede", "Largura (m)", "Altura (m)", "Área (m²)", "Porta/janela", "Total (m²)"], [[f"{k}", "", "", "", "", ""] for k in range(1, 7)], "medidas preencher") +
    '<div class="cartao-claro" style="margin-top:7mm">Área total ________ m² × demãos ____ = ________ m²<br><br>÷ rendimento ________ m² por litro = ________ litros<br><br>+ 10% = <b>comprar ________ litros</b><br><br>Marca e linha: ______________________ &nbsp; Código da cor: ______________<br><br>Lote: ______________ &nbsp; Loja: ______________________</div>')
pagina("Pra imprimir", "Lista", "de compras", "Risque o que já tem em casa.", tabela(["Item", "Quantidade", "Já tenho", "Preço"], [[x, "", "", ""] for x in ["Tinta de parede", "Tinta de teto", "Esmalte pra madeira", "Fundo ou selador", "Massa", "Rolo de 23 cm", "Rolinho de 9 cm", "Pincel ou trincha", "Bandeja e cabo extensor", "Fita pra pintura", "Lona ou papelão", "Lixas 150 e 220", "Máscara PFF2, óculos e luvas", "Marreta (não)"]] + [["<b>Total</b>", "", "", ""]], "medidas"))
pagina("Pra imprimir", "A cola", "do dia", "O resumo de tudo, em ordem.", checklist([
    "Parede seca, sem mofo e sem pó", "Furos tapados e lixados", "Disjuntor desligado, espelhos fora", "Piso forrado, fita no rodapé", "Fundo, se precisar", "Tinta bem mexida, diluída pelo rótulo", "Teto primeiro",
    "Recorte com pincel, depois rolo em W", "Uma parede inteira sem parar", "Esperar o tempo do rótulo", "Segunda demão", "Tirar a fita com a tinta levemente úmida", "Anotar cor, código e data na lata", "<b>PARAR</b>"]) + nota("Dúvida no meio do caminho? Veja a página [[Deu errado: e agora?]]."))
add(f"""
<span class="kicker">Fim</span>
<div class="grande">É só uma parede. 🎨</div>
<div class="cartao">
<p>Comece pela mais fácil: a que tem menos porta, menos janela e menos opinião da família.</p>
<p style="margin:0">Depois conta pra gente lá no canal <b>{CANAL}</b> que cor você escolheu. E em qual parede você parou.</p>
</div>
<div class="legal">
© 2026 {CANAL}. Todos os direitos reservados. Este e-book é de uso pessoal: não é permitido revender, compartilhar ou distribuir o arquivo, no todo ou em parte.<br>
Conteúdo informativo e geral, sem promessa de resultado. Siga sempre o rótulo e a ficha de segurança do fabricante. Não substitui a avaliação de engenheiro, eletricista ou pintor, nem orientação jurídica.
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
