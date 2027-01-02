# -*- coding: utf-8 -*-
"""Gera ebook.html do guia "Que Barulho É Esse?" (depois: node render.js gera PDF, capa e mockup).
Reaproveita o visual dos outros e-books (style.css + extras.css)."""
import os
import re

AQUI = os.path.dirname(os.path.abspath(__file__))
TITULO = "Que Barulho É Esse?"
SUBTITULO = "o guia do carro pra quem não entende de carro"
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
        f'<p class="lead">{lead}</p>{corpo}', sumario=f"{titulo} {marca}".strip())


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
  <h1>Que Barulho<br><span class="fundo">É Esse?</span></h1>
  <div class="sub">O guia do carro pra quem não entende de carro. E não quer só aumentar o rádio.</div>
</div>
<div class="prato-wrap">
  <div class="prato"><span class="comida emoji">🚗</span></div>
  <span class="flutua emoji" style="right:118mm;bottom:96mm;transform:rotate(-12deg)">🔧</span>
  <span class="flutua emoji" style="right:30mm;bottom:150mm;transform:rotate(10deg)">🔊</span>
  <span class="flutua emoji" style="right:12mm;bottom:112mm">🛞</span>
</div>
<div class="tag"><b>Inclui fichas pra imprimir</b><span>Diário do barulho, ficha do carro e cola do porta-luvas.</span></div>
<div class="autor">do canal {CANAL}</div>
""", classe="capa", sem_rodape=True)
SUMARIO_IDX = len(paginas)
add("", classe="sumario")

add(f"""
<span class="kicker">Antes de tudo</span>
<h2 class="titulo-pagina">Era só <span class="marca">um barulhinho</span></h2>
<div class="texto">
<p>No canal {CANAL}, o carro do Murilo começou a fazer tic. Ele fez o que muita gente faz: aumentou o rádio. Seis meses depois, tinha um robô abrindo o porta-malas dele, no meio da rua.</p>
<p>A história é inventada. O rádio, não. Quase todo mundo já ouviu um barulho no carro e torceu pra ele sumir sozinho. Alguns são bobagem: uma moeda, um garfo, uma garrafa. Outros são o carro avisando que o freio está no fim.</p>
<div class="balao">💡 Você não precisa saber consertar. Precisa saber descrever, decidir se dá pra rodar e fazer as perguntas certas.</div>
<p>É isso que este guia ensina: <b>ouvir, anotar, decidir e conversar com a oficina</b> sem se sentir perdido. Também tem a manutenção básica, as luzes do painel e o que fazer quando o carro para.</p>
<p>O que ele <b>não</b> faz: diagnóstico à distância. O mesmo barulho pode ter várias causas. E quando o manual do seu carro disser uma coisa e o guia outra, <b>vale o manual do carro</b>.</p>
<p class="assinatura">Agora, abaixa esse rádio 🔉</p></div>
""", sumario="Era só um barulhinho")

pagina("Leia primeiro", "Pare", "agora se...", "Os sinais que não esperam o fim de semana. Encoste num lugar seguro, desligue e peça ajuda.", checklist([
    "O pedal do freio ficou mole, afundou ou ficou duro demais", "A luz vermelha do óleo acendeu com o motor ligado", "O ponteiro da temperatura foi pro vermelho, ou saiu vapor do capô",
    "Cheiro forte de combustível ou de queimado, ou fumaça", "A direção ficou muito pesada ou o carro puxa forte pra um lado", "Uma batida forte vindo de uma roda, ou a roda parece bamba", "O pneu está vazio ou com uma bolha na lateral"]) +
    alerta("<b>Cheiro de combustível ou fogo:</b> desligue, tire todo mundo de perto e ligue 193. Não abra o capô se houver fogo ou muita fumaça.") +
    nota("<b>Na dúvida entre rodar e chamar o guincho, chame o guincho.</b> Muitos seguros incluem o serviço: procure o número hoje e anote na página [[Cola do porta-luvas]]."))

divisoria(1, "👂", "Ouvir", "Quem descreve bem o barulho economiza tempo de oficina.", ["Comece pelo porta-malas", "As quatro perguntas", "O teste de cinco minutos", "O dicionário dos barulhos", "Cheiros, tremidas e manchas"])

pagina("Ouvir", "Comece pelo", "porta-malas", "Antes de pensar em peça, pense em garfo.", passos([
    "<b>Esvazie tudo:</b> porta-malas, porta-luvas, bolsos das portas e console.", "<b>Olhe embaixo dos bancos.</b> Garrafa rolando é clássico. Embaixo do pedal do freio, é perigoso.", "<b>Levante o tapete do porta-malas.</b> Macaco, chave de roda e triângulo soltos batem em toda lombada.", "<b>Confira o estepe:</b> ele precisa estar preso e cheio.",
    "<b>Balance de leve</b> a placa, as calotas e o para-barro.", "<b>Tire suportes e enfeites</b> do painel e do espelho.", "<b>Dê uma volta com o carro vazio</b> e o rádio desligado."]) +
    nota("<b>Sumiu?</b> Devolva as coisas uma a uma. A culpada volta a fazer barulho.") +
    nota("<b>Não sumiu?</b> Ótimo também. Você acabou de descartar a causa mais barata, e já pode dizer isso na oficina."))

pagina("Ouvir", "As quatro", "perguntas", "É o que um bom mecânico vai querer saber.", itens([
    ("🔊", "Como é?", "Chiado, assobio, batida seca, ronco, estalo, rangido, tic-tic. Imite sem vergonha: ajuda muito."), ("📍", "De onde vem?", "Frente ou trás, esquerda ou direita, de dentro ou de fora. Um passageiro ajuda a localizar."),
    ("🕐", "Quando acontece?", "Ao ligar, frear, virar, acelerar, passar em lombada? Com o motor frio ou quente?"), ("📈", "O que muda?", "Aumenta com a velocidade do carro, com o giro do motor ou com nenhum dos dois?")]) +
    '<div class="cartao-claro"><b>A frase pronta pra oficina</b><br><br>“É um <b>[tipo de som]</b>, vem da <b>[lugar]</b>, aparece quando eu <b>[situação]</b>, começou <b>[quando]</b> e <b>[aumenta / diminui / continua igual]</b> quando eu acelero.”</div>' +
    nota("<b>Grave no celular.</b> Barulho de carro tem vergonha de mecânico: some quando você chega. Peça pra um passageiro gravar, nunca você dirigindo."))

pagina("Ouvir", "O teste", "de cinco minutos", "Em lugar plano, seguro e sem movimento. Pare se alguma coisa parecer errada.", tab2([
    ["Motor ligado, carro parado", "Se faz barulho aqui, olhe pro motor e pros acessórios dele."], ["Motor desligado", "Continua? Pode ser ventoinha, metal esfriando... ou alguma coisa que está dentro do carro."], ["Andando devagar, janela aberta", "Perto de um muro, o som das rodas volta e fica mais claro."],
    ["Freando de leve", "Apareceu ou mudou? Comece pelos freios."], ["Virando todo o volante, bem devagar", "Estalos repetidos pedem olhada na transmissão. Gemido, na direção."], ["Passando numa lombada", "Batida ou rangido: suspensão, ou coisa solta."]], "Situação", "O que observar") +
    nota("<b>A pista mais útil:</b> se o som acompanha a <b>velocidade do carro</b>, pense em roda, pneu e rolamento. Se acompanha o <b>giro do motor</b>, mesmo parado, pense em motor, correia e escapamento.") +
    alerta("Não ponha a mão, o cabelo ou roupa solta perto do motor ligado. A ventoinha pode ligar sozinha, mesmo com o carro desligado. E nunca entre embaixo de um carro apoiado só no macaco."))

pagina("Ouvir", "Dicionário", "dos barulhos", "São suspeitos, não culpados. Quem confirma é a oficina.", tabela(["O som", "Quando", "Suspeitos comuns", "Pressa"], [
    ["Chiado agudo", "ao frear", "pastilha perto do fim; às vezes só umidade ou poeira", "🟡 esta semana"], ["Metal raspando", "ao frear", "pastilha acabou, disco sendo comido", "🔴 não rode"],
    ["Assobio ou grito", "ao ligar ou acelerar", "correia gasta ou frouxa", "🟡 esta semana"], ["Estalos repetidos", "virando e acelerando", "junta homocinética", "🟡 esta semana"], ["Batida seca", "em buraco e lombada", "suspensão: bucha, bieleta, amortecedor", "🟡 esta semana"],
    ["Ronco que cresce", "com a velocidade", "rolamento de roda ou pneu gasto torto", "🟡 esta semana"], ["Ronco alto", "ao acelerar", "escapamento furado ou solto", "🟡 esta semana"], ["Tec-tec rápido", "com o giro do motor", "óleo baixo, entre outras causas", "🔴 veja o óleo já"],
    ["Clique, e não liga", "na partida", "bateria fraca ou mau contato", "🟡 não vai longe"], ["Batida forte no motor", "ao acelerar", "problema interno", "🔴 não rode"], ["Tic no ritmo da roda", "andando devagar", "pedrinha ou prego no pneu", "🟢 olhe hoje"]]) +
    alerta("<b>Escapamento furado</b> pode levar gás tóxico pra dentro do carro. Com dor de cabeça, sono ou enjoo ao dirigir, pare, saia e respire ar fresco."))

pagina("Ouvir", "Cheiros, tremidas", "e manchas", "O carro também avisa sem fazer barulho.", tabela(["Sinal", "Pode ser", "Faça"], [
    ["Cheiro doce", "vazamento do líquido de arrefecimento", "olhe o nível com o motor frio"], ["Cheiro de ovo podre", "catalisador ou bateria", "oficina em breve; se for a bateria, não mexa"], ["Cheiro de queimado", "freio, embreagem, óleo ou fio", "pare e espere esfriar"],
    ["Volante treme em velocidade", "balanceamento ou roda amassada", "borracharia"], ["Treme só ao frear", "disco de freio", "oficina esta semana"], ["Puxa pra um lado", "pneu murcho, alinhamento ou freio", "calibre; se continuar, oficina"]]) +
    '<h3 class="sub3">A mancha no chão da garagem</h3>' + tabela(["Cor e jeito", "Suspeito"], [["Água limpa, com o ar ligado", "normal: é o ar-condicionado"], ["Marrom ou preta, escorregadia", "óleo do motor"], ["Colorida e aguada (rosa, verde, laranja)", "arrefecimento"], ["Avermelhada e oleosa", "câmbio automático ou direção"], ["Amarelada, perto de uma roda", "pode ser fluido de freio: 🔴 não rode"]]) +
    nota("<b>Truque do papelão:</b> ponha um papelão limpo embaixo do carro à noite. De manhã, a mancha mostra a cor e o lugar. Fotografe e leve."))

divisoria(2, "💡", "O painel", "Vermelho é pare. Amarelo é marque. Verde e azul só contam o que está ligado.", ["Luzes vermelhas", "Luzes amarelas", "Superaqueceu"])

pagina("O painel", "Luzes", "vermelhas", "Ao ligar o carro, várias acendem e apagam: é o teste. O problema é a que fica.", tabela(["Luz", "Quer dizer", "Faça"], [
    ["🛢️ Óleo (um bule)", "pressão do óleo baixa", "encoste e desligue na hora; guincho"], ["🌡️ Temperatura", "motor quente demais", "pare; veja a página [[Superaqueceu]]"], ["🔋 Bateria", "ela não está sendo carregada", "desligue o que puder e vá à oficina mais perto; pode parar no caminho"],
    ["❗ Freio", "freio de mão puxado, fluido baixo ou defeito", "solte o freio de mão; continuou acesa, não rode"], ["🎈 Airbag", "o sistema pode não funcionar numa batida", "oficina o quanto antes"], ["🚪 Porta", "alguma porta está aberta", "feche. Essa foi fácil"]]) +
    alerta("<b>Luz do óleo não é lembrete de troca.</b> É o motor rodando sem proteção. Poucos minutos assim podem estragar o motor inteiro.") +
    nota("Os desenhos variam um pouco. No manual do seu carro tem uma página com todos. Tire uma foto dela hoje."))

pagina("O painel", "Luzes", "amarelas", "Dá pra chegar em casa. Não dá pra fingir que não viu.", tabela(["Luz", "Quer dizer", "Faça"], [
    ["⚙️ Motor (injeção)", "o computador do carro achou uma falha", "fixa: marque oficina; piscando: alivie o pé e pare logo"], ["🛞 Pressão dos pneus", "algum pneu está baixo", "calibre hoje e veja se ele murcha de novo"], ["🅰️ ABS", "o freio antitravamento está desligado", "o freio comum costuma funcionar; dirija com folga e marque"],
    ["↩️ Estabilidade", "piscando: está atuando; fixa: desligada ou com falha", "fixa sem você ter desligado: oficina"], ["⛽ Combustível", "está na reserva", "abasteça; rodar sempre na reserva não faz bem à bomba"]]) +
    '<h3 class="sub3">Passou o scanner? Pergunte</h3>' + checklist(["Qual é o código, por escrito?", "O que mais pode causar esse código?", "Que teste confirma a peça, antes de trocar?"]) +
    nota("O scanner aponta <b>onde o sistema percebeu a falha</b>, e não necessariamente a peça estragada. Apagar a luz sem achar a causa é aumentar o rádio, versão digital."))

pagina("O painel", "", "Superaqueceu", "Ponteiro no vermelho, luz acesa ou vapor. Calma: o erro caro vem da pressa.", passos([
    "<b>Desligue o ar-condicionado.</b>", "<b>Encoste assim que for seguro</b> e desligue o motor.", "<b>Pisca-alerta e triângulo.</b> Todo mundo fora da pista.", "<b>Não abra a tampa</b> do reservatório nem do radiador.", "<b>Espere esfriar</b> por completo. Costuma levar mais de meia hora.",
    "<b>Frio?</b> Olhe o nível pelo lado de fora do reservatório.", "<b>Nível baixo, mancha no chão ou dúvida:</b> guincho."]) +
    alerta("<b>Abrir a tampa quente pode causar queimadura grave.</b> O líquido está sob pressão e espirra longe.") +
    nota("<b>E completar com água?</b> Só com o motor frio, como emergência, pra chegar até a oficina perto. O líquido certo é a mistura indicada no manual. E se baixou, vazou: alguém precisa achar por onde."))

divisoria(3, "🧰", "Cuidar", "Dez minutos por mês evitam boa parte dos sustos.", ["A ronda de dez minutos", "Óleo sem mistério", "Pneus", "Freios, bateria e correias", "O calendário do carro"])

pagina("Cuidar", "A ronda", "de dez minutos", "Uma vez por mês, e antes de viajar. Carro frio, em lugar plano.", checklist([
    "Pneus calibrados, com o estepe", "Nível do óleo entre o mínimo e o máximo", "Líquido de arrefecimento entre as marcas (motor frio)", "Fluido de freio entre as marcas", "Água do limpador e palhetas inteiras", "Faróis, lanternas, freio, ré e setas: peça pra alguém olhar", "Nenhuma mancha nova no chão", "Triângulo, macaco e chave de roda no lugar e presos", "Documentos em dia e número do guincho salvo", "Uma volta com o rádio desligado"]) +
    nota("<b>Fluido de freio baixou?</b> Não é só completar. Pode ser pastilha gasta ou vazamento. Peça pra verificar.") +
    nota("<b>Nenhuma garrafa embaixo do banco do motorista.</b> Se ela parar atrás do freio, o pedal não desce."))

pagina("Cuidar", "Óleo", "sem mistério", "O item mais barato de cuidar. E um dos mais caros de esquecer.", passos([
    "<b>Carro plano, motor desligado</b> há alguns minutos (o manual diz quanto e se é a frio).", "<b>Puxe a vareta,</b> limpe com pano, ponha até o fim e puxe de novo.", "<b>Leia:</b> o óleo deve ficar entre as duas marcas.", "<b>Abaixo do mínimo?</b> Complete aos poucos, com o óleo do manual.", "<b>Nunca passe do máximo.</b> Óleo demais também faz mal."]) +
    tab2([["Qual óleo", "O do manual: viscosidade (tipo 5W-30) e norma. As duas coisas."], ["Quando trocar", "Pelo prazo do manual, em quilômetros <b>ou</b> em meses, o que vier antes."], ["Uso severo", "Trajeto curto, trânsito parado e poeira pedem troca mais cedo. Está no manual."], ["Filtro de óleo", "Troque junto, a menos que o manual diga outra coisa."], ["Cor escura", "Sozinha, não quer dizer que está ruim. Óleo escurece trabalhando."]], "Dúvida", "Resposta") +
    nota("<b>Baixou de novo em pouco tempo?</b> Está vazando ou queimando. Anote a data e quanto completou, e leve a anotação.") +
    nota("<b>Alguns carros não têm vareta:</b> o nível aparece no painel. O manual mostra onde."))

pagina("Cuidar", "", "Pneus", "Quatro pedaços de borracha do tamanho da sua mão. É tudo que encosta no chão.", tab2([
    ["Pressão", "A do manual ou da etiqueta (porta ou tampa do tanque). Não a do frentista."], ["Quando calibrar", "A cada duas semanas, com o pneu frio. Carregado, use a pressão pra carga."], ["Estepe", "Junto. Ele sempre murcha na semana em que você precisa."], ["Rodízio", "No prazo do manual, pra gastarem por igual."], ["Alinhar e balancear", "Se puxa, se treme, depois de pancada forte ou ao trocar pneus."]], "O quê", "Como") +
    '<h3 class="sub3">Está na hora de trocar?</h3>' + checklist(["O desgaste chegou na marquinha TWI, dentro do sulco (1,6 mm, o limite legal)", "Tem bolha, corte ou arame aparecendo", "A borracha está ressecada e rachada", "Gasta muito de um lado só: troque e descubra por quê"]) +
    nota("<b>A idade está escrita nele.</b> Procure DOT e os quatro últimos números: 2324 é a semana 23 de 2024. Pneu velho resseca mesmo sem rodar.") +
    alerta("<b>Bolha na lateral não tem conserto.</b> O pneu pode estourar. Ponha o estepe e respeite o limite de velocidade dele."))

pagina("Cuidar", "Freios, bateria", "e correias", "Três itens que costumam avisar. Se alguém estiver ouvindo.", itens([
    ("🛑", "Freios", "Peça pra medir pastilhas e discos em toda revisão. Chiado ao frear, pedal diferente ou carro puxando: antecipe. O fluido também tem prazo de troca."), ("🔋", "Bateria", "Costuma durar alguns anos. Partida arrastada e farol fraco são o aviso. Muitas lojas fazem o teste na hora."),
    ("⛓️", "Correia dentada", "Nem todo carro tem: alguns usam corrente. Se o seu tem, troque no prazo do manual. Se ela arrebentar, pode destruir o motor."), ("🌀", "Correia de acessórios", "É a que assobia. Rachada ou desfiada, troque.")]) +
    '<h3 class="sub3">Chupeta, na ordem certa</h3>' + passos(["Carros desligados, sem se encostar. Leia o manual: alguns têm pontos próprios.", "Vermelho no <b>+</b> da bateria fraca. Outra ponta no <b>+</b> da boa.", "Preto no <b>−</b> da boa. Outra ponta num <b>metal sem tinta</b> do motor parado, longe da bateria.", "Ligue o carro bom, espere alguns minutos e tente o outro.", "Pegou? Tire os cabos na ordem contrária."]) +
    alerta("Bateria inchada, rachada ou vazando: não faça chupeta. Carro híbrido ou elétrico: siga só o manual."))

pagina("Cuidar", "O calendário", "do carro", "Referências gerais. Copie os prazos do <b>seu</b> manual na última coluna.", tabela(["Item", "Costuma ser", "No meu manual"], [[a, b, ""] for a, b in [
    ("Óleo e filtro de óleo", "por km ou por tempo, o que vier antes"), ("Filtro de ar do motor", "antes, se roda na poeira"), ("Filtro do ar-condicionado", "cerca de uma vez por ano"), ("Filtro de combustível", "varia muito; em alguns fica no tanque"), ("Fluido de freio", "a cada 1 ou 2 anos, em muitos carros"), ("Líquido de arrefecimento", "varia com o tipo"), ("Velas", "varia muito com o tipo"), ("Correia dentada, se tiver", "por km ou anos; não atrase"), ("Óleo do câmbio", "confira: existe prazo em muitos carros"), ("Pastilhas e discos", "medir em toda revisão"), ("Palhetas", "quando riscam ou fazem barulho")]], "medidas preencher") +
    nota("<b>Perdeu o manual?</b> Muitas montadoras oferecem o PDF de graça no site delas. Procure pelo modelo e pelo ano.") +
    nota("<b>Comprou usado, sem histórico?</b> Peça uma revisão completa e comece a contar do zero, a partir do óleo, dos fluidos e da correia."))

divisoria(4, "🤝", "A oficina", "O primeiro disse suspensão. O segundo disse motor. Como saber?", ["Escolher antes de precisar", "O que dizer e perguntar", "O orçamento", "Seus direitos", "Frases pra desconfiar"])

pagina("A oficina", "Escolher", "antes de precisar", "Procurar mecânico com o carro parado é como procurar dentista com dor.", checklist([
    "Pedi indicação a duas ou três pessoas que têm carro parecido", "Li as avaliações ruins, e como a oficina respondeu", "Fiz um serviço pequeno primeiro, como a troca de óleo", "Me deixaram ver o carro e a peça", "Explicaram sem pressa quando eu disse que não entendi", "Dão orçamento por escrito e nota fiscal"]) +
    tab2([["Oficina de bairro", "Costuma ter conversa direta e preço menor. Depende muito de quem atende."], ["Especializada", "Boa pra câmbio, injeção, ar ou elétrica. Vá quando já souber a área."], ["Concessionária", "Conhece o modelo e tem peça da marca. Costuma custar mais."], ["Rede de serviços", "Prática pra pneu e óleo. Cuidado com a lista de extras no balcão."]], "Tipo", "Quando ajuda") +
    nota("<b>Carro na garantia de fábrica?</b> Leia o que o manual exige sobre revisões antes de levar em outro lugar, e guarde todas as notas."))

pagina("A oficina", "O que dizer", "e perguntar", "Conte o sintoma. Não chute a peça: se você pedir uma peça, podem trocar só ela.", tabela(["Em vez de...", "Diga..."], [
    ["“Acho que é a suspensão.”", "“Bate na frente, do lado direito, em lombada.”"], ["“Tá fazendo um barulho.”", "“É um chiado, só quando freio, desde segunda.”"], ["“Vê aí o que precisa.”", "“Quero o diagnóstico e o preço antes de qualquer serviço.”"], ["“Pode fazer.”", "“Me manda por escrito que eu confirmo.”"]]) +
    '<h3 class="sub3">Seis perguntas que valem dinheiro</h3>' + passos(["Como você descobriu que é essa peça?", "Pode me mostrar?", "O que acontece se eu não fizer agora? Posso rodar?", "O que é urgente e o que pode esperar?", "A peça é original, de outra marca ou recondicionada?", "Qual é a garantia, da peça e do serviço?"]) +
    nota("<b>Não entendeu? Diga:</b> “me explica como se eu nunca tivesse visto um carro”. Profissional bom gosta dessa pergunta."))

pagina("A oficina", "O", "orçamento", "Dois preços só se comparam se forem da mesma coisa.", checklist(["Nome de cada peça, marca e quantidade", "Preço das peças e da mão de obra, separados", "Prazo de entrega e forma de pagamento", "Garantia", "Data e validade do orçamento", "“Nada além disto sem a minha autorização”"]) +
    '<h3 class="sub3">Compare aqui</h3>' + tabela(["", "Oficina 1", "Oficina 2", "Oficina 3"], [[x, "", "", ""] for x in ["Diagnóstico", "Peças (marca)", "Mão de obra", "Total", "Garantia", "Me mostraram?"]], "medidas preencher") +
    nota("<b>Diagnósticos diferentes?</b> Não escolha pelo preço. Pergunte a cada um qual teste confirma. Se ninguém testou nada, procure quem teste.") +
    nota("<b>Serviço caro e sem urgência?</b> Uma segunda opinião custa pouco perto do motor errado."))

pagina("A oficina", "Seus", "direitos", "Do Código de Defesa do Consumidor (Lei 8.078/1990), em português de gente.", tab2([
    ["Orçamento prévio", "A oficina deve entregar orçamento com mão de obra, peças, condições e datas (art. 40). Se nada for combinado, vale por 10 dias."], ["Só com autorização", "Não pode fazer o serviço sem orçamento e sem você autorizar (art. 39, VI)."], ["Extra não combinado", "Serviço de terceiros que não estava no orçamento não é custo seu (art. 40, § 3º)."],
    ["Peças", "Devem ser originais, adequadas e novas, ou seguir a especificação do fabricante, salvo se você autorizar outra coisa (art. 21)."], ["Serviço mal feito", "Você pode pedir que refaçam, o dinheiro de volta ou abatimento (art. 20)."], ["Prazo pra reclamar", "90 dias pra serviço durável. Se o defeito era escondido, conta de quando ele aparece (art. 26)."]], "Direito", "Na prática") +
    passos(["<b>Fale com a oficina</b> e mande por escrito, com fotos e nota.", "<b>Não resolveu?</b> Registre no Procon ou no consumidor.gov.br, se a empresa participar.", "<b>Continua?</b> Juizado Especial Cível. Até 20 salários mínimos, dá pra entrar sem advogado."]) +
    nota("<b>Peça as peças velhas de volta</b> e combine isso antes. É um hábito que evita muita conversa. Este resumo é informativo e não substitui orientação jurídica."))

pagina("A oficina", "Frases", "pra desconfiar", "Nem sempre é má-fé. Mas sempre merece uma pergunta.", erros([
    ("“Não roda nem até a esquina.”", "Pode ser verdade. Pode ser pressa.", "peça pra ver o defeito e chame o guincho se for levar a outro lugar."), ("“Já aproveitei e troquei.”", "Sem autorização, não podia.", "peça o orçamento assinado e converse com calma."), ("“Tem que trocar o conjunto todo.”", "Às vezes tem. Às vezes é só uma parte.", "pergunte o que está gasto e o que só vem junto."),
    ("“Nota? Aí fica mais caro.”", "Sem nota, a garantia vira palavra.", "exija a nota."), ("“É normal, todo carro faz.”", "Alguns barulhos são mesmo.", "peça pra ouvir outro carro do mesmo modelo."), ("“Apaguei a luz, tá resolvido.”", "Apagar não é consertar.", "pergunte qual era o código e qual foi a causa.")]))

divisoria(5, "🛣️", "Quando ele para", "Primeiro as pessoas. Depois o carro. Por último, a culpa.", ["Parou na rua", "Trocar o pneu", "Comprar e vender sem tic"])

pagina("Quando ele para", "Parou", "na rua", "A ordem importa mais que a velocidade.", passos(["<b>Pisca-alerta</b> e, se der, role até o acostamento ou uma rua lateral.", "<b>Saia pelo lado sem trânsito.</b> Todo mundo atrás da mureta ou longe da pista.", "<b>Triângulo</b> a pelo menos 30 metros (uns 40 passos). Em via rápida, curva ou chuva, mais longe.", "<b>Chame ajuda:</b> guincho do seguro ou a concessionária da rodovia.", "<b>Mande sua localização</b> pra alguém de confiança.", "<b>Lugar perigoso ou carro no meio da pista?</b> Saia de perto e ligue 190 (ou 191, em rodovia federal)."]) +
    tab2([["193", "Bombeiros: fogo, pessoa presa, vazamento"], ["192", "SAMU: alguém passando mal ou ferido"], ["190", "Polícia Militar"], ["191", "Polícia Rodoviária Federal"]], "Ligue", "Pra quê") +
    '<h3 class="sub3">O kit do porta-malas (bem preso, por favor)</h3>' + checklist(["Lanterna e carregador de celular", "Colete refletivo e luvas", "Água pra beber e um pano"]) +
    alerta("Em rodovia, não tente consertar nem trocar pneu no acostamento estreito. Espere o socorro num lugar protegido."))

pagina("Quando ele para", "Trocar", "o pneu", "Treine uma vez na garagem. Na chuva, você agradece.", passos(["<b>Lugar plano e firme,</b> longe do trânsito. Freio de mão puxado, primeira marcha (ou P).", "<b>Calce</b> a roda do lado oposto com uma pedra ou calço.", "<b>Afrouxe os parafusos</b> meia volta, com o pneu ainda no chão.", "<b>Ponha o macaco</b> no ponto que o manual mostra e levante só o necessário.", "<b>Tire os parafusos</b> e a roda. Deite a roda embaixo do carro, perto do macaco.", "<b>Encaixe o estepe</b> e aperte com a mão, em cruz.", "<b>Tire a roda de baixo, abaixe o carro</b> e aperte firme, em cruz.", "<b>Calibre o estepe</b> e peça pra conferir o aperto logo depois."]) +
    alerta("<b>Nunca ponha parte nenhuma do corpo embaixo do carro</b> no macaco. Ele cai. Ninguém dentro do carro durante a troca.") +
    nota("<b>Estepe fino é provisório:</b> respeite a velocidade escrita nele e conserte o pneu logo.") +
    nota("<b>Seu carro não tem estepe?</b> Alguns trazem um kit de reparo. Veja hoje, no manual, como usar. E confira se a chave do parafuso antifurto está no carro."))

pagina("Quando ele para", "Comprar e vender", "sem tic", "O capítulo do Seu Arlindo.", '<h3 class="sub3">Vai comprar um usado</h3>' + checklist(["Vi o carro frio, de dia e sem chuva", "Dirigi com o rádio desligado, em rua lisa e em rua ruim", "Freei, virei tudo pros dois lados e passei em lombada", "Olhei o painel: as luzes acendem ao ligar e depois apagam", "Consultei multas, débitos, restrições, leilão e recall", "Levei a um mecânico <b>meu</b>, não do vendedor", "Abri o porta-malas e levantei o tapete"]) +
    '<h3 class="sub3">Vai vender o seu</h3>' + checklist(["Conte os defeitos que você conhece, por escrito", "Separe as notas e o histórico de manutenção", "Tire tudo de dentro, inclusive embaixo do estepe", "Comunique a venda ao Detran no prazo"]) +
    nota("<b>Recall é de graça.</b> Consulte pelo chassi no site da montadora ou pelo aplicativo Carteira Digital de Trânsito.") +
    nota("<b>Esconder defeito sai caro.</b> Além da briga, pode acabar em processo. Aumentar o rádio na hora do teste não conta como aviso."))

divisoria(6, "🖨️", "Pra imprimir", "Preencha, dobre e guarde no porta-luvas.", ["Diário do barulho", "Ficha do carro", "Histórico de manutenção", "Cola do porta-luvas"])
pagina("Pra imprimir", "Diário", "do barulho", "Três anotações já contam uma história. Leve pra oficina.", tabela(["Data", "Como é o som", "De onde vem", "Quando aparece", "Aumenta com"], [[""] * 5 for _ in range(9)], "medidas preencher") +
    '<div class="cartao-claro" style="margin-top:5mm">Já esvaziei o porta-malas: ( ) sim ( ) não &nbsp;&nbsp; Tem gravação: ( ) sim ( ) não<br><br>Aparece: ( ) motor frio ( ) motor quente ( ) parado ( ) andando ( ) desligado<br><br>Alguma luz acesa no painel? _______________________________________</div>')
pagina("Pra imprimir", "Ficha", "do carro", "Pra não ligar pro cunhado na loja de peças.", tabela(["Sobre ele", "Resposta"], [[x, ""] for x in ["Modelo, versão e ano", "Motor e combustível", "Placa", "Óleo: viscosidade e norma", "Quantidade de óleo, com filtro", "Pressão dos pneus, vazio", "Pressão dos pneus, carregado", "Medida do pneu", "Bateria: modelo e data", "Líquido de arrefecimento", "Correia dentada ou corrente?", "Palhetas: tamanho", "Lâmpadas: tipo", "Seguradora e apólice"]], "medidas preencher"))
pagina("Pra imprimir", "Histórico", "de manutenção", "Vale na próxima oficina. E vale na hora de vender.", tabela(["Data", "Km", "O que foi feito", "Onde", "Valor", "Próxima"], [[""] * 6 for _ in range(14)], "medidas preencher"))
add("""<div class="geladeira"><div class="gtopo">🚗 COLA DO PORTA-LUVAS</div>
<div class="gbloco alerta-g"><h3>Encoste e desligue</h3><p>Luz vermelha do óleo. Temperatura no vermelho. Freio estranho. Fumaça. Cheiro de combustível.</p></div>
<div class="gbloco"><h3>Parou na rua</h3><p>Pisca-alerta. Todo mundo fora da pista. Triângulo a 30 metros ou mais. Guincho.</p></div>
<div class="gbloco"><h3>Nunca</h3><p>Abrir a tampa com o motor quente. Entrar embaixo do carro no macaco. Autorizar serviço sem preço.</p></div>
<div class="gbloco"><h3>Emergência</h3><p>193 bombeiros · 192 SAMU · 190 polícia · 191 rodovia federal</p></div>
<div class="gbloco"><h3>Meus números</h3><p class="gnum">Guincho: _________________________</p><p class="gnum">Oficina: _________________________</p><p class="gnum">Seguro: __________________________</p></div>
<p class="glinha">Ouviu um tic? Abaixe o rádio. Depois, olhe embaixo do estepe.</p></div>""", classe="geladeira-pg", sumario="Cola do porta-luvas")

add(f"""
<span class="kicker">Fim</span>
<h2 class="titulo-pagina">Agora é <span class="marca">com você</span></h2>
<div class="texto"><p>Você não virou mecânico. Nem precisava. Mas agora sabe ouvir, anotar, decidir se dá pra rodar e perguntar “como você descobriu que é essa peça?” sem medo.</p>
<p>Faça três coisas hoje: salve o número do guincho, tire uma foto da página das luzes no manual do carro e dê uma volta com o rádio desligado.</p>
<p>Se ouvir um cuco, a gente não pode ajudar. Fale com o seu sogro.</p></div>
<div class="legal" style="margin-top:8mm;font-size:8.5pt;color:#5B5866"><b>Aviso:</b> material informativo. Não substitui o manual do veículo, nem a avaliação de um mecânico, nem orientação jurídica. Causas, prazos e valores são referências gerais e variam com o carro, o uso e a região. Em dúvida sobre a segurança do veículo, não rode. Personagens e história são ficção. Uso pessoal: pode imprimir as fichas à vontade, mas não revenda nem distribua o arquivo. © 2027 {CANAL}.</div>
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
