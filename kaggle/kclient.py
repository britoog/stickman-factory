"""Cliente minimo da API REST do Kaggle (www.kaggle.com). O token e injetado pelo proxy."""
import json, sys, time, urllib.request, urllib.parse

BASE = "https://www.kaggle.com/api/v1"
USER = "britoog"


def call(method, path, body=None, params=None):
    url = BASE + path + ("?" + urllib.parse.urlencode(params) if params else "")
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={"Content-Type": "application/json", "Authorization": "Bearer proxy-injected"})
    for attempt in range(8):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.loads(r.read() or b"{}")
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 7:
                time.sleep(60 * (attempt + 1))
                continue
            raise RuntimeError(f"{e.code} {e.read()[:500]!r}")


def push(slug, source, gpu=True, internet=True, title=None):
    body = {"slug": f"{USER}/{slug}", "newTitle": title or slug, "text": source, "language": "python",
            "kernelType": "script", "isPrivate": True, "enableGpu": gpu, "enableTpu": False,
            "enableInternet": internet, "datasetDataSources": [], "competitionDataSources": [],
            "kernelDataSources": [], "modelDataSources": [], "categoryIds": []}
    if gpu:
        body["machineShape"] = "NvidiaTeslaT4"
    return call("POST", "/kernels/push", body)


def status(slug):
    return call("GET", "/kernels/status", params={"userName": USER, "kernelSlug": slug})


def output(slug):
    return call("GET", "/kernels/output", params={"userName": USER, "kernelSlug": slug})


def wait(slug, every=30, limit=4 * 3600):
    t0 = time.time()
    while time.time() - t0 < limit:
        s = status(slug)
        st = str(s.get("status", "")).lower()
        print(f"[{int(time.time()-t0)}s] {st}", flush=True)
        if any(k in st for k in ("complete", "error", "cancel")):
            return s
        time.sleep(every)
    return s


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "push":
        print(push(sys.argv[2], open(sys.argv[3]).read()))
    elif cmd == "status":
        print(status(sys.argv[2]))
    elif cmd == "wait":
        print(wait(sys.argv[2]))
    elif cmd == "output":
        print(json.dumps(output(sys.argv[2]), indent=1)[:4000])


def download(slug, dest):
    import os, pathlib
    dest = pathlib.Path(dest); dest.mkdir(parents=True, exist_ok=True)
    files, token = [], None
    while True:
        o = call("GET", "/kernels/output", params={"userName": USER, "kernelSlug": slug, **({"pageToken": token} if token else {})})
        files += o.get("files") or []
        token = o.get("nextPageToken")
        if not token:
            break
    got = []
    for f in files:
        url = f.get("url") or f.get("urlNullable")
        name = f.get("fileName") or url.split("?")[0].rsplit("/", 1)[-1]
        p = dest / os.path.basename(name)
        with urllib.request.urlopen(url, timeout=300) as r:
            p.write_bytes(r.read())
        got.append(p)
    return got
