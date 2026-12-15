"""Cadastra um infoproduto na PerfectPay pela API (chave ppk_ do dono).

  python3 automacao/produtos/perfectpay.py opcoes                 # formatos, categorias, limites
  python3 automacao/produtos/perfectpay.py cadastrar <slug>       # cria/atualiza produto, imagem, plano e PDF
  python3 automacao/produtos/perfectpay.py status [<slug>]        # status de análise e link de venda

Lê `produtos/<slug>/produto.json` e grava os códigos em `produtos/<slug>/perfectpay.json`
(só códigos e links públicos; nenhum segredo). Cada etapa usa uma Idempotency-Key fixa,
então rodar de novo não duplica nada.

A chave fica salva como segredo de rede do ambiente (host app.perfectpay.com.br): o proxy a injeta.
E-mail e telefone de suporte vêm de `automacao/produtos/suporte.json` (fora do git) ou das
variáveis PP_SUPPORT_EMAIL / PP_SUPPORT_PHONE.

O que a API NÃO faz (fica no painel da PerfectPay): enviar o produto para análise, aprovar,
configurar afiliados, frete e saque. O produto nasce "em configuração" (status 6).
"""
import json
import os
import sys
import unicodedata
import urllib.error
import urllib.request
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = "https://app.perfectpay.com.br/api/v1"
KEY = os.environ.get("PERFECTPAY_API_KEY", "ppk_placeholder")  # o proxy troca pelo valor real
STATUS = {1: "aprovado", 2: "rejeitado", 3: "em análise", 4: "removido", 5: "bloqueado",
          6: "em configuração (falta enviar para análise no painel)", 7: "pré-análise"}


class PPError(RuntimeError):
    pass


def req(method, path, body=None, idem=None, files=None, fields=None):
    headers = {"Authorization": f"Bearer {KEY}", "Accept": "application/json",
               "User-Agent": "stickman-factory/1.0"}
    data = None
    if files is not None:
        boundary = "----sf" + uuid.uuid4().hex
        parts = []
        for k, v in (fields or {}).items():
            parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
        for k, (fname, content, ctype) in files.items():
            parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"; filename="{fname}"\r\n'
                         f'Content-Type: {ctype}\r\n\r\n'.encode() + content + b"\r\n")
        parts.append(f"--{boundary}--\r\n".encode())
        data = b"".join(parts)
        headers["Content-Type"] = f"multipart/form-data; boundary={boundary}"
    elif body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    if idem:
        headers["Idempotency-Key"] = idem
    r = urllib.request.Request(BASE + path, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(r, timeout=120) as resp:
            return json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as e:
        raise PPError(f"{method} {path} -> HTTP {e.code}: {e.read()[:1200].decode(errors='replace')}") from None


def norm(s):
    return unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()


def escolher(lista, termos, rotulo):
    """Acha o id em uma lista de opções ({id, name} ou parecido) pelo primeiro termo que bater."""
    itens = []
    for it in lista if isinstance(lista, list) else [{"id": k, "name": v} for k, v in lista.items()]:
        if isinstance(it, dict):
            iid = it.get("id", it.get("value"))
            nome = it.get("name") or it.get("label") or it.get("description") or ""
            itens.append((iid, nome))
    for t in termos:
        for iid, nome in itens:
            if norm(t) in norm(nome):
                return int(iid), nome
    raise PPError(f"nenhum {rotulo} bate com {termos}. Opções: {itens}")


def suporte():
    f = Path(__file__).parent / "suporte.json"
    d = json.loads(f.read_text()) if f.exists() else {}
    email = os.environ.get("PP_SUPPORT_EMAIL") or d.get("email")
    fone = os.environ.get("PP_SUPPORT_PHONE") or d.get("telefone")
    if not email or not fone:
        raise PPError("faltam e-mail/telefone de suporte (automacao/produtos/suporte.json ou PP_SUPPORT_*)")
    return email, fone


def carregar(slug):
    d = ROOT / "produtos" / slug
    prod = json.loads((d / "produto.json").read_text())
    est_f = d / "perfectpay.json"
    est = json.loads(est_f.read_text()) if est_f.exists() else {}
    return d, prod, est, est_f


def salvar(est_f, est):
    est_f.write_text(json.dumps(est, ensure_ascii=False, indent=1) + "\n")


def cadastrar(slug):
    d, prod, est, est_f = carregar(slug)
    email, fone = suporte()
    opts = req("GET", "/products/options")["data"]
    if "produto" not in est:
        fmt, fmt_nome = escolher(opts.get("product_formats", []), prod["formato_busca"], "formato")
        cat, cat_nome = escolher(opts.get("product_categories", []), prod["categoria_busca"], "categoria")
        body = {"name": prod["nome"][:255], "description": prod["descricao"][:1000],
                "product_format_id": fmt, "product_category_id": cat,
                "guarantee": prod.get("garantia_dias", 7),
                "support_email": email, "support_phone": fone, "url_sell": prod["url_venda"]}
        r = req("POST", "/products", body, idem=f"sf-{slug}-produto-v1")["data"]
        est["produto"] = {"code": r.get("product_code") or r.get("code"), "formato": fmt_nome, "categoria": cat_nome}
        salvar(est_f, est)
        print("✓ produto criado:", est["produto"])
    pc = est["produto"]["code"]
    if "imagem" not in est and prod.get("imagem"):
        img = d / prod["imagem"]
        req("POST", f"/products/{pc}/media", idem=f"sf-{slug}-imagem-v1", fields={"slot": "image_path"},
            files={"file": (img.name, img.read_bytes(), "image/png")})
        est["imagem"] = img.name
        salvar(est_f, est)
        print("✓ imagem enviada")
    if "plano" not in est:
        body = {"name": prod.get("plano_nome", prod["nome"])[:150], "price": float(prod["preco"]), "charge_type_enum": 1}
        if prod.get("mensagem_email"):
            body["message_mail"] = prod["mensagem_email"]
        r = req("POST", f"/products/{pc}/plans", body, idem=f"sf-{slug}-plano-v1")["data"]
        est["plano"] = {"code": r.get("code"), "preco": prod["preco"]}
        salvar(est_f, est)
        print("✓ plano criado:", est["plano"])
    pl = est["plano"]["code"]
    if "arquivo" not in est:
        f = d / prod["arquivo"]
        r = req("POST", f"/products/{pc}/plans/{pl}/files", idem=f"sf-{slug}-arquivo-v1",
                fields={"title": prod.get("arquivo_titulo", prod["nome"])[:50],
                        "description": prod.get("arquivo_descricao", "")[:255]},
                files={"file": (f.name, f.read_bytes(), "application/pdf")})["data"]
        est["arquivo"] = {"code": r.get("code"), "nome": f.name, "bytes": r.get("file_size")}
        salvar(est_f, est)
        print("✓ PDF entregável enviado")
    return atualizar_status(slug)


def atualizar_status(slug):
    d, prod, est, est_f = carregar(slug)
    if "produto" not in est:
        return est
    pc = est["produto"]["code"]
    p = req("GET", f"/products/{pc}")["data"]
    est["status"] = STATUS.get(p.get("status"), p.get("status"))
    lk = req("GET", f"/products/{pc}/links")
    est["links_bloqueados"] = bool(lk.get("sales_links_blocked"))
    if lk.get("reason"):
        est["motivo_bloqueio"] = lk["reason"]
    pl = est.get("plano", {}).get("code")
    link = next((x["url"] for x in lk.get("data", []) if x.get("plan_code") == pl), None)
    link = link or next((x["url"] for x in lk.get("data", []) if x.get("url")), None)
    if link:
        est["checkout"] = link
    salvar(est_f, est)
    return est


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "opcoes":
        print(json.dumps(req("GET", "/products/options")["data"], ensure_ascii=False, indent=1)[:6000])
    elif cmd == "cadastrar":
        print(json.dumps(cadastrar(sys.argv[2]), ensure_ascii=False, indent=1))
    elif cmd == "status":
        slugs = sys.argv[2:] or [p.parent.name for p in (ROOT / "produtos").glob("*/produto.json")]
        for s in slugs:
            e = atualizar_status(s)
            print(f"{s}: {e.get('status', 'não cadastrado')}  checkout={e.get('checkout', '-')}"
                  + ("  [links bloqueados: " + e.get("motivo_bloqueio", "") + "]" if e.get("links_bloqueados") else ""))
    else:
        sys.exit(__doc__)
