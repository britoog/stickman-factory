"""Gera e publica o site do canal no GitHub Pages (branch `site`):

  /                      central de links: todos os produtos, do mais novo ao mais antigo
                         (é o link que o ManyChat manda no direct)
  /produtos/<slug>/      página de vendas de cada produto (é o `url_sell` da PerfectPay)

  python3 automacao/produtos/site.py            # gera em _site/ e publica
  python3 automacao/produtos/site.py --local    # só gera em _site/ (para conferir)

O botão de compra usa o link de checkout de `produtos/<slug>/perfectpay.json`; enquanto o
produto não estiver aprovado na PerfectPay, o botão aparece como "Em breve".
"""
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "_site"
BASE_URL = "https://britoog.github.io/stickman-factory/"
CANAL = "Era Pra Ser Simples"
NAVY, YELLOW, PINK, CREAM, INK = "#26346B", "#FFD64A", "#FF5D8F", "#FBF7EC", "#221C24"

CSS = f"""
*{{box-sizing:border-box}}body{{margin:0;font-family:Inter,system-ui,-apple-system,Segoe UI,Roboto,sans-serif;
background:{CREAM};color:{INK};line-height:1.6}}a{{color:{NAVY}}}
.top{{background:{NAVY};color:#fff;text-align:center;padding:28px 16px 22px}}
.top img{{width:96px;height:96px;border-radius:50%;border:4px solid #fff}}
.top h1{{margin:10px 0 4px;font-size:26px;letter-spacing:.5px}}.top p{{margin:0;opacity:.85}}
.wrap{{max-width:720px;margin:0 auto;padding:20px 18px 60px}}
.card{{background:#fff;border-radius:18px;box-shadow:0 6px 0 rgba(0,0,0,.08);margin:18px 0;overflow:hidden;
border:2px solid {INK}}}.card img{{width:100%;display:block;background:{NAVY}}}
.card .in{{padding:16px 18px 20px}}.tag{{display:inline-block;background:{PINK};color:#fff;font-weight:800;
border-radius:8px;padding:2px 10px;font-size:13px;margin-right:6px}}.serie{{font-size:14px;opacity:.7}}
.btn{{display:block;text-align:center;background:{YELLOW};color:{INK};font-weight:900;font-size:19px;
text-decoration:none;padding:16px;border-radius:14px;border:3px solid {INK};box-shadow:0 5px 0 {INK};margin:18px 0}}
.btn.off{{background:#ddd;color:#666;border-color:#999;box-shadow:0 5px 0 #999;pointer-events:none}}
.sales h1{{font-size:30px;line-height:1.2}}.sales h2{{margin-top:34px;color:{NAVY}}}.sales hr{{border:0;border-top:2px dashed #ccc;margin:30px 0}}
.hero{{width:100%;border-radius:18px;border:2px solid {INK};margin:10px 0}}
.foot{{font-size:13px;opacity:.75;text-align:center;margin-top:40px}}
"""


def page(title, body, desc=""):
    return f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}"><meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}"><link rel="icon" href="/stickman-factory/avatar.png">
<style>{CSS}</style></head><body>{body}</body></html>"""


def suporte_email():
    import os
    f = Path(__file__).parent / "suporte.json"
    return (json.loads(f.read_text()).get("email") if f.exists() else None) or os.environ.get("PP_SUPPORT_EMAIL")


def produtos():
    out = []
    for pj in (ROOT / "produtos").glob("*/produto.json"):
        p = json.loads(pj.read_text())
        p["slug"] = pj.parent.name
        p["dir"] = pj.parent
        st = pj.parent / "perfectpay.json"
        p["pp"] = json.loads(st.read_text()) if st.exists() else {}
        out.append(p)
    return sorted(out, key=lambda p: p.get("criado_em", ""), reverse=True)


def checkout(p):
    pp = p["pp"]
    return pp.get("checkout") if pp.get("status") in ("aprovado", "pré-análise") and not pp.get("links_bloqueados") else None


def botao(p, texto):
    link = checkout(p)
    if link:
        return f'<a class="btn" href="{html.escape(link)}">{html.escape(texto)} →</a>'
    return '<span class="btn off">Em breve: as vendas abrem em poucos dias</span>'


def rodape():
    em = suporte_email()
    sup = f' · Suporte: <a href="mailto:{em}">{em}</a>' if em else ""
    return (f'<p class="foot">© 2026 {CANAL}{sup}<br>Pagamento processado pela PerfectPay. '
            'Os personagens e as histórias da série são ficção animada.</p>')


def build():
    shutil.rmtree(OUT, ignore_errors=True)
    (OUT / "produtos").mkdir(parents=True)
    shutil.copy(ROOT / "branding" / "avatar.png", OUT / "avatar.png")
    (OUT / ".nojekyll").write_text("")
    ps = produtos()
    cards = []
    for p in ps:
        d = OUT / "produtos" / p["slug"]
        d.mkdir(parents=True)
        img = p.get("imagem_site") or p.get("imagem")
        if img:
            shutil.copy(p["dir"] / img, d / img)
        md = (p["dir"] / p.get("pagina", "pagina.md")).read_text()
        preco = f"R$ {p['preco']:.2f}".replace(".", ",")
        md = md.replace("{{PRECO}}", preco)
        botoes = {}

        def sub(m):
            k = f"BTNPLACEHOLDER{len(botoes)}"
            botoes[k] = botao(p, m.group(1))
            return k
        md = re.sub(r"\{\{BOTAO:(.*?)\}\}", sub, md)
        corpo = markdown.markdown(md)
        for k, v in botoes.items():
            corpo = corpo.replace(f"<p>{k}</p>", v).replace(k, v)
        hero = f'<img class="hero" src="{img}" alt="{html.escape(p["nome_curto"])}">' if img else ""
        top = (f'<div class="top"><a href="../../"><img src="../../avatar.png" alt="{CANAL}"></a>'
               f'<h1>{CANAL}</h1><p>da série “{html.escape(p.get("serie", ""))}”</p></div>')
        (d / "index.html").write_text(page(p["nome"], top + f'<div class="wrap sales">{hero}{corpo}{botao(p, "Quero agora")}'
                                           f'{rodape()}</div>', p.get("chamada", "")))
        tags = "".join(f'<span class="tag">{html.escape(w)}</span>' for w in p.get("palavras", []))
        cards.append(f'<div class="card"><a href="produtos/{p["slug"]}/"><img src="produtos/{p["slug"]}/{img}" alt=""></a>'
                     f'<div class="in">{tags}<span class="serie">da série “{html.escape(p.get("serie", ""))}”</span>'
                     f'<h2>{html.escape(p["nome_curto"])}</h2><p>{html.escape(p.get("chamada", ""))}</p>'
                     f'<a class="btn" href="produtos/{p["slug"]}/">Ver o {html.escape(p["nome_curto"])}</a></div></div>')
    top = (f'<div class="top"><img src="avatar.png" alt="{CANAL}"><h1>{CANAL}</h1>'
           '<p>Comentou no vídeo? O link que você pediu está aqui 👇</p></div>')
    vazio = "" if cards else "<p>Nenhum material disponível ainda. Volta amanhã!</p>"
    (OUT / "index.html").write_text(page(f"{CANAL}: links das histórias",
                                         top + f'<div class="wrap">{"".join(cards)}{vazio}{rodape()}</div>',
                                         "Os links que aparecem nos vídeos do Era Pra Ser Simples."))
    print(f"site gerado em {OUT} ({len(ps)} produto(s))")


def publicar():
    remoto = subprocess.run(["git", "config", "--get", "remote.origin.url"], cwd=ROOT,
                            capture_output=True, text=True).stdout.strip()
    cache = Path.home() / ".cache" / "sf-site"
    shutil.rmtree(cache, ignore_errors=True)
    shutil.copytree(OUT, cache)

    def git(*a):
        subprocess.run(["git", *a], cwd=cache, check=True, capture_output=True)
    git("init", "-q")
    git("checkout", "-q", "-b", "site")
    git("add", "-A")
    git("-c", "user.name=stickman-factory", "-c", "user.email=bot@users.noreply.github.com",
        "commit", "-q", "-m", "Atualiza site")
    git("push", "-q", "-f", remoto, "site:site")
    print("publicado no branch `site`:", BASE_URL)


if __name__ == "__main__":
    build()
    if "--local" not in sys.argv:
        publicar()
