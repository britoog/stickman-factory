"""YouTube agendado à mão no YouTube Studio (o plano Free do Buffer não publica mais no YouTube).

A nuvem continua produzindo os vídeos em inglês e deixando-os no branch `midia`; a sessão do PC
(com navegador) agenda no YouTube Studio e marca aqui o que já foi agendado.

  python automacao/postagem/youtube_manual.py lista [N]    # próximos N vídeos a agendar (padrão 7)
  python automacao/postagem/youtube_manual.py baixar [N]   # baixa esses vídeos em youtube_upload/
  python automacao/postagem/youtube_manual.py marcar <serie> <parte> <due_at>
        # registra em fila.json que a parte foi agendada no Studio e APAGA o vídeo baixado (libera espaço)
  python automacao/postagem/youtube_manual.py limpar       # apaga de youtube_upload/ tudo que já foi agendado

Depois de marcar: git add automacao/postagem/fila.json && git commit && git push.
No Windows, o fuso precisa do pacote tzdata (pip install tzdata).
"""
import datetime as dt
import json
import sys
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).parent))
import agendar  # noqa: E402
import hospedagem  # noqa: E402

PASTA = agendar.ROOT / "youtube_upload"
BRT = ZoneInfo("America/Sao_Paulo")
NY = ZoneInfo("America/New_York")


def proximos(n=7):
    plano = [i for i in agendar.planejar() if i["plataforma"] == "youtube"]
    return plano[:n]


def arquivo(item):
    return PASTA / hospedagem.nome(item["serie"], item["parte"])


def lista(n=7):
    itens = proximos(n)
    if not itens:
        print("Nada pendente no YouTube.")
        return itens
    for k, i in enumerate(itens, 1):
        t = dt.datetime.fromisoformat(i["due_at"].replace("Z", "+00:00"))
        leg = i["legenda"]
        print(f"=== {k}. {i['serie']} parte {i['parte']}")
        print(f"agendar para: {t.astimezone(BRT):%d/%m/%Y %H:%M} (Brasília) = {t.astimezone(NY):%d/%m %H:%M} (Nova York)")
        print(f"due_at: {i['due_at']}")
        print(f"vídeo: {hospedagem.url(i['serie'], i['parte'])}")
        print(f"arquivo local: {arquivo(i)}")
        print(f"TÍTULO: {leg['title']}")
        print("DESCRIÇÃO:\n" + leg["text"])
        print(f"marcar: python automacao/postagem/youtube_manual.py marcar {i['serie']} {i['parte']} {i['due_at']}\n")
    return itens


def baixar(n=7):
    PASTA.mkdir(exist_ok=True)
    for i in proximos(n):
        destino = arquivo(i)
        if destino.exists() and destino.stat().st_size > 100_000:
            print(f"já baixado: {destino.name}")
            continue
        url = hospedagem.url(i["serie"], i["parte"])
        try:
            urllib.request.urlretrieve(url, destino)
            print(f"baixado: {destino.name} ({destino.stat().st_size // 1024} KB)")
        except Exception as e:
            print(f"! {destino.name}: não baixou ({e}). O vídeo não está no branch midia; avise a rotina da nuvem.")


def marcar(serie, parte, due_at):
    parte = int(parte)
    fila = agendar.carregar_fila()
    if any(p["serie"] == serie and p["parte"] == parte and p["plataforma"] == "youtube" for p in fila["posts"]):
        print("já estava marcado")
        return
    pend = {(s, p) for s, p, pl, _ in agendar.pendentes() if pl == "youtube"}
    if (serie, parte) not in pend:
        sys.exit(f"{serie} parte {parte} não está pendente no YouTube (confira o nome e a parte na lista)")
    dt.datetime.fromisoformat(due_at.replace("Z", "+00:00"))
    fila["posts"].append({"serie": serie, "parte": parte, "plataforma": "youtube", "due_at": due_at,
                          "manual": True, "video": hospedagem.url(serie, parte)})
    agendar.salvar_fila(fila)
    print(f"✓ marcado: youtube {serie} parte {parte} em {due_at}")
    apagar(PASTA / hospedagem.nome(serie, parte))


def apagar(f):
    if f.exists():
        mb = f.stat().st_size / 1e6
        f.unlink()
        print(f"🗑 apagado do computador: {f.name} ({mb:.0f} MB)")


def limpar():
    """Apaga os vídeos já agendados (marcados em fila.json) e restos de download incompleto."""
    if not PASTA.exists():
        print("youtube_upload/ não existe: nada a limpar")
        return
    feitos = {hospedagem.nome(p["serie"], p["parte"]) for p in agendar.carregar_fila()["posts"]
              if p["plataforma"] == "youtube"}
    n = 0
    for f in PASTA.iterdir():
        if f.is_file() and (f.name in feitos or f.stat().st_size < 100_000):
            apagar(f)
            n += 1
    print(f"limpeza: {n} arquivo(s) apagado(s); ficaram {sum(1 for f in PASTA.iterdir() if f.is_file())}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "lista"
    if cmd == "lista":
        lista(int(sys.argv[2]) if len(sys.argv) > 2 else 7)
    elif cmd == "baixar":
        baixar(int(sys.argv[2]) if len(sys.argv) > 2 else 7)
    elif cmd == "limpar":
        limpar()
    elif cmd == "marcar" and len(sys.argv) == 5:
        marcar(*sys.argv[2:5])
    else:
        print(__doc__)
