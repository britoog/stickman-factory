# -*- coding: utf-8 -*-
"""Gera ebook.html do guia "Tecnologia Sem Susto" (depois: node render.js gera PDF, capa e mockup).
Reaproveita o visual do e-book receitas-faceis (style.css + extras.css)."""
import os
import re

AQUI = os.path.dirname(os.path.abspath(__file__))
TITULO = "Tecnologia Sem Susto"
SUBTITULO = "o guia pra ensinar pais e avós a usar celular, WhatsApp e casa inteligente"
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
    """lista de (emoji, título, texto) no formato .legenda"""
    return '<div class="legenda">' + "".join(
        f'<div class="item"><span class="ic">{e}</span><div><h4>{t}</h4><p>{p}</p></div></div>' for e, t, p in lista
    ) + "</div>"


def erros(lista, inicio=1):
    return '<div class="erros">' + "".join(
        f'<div class="erro-item"><div class="n">{k}</div><div><h4>{t}</h4><p>{p}</p>'
        f'<div class="faca">✅ <b>Faça assim:</b> {f}</div></div></div>'
        for k, (t, p, f) in enumerate(lista, start=inicio)) + "</div>"


def divisoria(n, emoji, titulo, texto, lista):
    add(f"""<div class="bigemoji">{emoji}</div><div class="parte">Parte {n}</div><h2>{titulo}</h2><p>{texto}</p>
<div class="lista-div">{''.join(f'<div><b>★</b>{x}</div>' for x in lista)}</div>""",
        classe="divisoria", sumario=titulo, nivel=0)


# ---------------------------------------------------------------- capa
add(f"""
<div class="topo"><span>Guia prático</span><span class="selo-canal">{CANAL}</span></div>
<div class="miolo">
  <h1>Tecnologia<br><span class="fundo">Sem Susto</span></h1>
  <div class="sub">O guia pra ensinar pais e avós a usar celular, WhatsApp e casa inteligente, sem cair em golpe e sem ficar trancado do lado de fora.</div>
</div>
<div class="prato-wrap">
  <div class="prato"><span class="comida emoji">📱</span></div>
  <span class="flutua emoji" style="right:118mm;bottom:96mm;transform:rotate(-12deg)">💡</span>
  <span class="flutua emoji" style="right:30mm;bottom:150mm;transform:rotate(10deg)">🔒</span>
  <span class="flutua emoji" style="right:12mm;bottom:112mm">💬</span>
</div>
<div class="tag"><b>Inclui a cola de geladeira</b><span>Uma página pra imprimir com os passos e os números que mais importam.</span></div>
<div class="autor">do canal {CANAL}</div>
""", classe="capa", sem_rodape=True)

SUMARIO_IDX = len(paginas)
add("", classe="sumario")

# ---------------------------------------------------------------- intro
add(f"""
<span class="kicker">Antes de tudo</span>
<h2 class="titulo-pagina">Uma lâmpada trancou <span class="marca">o vovô do lado de fora</span></h2>
<div class="texto">
<p>No canal {CANAL}, o Seu Osvaldo, de 84 anos, ganhou do neto uma casa inteligente com 23 caixinhas. Em uma semana, a casa apagou sozinha durante a novela, ligou pro médico porque ele espirrou e, numa sexta às seis da manhã, trancou a porta com ele de pijama no quintal e chamou a polícia.</p>
<p>A história é animada, mas o problema é real: <b>a tecnologia chega na casa dos nossos pais e avós sem manual</b>. O neto instala, explica rápido, vai embora. E quem fica sozinho com o celular, o WhatsApp e a lâmpada que fala é justamente quem mais precisa de calma e de um passo a passo.</p>
<div class="balao">💡 O erro do Caio não foi dar a casa inteligente. Foi configurar tudo pra ele mesmo, sem cadastrar o avô, sem chave reserva e sem ensinar nada.</div>
<p>Este guia é pra quem quer fazer diferente. Ele foi escrito pra <b>você que vai ensinar</b> (filho, filha, neto, neta) e tem páginas pensadas pra <b>imprimir e deixar com quem está aprendendo</b>.</p>
<p>Aqui você encontra: como ensinar sem perder a paciência, como deixar o celular fácil de usar, o básico do WhatsApp, os golpes mais comuns e como se proteger, e como instalar casa inteligente sem trancar ninguém pra fora.</p>
<p class="assinatura">Bom proveito 📱<br><span style="font-weight:500;font-size:10pt;color:#5B5866">do canal {CANAL} (onde tudo era pra ser simples e nunca é; este guia é pra que seja)</span></p>
</div>
""", sumario="Uma lâmpada trancou o vovô do lado de fora")

add("""
<span class="kicker">Antes de ensinar</span>
<h2 class="titulo-pagina">Como ensinar <span class="marca">sem perder a paciência</span></h2>
<p class="lead">Quem está aprendendo não é lento: está aprendendo uma língua nova, com botões que mudam de lugar a cada atualização.</p>
""" + itens([
    ("👐", "A mão no celular é de quem aprende", "Não pegue o aparelho e faça por ele. Fale o passo e deixe a pessoa tocar. Fazer por ela ensina que ela não consegue."),
    ("1️⃣", "Uma coisa por visita", "Hoje, só chamada de vídeo. Na próxima, mandar foto. Cinco assuntos de uma vez viram nenhum."),
    ("📝", "Escreva a cola junto", "Peça pra pessoa anotar com as próprias palavras, no papel. \"Bolinha verde com telefone = WhatsApp\" vale mais que o nome certo."),
    ("🔁", "Repita três vezes", "Uma vez você mostra, uma vez vocês fazem juntos, uma vez ela faz sozinha enquanto você só olha."),
    ("🚫", "Fuja dos termos técnicos", "Em vez de \"app\", \"ícone\" e \"notificação\", use \"o programinha\", \"o desenho\" e \"o aviso que aparece em cima\"."),
    ("❤️", "Errar não quebra nada", "Diga isso em voz alta. O medo de estragar o celular é o que mais trava quem está começando. Quase tudo se desfaz com a setinha de voltar."),
]) + """
<div class="nota" style="margin-top:5mm"><b>Combine um horário fixo de dúvidas</b> (por exemplo, domingo depois do almoço). Assim a pessoa junta as perguntas, não se sente incomodando, e você não precisa responder no meio do expediente.</div>
""", sumario="Como ensinar sem perder a paciência")

# ---------------------------------------------------------------- parte 1: celular
divisoria(1, "📱", "Celular sem susto",
          "Antes de ensinar qualquer coisa, deixe o aparelho fácil de enxergar, de tocar e de pedir ajuda.",
          ["Letra grande e tela simples", "Contatos com foto", "Botão de emergência", "Chamada de vídeo"])

add("""
<span class="kicker">Celular · configuração</span>
<h2 class="titulo-pagina">Deixe o celular <span class="marca">fácil de enxergar</span></h2>
<p class="lead">Faça isso numa visita, sem pressa. Os nomes dos menus mudam um pouco de marca pra marca, mas todos têm essas opções em Configurações.</p>
<h3 class="sub3">No Android (Samsung, Motorola, Xiaomi e outros)</h3>
""" + passos([
    "<b>Configurações &gt; Tela &gt; Tamanho da fonte</b>: aumente até a pessoa ler sem óculos (ou com os óculos de sempre).",
    "<b>Configurações &gt; Tela &gt; Zoom da tela</b> (ou \"Tamanho da exibição\"): aumente um ou dois níveis.",
    "Procure um <b>Modo fácil / Modo simples</b> (em muitos Samsung fica em Configurações &gt; Tela). Ele deixa ícones e letras maiores.",
    "<b>Tempo limite da tela</b>: 2 minutos. Tela que apaga no meio da leitura é a reclamação número um.",
]) + """
<h3 class="sub3">No iPhone</h3>
""" + passos([
    "<b>Ajustes &gt; Tela e Brilho &gt; Tamanho do Texto</b> e ative <b>Texto em Negrito</b>.",
    "<b>Ajustes &gt; Acessibilidade &gt; Tamanho do Texto Maior</b> para letras ainda maiores.",
    "Nos modelos mais novos, existe o <b>Acesso Assistivo</b> (Ajustes &gt; Acessibilidade): uma tela com poucos botões gigantes.",
    "<b>Ajustes &gt; Tela e Brilho &gt; Bloqueio Automático</b>: 2 minutos.",
]) + """
<div class="nota"><b>Tela inicial com no máximo 6 desenhos:</b> Telefone, WhatsApp, Câmera, Fotos, Banco e mais um que a pessoa use muito. O resto vai pra uma pasta chamada "Outros" na segunda tela.</div>
""", sumario="Deixe o celular fácil de enxergar")

add("""
<span class="kicker">Celular · segurança</span>
<h2 class="titulo-pagina">Contatos com foto e <span class="marca">botão de emergência</span></h2>
<h3 class="sub3">Favoritos com foto</h3>
""" + passos([
    "Abra o contato de cada pessoa importante, toque em editar e <b>coloque uma foto do rosto</b>. Quem vê mal reconhece rosto mais rápido que nome.",
    "Marque essas pessoas como <b>Favoritos</b> (a estrelinha). Elas aparecem primeiro na hora de ligar.",
    "Use nomes do jeito que a pessoa fala: \"Filha Ana\", \"Neto Caio\", \"Dra. Marta (médica)\".",
]) + """
<h3 class="sub3">Emergência</h3>
""" + passos([
    "<b>Android</b>: Configurações &gt; Segurança e emergência (ou Emergência). Cadastre os <b>contatos de emergência</b> e as <b>informações médicas</b> (remédios, alergias, tipo sanguíneo).",
    "<b>iPhone</b>: app Saúde &gt; <b>Ficha Médica</b>, com contatos de emergência. Ative \"Mostrar quando bloqueado\".",
    "Ative o <b>SOS de emergência</b>: na maioria dos aparelhos, apertar o botão lateral várias vezes seguidas liga pra emergência e avisa os contatos. Teste junto, com o som desligado, pra pessoa saber que existe (e não acionar sem querer).",
]) + """
<div class="alerta">🚑 <b>Números que todo mundo deve saber de cor:</b> 192 (SAMU), 193 (Bombeiros), 190 (Polícia). Eles também estão na cola de geladeira, no fim do guia.</div>
""", sumario="Contatos com foto e botão de emergência")

add("""
<span class="kicker">Celular · o que mais importa</span>
<h2 class="titulo-pagina">Chamada de vídeo <span class="marca">em 4 passos</span></h2>
<p class="lead">É a primeira coisa que vale ensinar: é a que mais traz alegria e a que dá vontade de aprender o resto.</p>
""" + passos([
    "Abra o <b>WhatsApp</b> (a bolinha verde com o telefone).",
    "Toque na conversa da pessoa (por exemplo, \"Neto Caio\").",
    "Toque na <b>câmera filmadora</b> lá em cima, à direita. O telefone comum ao lado dela faz ligação só de voz.",
    "Pra desligar, toque no <b>botão vermelho</b>. Se ele sumir, toque uma vez no meio da tela que ele volta.",
]) + """
<h3 class="sub3">Pra atender</h3>
<p>Quando tocar, aparece a foto da pessoa. <b>Arraste o botão verde pra cima</b> (ou toque nele, dependendo do aparelho). Treine atendendo três ligações suas seguidas.</p>
""" + itens([
    ("🔊", "Não está ouvindo?", "Aperte o botão de volume do lado do celular pra cima, durante a ligação."),
    ("🙈", "A pessoa só vê o teto?", "Segure o celular em pé, na altura do rosto, com o braço apoiado na mesa."),
    ("🔄", "Está aparecendo a parede?", "Toque no desenho de setinhas em círculo: ele troca a câmera da frente pela de trás."),
]), sumario="Chamada de vídeo em 4 passos")

# ---------------------------------------------------------------- parte 2: WhatsApp
divisoria(2, "💬", "WhatsApp sem confusão",
          "O básico do dia a dia, como deixar os grupos menos barulhentos e como não espalhar notícia falsa.",
          ["Áudio, foto e figurinha", "Letra maior no WhatsApp", "Grupos silenciosos", "Correntes e notícias falsas"])

add("""
<span class="kicker">WhatsApp · básico</span>
<h2 class="titulo-pagina">O que dá pra fazer <span class="marca">numa conversa</span></h2>
""" + itens([
    ("🎤", "Mandar áudio", "Segure o microfone enquanto fala e solte pra enviar. Pra cancelar, arraste o dedo pra esquerda antes de soltar."),
    ("📷", "Mandar foto", "Toque na câmera ao lado de onde se escreve. Pra mandar uma foto que já está no celular, toque no clipe (ou no +) e em Galeria/Fotos."),
    ("🔍", "Ver a foto grande", "Toque na foto. Pra aumentar, encoste dois dedos e afaste."),
    ("↩️", "Responder uma mensagem específica", "Arraste a mensagem pra direita e escreva. A resposta aparece \"grudada\" nela."),
    ("🗑️", "Apagou sem querer?", "Mensagem enviada errado pode ser apagada pra todos: segure em cima dela, toque na lixeira e escolha \"Apagar para todos\"."),
    ("🔠", "Letra maior só no WhatsApp", "No Android: Configurações do WhatsApp &gt; Conversas &gt; Tamanho da fonte. No iPhone, ele usa o tamanho de letra do próprio celular."),
]) + """
<div class="nota" style="margin-top:5mm"><b>Grupos barulhentos:</b> abra o grupo, toque no nome dele lá em cima e escolha <b>Silenciar notificações &gt; Sempre</b>. As mensagens continuam chegando, mas o celular para de apitar a cada figurinha de bom dia.</div>
""", sumario="O que dá pra fazer numa conversa")

add("""
<span class="kicker">WhatsApp · notícias</span>
<h2 class="titulo-pagina">Antes de encaminhar, <span class="marca">pare 10 segundos</span></h2>
<p class="lead">Corrente e notícia falsa não são só chatas: muitas têm link de golpe escondido.</p>
""" + erros([
    ("Apareceu \"Encaminhada com frequência\"?", "As duas setinhas em cima da mensagem querem dizer que ela já passou por muita gente. Não é sinal de que é verdade.",
     "Desconfie em dobro. Pergunte a alguém da família antes de repassar."),
    ("Tem pressa, medo ou prêmio?", "\"Urgente\", \"repasse pra 10 pessoas\", \"o governo vai liberar\", \"ganhe um kit grátis\": é assim que golpe e mentira se espalham.",
     "Quanto mais a mensagem apressa, mais devagar você vai."),
    ("Tem link?", "Link de prêmio, de cadastro, de \"benefício\" ou de entrega é o jeito mais comum de roubar dados.",
     "<b>Não toque no link.</b> Se for coisa de banco, governo ou loja, entre pelo aplicativo oficial ou ligue pro número oficial."),
    ("Saúde e remédio milagroso?", "Receita caseira que \"cura\" doença e áudio de \"médico\" desconhecido podem fazer mal de verdade.",
     "Pergunte ao médico de confiança antes de mudar qualquer tratamento."),
]), sumario="Antes de encaminhar, pare 10 segundos")

# ---------------------------------------------------------------- parte 3: golpes
divisoria(3, "🛡️", "Golpes: como reconhecer e se proteger",
          "Os golpes mais comuns contra pessoas mais velhas, as regras de ouro, o que configurar hoje e o que fazer se cair.",
          ["Os 6 golpes mais comuns", "Regras de ouro e palavra-senha", "Proteções pra configurar hoje", "Caiu num golpe? Primeiros 30 minutos"])

add("""
<span class="kicker">Golpes · reconheça</span>
<h2 class="titulo-pagina">Os 6 golpes <span class="marca">mais comuns</span></h2>
""" + erros([
    ("\"Oi mãe, troquei de número\"", "Alguém com a foto do filho ou do neto diz que mudou de número e logo pede um Pix \"pra pagar uma conta urgente\".",
     "Ligue pro número antigo ou faça chamada de vídeo. Se não aparecer o rosto, não é ele. Use a palavra-senha da família."),
    ("Falsa central do banco", "Ligam dizendo que houve uma compra suspeita e pedem senha, código que chegou por SMS ou que você faça um Pix \"de teste\".",
     "Desligue. O banco nunca pede senha nem código. Ligue você pro número que está <b>atrás do cartão</b>."),
    ("Motoboy busca o cartão", "Depois da falsa ligação, dizem que vão mandar alguém buscar o cartão \"pra perícia\".",
     "Banco não busca cartão em casa. Não entregue o cartão a ninguém. Corte o cartão e ligue pro banco."),
    ("Link de prêmio, entrega ou taxa", "SMS ou mensagem com \"sua encomenda está retida\", \"você ganhou\", \"regularize seu benefício\".",
     "Não toque no link. Consulte direto no site ou aplicativo oficial."),
    ("Falso suporte técnico", "Pedem pra instalar um programa \"pra ajudar\" ou pra compartilhar a tela. Com isso, enxergam tudo, inclusive o banco.",
     "Nunca instale nada nem compartilhe a tela a pedido de quem ligou. Desligue e chame alguém da família."),
    ("Empréstimo ou benefício que você não pediu", "Oferecem empréstimo consignado, \"revisão de aposentadoria\" ou dinheiro esquecido, e pedem documento, selfie ou taxa adiantada.",
     "Não mande foto de documento nem selfie. Não pague taxa adiantada. Consulte o banco ou o órgão oficial."),
]), sumario="Os 6 golpes mais comuns")

add("""
<span class="kicker">Golpes · proteja-se</span>
<h2 class="titulo-pagina">Regras de ouro e <span class="marca">palavra-senha</span></h2>
<div class="cartao-claro">
<ol class="regras">
<li><b>Ninguém de verdade pede senha, código ou Pix com pressa.</b> Pressa é a assinatura do golpe.</li>
<li><b>Desligue e ligue você.</b> Pro número atrás do cartão, pro número antigo do filho, pro número que você já tinha.</li>
<li><b>Código que chega por SMS é como a chave de casa:</b> não se passa pra ninguém, nem pra quem diz ser do banco ou do WhatsApp.</li>
<li><b>Na dúvida, não faça nada e chame alguém da família.</b> Esperar uma hora nunca fez ninguém perder dinheiro; correr faz.</li>
<li><b>Não instale programa e não compartilhe a tela</b> a pedido de quem ligou.</li>
</ol>
</div>
<h3 class="sub3">A palavra-senha da família</h3>
<p>Combinem uma palavra que só a família sabe (o nome do primeiro cachorro, um apelido antigo, um prato). Se alguém mandar mensagem pedindo dinheiro dizendo ser parente, a pergunta é: <b>"qual é a nossa palavra?"</b>. Golpista não sabe.</p>
<div class="nota"><b>Escreva a palavra só na memória</b>, nunca no celular nem no papel da geladeira. E não use a palavra em nenhuma senha.</div>
""", sumario="Regras de ouro e palavra-senha")

add("""
<span class="kicker">Golpes · configure hoje</span>
<h2 class="titulo-pagina">Proteções pra <span class="marca">configurar hoje</span></h2>
<p class="lead">Leva meia hora, numa visita. Faça junto, explicando o que cada coisa faz.</p>
""" + passos([
    "<b>WhatsApp &gt; Configurações &gt; Conta &gt; Confirmação em duas etapas</b>: crie um PIN de 6 números. Sem ele, ninguém consegue clonar o WhatsApp só com o código do SMS. Anote o PIN num lugar seguro da família.",
    "<b>WhatsApp &gt; Configurações &gt; Privacidade &gt; Foto do perfil</b>: \"Meus contatos\". Assim, estranhos não pegam a foto pra se passar pela pessoa.",
    "<b>WhatsApp &gt; Privacidade &gt; Ligações &gt; Silenciar ligações desconhecidas</b>: ligação de número que não está na agenda não toca.",
    "<b>No aplicativo do banco</b>: diminua o <b>limite do Pix</b>, principalmente o noturno, e veja se existe a opção de cadastrar só contatos confiáveis pra valores maiores.",
    "<b>Bloqueio de tela</b> com senha ou digital. Celular perdido sem bloqueio é porta aberta pro WhatsApp e pro banco.",
    "<b>Atualizações</b>: deixe as atualizações automáticas ligadas. Elas fecham brechas de segurança.",
]) + """
<div class="nota"><b>Anote num papel guardado em casa:</b> o e-mail do celular, a senha desse e-mail e o PIN do WhatsApp. É o que vai salvar vocês se o celular quebrar ou for roubado.</div>
""", sumario="Proteções pra configurar hoje")

add("""
<span class="kicker">Golpes · se acontecer</span>
<h2 class="titulo-pagina">Caiu num golpe? <span class="marca">Os primeiros 30 minutos</span></h2>
<p class="lead">Primeiro: ninguém é bobo por cair em golpe. Eles são profissionais. O que importa é agir rápido, sem vergonha de pedir ajuda.</p>
""" + passos([
    "<b>Ligue pro banco na hora</b>, pelo número atrás do cartão ou pelo aplicativo. Peça o bloqueio do cartão e da conta, se for o caso.",
    "<b>Pix enviado pra golpista?</b> Avise o banco imediatamente e peça a abertura do <b>MED (Mecanismo Especial de Devolução)</b> do Pix. Quanto mais cedo, maior a chance de o dinheiro ainda estar na conta do golpista.",
    "<b>Registre um boletim de ocorrência.</b> Na maioria dos estados dá pra fazer pela internet, na Delegacia Eletrônica da Polícia Civil. Guarde prints das conversas, o número e o comprovante.",
    "<b>WhatsApp clonado?</b> Avise os contatos por outro meio (SMS, ligação, outro parente) que não é você pedindo dinheiro. Reinstale o WhatsApp no seu celular e confirme o número: isso desconecta o golpista. Depois, ative a confirmação em duas etapas.",
    "<b>Entregou senha ou instalou programa?</b> Desinstale o programa, troque as senhas do banco e do e-mail num aparelho seguro e peça ajuda pra revisar o celular.",
]) + """
<div class="alerta">📞 Desconfie também do \"golpe do golpe\": alguém que liga dizendo que vai <b>recuperar o seu dinheiro</b> mediante uma taxa. Recuperação é com o seu banco e com a polícia, nunca com quem ligou.</div>
""", sumario="Caiu num golpe? Os primeiros 30 minutos")

# ---------------------------------------------------------------- parte 4: casa inteligente
divisoria(4, "💡", "Casa inteligente sem trancar ninguém pra fora",
          "Assistente de voz, lâmpada, tomada e fechadura podem dar muita autonomia. Desde que sejam configurados pra quem mora na casa.",
          ["Antes de comprar", "Configuração segura", "Cola de comandos de voz", "Privacidade"])

add("""
<span class="kicker">Casa inteligente · antes de comprar</span>
<h2 class="titulo-pagina">Cinco perguntas <span class="marca">antes de instalar</span></h2>
""" + erros([
    ("Isso resolve um problema real de quem mora lá?", "Acender a luz do quarto sem levantar no escuro resolve. Cortina que abre sozinha às 7h talvez só assuste.",
     "Comece com <b>uma coisa útil</b>: luz do quarto, lembrete de remédio, ligação por voz pra família."),
    ("O Wi-Fi da casa é bom?", "Sem internet estável, o assistente para de responder justamente quando precisa.",
     "Teste o Wi-Fi no cômodo onde o aparelho vai ficar antes de comprar."),
    ("Quem é o dono da conta?", "Se a conta é do neto, a casa obedece o neto. Foi assim que o Seu Osvaldo ficou do lado de fora.",
     "O <b>morador</b> precisa estar cadastrado como dono ou administrador da casa no aplicativo. O parente entra como segundo membro."),
    ("E quando acabar a luz ou a internet?", "Fechadura inteligente sem plano B é o pesadelo de qualquer família.",
     "Só instale fechadura que tenha <b>chave física</b> ou <b>teclado com código</b>, e deixe uma chave reserva com um vizinho de confiança."),
    ("Quem vai ajudar quando der problema?", "Todo aparelho dá defeito, atualiza ou desconecta um dia.",
     "Combine quem é o \"suporte da família\" e deixe o telefone dele na cola de geladeira."),
]), sumario="Cinco perguntas antes de instalar")

add("""
<span class="kicker">Casa inteligente · configuração</span>
<h2 class="titulo-pagina">Configuração <span class="marca">segura</span></h2>
<p class="lead">Vale para Alexa, Google, aplicativos de lâmpadas e tomadas e a maioria das fechaduras.</p>
""" + passos([
    "<b>Cadastre o morador como dono da casa</b> no aplicativo e, se o assistente tiver, faça o <b>reconhecimento da voz</b> dele.",
    "<b>Nomes curtos e únicos</b> pros aparelhos: \"luz do quarto\", \"luz da sala\", \"ventilador\". Nada de \"Lâmpada Smart 2 RGB\".",
    "<b>Desative as compras por voz</b> nas configurações do assistente, ou proteja com um código.",
    "<b>Fechadura:</b> desative abrir e trancar por voz, ou exija um código. Nunca deixe uma rotina trancar a porta sozinha sem combinar com o morador.",
    "<b>Modos automáticos</b> (férias, ausência, segurança): só ative se o morador souber o que é, como liga e como desliga. Escreva isso na cola.",
    "<b>Ligações e mensagens pela voz</b>: cadastre os contatos da família no assistente. \"Ligar pra Ana\" é dos comandos mais úteis pra quem mora sozinho.",
    "<b>Lembretes</b>: configure junto os lembretes de remédio, com o nome do remédio no texto (\"tomar o remédio da pressão\").",
    "<b>Teste tudo com o morador</b> antes de ir embora: cada comando da cola, falado por ele, não por você.",
]), sumario="Configuração segura")

add("""
<span class="kicker">Casa inteligente · imprimir</span>
<h2 class="titulo-pagina">Cola de <span class="marca">comandos de voz</span></h2>
<p class="lead">Recorte e cole perto do assistente. Troque o nome pelo da sua casa: na Alexa você começa com "Alexa, …"; no Google, com "Ok Google, …" ou "Ei Google, …".</p>
<table class="medidas cola">
  <tr><th>Pra…</th><th>Fale assim</th></tr>
  <tr><td>Acender ou apagar a luz</td><td>"…, acende a luz do quarto" / "…, apaga a luz da sala"</td></tr>
  <tr><td>Saber as horas e o dia</td><td>"…, que horas são?" / "…, que dia é hoje?"</td></tr>
  <tr><td>Ligar pra família</td><td>"…, liga pra Ana"</td></tr>
  <tr><td>Lembrete de remédio</td><td>"…, me lembra de tomar o remédio da pressão às 8 da manhã todo dia"</td></tr>
  <tr><td>Despertador</td><td>"…, me acorda às 7 horas"</td></tr>
  <tr><td>Previsão do tempo</td><td>"…, vai chover hoje?"</td></tr>
  <tr><td>Ouvir rádio ou música</td><td>"…, toca a rádio [nome]" / "…, toca música sertaneja"</td></tr>
  <tr><td>Abaixar ou parar</td><td>"…, abaixa o volume" / "…, para"</td></tr>
  <tr><td>Desligar o modo automático</td><td>"…, desliga o modo [nome do modo]" (escreva aqui o nome exato: ____________)</td></tr>
</table>
<div class="nota" style="margin-top:5mm"><b>Se o assistente não entender:</b> fale mais devagar, perto do aparelho, sem barulho da TV. Ainda não deu? Use o interruptor ou o aplicativo. Tecnologia é ajuda, não obrigação.</div>
""", sumario="Cola de comandos de voz")

add("""
<span class="kicker">Casa inteligente · privacidade</span>
<h2 class="titulo-pagina">O assistente <span class="marca">está ouvindo?</span></h2>
<p>Os assistentes ficam esperando a palavra de ativação (como "Alexa" ou "Ok Google") e, depois dela, gravam o pedido pra responder. Às vezes eles acordam sem querer, quando a TV fala algo parecido.</p>
""" + itens([
    ("🎙️", "Botão do microfone", "Quase todo assistente tem um botão que desliga o microfone (a luz fica vermelha). Mostre onde fica."),
    ("🗂️", "Histórico de gravações", "No aplicativo do assistente dá pra ver e apagar as gravações, e programar a exclusão automática."),
    ("📷", "Câmeras", "Câmera dentro de casa só com o morador de acordo, sabendo onde ela fica e quem vê as imagens."),
    ("📺", "A TV acordou o assistente?", "Afaste o aparelho da TV ou mude a palavra de ativação nas configurações, se o seu modelo permitir."),
]) + """
<div class="alerta">🔐 Ninguém do suporte de verdade liga pedindo pra você falar um código pro assistente ou instalar um aplicativo. Vale a mesma regra dos golpes: desligue e chame a família.</div>
""", sumario="O assistente está ouvindo?")

# ---------------------------------------------------------------- parte 5: checklists
divisoria(5, "✅", "Pra imprimir",
          "O checklist de quem vai configurar e a cola de geladeira de quem vai usar.",
          ["Checklist da visita de configuração", "Cola de geladeira"])

CHECK = [
    "Letra e ícones grandes; tela apaga em 2 minutos",
    "Tela inicial com no máximo 6 aplicativos",
    "Favoritos com foto e nomes do jeito que a pessoa fala",
    "Contatos de emergência e informações médicas cadastrados",
    "SOS de emergência ativado e explicado",
    "Chamada de vídeo treinada (fazer e atender, 3 vezes)",
    "WhatsApp: confirmação em duas etapas com PIN anotado",
    "WhatsApp: foto do perfil só pros contatos",
    "WhatsApp: silenciar ligações desconhecidas e grupos barulhentos",
    "Banco: limite de Pix (principalmente o noturno) reduzido",
    "Palavra-senha da família combinada",
    "Bloqueio de tela e atualizações automáticas ligados",
    "Papel guardado com e-mail, senha do e-mail e PIN do WhatsApp",
    "Casa inteligente: morador como dono da conta, compras por voz desligadas",
    "Fechadura: chave física ou código, chave reserva com alguém de confiança",
    "Cola de comandos e cola de geladeira impressas e testadas",
]
add("""
<span class="kicker">Pra quem vai configurar</span>
<h2 class="titulo-pagina">Checklist da <span class="marca">visita</span></h2>
<p class="lead">Não precisa ser tudo num dia. Marque o que já foi feito e combine a próxima visita.</p>
<ul class="checklist">""" + "".join(f"<li><span class=\"box\"></span>{x}</li>" for x in CHECK) + """</ul>
""", sumario="Checklist da visita")

add("""
<div class="geladeira">
<div class="gtopo">📌 COLA DE GELADEIRA</div>
<div class="gbloco"><h3>Emergência</h3>
<p class="gnum">🚑 192 SAMU &nbsp;&nbsp; 🚒 193 Bombeiros &nbsp;&nbsp; 🚓 190 Polícia</p></div>
<div class="gbloco"><h3>Família (quem ajudar com o celular e a casa)</h3>
<p class="glinha">Nome: ______________________ Telefone: ______________________</p>
<p class="glinha">Nome: ______________________ Telefone: ______________________</p></div>
<div class="gbloco"><h3>Banco (número atrás do cartão)</h3>
<p class="glinha">______________________________________________</p></div>
<div class="gbloco alerta-g"><h3>🛑 Pediram senha, código, Pix ou pra instalar algo?</h3>
<p><b>DESLIGUE.</b> Ligue você pro número que já tinha. Na dúvida, chame a família.<br>Mensagem pedindo dinheiro? Pergunte: <b>"qual é a nossa palavra?"</b></p></div>
<div class="gbloco"><h3>📞 Chamada de vídeo</h3>
<p>WhatsApp → conversa da pessoa → câmera lá em cima → botão vermelho pra desligar.</p></div>
<div class="gbloco"><h3>💡 A casa travou?</h3>
<p>Desligar o modo automático: "__________________________________"<br>Chave reserva com: ______________________</p></div>
</div>
""", classe="geladeira-pg", sumario="Cola de geladeira")

add(f"""
<span class="kicker">Fim</span>
<div class="grande">Agora é com vocês. 📱</div>
<div class="cartao">
<p>Escolha <b>uma coisa deste guia pra fazer nesta semana</b>. A chamada de vídeo é um ótimo começo. Na visita seguinte, as proteções contra golpe. Aos poucos, a tecnologia deixa de dar medo e começa a dar autonomia.</p>
<p>E lembre do Seu Osvaldo: no fim da história, quem precisou de tutorial foi o neto. Com paciência, quem está aprendendo hoje pode virar o especialista da família.</p>
<p style="margin:0">Conta pra gente lá no canal <b>{CANAL}</b> como foi. Se a história da sua família render, quem sabe ela não vira vídeo? 😅</p>
</div>
<div class="legal">
© 2026 {CANAL}. Todos os direitos reservados. Este e-book é de uso pessoal: não é permitido revender, compartilhar ou distribuir o arquivo, no todo ou em parte.<br>
Os caminhos de menus mudam conforme o modelo do aparelho e as atualizações; use-os como referência. As orientações sobre golpes são gerais e não substituem o atendimento do seu banco, da polícia ou de um profissional. Alexa, Google, WhatsApp, Android e iPhone são marcas de seus respectivos donos; este guia não é afiliado a elas.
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
