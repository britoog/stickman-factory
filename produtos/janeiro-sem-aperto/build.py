# -*- coding: utf-8 -*-
"""Gera ebook.html do guia "Janeiro Sem Aperto" (depois: node render.js gera PDF, capa e mockup).
Reaproveita o visual dos outros e-books (style.css + extras.css)."""
import os
import re

AQUI = os.path.dirname(os.path.abspath(__file__))
TITULO = "Janeiro Sem Aperto"
SUBTITULO = "o guia pra organizar as contas do começo do ano e dividir despesas sem brigar"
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
add(f"""
<div class="topo"><span>Guia prático</span><span class="selo-canal">{CANAL}</span></div>
<div class="miolo">
  <h1>Janeiro<br><span class="fundo">Sem Aperto</span></h1>
  <div class="sub">O guia pra organizar as contas do começo do ano (fatura de dezembro, IPVA, IPTU, material escolar) e dividir a conta da galera sem perder amigo.</div>
</div>
<div class="prato-wrap">
  <div class="prato"><span class="comida emoji">🗓️</span></div>
  <span class="flutua emoji" style="right:118mm;bottom:96mm;transform:rotate(-12deg)">💳</span>
  <span class="flutua emoji" style="right:30mm;bottom:150mm;transform:rotate(10deg)">🏖️</span>
  <span class="flutua emoji" style="right:12mm;bottom:112mm">🧾</span>
</div>
<div class="tag"><b>Inclui planilha e calendário pra imprimir</b><span>E mensagens prontas pra cobrar amigo sem climão.</span></div>
<div class="autor">do canal {CANAL}</div>
""", classe="capa", sem_rodape=True)

SUMARIO_IDX = len(paginas)
add("", classe="sumario")

# ---------------------------------------------------------------- intro
add(f"""
<span class="kicker">Antes de tudo</span>
<h2 class="titulo-pagina">R$ 6.400 no cartão <span class="marca">e uma rede pra dormir</span></h2>
<div class="texto">
<p>No canal {CANAL}, o Diego organizou o Réveillon de oito amigos numa casa de praia. Disse a frase mais perigosa das finanças brasileiras: <b>"deixa que eu pago no meu cartão, depois vocês me fazem o pix"</b>. Em uma semana o grupo tinha catorze pessoas e um cachorro, a conta foi pra R$ 6.400, e quem pagou tudo dormiu na rede.</p>
<p>A história é animada, mas o roteiro é conhecido: dezembro é o mês das festas, das viagens e do "depois a gente acerta". Janeiro é o mês em que tudo chega junto: <b>a fatura de dezembro, o IPVA, o IPTU, o material escolar, a matrícula, os seguros e as assinaturas anuais</b>.</p>
<div class="balao">💡 O problema do Diego não foi a viagem. Foi não ter combinado nada antes: nem o valor, nem o prazo, nem quem paga por quem.</div>
<p>Este guia tem duas metades. A primeira organiza <b>as suas contas do começo do ano</b>: o que chega, o que pagar primeiro, quando vale a pena pagar à vista e como negociar. A segunda ensina a <b>organizar dinheiro em grupo</b> (viagem, festa, casa dividida) sem virar o banco dos amigos.</p>
<p>No fim tem páginas pra imprimir: a planilha do mês, o calendário de vencimentos e o checklist de janeiro.</p>
<p class="assinatura">Bom proveito 🗓️<br><span style="font-weight:500;font-size:10pt;color:#5B5866">do canal {CANAL} (onde tudo era pra ser simples e nunca é; este guia é pra que seja)</span></p>
</div>
""", sumario="R$ 6.400 no cartão e uma rede pra dormir")

add("""
<span class="kicker">Como usar este guia</span>
<h2 class="titulo-pagina">O método <span class="marca">em 4 passos</span></h2>
<p class="lead">Uma tarde com papel e caneta (ou a planilha da página 25) resolve mais do que um mês de preocupação.</p>
""" + itens([
    ("📋", "1. Listar", "Anote tudo o que vence de janeiro a março: valor, data e se dá pra parcelar. O que não está no papel vira susto."),
    ("🧮", "2. Comparar", "Some o que entra e o que sai. A diferença diz se você vai pagar tudo à vista, parcelar ou precisar negociar."),
    ("🥇", "3. Priorizar", "Pague primeiro o que é essencial e o que tem os juros mais altos. Multa pequena espera; rotativo do cartão, não."),
    ("🤝", "4. Combinar", "Com o banco, com a escola e com os amigos. Quase todo aperto fica menor quando alguém liga antes do vencimento."),
]) + """
<div class="nota" style="margin-top:5mm"><b>Faça isso na primeira semana de janeiro.</b> Quanto mais cedo você vê o tamanho do mês, mais opções você tem: desconto à vista, data de vencimento, parcelamento sem juros.</div>
""", sumario="O método em 4 passos")

# ---------------------------------------------------------------- parte 1
divisoria(1, "🔍", "O raio-x de janeiro",
          "Antes de pagar qualquer coisa, descubra o tamanho do mês.",
          ["As contas que chegam juntas", "Quanto sobra (ou falta)", "O que pagar primeiro"])

add("""
<span class="kicker">O raio-x</span>
<h2 class="titulo-pagina">As contas que <span class="marca">chegam juntas</span></h2>
<p class="lead">Nem todas valem pra todo mundo. Risque o que não é seu e complete o resto.</p>
""" + tabela(["Conta", "Quando costuma chegar", "Dá pra parcelar?"], [
    ["Fatura do cartão (gastos de dezembro)", "janeiro", "sim, mas com juros (página 16)"],
    ["IPVA", "janeiro a março (conforme o estado e a placa)", "em geral sim, sem juros"],
    ["IPTU", "janeiro a março (conforme a cidade)", "em geral sim"],
    ["Licenciamento do carro", "conforme o calendário do estado", "normalmente não"],
    ["Material escolar e uniforme", "janeiro e fevereiro", "no cartão, se couber"],
    ["Matrícula e 1ª mensalidade", "dezembro a fevereiro", "às vezes, negociando"],
    ["Seguros (carro, casa, vida)", "na data de renovação", "sim"],
    ["Anuidade do cartão e assinaturas anuais", "no aniversário do contrato", "depende"],
    ["Contas fixas (aluguel, luz, água, internet)", "todo mês", "não"],
]) + """
<div class="nota" style="margin-top:5mm">Os calendários de IPVA, IPTU e licenciamento mudam de estado pra estado e de cidade pra cidade. <b>Confira sempre no site oficial da Secretaria da Fazenda do seu estado e da sua prefeitura</b>: é de graça e é lá que saem as guias de verdade.</div>
""", sumario="As contas que chegam juntas")

add("""
<span class="kicker">O raio-x</span>
<h2 class="titulo-pagina">Quanto sobra <span class="marca">(ou falta)</span></h2>
<p class="lead">A conta é simples: o que entra menos o que sai. O difícil é ser honesto com os números.</p>
""" + tabela(["Exemplo (família fictícia)", "Valor"], [
    ["Salário líquido + extras de janeiro", "R$ 5.200"],
    ["(−) Contas fixas do mês", "R$ 2.600"],
    ["(−) Mercado, transporte e farmácia", "R$ 1.300"],
    ["= Sobra pra contas de começo de ano", "<b>R$ 1.300</b>"],
    ["Contas de começo de ano (fatura extra, IPVA, IPTU, escola)", "R$ 3.900"],
    ["= Diferença", "<b style='color:#c0392b'>faltam R$ 2.600</b>"],
]) + """
<div class="texto" style="margin-top:5mm">
<p>Se sobrou: ótimo, siga a ordem da próxima página e veja onde o pagamento à vista dá desconto.</p>
<p>Se faltou, como no exemplo, você tem três ferramentas, nesta ordem: <b>parcelar sem juros</b> o que permite (IPVA, IPTU), <b>cortar ou adiar</b> o que não é essencial (assinaturas, compras) e <b>negociar</b> o que tem juros (cartão). Empréstimo é a última opção, e só se ele for mais barato que a dívida que vai substituir.</p>
</div>
<div class="alerta">⚠️ Não conte com dinheiro que ainda não entrou: o pix do amigo, o 13º que "deve sair", a venda que "tá quase". Entra na conta quando cair.</div>
""", sumario="Quanto sobra (ou falta)")

add("""
<span class="kicker">O raio-x</span>
<h2 class="titulo-pagina">O que pagar <span class="marca">primeiro</span></h2>
<p class="lead">Quando o dinheiro não dá pra tudo, a ordem importa mais do que o valor.</p>
""" + erros([
    ("Essencial pra viver", "Aluguel ou prestação da casa, luz, água, gás, comida, remédio e o transporte pro trabalho.",
     "pague antes de qualquer outra coisa. Atrasar essas contas cria problemas que custam muito mais caro que juros."),
    ("Dívida com juros altos", "Rotativo do cartão e cheque especial estão entre os juros mais altos do país.",
     "pague a fatura inteira se puder. Se não puder, negocie um parcelamento antes do vencimento (página 17)."),
    ("Impostos com desconto à vista", "IPVA e IPTU costumam ter desconto pra quem paga a cota única.",
     "se sobrar dinheiro depois dos itens 1 e 2, compare o desconto com o parcelamento (página 10)."),
    ("O que pode esperar", "Compras, assinaturas, upgrades, a viagem do Carnaval.",
     "adie ou corte. Janeiro não é mês de assumir parcela nova."),
]), sumario="O que pagar primeiro")

# ---------------------------------------------------------------- parte 2
divisoria(2, "🧾", "As contas grandes do começo do ano",
          "IPVA, IPTU, escola e as cobranças anuais que a gente esquece até chegar.",
          ["IPVA e IPTU: à vista ou parcelado", "Material escolar sem exagero", "Matrícula e mensalidade", "A caçada às assinaturas"])

add("""
<span class="kicker">Contas grandes</span>
<h2 class="titulo-pagina">IPVA e IPTU: <span class="marca">à vista ou parcelado?</span></h2>
<p class="lead">O desconto da cota única parece pequeno, mas é dinheiro garantido. A pergunta é de onde ele sai.</p>
<div class="texto">
<p><b>Regra prática:</b> vale pagar à vista se o dinheiro já está guardado e o desconto é maior do que o rendimento que esse dinheiro teria nos meses do parcelamento. Pra quase todo mundo, isso é verdade quando o desconto passa de uns poucos por cento.</p>
<p><b>Não vale</b> pagar à vista no cartão parcelado com juros, tirar do cheque especial ou atrasar outra conta pra pegar o desconto. Aí o "desconto" sai mais caro.</p>
</div>
""" + tabela(["Exemplo: IPVA de R$ 2.000", "Cota única com 3% de desconto", "Parcelado em 3x"], [
    ["Quanto você paga", "R$ 1.940", "R$ 2.000"],
    ["Quando sai do bolso", "tudo agora", "R$ 666,67 por mês"],
    ["Economia", "R$ 60", "R$ 0"],
    ["Melhor pra quem…", "já tem o dinheiro guardado", "está com o mês apertado"],
]) + """
<div class="nota" style="margin-top:5mm"><b>IPTU:</b> muitas prefeituras têm isenção ou desconto pra aposentados, pessoas com deficiência e imóveis de baixo valor. As regras são locais: procure "isenção IPTU" no site da sua prefeitura antes de pagar. O mesmo vale pro IPVA, que tem isenções em alguns estados (por exemplo, pra pessoas com deficiência).</div>
""", sumario="IPVA e IPTU: à vista ou parcelado?")

add("""
<span class="kicker">Contas grandes</span>
<h2 class="titulo-pagina">Material escolar <span class="marca">sem exagero</span></h2>
<p class="lead">A lista chega longa. Antes de ir pra papelaria, passe ela por este filtro.</p>
""" + itens([
    ("🔎", "Separe o que já tem em casa", "Tesoura, régua, estojo, mochila e lancheira do ano passado costumam servir. Revise a lista com a criança: vira uma brincadeira de caça ao tesouro."),
    ("⚖️", "Conheça a regra", "A Lei 12.886/2013 proíbe a escola particular de exigir material de uso coletivo (como papel higiênico, produtos de limpeza e copos descartáveis) na lista. Se aparecer, você pode questionar."),
    ("🏷️", "Marca não é obrigatória", "A escola pode indicar o tipo do material, mas não pode exigir uma marca específica."),
    ("👨‍👩‍👧", "Compre em grupo", "Pais da mesma turma podem juntar as listas e negociar desconto por quantidade numa papelaria ou atacado."),
    ("🧮", "Pesquise o preço de 5 itens", "Escolha os 5 mais caros da lista e compare em três lugares. É onde está a maior parte da diferença."),
    ("📅", "Não precisa ser tudo no 1º dia", "Pergunte o que é usado nas primeiras semanas. O resto pode ser comprado em fevereiro, depois da fatura de janeiro."),
]), sumario="Material escolar sem exagero")

add("""
<span class="kicker">Contas grandes</span>
<h2 class="titulo-pagina">Matrícula, mensalidade <span class="marca">e o que dá pra negociar</span></h2>
<p class="lead">Escola, curso e academia negociam mais do que parece, principalmente antes das aulas começarem.</p>
""" + passos([
    "<b>Pergunte pelos descontos que já existem:</b> pontualidade, irmãos, pagamento anual, convênio com a empresa onde você trabalha.",
    "<b>Peça pra mudar o vencimento</b> pra depois do dia em que o salário cai. Parece pouco, mas evita atraso e multa todo mês.",
    "<b>Leia o contrato antes de assinar:</b> reajuste, multa de cancelamento, taxa de material e o que acontece se você precisar sair no meio do ano.",
    "<b>Compare o custo do ano inteiro</b>, não só a mensalidade: matrícula + 12 mensalidades + material + uniforme + transporte.",
    "<b>Peça por escrito</b> qualquer desconto combinado na conversa.",
]) + """
<div class="balao" style="margin-top:5mm">💬 Frase que ajuda: "Eu quero muito continuar aqui, mas o orçamento deste ano está apertado. Existe alguma condição pra pagamento em dia ou pra mudar o vencimento?"</div>
""", sumario="Matrícula, mensalidade e o que dá pra negociar")

add("""
<span class="kicker">Contas grandes</span>
<h2 class="titulo-pagina">A caçada <span class="marca">às assinaturas</span></h2>
<p class="lead">Streaming, aplicativo, clube, nuvem, jogo, academia que você não vai. Pequenas, mensais, e somadas no fim do ano viram uma viagem.</p>
""" + passos([
    "Abra as faturas do cartão dos últimos 3 meses e marque toda cobrança que se repete.",
    "No celular, veja as assinaturas ativas na loja de aplicativos (Android: Play Store → perfil → Pagamentos e assinaturas; iPhone: Ajustes → seu nome → Assinaturas).",
    "Para cada uma, pergunte: usei este mês? Se não, cancele. Dá pra assinar de novo quando quiser.",
    "Procure cobranças anuais: anuidade do cartão, antivírus, domínio, seguro do celular. Anote a data na página 26.",
    "Ligue pro cartão e peça isenção ou desconto da anuidade. Muitos bancos oferecem quando o cliente pede.",
]) + tabela(["Assinatura", "Valor por mês", "Usei este mês?", "Fica ou sai?"],
            [["", "", "", ""] for _ in range(6)], "medidas cola") + """
""", sumario="A caçada às assinaturas")

# ---------------------------------------------------------------- parte 3
divisoria(3, "💳", "A fatura de dezembro",
          "O cartão aceitou tudo em dezembro. Agora é hora de entender a conta e não deixar ela crescer.",
          ["Entendendo a fatura", "Rotativo, parcelamento ou empréstimo?", "Roteiro pra negociar com o banco"])

add("""
<span class="kicker">O cartão</span>
<h2 class="titulo-pagina">Entendendo <span class="marca">a fatura</span></h2>
<p class="lead">Três datas e três valores. Sabendo onde eles estão, a fatura para de assustar.</p>
""" + itens([
    ("📆", "Data de fechamento", "Compras feitas depois dela só entram na fatura seguinte. É por isso que algumas compras de dezembro só aparecem em fevereiro."),
    ("⏰", "Data de vencimento", "Até quando pagar sem juros. Se o salário cai depois dela, peça ao banco pra mudar o vencimento."),
    ("💯", "Valor total", "O único valor que, pago até o vencimento, não gera juros nenhum."),
    ("🔻", "Pagamento mínimo", "Pagar só o mínimo joga o resto no rotativo, que tem juros muito altos. É uma saída de emergência, não um plano."),
    ("🧩", "Parcelas futuras", "Compras parceladas já comprometem as próximas faturas. Some elas antes de fazer qualquer compra nova."),
    ("🔍", "Lançamentos estranhos", "Confira linha por linha. Cobrança que você não reconhece: conteste no aplicativo do banco no mesmo dia."),
]) + """
<div class="nota" style="margin-top:5mm"><b>Dica que evita o "Diego":</b> se você pagou algo pros amigos no cartão, marque essas linhas na fatura e mande a foto no grupo antes do vencimento, com o valor de cada um.</div>
""", sumario="Entendendo a fatura")

add("""
<span class="kicker">O cartão</span>
<h2 class="titulo-pagina">Rotativo, parcelamento <span class="marca">ou empréstimo?</span></h2>
<p class="lead">Se não dá pra pagar a fatura inteira, existe uma ordem do menos ruim pro pior.</p>
""" + erros([
    ("Pagar o total (mesmo cortando outras coisas)", "Sem juros. Se dá pra adiar compras e assinaturas pra fechar a fatura, é a melhor escolha.",
     "corte o que pode esperar este mês e pague o total."),
    ("Empréstimo mais barato pra quitar a fatura", "Consignado ou um empréstimo pessoal com juros menores que os do cartão podem sair mais baratos.",
     "compare sempre o CET (Custo Efetivo Total), que inclui juros, taxas e seguros. O menor CET vence."),
    ("Parcelamento da fatura oferecido pelo banco", "Tem juros, mas costuma ser menor que o rotativo e tem parcela fixa.",
     "veja o CET e o valor total no fim. Parcele no menor número de vezes que caiba no orçamento."),
    ("Rotativo (pagar só o mínimo)", "Os juros mais altos. Desde 2024, a Lei 14.690/2023 limita os juros e encargos do rotativo e do parcelamento da fatura a 100% do valor original da dívida, mas isso ainda pode dobrar o que você deve.",
     "use só por um mês, em emergência, e saia dele assim que puder."),
]) + """
<div class="alerta">⚠️ Nunca pague uma fatura com outro cartão ou com o cheque especial. É trocar uma dívida cara por outra igual ou pior.</div>
""", sumario="Rotativo, parcelamento ou empréstimo?")

add("""
<span class="kicker">O cartão</span>
<h2 class="titulo-pagina">Roteiro pra <span class="marca">negociar com o banco</span></h2>
<p class="lead">Ligue (ou use o chat do aplicativo) antes do vencimento. Quem liga antes tem mais opção do que quem já está atrasado.</p>
""" + passos([
    "<b>Tenha os números na mão:</b> valor da fatura, quanto você consegue pagar agora e quanto consegue pagar por mês.",
    "<b>Diga o que você quer:</b> \"Não consigo pagar a fatura inteira. Quero saber as opções de parcelamento e o CET de cada uma.\"",
    "<b>Peça o valor total</b> de cada proposta (parcela × número de parcelas), não só a parcela.",
    "<b>Não aceite na primeira oferta.</b> Pergunte: \"Existe uma condição melhor pra entrada maior?\" ou \"E em menos parcelas?\"",
    "<b>Anote</b> o protocolo, o nome de quem atendeu, o valor e as datas. Peça a proposta por escrito no aplicativo ou e-mail.",
    "<b>Só aceite o que cabe.</b> Parcela que aperta demais vira atraso no segundo mês.",
]) + """
<div class="nota" style="margin-top:5mm">Dívidas já atrasadas também podem ser negociadas nos canais oficiais do seu banco e em plataformas públicas de renegociação, como o Serasa Limpa Nome e o Desenrola, quando estiverem disponíveis. <b>Desconfie de quem cobra pra "limpar seu nome"</b> ou pede pagamento antecipado por fora dos canais oficiais.</div>
""", sumario="Roteiro pra negociar com o banco")

# ---------------------------------------------------------------- parte 4
divisoria(4, "🏖️", "Dinheiro em grupo sem briga",
          "Viagem, festa, casa dividida, presente da firma. O jeito de organizar sem virar o banco dos amigos.",
          ["As 3 regras da Duda", "Organizando a viagem em grupo", "Rateio justo", "Mensagens prontas pra cobrar", "Quando alguém não paga"])

add("""
<span class="kicker">Em grupo</span>
<h2 class="titulo-pagina">As 3 regras <span class="marca">da Duda</span></h2>
<p class="lead">Na série, foi a melhor amiga do Diego quem resolveu a bagunça. Estas são as regras que ela deixou.</p>
""" + erros([
    ("Ninguém paga a viagem de todo mundo no cartão", "Quem paga por todos vira credor de todos, assume os juros se alguém atrasar e perde o poder de negociar.",
     "cada um paga a sua parte direto, ou o grupo junta o dinheiro antes numa conta ou \"caixinha\" combinada."),
    ("Pix antes da reserva", "Promessa de pagamento não é pagamento. Se a pessoa não consegue pagar antes, ela não está confirmada.",
     "defina um prazo (por exemplo, 3 dias) e só reserve com o valor na conta. Quem não pagou, não está na lista."),
    ("Quem leva gente, paga pela gente", "Namorada, primo, cachorro: cada acréscimo muda o valor da casa, a taxa de limpeza e às vezes o contrato.",
     "o convidado extra entra na divisão, e quem trouxe é o responsável pelo pagamento dele."),
]) + """
<div class="balao" style="margin-top:5mm">💡 Combinar antes parece chato. Cobrar depois é muito mais chato. As regras não são falta de confiança: são o que mantém a amizade depois da viagem.</div>
""", sumario="As 3 regras da Duda")

add("""
<span class="kicker">Em grupo</span>
<h2 class="titulo-pagina">Organizando a viagem <span class="marca">passo a passo</span></h2>
<p class="lead">Do "bora?" no grupo até a volta pra casa, sem ninguém dormindo na rede por falta de combinado.</p>
""" + passos([
    "<b>Orçamento antes do entusiasmo:</b> defina um teto por pessoa (hospedagem + transporte + comida) antes de olhar casas.",
    "<b>Lista fechada:</b> confirme quantas pessoas vão e quem são. Convidado extra só com o grupo de acordo.",
    "<b>Leia as regras da hospedagem:</b> limite de pessoas, taxa por hóspede extra, animal, limpeza, caução e multa. Mande o print no grupo.",
    "<b>Escolha um tesoureiro que não pague tudo:</b> ele só organiza a planilha, as datas e as cobranças.",
    "<b>Sinal e saldo com datas:</b> por exemplo, 50% até dia 5 e o resto até dia 20. Quem não pagou o sinal libera a vaga.",
    "<b>Caixinha da comida:</b> cada um coloca um valor fixo no primeiro dia; o que sobrar volta, o que faltar se divide.",
    "<b>Fechamento em até 3 dias após a volta:</b> planilha final, quem pagou o quê, quem deve pra quem. Depois disso a memória falha e começa a briga.",
]), sumario="Organizando a viagem passo a passo")

add("""
<span class="kicker">Em grupo</span>
<h2 class="titulo-pagina">Rateio <span class="marca">justo</span></h2>
<p class="lead">Dividir igual nem sempre é dividir justo. Combine o critério antes, conforme o tipo de gasto.</p>
""" + tabela(["Tipo de gasto", "Critério que costuma funcionar"], [
    ["Hospedagem", "por quarto ou por cama (casal num quarto = 2 pessoas; quem dorme na sala paga menos)"],
    ["Taxa de limpeza e caução", "igual por pessoa"],
    ["Mercado e churrasco", "por pessoa adulta; criança pequena entra com meia cota, se o grupo topar"],
    ["Bebida alcoólica", "só entre quem bebe"],
    ["Combustível e pedágio", "por carro, dividido entre quem foi naquele carro"],
    ["Passeios", "só quem foi"],
]) + """
<div class="cartao-claro" style="margin-top:5mm"><b>Exemplo:</b> casa de R$ 4.800 com 6 quartos e 14 pessoas. Dividindo por cama: 4 casais (8 camas em 4 quartos), 2 quartos com 2 solteiros cada (4 camas) e 2 pessoas na sala com colchão. Se o grupo combinar que a sala paga metade, são 12 cotas inteiras + 2 meias = 13 cotas. Cota = R$ 4.800 ÷ 13 ≈ <b>R$ 369</b>; quem dorme na sala paga ≈ <b>R$ 185</b>. E quem dorme na rede, convenhamos, não paga nada.</div>
""", sumario="Rateio justo")

add("""
<span class="kicker">Em grupo</span>
<h2 class="titulo-pagina">Mensagens prontas <span class="marca">pra cobrar sem climão</span></h2>
<p class="lead">Copie, ajuste o nome e mande. Cobrança clara e leve funciona melhor do que indireta no grupo.</p>
""" + itens([
    ("1️⃣", "Antes de reservar", "\"Gente, a casa fica R$ ___ por pessoa. Pra confirmar, o pix é até ___ (chave: ___). Quem pagar até lá está dentro. Depois disso, abro a vaga.\""),
    ("2️⃣", "Lembrete amigável", "\"Oi, ___! Passando pra lembrar do pix da casa (R$ ___) até ___. Se precisar dividir em duas vezes, me fala hoje que a gente vê.\""),
    ("3️⃣", "Fechamento da viagem", "\"Fechei as contas! Segue a planilha. Cada um deu ___ e o saldo de cada um está na última coluna. Quem tem a receber, recebe até ___.\""),
    ("4️⃣", "Quando atrasou", "\"___, ficou pendente o seu valor da viagem (R$ ___). Consegue me mandar até sexta? Se estiver difícil, me fala um valor por semana que funcione.\""),
    ("5️⃣", "Pra recusar ser o banco", "\"Dessa vez não consigo colocar no meu cartão. Bora cada um pagar direto a sua parte?\""),
]), sumario="Mensagens prontas pra cobrar sem climão")

add("""
<span class="kicker">Em grupo</span>
<h2 class="titulo-pagina">Quando alguém <span class="marca">não paga</span></h2>
<p class="lead">Acontece. O objetivo é receber o dinheiro sem transformar a viagem em novela.</p>
""" + passos([
    "<b>Fale em particular, não no grupo.</b> Exposição faz a pessoa se defender em vez de pagar.",
    "<b>Ofereça um parcelamento simples:</b> um valor por semana ou por mês, com datas. Muitas vezes o problema é o valor de uma vez, não a vontade.",
    "<b>Registre por escrito</b> o combinado (uma mensagem já serve) e mande um lembrete no dia anterior de cada parcela.",
    "<b>Separe a amizade da dívida:</b> continue convidando, mas não adiante dinheiro de novo enquanto a pendência existir.",
    "<b>Decida o seu limite.</b> Valores pequenos às vezes custam mais em desgaste do que valem. Valores grandes podem ser cobrados formalmente; para isso, guarde comprovantes e conversas.",
]) + """
<div class="balao" style="margin-top:5mm">💬 No fim da série, a "multa" que fez todo mundo pagar era um susto combinado. Funcionou na ficção. Na vida real, o que funciona é o combinado <b>antes</b>: valor, prazo e quem paga por quem.</div>
""", sumario="Quando alguém não paga")

# ---------------------------------------------------------------- parte 5
divisoria(5, "🖨️", "Pra imprimir",
          "Três páginas pra deixar na porta da geladeira até março.",
          ["Planilha do mês", "Calendário de vencimentos", "Checklist de janeiro"])

add("""
<span class="kicker">Pra imprimir</span>
<h2 class="titulo-pagina">Planilha <span class="marca">do mês</span></h2>
<p class="lead">Mês: ______________ &nbsp;&nbsp; Quanto entra: R$ ______________</p>
""" + tabela(["Conta", "Vencimento", "Valor", "Pago?"],
            [["Aluguel / prestação", "", "", ""], ["Luz", "", "", ""], ["Água", "", "", ""], ["Internet e celular", "", "", ""],
             ["Mercado", "", "", ""], ["Transporte / combustível", "", "", ""], ["Fatura do cartão", "", "", ""],
             ["IPVA (parcela)", "", "", ""], ["IPTU (parcela)", "", "", ""], ["Escola / material", "", "", ""],
             ["", "", "", ""], ["", "", "", ""], ["", "", "", ""], ["<b>TOTAL</b>", "", "", ""]], "medidas cola") + """
<p class="lead" style="margin-top:4mm">Sobra (entra − total): R$ ______________</p>
""", sumario="Planilha do mês")

add("""
<span class="kicker">Pra imprimir</span>
<h2 class="titulo-pagina">Calendário <span class="marca">de vencimentos</span></h2>
<p class="lead">Anote o dia e o valor. Ponha um alarme no celular dois dias antes de cada um.</p>
""" + tabela(["Conta", "Janeiro", "Fevereiro", "Março"],
            [["Fatura do cartão", "", "", ""], ["IPVA", "", "", ""], ["IPTU", "", "", ""], ["Licenciamento", "", "", ""],
             ["Matrícula / mensalidade", "", "", ""], ["Seguro", "", "", ""], ["Anuidade / assinaturas anuais", "", "", ""],
             ["Parcela da viagem / festa", "", "", ""], ["", "", "", ""], ["", "", "", ""], ["", "", "", ""]], "medidas cola"),
    sumario="Calendário de vencimentos")

CHECK = [
    "Listei todas as contas de janeiro a março (página 6)",
    "Fiz a conta do que sobra ou falta (página 7)",
    "Conferi a fatura de dezembro linha por linha",
    "Marquei na fatura o que paguei pelos amigos e mandei a cobrança",
    "Consultei IPVA, IPTU e licenciamento nos sites oficiais",
    "Comparei cota única x parcelamento",
    "Procurei isenções de IPTU e IPVA que se aplicam a mim",
    "Revisei a lista de material escolar e o que já tenho em casa",
    "Pedi desconto ou mudança de vencimento na escola / academia",
    "Cancelei as assinaturas que não uso",
    "Pedi isenção ou desconto da anuidade do cartão",
    "Negociei a fatura antes do vencimento (se precisei)",
    "Coloquei alarmes dos vencimentos no celular",
    "Combinei as 3 regras antes da próxima viagem em grupo",
]
add("""
<span class="kicker">Pra imprimir</span>
<h2 class="titulo-pagina">Checklist <span class="marca">de janeiro</span></h2>
<p class="lead">Um por dia já resolve o mês. Marque conforme for fazendo.</p>
<ul class="checklist">""" + "".join(f"<li><span class=\"box\"></span>{x}</li>" for x in CHECK) + """</ul>
""", sumario="Checklist de janeiro")

add(f"""
<span class="kicker">Fim</span>
<div class="grande">Que 2027 seja mais leve. 🗓️</div>
<div class="cartao">
<p>Escolha <b>uma coisa deste guia pra fazer ainda esta semana</b>. Listar as contas é um ótimo começo: só de ver o tamanho do mês, metade da ansiedade vai embora.</p>
<p>E lembre do Diego: no fim da história, ele recebeu tudo de volta e passou a meia-noite fora da rede. Não por sorte, mas porque alguém finalmente combinou as regras.</p>
<p style="margin:0">Conta pra gente lá no canal <b>{CANAL}</b> como foi o seu janeiro. Se a história render, quem sabe ela não vira vídeo? 😅</p>
</div>
<div class="legal">
© 2026 {CANAL}. Todos os direitos reservados. Este e-book é de uso pessoal: não é permitido revender, compartilhar ou distribuir o arquivo, no todo ou em parte.<br>
Este guia tem caráter educativo e não é recomendação de investimento nem consultoria financeira, contábil ou jurídica. Prazos, descontos e isenções de impostos variam por estado e município e podem mudar: confirme sempre nos sites oficiais. Os valores dos exemplos são fictícios. Serasa e Desenrola são marcas ou programas de seus respectivos titulares; este guia não é afiliado a eles.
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
