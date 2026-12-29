# -*- coding: utf-8 -*-
"""Gera ebook.html do guia "Mudança Sem Caos" (depois: node render.js gera PDF, capa e mockup).
Reaproveita o visual dos outros e-books (style.css + extras.css)."""
import os
import re

AQUI = os.path.dirname(os.path.abspath(__file__))
TITULO = "Mudança Sem Caos"
SUBTITULO = "o guia pra planejar, embalar e mudar de casa sem perder nada"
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
  <h1>Mudança<br><span class="fundo">Sem Caos</span></h1>
  <div class="sub">O guia pra planejar, medir, embalar e chegar na casa nova sabendo onde está cada coisa.</div>
</div>
<div class="prato-wrap">
  <div class="prato"><span class="comida emoji">📦</span></div>
  <span class="flutua emoji" style="right:118mm;bottom:96mm;transform:rotate(-12deg)">🛋️</span>
  <span class="flutua emoji" style="right:30mm;bottom:150mm;transform:rotate(10deg)">🚚</span>
  <span class="flutua emoji" style="right:12mm;bottom:112mm">🔑</span>
</div>
<div class="tag"><b>Inclui etiquetas e checklists pra imprimir</b><span>E a tabela do que medir antes de o sofá chegar no elevador.</span></div>
<div class="autor">do canal {CANAL}</div>
""", classe="capa", sem_rodape=True)
SUMARIO_IDX = len(paginas)
add("", classe="sumario")

add(f"""
<span class="kicker">Antes de tudo</span>
<h2 class="titulo-pagina">40 caixas <span class="marca">escritas "diversos"</span></h2>
<div class="texto">
<p>No canal {CANAL}, a Bia disse ao porteiro que a mudança dela tinha doze caixas. Tinha cinquenta e três. Em quarenta estava escrita a mesma palavra: <b>diversos</b>. O sofá foi medido, o elevador não. E a chave do apartamento passou o dia inteiro no bolso do amigo da Kombi.</p>
<p>A história é inventada, mas os três erros são os mais comuns de qualquer mudança: <b>começar tarde, não medir e não identificar as caixas</b>. Nenhum deles se resolve com força no dia. Todos se resolvem com uma hora de papel e caneta algumas semanas antes.</p>
<div class="balao">💡 Mudança boa não é a que termina rápido. É aquela em que, na primeira noite, você acha a escova de dentes.</div>
<p>Este guia segue a ordem em que as coisas acontecem: <b>planejar, medir, embalar, transportar e chegar</b>. No fim ficam as páginas pra imprimir, com o inventário e as etiquetas das caixas.</p>
<p>Se a sua mudança já é nesta semana, vá direto pra página [[Faltam poucos dias? faça só isto]].</p>
<p class="assinatura">Boa mudança 📦<br><span style="font-weight:500;font-size:10pt;color:#5B5866">do canal {CANAL}</span></p>
</div>
""", sumario='40 caixas escritas "diversos"')

pagina("Como usar", "O método", "em 5 passos", "Cada passo evita um tipo de problema diferente.", itens([
    ("🗓️", "1. Planejar", "Data, orçamento e um calendário de quatro semanas. É o que evita a correria e a taxa de urgência."),
    ("📏", "2. Medir", "Móveis, portas, corredor e elevador. É o que evita o sofá na calçada."),
    ("🏷️", "3. Embalar com sistema", "Um cômodo por vez, com número e etiqueta. É o que evita as quarenta caixas iguais."),
    ("🚚", "4. Transportar combinado", "Preço, horário, ajudantes e responsabilidade por escrito. É o que evita a surpresa na conta."),
    ("🔑", "5. Chegar com ordem", "Cama, banheiro e cozinha primeiro. É o que faz a primeira noite parecer casa."),
]) + nota("<b>Escolha um lugar único pra tudo da mudança:</b> uma pasta ou um caderno com orçamentos, contrato, medidas e inventário. No dia, ele vai com você, nunca numa caixa."))

pagina("Emergência", "Faltam poucos dias?", "faça só isto", "Sem tempo pro guia inteiro, estas oito coisas resolvem a maior parte dos problemas.", passos([
    "<b>Reserve o elevador</b> e pergunte os horários de mudança nos dois endereços.",
    "<b>Confirme o transporte por escrito:</b> dia, hora, endereço, andares, preço e o que está incluído.",
    "<b>Meça os três maiores móveis</b> e as passagens (página [[A tabela de medidas]]).",
    "<b>Peça a ligação ou a troca de titularidade</b> de luz, água, gás e internet na casa nova.",
    "<b>Separe a mala da primeira noite</b> antes de fechar qualquer caixa (página [[A caixa da primeira noite]]).",
    "<b>Embale por cômodo</b> e escreva em toda caixa: cômodo, número e conteúdo.",
    "<b>Junte documentos, remédios, chaves e carregadores</b> numa bolsa que fica com você.",
    "<b>Fotografe</b> os dois imóveis vazios e a parte de trás dos aparelhos antes de desligar os cabos.",
]) + nota("O que não deu tempo de separar vai pra caixa com o nome do cômodo e a palavra <b>TRIAR</b>. É honesto, e é melhor que \"diversos\"."))

divisoria(1, "🗓️", "Planejar", "Quatro semanas bastam pra uma mudança tranquila.",
          ["O calendário de 4 semanas", "Quanto custa", "Escolher o transporte", "Contrato e condomínio"])
pagina("Planejar", "O calendário", "de 4 semanas", "Adapte as datas, mas mantenha a ordem.", tabela(["Quando", "O que fazer"], [
    ["4 semanas antes", "Definir a data, avisar o proprietário ou a imobiliária, pedir 3 orçamentos de transporte, começar a triagem do que não vai."],
    ["3 semanas antes", "Medir móveis e passagens, fechar o transporte, reservar elevador nos dois prédios, juntar caixas."],
    ["2 semanas antes", "Embalar o que quase não usa: livros, enfeites, roupa de outra estação, louça de festa. Agendar luz, água, gás e internet."],
    ["1 semana antes", "Embalar quase tudo, atualizar endereço em bancos e lojas, consumir o que está no freezer, confirmar horários."],
    ["2 dias antes", "Desmontar móveis, separar a caixa da primeira noite, limpar e secar a geladeira."],
    ["No dia", "Conferir as caixas pela lista, última volta pela casa, leitura dos medidores, fotos, chaves."],
    ["1 semana depois", "Abrir as caixas que faltam, testar aparelhos, devolver ou doar as caixas vazias."],
]) + nota("<b>Fuja do pico, se puder.</b> Fim de mês, sexta e sábado costumam ser os dias mais disputados. Meio de semana e meio de mês dão mais escolha de horário e, às vezes, preço melhor."))
pagina("Planejar", "Quanto custa", "de verdade", "O frete é só uma das linhas. Preencha com os seus orçamentos.", tabela(["Item", "Previsto", "Gasto"], [
    [x, "R$", "R$"] for x in ["Transporte e ajudantes", "Caixas, fita, plástico-bolha", "Montagem e desmontagem de móveis", "Taxa de mudança do condomínio (se houver)",
     "Pintura e reparos do imóvel antigo", "Limpeza dos dois imóveis", "Caução, primeiro aluguel ou seguro-fiança", "Instalação de internet, chuveiro, varal, cortina", "Comida do dia pra você e os ajudantes", "Reserva pra imprevisto"]], "medidas preencher")
    + nota("<b>Reserva:</b> separe de 10% a 15% do total. Quase toda mudança tem uma peça que falta, uma chave extra ou um chuveiro que não serve."))
pagina("Planejar", "Caminhão, carreto", "ou amigo da Kombi?", "Os três funcionam. Depende do volume, da distância e do que pode quebrar.", tabela(["Opção", "Boa quando", "Cuidado com"], [
    ["Empresa de mudança", "casa com muitos móveis, andar alto, outra cidade", "ler o que o contrato cobre e o que é cobrado à parte"],
    ["Carreto", "poucos móveis, mesma cidade", "combinar ajudantes, espera e escada antes"],
    ["Amigo com carro grande", "quarto ou quitinete, poucas caixas", "número de viagens, combustível e o que acontece se algo quebrar"],
]) + '<h3 class="sub3">O que perguntar em todo orçamento</h3>' + passos([
    "O preço inclui ajudantes, desmontagem e material de embalagem?",
    "Tem cobrança por escada, por andar, por distância até a porta ou por hora parada?",
    "Existe seguro? O que ele cobre e o que fica de fora?",
    "Qual é o prazo pra avisar se algo chegar quebrado, e pra quem?",
    "Qual é a regra se eu precisar mudar a data?",
]) + alerta("Desconfie de preço muito abaixo dos outros e de pedido de pagamento integral antecipado. Peça nome completo ou CNPJ, avaliações e tudo por escrito, mesmo que seja por mensagem."))
pagina("Planejar", "Contrato e condomínio", "antes da caixa", "Duas conversas chatas que saem baratas quando são feitas cedo.", itens([
    ("📄", "Vai sair de aluguel?", "Leia no contrato o prazo de aviso e a multa. No contrato por prazo indeterminado, a Lei do Inquilinato (8.245/1991) prevê aviso por escrito com 30 dias. Saindo antes do fim do prazo, a multa é proporcional ao tempo que falta."),
    ("📸", "Vistoria de saída", "Compare com o laudo de entrada. Conserte o que é seu, fotografe tudo e peça a confirmação da entrega das chaves por escrito."),
    ("🔍", "Vistoria de entrada", "Teste torneiras, tomadas, descargas, janelas e fechaduras. Anote e fotografe os defeitos antes de colocar os móveis, e envie dentro do prazo do contrato."),
    ("🏢", "Condomínio", "Pergunte: dias e horários permitidos, reserva e tamanho do elevador, taxa, cadastro de moradores e de bichos, e onde o caminhão pode parar."),
]) + nota("<b>Mensagem pronta:</b> \"Oi! Vou me mudar para o apartamento ___ no dia ___. Pode me dizer os horários de mudança, como reservo o elevador, as medidas da porta dele e se existe alguma taxa?\""))

divisoria(2, "📏", "Medir", "Sofá não se empurra. Sofá se mede (e, se precisar, se desmonta).",
          ["A tabela de medidas", "Quando não passa", "O que não levar"])
pagina("Medir", "A tabela", "de medidas", "Meça em centímetros. Anote as passagens primeiro, os móveis depois.", tabela(["Passagem", "Largura", "Altura", "Profundidade"], [
    [x, "", "", y] for x, y in [("Portão ou entrada do prédio", "—"), ("Porta do elevador", "—"), ("Dentro do elevador", ""), ("Escada (parte mais estreita)", "—"), ("Corredor (parte mais estreita)", "—"), ("Porta do apartamento", "—"), ("Porta do quarto", "—")]], "medidas preencher")
    + '<div style="height:4mm"></div>' + tabela(["Móvel", "Largura", "Altura", "Profundidade"], [[x, "", "", ""] for x in ["Sofá", "Geladeira", "Guarda-roupa", "Cama / colchão", "Mesa", "Máquina de lavar"]], "medidas preencher")
    + nota("<b>Como comparar:</b> as duas menores medidas do móvel precisam passar pela largura e pela altura da porta, com folga de uns 5 cm. Meça a porta no vão livre, com a folha aberta."))
pagina("Medir", "Não passou.", "E agora?", "Tente nesta ordem. Força é a última ideia, e quase sempre a pior.", passos([
    "<b>Tire o que sai:</b> pés, almofadas, braços, portas, gavetas e puxadores. Guarde os parafusos num saquinho preso no próprio móvel.",
    "<b>Tire a folha da porta</b> do apartamento ou do quarto. Costuma liberar alguns centímetros.",
    "<b>Mude a posição:</b> um sofá pode entrar em pé e girar no vão, se a altura da porta e do teto deixarem.",
    "<b>Troque o caminho:</b> elevador de serviço, escada ou varanda.",
    "<b>Chame um montador</b> pra desmontar por completo. Peça o valor antes.",
    "<b>Içamento</b> pela janela, só com empresa especializada e autorização do condomínio.",
]) + alerta("<b>Se algo ficar preso no elevador:</b> não force a porta e não tente mover a cabine. Aperte o alarme ou o interfone e chame a portaria e a empresa de manutenção. Se tiver alguém preso passando mal, ligue 193 (Bombeiros).")
    + nota("Tire uma foto do móvel montado e outra de cada etapa da desmontagem. É o manual que você vai procurar depois."))
pagina("Medir", "O que", "não precisa ir", "Cada coisa que fica pra trás é uma caixa a menos pra pagar, subir e abrir.", tabela(["Pergunta", "Se a resposta for não"], [
    ["Usei no último ano?", "doar ou vender"], ["Cabe na casa nova? (medi?)", "vender antes da mudança, com tempo"],
    ["Funciona ou vou mesmo consertar?", "descartar no lugar certo"], ["Pagaria pra transportar isso?", "não leve"], ["Tenho outro igual?", "fique com o melhor"],
]) + '<h3 class="sub3">Pra onde mandar</h3>' + passos([
    "<b>Vender:</b> comece quatro semanas antes. Na última semana, quem decide o preço é o comprador.",
    "<b>Doar:</b> roupas, louça e móveis em bom estado. Combine a retirada: muitas instituições buscam.",
    "<b>Móvel velho e entulho:</b> pergunte à prefeitura sobre ecoponto ou coleta agendada. Calçada não é lugar.",
    "<b>Eletrônicos, pilhas, lâmpadas e remédios:</b> pontos de coleta próprios, nunca o lixo comum.",
]))

divisoria(3, "🏷️", "Embalar", "Um cômodo por vez, da coisa menos usada pra mais usada.",
          ["Material e quantidades", "O sistema das etiquetas", "Cômodo por cômodo", "Frágeis e aparelhos", "A caixa da primeira noite"])
pagina("Embalar", "Material:", "o que ter em mãos", "Quantidades aproximadas pra um apartamento de dois quartos. Ajuste ao seu.", tabela(["Item", "Quanto", "Dica"], [
    ["Caixas pequenas", "15 a 20", "pra livros, louça e o que pesa"], ["Caixas médias", "15 a 20", "cozinha, brinquedos, banheiro"], ["Caixas grandes", "5 a 10", "só coisa leve: edredom, almofada"],
    ["Fita adesiva larga", "4 a 6 rolos", "duas passadas no fundo, em cruz"], ["Papel (jornal ou kraft)", "bastante", "jornal pode manchar louça clara: ponha papel branco antes"],
    ["Plástico-bolha", "1 rolo", "só pros frágeis"], ["Caneta grossa", "3", "uma por pessoa; elas somem"], ["Saquinhos com fecho", "20", "parafusos e cabos"],
]) + nota("<b>Caixa de graça:</b> supermercado, farmácia, papelaria e grupos do bairro. Escolha as limpas, secas e firmes. Caixa que guardou alimento pode trazer inseto: olhe bem.")
    + nota("<b>Economize plástico-bolha:</b> toalhas, lençóis e camisetas protegem louça e já vão embalados."))
pagina("Embalar", "O sistema", "das etiquetas", "Toda caixa responde a três perguntas, em dois lados e nunca só na tampa.", itens([
    ("🚪", "Qual cômodo?", "O cômodo da casa NOVA. Quem carrega lê e já deixa no lugar certo."),
    ("🔢", "Qual número?", "\"Cozinha 3/9\" quer dizer terceira de nove. Se só chegaram oito, você sabe na hora."),
    ("📝", "O que tem dentro?", "Três ou quatro palavras: \"panelas, tampas, escorredor\"."),
]) + '<h3 class="sub3">Três marcas que ajudam</h3>' + tabela(["Marca", "Significa"], [
    ["★ ABRIR PRIMEIRO", "vai ser usada nas primeiras 48 horas"], ["FRÁGIL ↑", "este lado pra cima, nada pesado em cima"], ["TRIAR", "não deu tempo de separar; abrir com calma"],
]) + nota("Anote o número também no inventário (página [[Inventário das caixas]]). E combine com todo mundo: <b>a palavra \"diversos\" está proibida</b>."))
pagina("Embalar", "Cômodo", "por cômodo", "Comece pelo que você não vai usar até a mudança. Cozinha e banheiro ficam por último.", tabela(["Cômodo", "Como embalar"], [
    ["Sala", "Livros em caixa pequena, com a lombada pra baixo. Quadros em pé, com papelão dos dois lados. Foto dos cabos da TV antes de tirar."],
    ["Quartos", "Roupa dobrada em malas. A de cabide vai em saco grande, com os cabides juntos. Colchão com capa plástica."],
    ["Cozinha", "Pratos em pé, papel entre eles. Potes encaixados COM as tampas num saco. Facas enroladas, com o corte protegido e identificado."],
    ["Banheiro", "Tampa bem fechada, plástico filme no gargalo e tudo dentro de saco. Xampu aberto numa caixa estraga a caixa inteira."],
    ["Área de serviço", "Produtos de limpeza separados de comida e roupa, em pé e sem misturar. Varal e vassouras amarrados."],
    ["Quarto das crianças", "Por último, e deixe a criança escolher e etiquetar uma caixa só dela."],
]) + nota("<b>Peso:</b> se você não levanta com facilidade, está cheia demais. Uns 15 kg é um bom limite. Coisa pesada em caixa pequena, coisa leve em caixa grande."))
pagina("Embalar", "Frágeis", "e aparelhos", "O que quebra quase sempre quebrou porque tinha espaço pra balançar.", erros([
    ("Copos soltos na caixa", "Vidro batendo em vidro é o jeito mais rápido de perder um jogo inteiro.", "papel dentro e fora de cada copo, em pé, com papel amassado preenchendo os vazios. Balance: não pode fazer barulho."),
    ("Geladeira desligada na hora", "Gelo derretendo no caminhão molha o que estiver perto.", "esvazie, descongele e seque na véspera. Transporte em pé e siga o tempo de espera do manual antes de religar."),
    ("Máquina de lavar solta", "O tambor balança e pode danificar o aparelho.", "escorra a água e recoloque as travas de transporte, se o modelo tiver. Veja no manual."),
    ("TV deitada", "A tela pode trincar com o próprio peso e a vibração.", "leve em pé, na caixa original ou entre cobertores, sem nada apoiado na tela."),
]) + alerta("<b>Botijão de gás, álcool, tinta e solventes</b> não vão em caixa nem em carro fechado. Pergunte à distribuidora de gás sobre a troca no novo endereço."))
pagina("Embalar", "A caixa", "da primeira noite", "É a última a sair e a primeira a entrar. Se só ela chegar, você dorme bem.", checklist([
    "Lençol, travesseiro, cobertor e toalha de cada pessoa", "Uma troca de roupa e pijama", "Escova de dentes, sabonete, papel higiênico",
    "Carregadores e uma extensão", "Abridor, faca, tesoura e fita", "Chave de fenda, chave Phillips e lâmpada", "Água, café, lanche, copos e talheres",
    "Pano, saco de lixo e detergente", "Ração, potes e cama do bicho", "Brinquedo preferido da criança"]) +
    nota("<b>Bolsa que fica com você (nunca no caminhão):</b> documentos, contrato, remédios, dinheiro, joias, notebook, <b>todas as chaves</b> e este guia. Decida quem guarda as chaves e avise todo mundo."))

divisoria(4, "🚚", "O dia da mudança", "Uma pessoa coordena, as outras carregam.",
          ["O roteiro do dia", "Crianças e bichos", "Contas e endereço"])
pagina("O dia", "O roteiro", "hora a hora", "Exemplo com elevador reservado das 10h ao meio-dia. Conte de trás pra frente a partir do seu horário.", tabela(["Hora", "O que acontece"], [
    ["7h00", "Café, bolsa das chaves separada, camas desmontadas"], ["7h45", "Chegada do transporte: mostrar os frágeis e o que não vai"],
    ["8h00", "Carregar: móveis grandes e pesados primeiro, caixas por cima, primeira noite por último"], ["9h15", "Última volta: armários, varal, atrás das portas, área de serviço"],
    ["9h30", "Fotos do imóvel vazio, leitura dos medidores, registros e janelas fechados"], ["10h00", "Elevador liberado: proteger as paredes e subir primeiro os móveis grandes"],
    ["11h15", "Caixas, conferidas pelo número na porta"], ["11h50", "Devolver o elevador limpo e agradecer à portaria"],
]) + nota("<b>Quem faz o quê:</b> uma pessoa fica na porta com o inventário, outra mostra onde cada caixa vai. Quem coordena não carrega.")
   + nota("<b>Pra ajudar as costas:</b> dobre os joelhos, mantenha a caixa perto do corpo e não gire o tronco com peso. Móvel grande, sempre em dupla."))
pagina("O dia", "Crianças", "e bichos", "Porta aberta, gente estranha e caixas pelo chão: é um dia fácil pra um gato sumir.", itens([
    ("🐈", "Gato", "Deixe num quarto fechado, com água, caixa de areia e um aviso na porta, ou com alguém de confiança. Só abra a caixa de transporte na casa nova, num cômodo fechado e com janelas protegidas."),
    ("🐕", "Cachorro", "Passeio longo antes. Se puder, fica com um amigo no dia. Plaquinha com o telefone atualizado na coleira."),
    ("📦", "Confira as caixas abertas", "Bicho pequeno entra em caixa. Olhe dentro antes de passar a fita."),
    ("🧒", "Criança pequena", "O ideal é alguém cuidando só dela. Monte o quarto dela primeiro: rotina e cama conhecidas ajudam na primeira noite."),
    ("👵", "Pessoas idosas", "Poltrona montada cedo, remédios à mão e caminho livre de caixas até o banheiro."),
]) + nota("Vai mudar de cidade? Atualize a carteira de vacinação do bicho e já anote o endereço de uma clínica perto da casa nova."))
pagina("O dia", "Contas e endereço:", "quem avisar", "Marque o que se aplica. As duas primeiras semanas resolvem quase tudo.", checklist([
    "Luz, água e gás: nova ligação ou troca de titularidade", "Contas do imóvel antigo encerradas ou passadas pro próximo morador", "Internet: transferência ou cancelamento (veja a fidelidade)",
    "Bancos e cartões", "Trabalho, escola e plano de saúde", "Lojas e aplicativos de entrega: apague o endereço velho", "Seguro do carro e da casa",
    "Carro: se mudou de cidade, o Detran exige atualizar o registro (o prazo legal é de 30 dias)", "Título de eleitor: veja a regra no site da Justiça Eleitoral", "Correspondência: combine com a portaria ou o próximo morador",
]) + nota("Guarde o número de protocolo de cada pedido e a foto dos medidores com a data. Se vier uma cobrança do endereço antigo, é a sua prova."))

divisoria(5, "🔑", "A casa nova", "Não precisa abrir tudo hoje. Precisa abrir na ordem certa.",
          ["A ordem de abrir", "Se algo quebrou ou sumiu"])
pagina("A casa nova", "A ordem", "de abrir as caixas", "Meta realista: vida normal em dois dias, caixas zeradas em duas semanas.", tabela(["Quando", "O que montar"], [
    ["Antes de tudo", "Limpeza rápida, teste de tomadas e registros, foto dos defeitos"], ["Primeiras 3 horas", "Camas, chuveiro, banheiro e geladeira no lugar"], ["Primeira noite", "Só a caixa da primeira noite. Peça comida e pare."],
    ["Dia 2", "Cozinha básica: fogão, uma panela, pratos, café"], ["Dias 3 a 5", "Roupas, mesa de trabalho, internet"], ["Semana 2", "Livros, enfeites, quadros e as caixas TRIAR"], ["Dia 30", "Caixa que continua fechada: abra, decida e, se não fez falta, doe"],
]) + nota("<b>Troque o segredo da fechadura</b> ou instale uma nova. Você não sabe quantas cópias da chave existem.")
   + nota("<b>Conheça a casa antes de precisar:</b> descubra onde ficam o registro de água, o registro de gás e o quadro de luz. Mostre pra todo mundo que mora com você."))
pagina("A casa nova", "Se algo", "quebrou ou sumiu", "Quanto antes você registra, mais fácil é resolver.", passos([
    "<b>Confira os números</b> das caixas ainda com a equipe presente. Falta alguma? Olhe o caminhão antes de ele sair.",
    "<b>Anote no recibo</b> ou na ordem de serviço o que chegou danificado, antes de assinar.",
    "<b>Fotografe</b> o dano, a embalagem e a etiqueta da caixa no mesmo dia.",
    "<b>Avise por escrito</b> a empresa, com fotos, lista e uma proposta: conserto, troca ou reembolso.",
    "<b>Sem acordo?</b> Procure o Procon da sua cidade ou o site consumidor.gov.br, se a empresa for cadastrada. O Código de Defesa do Consumidor vale pra serviço de mudança contratado.",
]) + '<div class="cartao-claro"><b>Mensagem pronta</b><br>"Olá! Na mudança do dia ___, contrato/pedido ___, os itens abaixo chegaram danificados: ___. Seguem as fotos feitas no dia. Peço ___ (conserto, troca ou reembolso) e um retorno até ___. Obrigado(a)."</div>'
   + nota("<b>Foi o amigo da Kombi?</b> Aí não é caso de Procon, é de conversa. Combine antes quem paga combustível, almoço e eventual prejuízo. E devolva a Kombi vazia."))

divisoria(6, "🖨️", "Pra imprimir", "Leve estas páginas numa prancheta.",
          ["Inventário das caixas", "Etiquetas", "Checklist final"])
pagina("Pra imprimir", "Inventário", "das caixas", "Uma linha por caixa. Imprima quantas folhas precisar.", tabela(["Nº", "Cômodo", "O que tem dentro", "★", "Chegou"], [["&nbsp;", "", "", "", ""] for _ in range(19)], "medidas preencher"))
add('<span class="kicker">Pra imprimir</span><h2 class="titulo-pagina">Etiquetas <span class="marca">pra recortar</span></h2><div class="etiquetas">' +
    '<div class="etq"><div class="top"><span>CÔMODO: __________</span><span>___/___</span></div><div class="ln">O que tem dentro:</div><div class="ln"></div><div class="rod">☐ Abrir primeiro &nbsp; ☐ Frágil &nbsp; ☐ Triar</div></div>' * 8 +
    '</div>', sumario="Etiquetas pra recortar")
pagina("Pra imprimir", "Checklist", "final", "Cole na porta. Quando tudo estiver marcado, pode sair.", checklist([
    "Data combinada e transporte confirmado por escrito", "Elevador reservado nos dois endereços", "Passagens e móveis grandes medidos", "Luz, água, gás e internet agendados",
    "Triagem feita: vendido, doado, descartado", "Todas as caixas com cômodo, número e conteúdo", "Parafusos em saquinhos presos nos móveis", "Geladeira descongelada e seca",
    "Caixa da primeira noite separada", "Documentos, remédios e chaves na bolsa comigo", "Bichos e crianças com alguém de confiança", "Leitura dos medidores e fotos dos dois imóveis", "Última volta: armários, varal, atrás das portas"]))
add(f"""
<span class="kicker">Fim</span>
<div class="grande">Bem-vindo à casa nova. 🔑</div>
<div class="cartao">
<p>Se for pra fazer <b>uma coisa só hoje</b>, pegue a trena e meça a porta do elevador. São dois minutos.</p>
<p style="margin:0">E conta pra gente lá no canal <b>{CANAL}</b> quantas caixas a sua mudança tinha, e quantas você achava que ia ter.</p>
</div>
<div class="legal">
© 2026 {CANAL}. Todos os direitos reservados. Este e-book é de uso pessoal: não é permitido revender, compartilhar ou distribuir o arquivo, no todo ou em parte.<br>
Conteúdo educativo, que não substitui orientação jurídica nem o trabalho de profissionais de transporte, elétrica, gás ou elevadores. Regras de condomínio, contratos e serviços públicos variam: confirme sempre com os responsáveis e nos sites oficiais. Quantidades e horários são exemplos.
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
