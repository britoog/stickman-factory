"""Hospeda os MP4 num branch só de mídia (`midia`) do repositório público, com
link direto em raw.githubusercontent.com, que o Buffer consegue baixar.

O branch tem sempre UM commit, refeito a cada execução: vídeos já publicados
há mais de alguns dias saem, então o repositório não incha.
(Releases do GitHub seriam o ideal, mas as sessões na nuvem não podem criá-los.)
"""
import json
import shutil
import subprocess
import urllib.request
from pathlib import Path

CFG = json.loads((Path(__file__).parent / "config.json").read_text(encoding="utf-8"))
REPO = CFG["repo"]
BRANCH = "midia"
ROOT = Path(__file__).resolve().parents[2]
CACHE = Path.home() / ".cache" / "sf-midia"


def nome(serie, parte, variante=""):
    """variante: "" (vídeo padrão) ou "tiktok" (CTA 'me segue' no lugar de 'comenta')."""
    return f"{serie}-parte{parte}{'-' + variante if variante else ''}.mp4"


def url(serie, parte, variante=""):
    return f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/{nome(serie, parte, variante)}"


def git(*args, cwd=CACHE):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()[:400]}")
    return r.stdout


def no_ar(serie, parte, variante=""):
    req = urllib.request.Request(url(serie, parte, variante), method="HEAD")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status == 200
    except Exception:
        return False


def sincronizar(necessarios):
    """necessarios: {(serie, parte, variante): Path local ou None}. Deixa no branch exatamente
    esses vídeos (os sem arquivo local são mantidos da versão publicada).
    Devolve o conjunto de (serie, parte, variante) que ficaram disponíveis."""
    remoto = subprocess.run(["git", "config", "--get", "remote.origin.url"], cwd=ROOT,
                            capture_output=True, text=True).stdout.strip()
    shutil.rmtree(CACHE, ignore_errors=True)
    CACHE.mkdir(parents=True)
    git("init", "-q")
    git("remote", "add", "origin", remoto)
    tem_branch = subprocess.run(["git", "fetch", "-q", "--depth", "1", "origin", BRANCH],
                                cwd=CACHE, capture_output=True).returncode == 0
    if not tem_branch and git("ls-remote", "origin", f"refs/heads/{BRANCH}").strip():
        # o branch existe mas o download falhou: seguir daqui apagaria os vídeos que só existem lá
        raise RuntimeError(f"não consegui baixar o branch {BRANCH}; nada foi alterado, tente de novo")
    if tem_branch:
        git("checkout", "-q", "FETCH_HEAD")
    git("checkout", "-q", "--orphan", "novo")

    queridos = {nome(s, p, v) for s, p, v in necessarios}
    for f in CACHE.glob("*.mp4"):
        if f.name not in queridos:
            f.unlink()
    disponiveis = set()
    for (s, p, v), local in necessarios.items():
        destino = CACHE / nome(s, p, v)
        if local and local.exists():
            shutil.copy2(local, destino)
        if destino.exists():
            disponiveis.add((s, p, v))
    (CACHE / "README.md").write_text(
        "Vídeos para postagem automática. Este branch é refeito a cada execução.\n")
    git("add", "-A")
    git("-c", "user.name=stickman-factory", "-c", "user.email=bot@users.noreply.github.com",
        "commit", "-q", "-m", "Atualiza vídeos para postagem")
    git("push", "-q", "-f", "origin", f"novo:{BRANCH}")
    return disponiveis
