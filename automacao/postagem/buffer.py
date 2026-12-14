"""Cliente mínimo da API GraphQL do Buffer.

A chave NÃO fica neste repositório: ela é salva como segredo de rede do
ambiente da nuvem, e o proxy a injeta nas chamadas para o host do Buffer.
Fora da nuvem, defina BUFFER_API_KEY no ambiente.

Uso:
  python3 buffer.py canais    # lista os canais conectados (pegue os IDs p/ config.json)
  python3 buffer.py schema    # mostra os campos de CreatePostInput (confere o formato)
"""
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

CFG = json.loads((Path(__file__).parent / "config.json").read_text())
ENDPOINT = os.environ.get("BUFFER_ENDPOINT", CFG["buffer_endpoint"])
# Na nuvem o proxy troca este valor pela chave real.
KEY = os.environ.get("BUFFER_API_KEY", "placeholder")


class BufferError(RuntimeError):
    pass


def gql(query, variables=None):
    body = json.dumps({"query": query, "variables": variables or {}}).encode()
    req = urllib.request.Request(ENDPOINT, data=body, method="POST", headers={
        "Content-Type": "application/json",
        "Authorization": f"Bearer {KEY}",
        "User-Agent": "stickman-factory/1.0",
    })
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            data = json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise BufferError(f"HTTP {e.code}: {e.read()[:500]!r}") from None
    if data.get("errors"):
        raise BufferError(json.dumps(data["errors"], ensure_ascii=False)[:1500])
    return data["data"]


def organizacoes():
    return gql("query { account { organizations { id name } } }")["account"]["organizations"]


def canais():
    out = []
    for org in organizacoes():
        q = """query($id: OrganizationId!) {
                 channels(input: {organizationId: $id}) { id name service }
               }"""
        for c in gql(q, {"id": org["id"]})["channels"]:
            out.append({**c, "organization": org["name"]})
    return out


def tipo(nome):
    q = """query($n: String!) { __type(name: $n) {
             name kind
             inputFields { name type { name kind ofType { name kind ofType { name kind } } } }
             enumValues { name } } }"""
    return gql(q, {"n": nome})["__type"]


def montar_input(plataforma, canal_cfg, texto, video_url, due_at_iso, titulo=None):
    """Monta o CreatePostInput. Campos por rede conferidos com `buffer.py schema`."""
    inp = {
        "channelId": canal_cfg["channel_id"],
        "text": texto,
        "schedulingType": "automatic",
        "mode": "customScheduled",
        "dueAt": due_at_iso,
        "assets": {"videos": [{"url": video_url}]},
    }
    if plataforma == "youtube":
        inp["metadata"] = {"youtube": {
            "title": (titulo or texto)[:100],
            "categoryId": canal_cfg.get("categoria_id", "23"),
            "privacy": canal_cfg.get("privacidade", "public"),
        }}
    elif plataforma == "instagram":
        inp["metadata"] = {"instagram": {"type": "reel", "shouldShareToFeed": True}}
    elif plataforma == "tiktok" and titulo:
        inp["metadata"] = {"tiktok": {"title": titulo[:90]}}
    return inp


CREATE = """mutation($input: CreatePostInput!) {
  createPost(input: $input) {
    __typename
    ... on PostActionSuccess { post { id dueAt } }
    ... on MutationError { message }
  }
}"""


def criar_post(inp):
    r = gql(CREATE, {"input": inp})["createPost"]
    if "post" not in r:
        raise BufferError(f"{r.get('__typename')}: {r.get('message')}")
    return r["post"]


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "canais"
    if cmd == "canais":
        for c in canais():
            print(f"{c['service']:<12} {c['id']}  {c['name']}  ({c['organization']})")
    elif cmd == "schema":
        for n in sys.argv[2:] or ["CreatePostInput"]:
            print(json.dumps(tipo(n), indent=1, ensure_ascii=False))
    else:
        sys.exit(__doc__)
