# -*- coding: utf-8 -*-
"""Gera ebook.html do guia "Manual do Cachorro" (depois: node render.js gera PDF, capa e mockup).
Reaproveita o visual dos outros e-books (style.css + extras.css)."""
import os
import re

AQUI = os.path.dirname(os.path.abspath(__file__))
TITULO = "Manual do Cachorro"
SUBTITULO = "o guia de quem cuida (ou vai cuidar) de um"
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
  <h1>Manual do<br><span class="fundo">Cachorro</span></h1>
  <div class="sub">O guia de quem cuida, ou vai cuidar, de um. Por três dias ou pela vida toda.</div>
</div>
<div class="prato-wrap">
  <div class="prato"><span class="comida emoji">🐶</span></div>
  <span class="flutua emoji" style="right:118mm;bottom:96mm;transform:rotate(-12deg)">🧦</span>
  <span class="flutua emoji" style="right:30mm;bottom:150mm;transform:rotate(10deg)">🦴</span>
  <span class="flutua emoji" style="right:12mm;bottom:112mm">🐾</span>
</div>
<div class="tag"><b>Inclui fichas pra imprimir</b><span>E um capítulo só pra quem vai ficar com o cachorro de alguém.</span></div>
<div class="autor">do canal {CANAL}</div>
""", classe="capa", sem_rodape=True)
SUMARIO_IDX = len(paginas)
add("", classe="sumario")

add(f"""
<span class="kicker">Antes de tudo</span>
<h2 class="titulo-pagina">Era só <span class="marca">cuidar do cachorro</span></h2>
<div class="texto">
<p>No canal {CANAL}, a Camila viajou por três dias e deixou o Pudim com o namorado. Deixou também um manual de 42 regras. O Otávio achou exagero. Horas depois, estava no veterinário, olhando um raio-x com uma meia dentro.</p>
<p>A história é inventada. A meia, nem tanto: cachorro engole coisa, se assusta, sente calor, adoece e não sabe contar. Quem cuida precisa saber <b>o que é normal, o que não é e pra quem ligar</b>.</p>
<div class="balao">💡 Cachorro não precisa de gente perfeita. Precisa de rotina, paciência e um portão fechado.</div>
<p>Este guia serve pra três pessoas: quem está pensando em ter um cachorro, quem acabou de levar um pra casa e quem vai ficar com o cachorro de outra pessoa. Nesse último caso, comece pela página [[O que perguntar antes de ele chegar]].</p>
<p>O que ele <b>não</b> faz: diagnóstico, receita de remédio ou adestramento de cachorro agressivo. Cada animal é um. Quando o veterinário disser uma coisa e o guia outra, <b>vale o veterinário</b>.</p>
<p class="assinatura">Agora, guarda essas meias 🧦<br><span style="font-weight:500;font-size:10pt;color:#5B5866">do canal {CANAL}</span></p>
</div>
""", sumario="Era só cuidar do cachorro")

pagina("Leia primeiro", "Três números", "na geladeira", "Faça isto hoje, antes de ler o resto.", '<div class="cartao-claro"><b>1. Veterinário de confiança</b><br><br>Nome: ______________________ Telefone: ______________________<br><br><b>2. Clínica 24 horas mais perto</b><br><br>Nome: ______________________ Telefone: ______________________<br><br>Endereço: ____________________________________________<br><br><b>3. Alguém que dirige e atende de madrugada</b><br><br>Nome: ______________________ Telefone: ______________________</div>' +
    nota("<b>Confirme a clínica 24 horas por telefone.</b> Algumas fecham de madrugada ou só atendem com aviso. Melhor descobrir numa terça à tarde.") +
    alerta("<b>Está com uma emergência agora?</b> Pule pra página [[Corre ou espera?]]. Na dúvida, ligue pro veterinário antes de dar qualquer coisa ao cachorro."))

divisoria(1, "🤔", "Antes do sim", "Um cachorro vive, em geral, de 10 a 15 anos. Vale meia hora de papel.", ["As perguntas difíceis", "A conta do mês", "Qual cachorro combina", "A casa segura"])

pagina("Antes do sim", "As perguntas", "difíceis", "Responda com a sua vida de hoje, não com a que você quer ter.", checklist([
    "Todo mundo que mora aqui quer o cachorro", "O contrato e o condomínio permitem, e eu li", "Alguém passeia com ele todo dia, inclusive com chuva", "Ele não vai passar o dia inteiro sozinho, todos os dias",
    "Sei com quem ele fica quando eu viajar", "Cabe no orçamento, com folga pra um susto", "Aceito pelo no sofá e uma meia a menos", "Ninguém em casa tem alergia séria a cachorro"]) +
    nota("<b>Marcou menos de seis?</b> Não é um não. É um ainda não. Uma boa prévia é ser lar temporário de uma ONG ou ficar com o cachorro de um amigo por um fim de semana.") +
    alerta("Cachorro não é presente surpresa. Quem vai cuidar precisa escolher junto."))

pagina("Antes do sim", "A conta", "do mês", "Os preços mudam muito de cidade e de porte. Pesquise e preencha com os seus.", tabela(["Gasto", "Com que frequência", "Valor aqui"], [
    ["Ração", "todo mês", ""], ["Antipulgas e carrapatos", "conforme o produto", ""], ["Vermífugo", "conforme o veterinário", ""], ["Saquinhos e tapete higiênico", "todo mês", ""], ["Banho e tosa", "conforme a pelagem", ""],
    ["Consulta de rotina", "pelo menos 1 vez por ano", ""], ["Vacinas", "reforços periódicos", ""], ["Passeador, creche ou hotel", "se precisar", ""], ["Castração", "uma vez, se indicada", ""], ["Cama, guia, potes, caixa", "no começo", ""]], "medidas preencher") +
    nota("<b>Reserva da meia:</b> junte um pouco todo mês só pra emergência. Exame e cirurgia costumam ser o gasto que ninguém planejou.") +
    nota("<b>Pra economizar sem descuidar:</b> veja se a prefeitura tem castração, vacina antirrábica ou atendimento gratuito, e pergunte nos hospitais veterinários de universidades."))

pagina("Antes do sim", "Qual cachorro", "combina", "Energia importa mais que tamanho. E mais que foto.", tab2([
    ["Você fica pouco em casa", "Adulto calmo. Filhote pede gente por perto várias vezes ao dia."], ["Apartamento pequeno", "Porte não decide sozinho: há grandes tranquilos e pequenos elétricos. Pergunte sobre energia e latido."],
    ["Criança pequena em casa", "Cachorro já acostumado com criança. E um adulto sempre junto."], ["Primeiro cachorro da vida", "Adulto de temperamento conhecido. O abrigo sabe contar como ele é."], ["Você corre ou faz trilha", "Cachorro ativo, adulto e liberado pelo veterinário."], ["Focinho curto (pug, buldogue)", "Cuidado extra com calor e respiração. Informe-se antes."]], "Se...", "Procure...") +
    '<h3 class="sub3">O que perguntar no abrigo ou pro criador</h3>' + passos(["Como ele reage a gente, criança, cachorro e gato?", "Já teve alguma doença? Toma remédio?", "Quais vacinas tomou? Tem carteirinha?", "Tem medo de quê?", "Posso visitar mais de uma vez?"]) +
    nota("<b>Vai comprar?</b> Visite o lugar e veja a mãe. Desconfie de quem não deixa visitar ou entrega filhote muito novo: eles precisam da mãe e dos irmãos até perto dos dois meses."))

pagina("Antes do sim", "A casa", "segura", "Abaixe na altura dele e olhe em volta. É outra casa.", itens([
    ("🧦", "Chão", "Meia, elástico, brinquedo pequeno, caroço, linha e agulha. Tudo isso já foi parar em barriga de cachorro."), ("🔌", "Fios", "Prenda ou esconda. Filhote rói."),
    ("🗑️", "Lixo", "Lixeira com tampa firme ou dentro do armário."), ("🧴", "Produtos", "Limpeza, remédios e veneno em armário alto e fechado."), ("🪴", "Plantas", "Comigo-ninguém-pode, lírio, espirradeira e cica são tóxicas. Tire do alcance."), ("🪟", "Alturas", "Tela na janela e na sacada. Portão sem vão.")]) +
    checklist(["Identifiquei a coleira com nome e telefone", "Testei o portão e a porta", "Separei um canto calmo com cama e água", "Guardei sapatos e meias"]) +
    alerta("<b>Veneno de rato e de lesma</b> mata cachorro, inclusive o que come o rato envenenado. Se tem bicho em casa, não use."))

divisoria(2, "🏠", "Os primeiros dias", "Ele não sabe que é a casa dele. Vai descobrir aos poucos.", ["O primeiro dia", "A rotina", "Xixi no lugar certo", "O que ele come", "O que ele não pode comer"])

pagina("Primeiros dias", "O primeiro", "dia", "Menos festa, mais calma. A família inteira pode visitar na semana que vem.", passos([
    "<b>No caminho:</b> caixa de transporte ou cinto próprio. Nunca solto no carro.", "<b>Antes de entrar:</b> passe no lugar do xixi e espere.", "<b>Apresente um cômodo</b> de cada vez, com ele na guia.", "<b>Mostre</b> água, cama e banheiro.",
    "<b>Deixe ele vir.</b> Sente no chão, de lado, sem abraçar.", "<b>Mesma ração</b> que ele já comia. A troca fica pra depois.", "<b>À noite,</b> ponha a cama perto da sua. Chorar nas primeiras noites é comum."]) +
    tab2([["Primeiros dias", "Assustado, dorme muito ou come pouco."], ["Primeiras semanas", "Começa a entender a rotina e a testar limites."], ["Primeiros meses", "Mostra quem ele é. A confiança chega."]], "Fase", "O que costuma acontecer") +
    nota("São médias, não prazos. Cachorro resgatado pode precisar de mais tempo. Se ele <b>não comer nada por 24 horas</b>, ou se for filhote e pular refeições, ligue pro veterinário.") +
    nota("<b>Já tem outro cachorro?</b> Apresente na rua, em lugar neutro, com os dois na guia e sem brinquedo nem comida por perto."))

pagina("Primeiros dias", "A rotina", "que acalma", "Cachorro não olha relógio. Mas sabe exatamente a hora.", tabela(["Hora", "O quê", "Detalhe"], [
    ["Ao acordar", "xixi e passeio", "antes do seu café, sinto muito"], ["Manhã", "comida", "pote por 15 a 20 minutos, depois recolha"], ["Meio do dia", "xixi e brincadeira", "filhote precisa de mais saídas"], ["Fim da tarde", "passeio mais longo", "quando o chão já esfriou"], ["Noite", "comida e sossego", "nada de bagunça antes de dormir"], ["Antes de dormir", "último xixi", "curto e sem festa"]]) +
    '<div class="cartao-claro" style="margin-top:5mm"><b>As regras da casa</b> (todo mundo igual, todo dia)<br><br>Sofá: ( ) pode ( ) não pode &nbsp;&nbsp; Cama: ( ) pode ( ) não pode<br><br>Comida da mesa: ( ) nunca &nbsp;&nbsp; Quem passeia de manhã: ______________<br><br>Palavra pra parar: ______________ &nbsp;&nbsp; Palavra pra soltar: ______________</div>' +
    nota("<b>Sobre o sofá:</b> não existe resposta certa. Existe resposta igual. Se um deixa e o outro briga, quem fica confuso é ele.") +
    nota("<b>Aprender funciona assim:</b> acertou, ganha petisco ou carinho na mesma hora. Dois ou três treinos de cinco minutos por dia rendem mais que um de meia hora."))

pagina("Primeiros dias", "Xixi no", "lugar certo", "É questão de repetição. E de tapete longe da comida.", passos([
    "<b>Escolha o lugar</b> e não mude: tapete, jornal, grama ou rua.", "<b>Leve até lá</b> ao acordar, depois de comer, de beber, de brincar e de dormir.", "<b>Espere quieto.</b> Conversa distrai.", "<b>Acertou? Premie ali,</b> nos primeiros segundos.", "<b>Não dá pra vigiar?</b> Deixe num espaço menor, com o tapete.", "<b>Errou?</b> Limpe e siga em frente. Ele não liga a bronca ao xixi de antes."]) +
    tab2([["2 meses", "cerca de 2 horas"], ["3 meses", "cerca de 3 horas"], ["4 meses", "cerca de 4 horas"], ["Adulto saudável", "até 6 a 8 horas, mas menos é melhor"]], "Idade", "Quanto costuma segurar, de dia") +
    nota("<b>Limpeza:</b> use produto enzimático próprio pra urina. Evite os que têm amônia: o cheiro lembra xixi e convida a repetir.") +
    alerta("Esfregar o focinho no xixi não ensina nada, só assusta. Adulto que sabia e <b>começou a errar de repente</b> pode estar doente: marque consulta."))

pagina("Primeiros dias", "O que ele", "come", "Ração completa, na quantidade certa. O resto é detalhe ou barriga.", tab2([
    ["Qual ração", "Completa, pra idade e o porte dele. Filhote come ração de filhote."], ["Quanto", "Comece pela tabela da embalagem e ajuste com o veterinário. Use medidor, não o olho."], ["Quantas vezes", "Filhote: 3 a 4 por dia. Adulto: em geral, 2."], ["Petisco", "No máximo 10% do que ele come no dia."], ["Água", "Limpa, fresca e sempre disponível. Troque todo dia."], ["Trocar de ração", "Aos poucos, em 7 a 10 dias, misturando cada vez mais a nova."]], "Dúvida", "Resposta curta") +
    '<h3 class="sub3">Ele está no peso?</h3>' + tab2([["Sinto as costelas com um toque leve e vejo a cintura de cima", "Peso bom, em geral."], ["Preciso apertar pra achar as costelas", "Provável sobrepeso."], ["Vejo costelas e quadril de longe", "Pode estar magro. Algumas raças são assim. Confirme."]], "Teste da mão", "O que sugere") +
    nota("<b>Petisco que costuma ser seguro,</b> em pedaço pequeno e sem tempero: cenoura, maçã sem semente, banana, abobrinha cozida, frango cozido sem osso.") +
    nota("<b>Comida caseira</b> pode funcionar, mas precisa de receita de veterinário. Arroz com frango todo dia não é completo."))

pagina("Primeiros dias", "O que ele", "não pode comer", "Imprima esta página. É a mais importante pra quem está de visita.", tabela(["Proibido", "Por quê"], [
    ["Chocolate, café, chá preto, energético", "afetam coração e nervos. Quanto mais amargo o chocolate, pior"], ["Uva e uva-passa", "podem parar os rins, mesmo em pouca quantidade"], ["Cebola, alho, cebolinha, alho-poró", "destroem células do sangue, crus ou cozidos"], ["Xilitol (chiclete, bala, doce e pasta sem açúcar)", "derruba o açúcar do sangue e agride o fígado"],
    ["Macadâmia", "fraqueza, tremor e vômito"], ["Álcool e massa de pão crua", "intoxicação. A massa ainda cresce na barriga"], ["Osso cozido", "lasca, fura e entope"], ["Gordura, pele de assado, fritura", "pode inflamar o pâncreas"], ["Caroço de manga, pêssego, milho na espiga", "entopem o intestino"], ["Remédio de gente", "paracetamol, ibuprofeno e diclofenaco podem matar"]]) +
    alerta("<b>Comeu?</b> Não espere passar mal. Ligue pro veterinário com três dados: o que foi, quanto e há quanto tempo. Guarde a embalagem.") +
    nota("<b>Natal, Páscoa e churrasco</b> são as datas da encrenca. Avise as visitas: a cara de fome é atuação."))

divisoria(3, "🦮", "O dia a dia", "Gastar energia, usar o nariz e ficar bem sozinho.", ["O passeio", "Roer e morder", "Ficar sozinho", "Latido", "Banho, pelo, unha e dente", "Vacinas e prevenção"])

pagina("Dia a dia", "O", "passeio", "É o jornal dele. Deixe ler.", checklist(["Coleira ou peitoral firme: dois dedos cabem por baixo", "Plaquinha com nome e telefone", "Guia na mão, inclusive se ele for bonzinho", "Saquinhos", "Água, se passar de meia hora"]) +
    passos(["<b>Teste o chão:</b> encoste as costas da mão por 7 segundos. Se incomodar você, queima a pata dele.", "<b>Deixe cheirar.</b> Farejar cansa mais do que parece.", "<b>Puxou? Pare.</b> Ande de novo quando a guia afrouxar. Repita com paciência.", "<b>Outro cachorro?</b> Pergunte antes de chegar perto. Muitos não gostam.", "<b>Recolha.</b> Sempre. E confira antes de jogar, se alguém estiver esperando uma aliança."]) +
    tab2([["Filhote sem todas as vacinas", "Espere a liberação do veterinário pra pisar na rua. Até lá, colo e visitas seguras."], ["Adulto comum", "Em geral, dois passeios por dia, somando de 30 a 60 minutos."], ["Idoso", "Mais curtos e mais vezes, no ritmo dele."], ["Chuva ou fogos", "Saída rápida pro xixi. Brinque de farejar em casa."]], "Quem", "Quanto") +
    nota("Soltar, só em lugar cercado. Até o mais obediente corre atrás de uma moto."))

pagina("Dia a dia", "Roer", "e morder", "Roer é necessidade. O problema é o que está por perto.", passos([
    "<b>Ofereça o certo:</b> brinquedo firme, maior que a boca dele, sem parte que solte.", "<b>Troque, não arranque.</b> Mostre um petisco, diga a palavra de soltar e premie quando ele largar.", "<b>Gaste energia antes</b> de deixar sozinho.", "<b>Faça rodízio:</b> metade dos brinquedos guardada, troca toda semana."]) +
    erros([("Correr atrás pra pegar a meia", "Vira a melhor brincadeira do dia. Ou ele engole pra não perder.", "ofereça algo melhor e troque."), ("Brincar com a mão", "Filhote aprende que dedo é brinquedo.", "mordeu? Pare a brincadeira por alguns segundos e dê um mordedor."), ("Osso, chifre ou pedra pra roer", "Dente quebra.", "se a sua unha não marca o brinquedo, ele é duro demais.")]) +
    nota("<b>Aviso de mordida:</b> corpo duro, olhar fixo, lábio levantado, rosnado. Não castigue o rosnado: é o aviso. Afaste-se, dê espaço e descubra a causa.") +
    alerta("<b>Mordeu alguém?</b> Lave com água e sabão por vários minutos e procure um posto de saúde no mesmo dia, mesmo com o cachorro vacinado. A equipe avalia o risco de raiva."))

pagina("Dia a dia", "Ficar", "sozinho", "Aprende-se em minutos. Literalmente: um, dois, cinco.", passos(["Deixe um canto com cama, água e um brinquedo recheável.", "Pegue a chave, sente de novo. Repita até ele não ligar.", "Saia por um minuto. Volte sem festa.", "Aumente aos poucos: cinco, dez, trinta minutos.", "Se ele se desesperar, volte um passo."]) +
    tab2([["Roeu um chinelo, dormiu o resto", "Tédio. Mais passeio e brinquedo."], ["Uiva, baba, arranha a porta, faz xixi só quando está só", "Pode ser ansiedade de separação. Procure um veterinário comportamental."]], "Quando você volta...", "Pode ser") +
    '<h3 class="sub3">Brincadeiras de 5 minutos que cansam</h3>' + itens([("🔍", "Caça ao petisco", "Esconda dez grãos de ração pela sala."), ("🧺", "Toalha enrolada", "Ração dentro, ele desenrola. Com você olhando."), ("🥤", "Caixa de papelão", "Petisco dentro, sem fita nem grampo."), ("✋", "Senta, deita, fica", "Três repetições de cada e acabou.")]) +
    nota("<b>Jornada longa fora?</b> Combine uma visita no meio do dia: vizinho, passeador ou creche."))

pagina("Dia a dia", "Latido:", "o que ele quer dizer", "Primeiro descubra o motivo. Depois, o que fazer.", tabela(["Quando late", "Quer dizer", "Experimente"], [
    ["Campainha, portão", "tem alguém aí", "premie o silêncio e ensine a ir pra cama quando tocar"], ["Olhando pra você", "me dá atenção", "espere dois segundos de silêncio e só então atenda"], ["Janela", "estou de guarda", "película ou cortina na parte de baixo"], ["Sozinho", "tédio ou angústia", "veja a página [[Ficar sozinho]]"], ["Fogos e trovão", "medo", "janela fechada, som ligado, esconderijo aberto"], ["De repente, sem motivo", "pode ser dor", "veterinário"]]) +
    '<h3 class="sub3">Noite de fogos</h3>' + passos(["Passeie cedo, com guia dupla se ele for assustado.", "Feche portas, janelas e portão. Muita fuga acontece nesse dia.", "Monte um esconderijo com cobertor no cômodo mais silencioso.", "Fique por perto. Carinho não piora o medo.", "Pavor de verdade? Fale com o veterinário semanas antes."]) +
    alerta("Não dê calmante por conta própria. E não use coleira de choque: ela soma dor ao medo."))

pagina("Dia a dia", "Banho, pelo,", "unha e dente", "Comece com um minuto e um petisco. Nunca com uma guerra.", tabela(["Cuidado", "Frequência comum", "Como"], [
    ["Banho", "a cada 2 a 4 semanas, conforme o pelo", "água morna, xampu de cachorro, algodão nas orelhas, secar bem"], ["Escovar", "curto: 1 vez por semana. Longo: quase todo dia", "no sentido do pelo, sem puxar nó"], ["Unhas", "quando fazem barulho no piso", "só a pontinha. Na dúvida, peça pra alguém mostrar"], ["Orelhas", "olhar toda semana", "produto indicado pelo veterinário. Nada de cotonete lá dentro"], ["Dentes", "o ideal é todo dia", "pasta de cachorro. A de gente faz mal"], ["Carrapatos", "depois de mato ou passeio", "olhe orelhas, axilas e entre os dedos"]]) +
    nota("<b>Achou um carrapato?</b> Use luva e pinça rente à pele, puxe devagar e reto. Não queime nem aperte. Anote a data: febre ou desânimo nas semanas seguintes é motivo de consulta.") +
    nota("<b>Aproveite o banho pra examinar:</b> caroço, ferida, mau cheiro na orelha, dente quebrado. Achar cedo ajuda.") +
    alerta("Cheiro forte, coceira que não para, orelha vermelha ou pelo caindo em falhas não se resolve com mais banho."))

pagina("Dia a dia", "Vacinas", "e prevenção", "O calendário certo é o do veterinário dele. Este é o mapa.", tabela(["O quê", "Quando costuma ser"], [
    ["Vacina múltipla (V8, V10)", "filhote: começa entre 6 e 8 semanas, com doses a cada 2 a 4 semanas até cerca de 16 semanas. Depois, reforços"], ["Antirrábica", "a partir de cerca de 12 semanas, com reforço anual. Muitas prefeituras oferecem de graça"], ["Outras (gripe, giárdia, leishmaniose)", "conforme a região e a rotina dele"], ["Vermífugo", "filhote: várias doses. Adulto: conforme o risco"], ["Pulga e carrapato", "o ano todo, no intervalo do produto"], ["Coleira contra o mosquito-palha", "onde há leishmaniose. Pergunte se é o caso da sua cidade"], ["Consulta de rotina", "1 vez por ano. A partir dos 7 anos, de preferência 2"]]) +
    nota("<b>Castração:</b> evita ninhada e reduz algumas doenças. A melhor idade depende do porte e do sexo. Converse antes do primeiro cio.") +
    nota("<b>Guarde a carteirinha</b> e tire uma foto dela. Hotel, viagem e emergência pedem.") +
    alerta("Use produto feito pra <b>cachorro</b> e pro <b>peso</b> dele. Dose dividida no olho falha ou intoxica. Alguns antipulgas de cachorro matam gatos."))

divisoria(4, "🚨", "Quando dá errado", "Calma, telefone e transporte. Nessa ordem.", ["Corre ou espera?", "Ele engoliu alguma coisa", "Calor demais", "Kit de primeiros socorros", "Ele fugiu"])

pagina("Emergência", "Corre", "ou espera?", "Na dúvida, ligue. Nenhum veterinário acha ruim.", '<h3 class="sub3">🔴 Vá agora, avisando no caminho</h3>' + checklist(["Respira com esforço, ou língua e gengiva azuladas ou muito brancas", "Barriga inchada e dura, tenta vomitar e não sai nada", "Convulsão, desmaio ou não consegue ficar em pé", "Comeu veneno, remédio ou algo da lista proibida", "Atropelamento ou queda, mesmo que pareça bem", "Sangramento que não para com 5 minutos de pressão", "Faz força e não sai xixi"]) +
    '<h3 class="sub3">🟡 Ligue hoje</h3>' + tab2([["Vômito ou diarreia", "mais de uma vez, com sangue, ou em filhote e idoso"], ["Não come", "há 24 horas"], ["Manca", "não apoia a pata ou piora"], ["Olho", "fechado, vermelho ou com secreção"]], "Sinal", "Quando") +
    nota("<b>Normal em repouso, no adulto:</b> de 10 a 30 respirações por minuto, gengiva rosada e úmida, temperatura entre 37,5 °C e 39,2 °C. Conte a respiração dele dormindo um dia desses, pra saber o normal <b>dele</b>.") +
    alerta("Cachorro com dor pode morder até o dono. Mexa devagar e use uma toalha."))

pagina("Emergência", "Ele engoliu", "alguma coisa", "A página da meia.", passos(["<b>Tire o resto de perto</b> e veja o que falta.", "<b>Anote:</b> o que era, tamanho, hora.", "<b>Ligue pro veterinário</b>, mesmo que ele esteja ótimo. As primeiras horas são as que dão mais opções.", "<b>Leve</b> a embalagem ou o par da peça.", "<b>Não dê comida, água à força nem remédio</b> até falar com alguém."]) +
    tabela(["O que foi", "Por que preocupa"], [["Meia, pano, brinquedo", "pode travar o intestino, às vezes dias depois"], ["Linha, fio dental, fita", "corta por dentro. Se aparecer na boca ou atrás, <b>não puxe</b>"], ["Pilha ou bateria", "queima em pouco tempo. Emergência"], ["Ímãs", "dois ou mais se grudam através do intestino. Emergência"], ["Objeto cortante ou osso", "pode perfurar"]]) +
    alerta("<b>Não provoque vômito em casa.</b> Água oxigenada, sal e dedo na garganta machucam, e alguns objetos ferem na volta. Quem decide é o veterinário.") +
    nota("<b>Sinais de que travou:</b> vômito que se repete, não come, barriga dolorida, não faz cocô, fica prostrado. Vá na hora.") +
    nota("<b>Engasgou e não respira?</b> Se você vê o objeto e alcança, tire com cuidado. Se não, corra pra clínica. Peça pro seu veterinário ensinar a manobra antes de precisar."))

pagina("Emergência", "Calor", "demais", "Cachorro quase não sua. Ele esfria pela boca, e isso tem limite.", '<h3 class="sub3">Sinais</h3>' + tab2([["Começo", "ofego muito forte, baba grossa, procura o chão frio"], ["Grave", "gengiva muito vermelha ou pálida, vômito, anda torto, desmaia"]], "Fase", "O que aparece") +
    '<h3 class="sub3">O que fazer</h3>' + passos(["Leve pra sombra ou ar-condicionado.", "Molhe o corpo todo com água fresca da torneira.", "Ligue um ventilador em cima do pelo molhado.", "Ofereça água em pequenas quantidades, se ele estiver acordado.", "Vá pro veterinário, <b>mesmo que melhore</b>. O estrago por dentro aparece depois."]) +
    alerta("<b>Nunca no carro parado.</b> Nem com a janela aberta, nem por cinco minutos. A temperatura lá dentro sobe rápido.") +
    nota("<b>Mais risco:</b> focinho curto, idosos, filhotes, acima do peso, pelo escuro ou grosso.") + nota("<b>Pra evitar:</b> passeio antes das 9h e depois das 17h, água em mais de um pote, chão fresco. Não raspe o pelo sem perguntar: em muitas raças, ele também protege do sol."))

pagina("Emergência", "Kit e", "fuga", "Monte a caixa hoje. Salve as fotos hoje.", '<h3 class="sub3">A caixa de primeiros socorros</h3>' + checklist(["Gaze, atadura e esparadrapo", "Soro fisiológico", "Tesoura sem ponta, pinça e luvas", "Termômetro digital só dele", "Toalha grande, que também vira maca", "Cópia da carteirinha e telefones"]) +
    '<h3 class="sub3">Ele fugiu</h3>' + passos(["<b>Comece na hora,</b> perto de casa, chamando com voz alegre.", "<b>Deixe na porta</b> a cama dele e uma roupa sua.", "<b>Publique</b> foto, bairro e telefone nos grupos da região. Guarde um detalhe em segredo, pra confirmar quem diz que achou.", "<b>Visite</b> clínicas, pet shops, abrigos e o centro de zoonoses.", "<b>Achou e ele está assustado?</b> Não corra atrás. Sente, vire de lado, jogue petisco."]) +
    alerta("<b>Golpe comum:</b> pedem um Pix antes de devolver. Peça uma chamada de vídeo com o cachorro. Não pague adiantado.") +
    nota("<b>Microchip</b> é um registro sob a pele, não um rastreador. Só funciona com o seu telefone atualizado no cadastro."))

divisoria(5, "🧳", "O cachorro é de outra pessoa", "O capítulo do Otávio.", ["O que perguntar antes de ele chegar", "Os três primeiros dias", "O que não fazer"])

pagina("Cachorro de visita", "O que perguntar", "antes de ele chegar", "Dez minutos de conversa. Leve a ficha da página [[Ficha do cachorro]].", checklist(["O que, quanto e a que horas ele come", "Toma remédio? Mostre como dar", "Onde e quando faz xixi e cocô", "Do que tem medo", "Como reage a criança, gato, cachorro e visita", "Já fugiu? Já mordeu? Já engoliu alguma coisa?", "Dorme onde? Pode no sofá, <b>de verdade</b>?", "Tem palavra que não se fala?", "Nome do veterinário e quem paga uma emergência", "Até que valor eu decido sem conseguir falar com você"]) +
    '<h3 class="sub3">O que ele traz</h3><p>Ração pra todos os dias e mais dois. Cama ou pano com cheiro de casa. Guia, coleira com telefone, brinquedo preferido, remédios, carteirinha.</p>' +
    nota("<b>A pergunta que mais ajuda:</b> \"Me conta uma vez em que ele te deu trabalho.\" A resposta vale pela ficha inteira.") +
    nota("<b>Combine a notícia:</b> uma foto de manhã e uma à noite. Se algo der errado, conte na hora. O quadro atrás de você vai entregar."))

pagina("Cachorro de visita", "Os três", "primeiros dias", "O objetivo não é ele te amar. É ele comer, dormir e continuar aí.", '<div class="cronograma"><div class="bloco"><h4><span>DIA 1</span>Chegada</h4><ul><li>Passeie antes de entrar em casa. Entre na guia.</li><li>Mostre água, cama e banheiro. Depois, deixe quieto.</li><li>Comida no horário de sempre. Comer pouco no primeiro dia é comum.</li><li>Confira portas, portão e meias antes de dormir.</li></ul></div><div class="bloco"><h4><span>DIA 2</span>Rotina</h4><ul><li>Mesmos horários da casa dele.</li><li>Dois passeios, sempre na guia, mesmo que ele \"sempre ande solto\".</li><li>Uma brincadeira de farejar.</li><li>Primeira saída sua: curta. Volte e veja como ficou.</li></ul></div><div class="bloco"><h4><span>DIA 3</span>Confiança</h4><ul><li>Ele já sabe onde é tudo. E já sabe abrir o lixo.</li><li>Confira: comeu, bebeu, fez xixi, fez cocô?</li><li>Separe as coisas dele e anote o que aconteceu, pra contar pro dono.</li></ul></div></div>' +
    tab2([["Não come há 24 horas", "Avise o dono e ligue pro veterinário"], ["Chora à noite", "Cama perto de você e o pano com cheiro de casa"], ["Não fez cocô em 24 horas", "Mais passeio, mais água. Avise. Com vômito ou dor, veterinário"], ["Rosnou pra você", "Afaste-se, não encare, não pegue o que ele está guardando"]], "Aconteceu...", "Faça"))

pagina("Cachorro de visita", "O que", "não fazer", "Seis ideias ótimas que acabam mal.", erros([
    ("Dar banho de surpresa", "Ele já está longe de casa. Agora está longe de casa e molhado.", "pano úmido resolve três dias."), ("Trocar a ração por uma melhor", "Mudança brusca dá diarreia.", "use a que veio."), ("Soltar na praça", "Assustado, ele procura a casa dele. Não a sua.", "guia sempre."),
    ("Apresentar pra todo mundo", "Muita gente nova cansa e assusta.", "uma visita por vez, sentada."), ("Dar remédio seu", "Muitos são tóxicos.", "ligue pro veterinário dele."), ("Esconder o que aconteceu", "O dono conhece o histórico e pode ajudar.", "conte na hora, com calma e com foto.")]))

divisoria(6, "🖨️", "Pra imprimir", "Preencha, recorte e pregue na geladeira.", ["Ficha do cachorro", "Quadro da semana", "Autorização pra emergência", "Cola da geladeira"])
pagina("Pra imprimir", "Ficha", "do cachorro", "O manual da Camila, numa página.", tabela(["Sobre ele", "Resposta"], [[x, ""] for x in ["Nome, idade e peso", "Ração, quantidade e horários", "Petiscos que pode", "Alergias e proibições", "Remédios: nome, dose, hora", "Xixi e cocô: onde e quando", "Passeios: horários e trajeto", "Tem medo de", "Com criança, gato e outros cachorros", "Comandos que conhece", "Palavra proibida", "Esconderijo preferido", "O que já engoliu", "Número do microchip"]], "medidas preencher") +
    '<div class="cartao-claro" style="margin-top:5mm">Dono(a): __________________ Telefone: __________________<br><br>Veterinário: ________________ Telefone: __________________</div>')
pagina("Pra imprimir", "Quadro", "da semana", "Marque na hora. Evita o segundo jantar que ele jura que não teve o primeiro.", tabela(["", "Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"], [[x] + [""] * 7 for x in ["Comida, manhã", "Comida, noite", "Água trocada", "Passeio 1", "Passeio 2", "Cocô", "Remédio", "Brincadeira", "Escovar"]], "medidas preencher") +
    '<h3 class="sub3">Datas pra não esquecer</h3>' + tabela(["O quê", "Última vez", "Próxima"], [[x, "", ""] for x in ["Vacina múltipla", "Antirrábica", "Vermífugo", "Antipulgas", "Consulta"]], "medidas preencher"))
pagina("Pra imprimir", "Autorização", "pra emergência", "Pra deixar com quem vai cuidar. Ajuda a clínica a agir se você não atender.", '<div class="cartao-claro" style="line-height:2.1">Eu, ______________________________________, CPF ____________________, responsável pelo cachorro ____________________, autorizo ______________________________________, CPF ____________________, a levá-lo ao veterinário e a autorizar atendimento de urgência entre ____/____ e ____/____.<br><br>Posso arcar com gastos de até R$ ______________ sem consulta prévia. Acima disso, tentar contato com:<br>1. ______________________ Tel. ______________________<br>2. ______________________ Tel. ______________________<br><br>Doenças, alergias e remédios: __________________________________<br><br>Clínica preferida: ____________________________________________<br><br>Data: ____/____/______ &nbsp;&nbsp; Assinatura: ____________________________</div>' +
    nota("É um modelo simples de combinado entre as partes, não um documento jurídico completo. A clínica pode pedir o formulário dela, principalmente pra cirurgia e anestesia. Pergunte antes."))
add("""<div class="geladeira"><div class="gtopo">🐾 COLA DA GELADEIRA</div>
<div class="gbloco"><h3>Nunca</h3><p>Chocolate, uva, cebola, alho, chiclete sem açúcar, álcool, osso cozido, remédio de gente.</p></div>
<div class="gbloco"><h3>Todo dia</h3><p>Água limpa. Comida na hora. Dois passeios na guia. Uma brincadeira. Portão fechado.</p></div>
<div class="gbloco"><h3>Antes de sair de casa</h3><p>Lixo fechado. Meias guardadas. Fios fora do alcance. Janela com tela.</p></div>
<div class="gbloco alerta-g"><h3>Vá agora pro veterinário</h3><p>Respira mal. Barriga inchada e dura. Convulsão. Desmaio. Veneno. Engoliu pilha, ímã ou linha.</p></div>
<div class="gbloco"><h3>Telefones</h3><p class="gnum">Veterinário: ______________________</p><p class="gnum">24 horas: ________________________</p><p class="gnum">Dono(a): _________________________</p></div>
<p class="glinha">Se sumiu uma meia, ele vai olhar pra parede. Ligue mesmo assim.</p></div>""", classe="geladeira-pg", sumario="Cola da geladeira")

add(f"""
<span class="kicker">Fim</span>
<h2 class="titulo-pagina">Agora é <span class="marca">com vocês</span></h2>
<div class="texto"><p>Você não vai acertar tudo. Ninguém acerta. Mas agora você sabe o que ele não pode comer, quando correr e pra quem ligar. O resto vocês dois descobrem juntos.</p>
<p>Se este guia ajudar, deixe a página da geladeira num lugar que todo mundo veja. Inclusive o namorado.</p>
<p><b>Cuidar também é lei:</b> abandonar ou maltratar animal é crime no Brasil (Lei 9.605/1998, artigo 32), com pena maior quando é cachorro ou gato (Lei 14.064/2020). Viu acontecer? Denuncie à polícia ou ao órgão ambiental da sua cidade.</p></div>
<div class="legal" style="margin-top:8mm;font-size:8.5pt;color:#5B5866"><b>Aviso:</b> material informativo. Não substitui consulta, diagnóstico ou orientação de médico-veterinário. Idades, intervalos e quantidades são referências gerais e variam com o animal, a região e o produto. Personagens e história são ficção. Uso pessoal: pode imprimir as fichas à vontade, mas não revenda nem distribua o arquivo. © 2027 {CANAL}.</div>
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
