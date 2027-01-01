"""Agenda no Buffer as partes já renderizadas, sem passar do limite da fila.

  python3 agendar.py            # simula (não chama o Buffer) e mostra o plano
  python3 agendar.py --enviar   # sobe os vídeos e agenda de verdade
  python3 agendar.py --status   # mostra a fila salva

Regras:
- cada série em `ordem_series` (config.json) tem `series/<serie>/posts.json`
  com as legendas e as plataformas (`targets`);
- partes da mesma série saem em ordem, com no mínimo
  `intervalo_min_entre_partes_horas` entre uma e outra (o vídeo diz "parte 2 amanhã");
- cada canal usa os horários fixos dele e nunca passa de `limite_fila_por_canal`
  posts agendados no futuro (o plano grátis do Buffer aceita 10);
- o que foi agendado fica em `fila.json` (commitado), então a próxima execução continua de onde parou;
- um canal com `"variante"` em config.json (o TikTok usa "tiktok") recebe `partN_v2_<variante>.mp4`,
  gerado com `factory2.py ... --platform <variante>`.
"""
import datetime as dt
import json
import sys
import time
from pathlib import Path
from zoneinfo import ZoneInfo

AQUI = Path(__file__).parent
ROOT = AQUI.parents[1]
CFG = json.loads((AQUI / "config.json").read_text(encoding="utf-8"))
FILA = AQUI / "fila.json"
UTC = dt.timezone.utc


def carregar_fila():
    return json.loads(FILA.read_text(encoding="utf-8")) if FILA.exists() else {"posts": []}


def salvar_fila(f):
    f["posts"].sort(key=lambda p: p["due_at"])
    FILA.write_text(json.dumps(f, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def pendentes():
    """Todos os (série, parte, plataforma) que ainda precisam ser postados, em ordem."""
    feitos = {(p["serie"], p["parte"], p["plataforma"]) for p in carregar_fila()["posts"]}
    out = []
    for serie in CFG["ordem_series"]:
        pj = ROOT / "series" / serie / "posts.json"
        if not pj.exists():
            print(f"! {serie}: sem posts.json, pulando")
            continue
        posts = json.loads(pj.read_text(encoding="utf-8"))
        for parte in sorted(posts["parts"], key=int):
            for plat in posts["targets"]:
                if (serie, int(parte), plat) not in feitos:
                    out.append((serie, int(parte), plat, posts["parts"][parte][plat]))
    return out


def proximos_horarios(plat, depois_de):
    c = CFG["canais"][plat]
    tz = ZoneInfo(c["fuso"])
    dia = depois_de.astimezone(tz).date()
    while True:
        for h in c["horarios"]:
            hh, mm = map(int, h.split(":"))
            t = dt.datetime(dia.year, dia.month, dia.day, hh, mm, tzinfo=tz)
            if t > depois_de:
                yield t.astimezone(UTC)
        dia += dt.timedelta(days=1)


def planejar(agora=None):
    agora = agora or dt.datetime.now(UTC)
    fila = carregar_fila()
    usados = {(p["plataforma"], p["due_at"]) for p in fila["posts"]}
    # (plataforma, "utc"/"local", data) -> posts. O Buffer limita o YouTube a 1 por dia e já recusou posts
    # pelas duas contagens (dia em UTC e dia no fuso local), então o limite vale para ambas.
    por_dia = {}
    def dias(plat, iso):
        t = dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))
        return [(plat, "utc", t.astimezone(UTC).date()),
                (plat, "local", t.astimezone(ZoneInfo(CFG["canais"][plat]["fuso"])).date())]
    def contar(plat, iso):
        for k in dias(plat, iso):
            por_dia[k] = por_dia.get(k, 0) + 1
    for p in fila["posts"]:
        contar(p["plataforma"], p["due_at"])
    ultimo = {}  # (serie, plataforma) -> due_at da última parte
    for p in fila["posts"]:
        k = (p["serie"], p["plataforma"])
        ultimo[k] = max(ultimo.get(k, ""), p["due_at"])
    no_futuro = {}
    for p in fila["posts"]:
        if dt.datetime.fromisoformat(p["due_at"]) > agora:
            no_futuro[p["plataforma"]] = no_futuro.get(p["plataforma"], 0) + 1

    gap = dt.timedelta(hours=CFG["intervalo_min_entre_partes_horas"])
    minimo = agora + dt.timedelta(hours=CFG["antecedencia_min_horas"])
    plano, bloqueadas = [], set()
    for serie, parte, plat, legenda in pendentes():
        if (serie, plat) in bloqueadas:
            continue  # uma parte anterior não coube: não pula na frente dela
        if no_futuro.get(plat, 0) >= CFG["limite_fila_por_canal"]:
            bloqueadas.add((serie, plat))
            continue
        desde = minimo
        if (serie, plat) in ultimo:
            desde = max(desde, dt.datetime.fromisoformat(ultimo[(serie, plat)]) + gap)
        for t in proximos_horarios(plat, desde):
            iso = t.isoformat().replace("+00:00", "Z")
            cap = CFG["canais"][plat].get("max_por_dia", 99)
            if (plat, iso) not in usados and all(por_dia.get(k, 0) < cap for k in dias(plat, iso)):
                break
        usados.add((plat, iso))
        contar(plat, iso)
        ultimo[(serie, plat)] = iso
        no_futuro[plat] = no_futuro.get(plat, 0) + 1
        plano.append({"serie": serie, "parte": parte, "plataforma": plat,
                      "due_at": iso, "legenda": legenda})
    return plano


def variante(plat):
    return CFG["canais"][plat].get("variante", "")


def video_local(serie, parte, var=""):
    f = ROOT / "series" / serie / "out" / f"part{parte}_v2{'_' + var if var else ''}.mp4"
    return f if f.exists() else None


def hospedar(plano, agora=None):
    """Mantém no branch de mídia os vídeos ainda não postados e os postados há menos de 3 dias."""
    import hospedagem
    agora = agora or dt.datetime.now(UTC)
    precisa = {(s, p, variante(pl)) for s, p, pl, _ in pendentes()}
    # posts já agendados guardam a variante com que foram enviados (os antigos não têm: vídeo padrão)
    precisa |= {(p["serie"], p["parte"], p.get("variante", "")) for p in carregar_fila()["posts"]
                if dt.datetime.fromisoformat(p["due_at"]) > agora - dt.timedelta(days=3)}
    disp = hospedagem.sincronizar({k: video_local(*k) for k in sorted(precisa)})
    falta = sorted({(i["serie"], i["parte"], variante(i["plataforma"])) for i in plano} - disp)
    for s, p, v in falta:
        extra = f" (versão {v}: factory2.py series/{s} {p} --platform {v})" if v else ""
        print(f"! {s} parte {p}{extra}: vídeo não renderizado nesta máquina nem publicado antes")
    return disp


def criar_com_espera(buffer, inp, esperas=(20, 40, 60, 90)):
    """Logo depois do push no branch `midia`, o Buffer pode ainda não conseguir ler o vídeo.
    Só esse erro é repetido (o post não foi criado); qualquer outro para a execução."""
    for espera in (*esperas, None):
        try:
            return buffer.criar_post(inp)
        except buffer.BufferError as e:
            if espera is None or "could not be read" not in str(e):
                raise
            print(f"  vídeo ainda não legível pelo Buffer; nova tentativa em {espera}s", flush=True)
            time.sleep(espera)


def enviar(plano):
    import buffer
    import hospedagem
    disp = hospedar(plano)
    fila = carregar_fila()
    fora = set()  # canais que o plano do Buffer não publica sozinho: ficam pendentes, os outros seguem
    for item in plano:
        if item["plataforma"] in fora:
            continue
        plat, c = item["plataforma"], CFG["canais"][item["plataforma"]]
        if c.get("manual"):
            continue  # agendado à mão (youtube_manual.py); o vídeo fica no branch midia esperando
        if not c["channel_id"]:
            print(f"! {plat}: channel_id vazio em config.json (rode `python3 buffer.py canais`)")
            continue
        var = variante(plat)
        if (item["serie"], item["parte"], var) not in disp:
            continue
        url = hospedagem.url(item["serie"], item["parte"], var)
        leg = item["legenda"]
        texto, titulo = (leg["text"], leg["title"]) if isinstance(leg, dict) else (leg, None)
        inp = buffer.montar_input(plat, c, texto, url, item["due_at"], titulo)
        try:
            post = criar_com_espera(buffer, inp)
        except buffer.BufferError as e:
            if "Automatic publishing" not in str(e):
                raise
            print(f"! {plat}: não agendado, continua pendente. {e}")
            fora.add(plat)
            continue
        fila["posts"].append({k: item[k] for k in ("serie", "parte", "plataforma", "due_at")}
                             | {"buffer_id": post["id"], "video": url} | ({"variante": var} if var else {}))
        salvar_fila(fila)  # salva a cada post: se cair no meio, não duplica
        print(f"✓ {plat:<9} {item['due_at']}  {item['serie']} parte {item['parte']}")


def reciclar_erros(dias=14, agora=None):
    """Posts que o Buffer não conseguiu publicar (status error, ex.: limite diário do YouTube) voltam
    a ficar pendentes: saem de fila.json e o próximo planejamento agenda de novo."""
    import buffer
    agora = agora or dt.datetime.now(UTC)
    fila = carregar_fila()
    manter, voltam = [], []
    for p in fila["posts"]:
        due = dt.datetime.fromisoformat(p["due_at"].replace("Z", "+00:00"))
        if agora - dt.timedelta(days=dias) < due < agora and p.get("buffer_id"):
            try:
                r = buffer.gql("query($id:PostId!){post(input:{id:$id}){status error{message}}}",
                               {"id": p["buffer_id"]})["post"]
            except Exception:
                r = None
            if r and r.get("status") == "error":
                voltam.append((p, (r.get("error") or {}).get("message", "")))
                continue
        manter.append(p)
    if voltam:
        fila["posts"] = manter
        salvar_fila(fila)
    for p, msg in voltam:
        print(f"↺ {p['plataforma']:<9} {p['serie']} parte {p['parte']}: não publicado ({msg[:90]}); volta pra fila")
    return voltam


def mostrar(plano, titulo):
    print(titulo)
    for p in plano:
        tz = ZoneInfo(CFG["canais"][p["plataforma"]]["fuso"])
        local = dt.datetime.fromisoformat(p["due_at"]).astimezone(tz).strftime("%a %d/%m %H:%M")
        print(f"  {p['plataforma']:<9} {local} ({tz.key.split('/')[-1]})  {p['serie']} parte {p['parte']}")
    if not plano:
        print("  (nada)")


if __name__ == "__main__":
    if "--hospedar" in sys.argv:  # só sobe os vídeos (teste)
        print(sorted(hospedar(planejar())))
    elif "--status" in sys.argv:
        mostrar(carregar_fila()["posts"], "Fila salva:")
    elif "--reciclar" in sys.argv:  # só devolve pra fila o que falhou no Buffer
        reciclar_erros()
    elif "--enviar" in sys.argv:
        reciclar_erros()
        enviar(planejar())
    else:
        mostrar(planejar(), "Simulação (nada foi enviado):")
