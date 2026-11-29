#!/usr/bin/env python3
"""Allinea CV/Lessons al corso Moodle (accesso da ospite).

Uso:  python3 sync_moodle.py            scarica il nuovo e i file ricaricati
      python3 sync_moodle.py --dry      mostra solo cosa farebbe
      python3 sync_moodle.py --init     registra nella mappa le risorse gia' presenti (senza scaricare)

Regole di nomenclatura (le stesse usate a mano finora):
- slide (titolo senza "Lab"/"seminar" e senza code/notebook/sample/solutions) -> nuova lezione, Lessons/L<n>.pdf
- "Lab ..." / "seminar ..."                                            -> nuova lezione, Lessons/L<n>/lab/<file>
- "... code" / "notebook" / "sample" / "solutions"                     -> allegato della lezione precedente, Lessons/L<n>/lab/<file>
- uno .zip viene anche estratto accanto, in una cartella col suo nome
- file ricaricato dal docente: la versione vecchia diventa <nome>_vecchia_<data>.<ext>
Mappa persistente: _sito/moodle_map.json (id Moodle -> lezione e percorso).
"""
import html, json, os, re, sys, urllib.request, http.cookiejar, zipfile, datetime
from email.utils import parsedate_to_datetime

COURSE = "https://elearning.di.unipi.it/course/view.php?id=1171"
CV = os.path.expanduser("~/mnt/CV") if os.path.isdir(os.path.expanduser("~/mnt/CV")) else \
     os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LESSONS = os.path.join(CV, "Lessons")
MAP = os.path.join(CV, "_sito", "moodle_map.json")
ATTACH = re.compile(r"\b(code|notebook|sample|solutions?)\b", re.I)
NEWLESSON_LAB = re.compile(r"^\s*(lab|seminar)\b", re.I)

cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.addheaders = [("User-Agent", "Mozilla/5.0 cv-sync")]

def get(url, method="GET"):
    req = urllib.request.Request(url, method=method)
    return op.open(req, timeout=60)

def resources():
    s = get(COURSE).read().decode("utf-8", "ignore")
    out, seen = [], set()
    for m in re.finditer(r'<a[^>]+href="https://elearning\.di\.unipi\.it/mod/(\w+)/view\.php\?id=(\d+)"[^>]*>(.*?)</a>', s, re.S):
        kind, rid, t = m.group(1), m.group(2), m.group(3)
        if kind == "forum" or rid in seen: continue
        seen.add(rid)
        t = html.unescape(" ".join(re.sub("<[^>]+>", " ", t).split()))
        t = re.sub(r"\s+(File|Folder|URL|Page|Cartella)$", "", t)
        out.append((kind, rid, t))
    return out

def head(rid):
    r = get(f"https://elearning.di.unipi.it/mod/resource/view.php?id={rid}&redirect=1", "HEAD")
    cd = r.headers.get("Content-Disposition", "")
    fn = re.search(r'filename="?([^";]+)', cd)
    return r.geturl(), (fn.group(1) if fn else os.path.basename(r.geturl().split("?")[0])), \
           r.headers.get("Last-Modified", ""), int(r.headers.get("Content-Length") or 0)

def lnum(L): return int(L[1:])

def plan(m, res):
    known = m["risorse"]
    last = max([lnum(v["L"]) for v in known.values()] or [0])
    prevL = None
    todo = []
    for kind, rid, title in res:
        if rid in known:
            prevL = known[rid]["L"]; todo.append(("noto", rid, title, known[rid])); continue
        if kind != "resource":
            todo.append(("ignoto", rid, title, {"tipo": kind})); continue
        url, fn, lm, size = head(rid)
        ext = os.path.splitext(fn)[1].lower()
        if ATTACH.search(title) and prevL:
            L = prevL; path = f"{L}/lab/{fn}"
        else:
            last += 1; L = f"L{last}"
            path = f"{L}.pdf" if (ext == ".pdf" and not NEWLESSON_LAB.match(title)) else f"{L}/lab/{fn}"
        prevL = L
        todo.append(("nuovo", rid, title, {"L": L, "titolo": title, "path": path, "url": url,
                                           "last_modified": lm, "size": size}))
    return todo

def stamp(lm):
    try: return parsedate_to_datetime(lm).strftime("%Y-%m-%d")
    except Exception: return datetime.date.today().isoformat()

def download(e):
    dst = os.path.join(LESSONS, e["path"])
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.exists(dst):
        b, x = os.path.splitext(dst)
        old = f"{b}_vecchia_{stamp(e.get('old_lm',''))}{x}"
        if not os.path.exists(old): os.rename(dst, old)
    tmp = dst + ".part"
    with get(e["url"]) as r, open(tmp, "wb") as f:
        while True:
            c = r.read(1 << 20)
            if not c: break
            f.write(c)
    os.rename(tmp, dst)
    if dst.endswith(".zip"):
        root = os.path.splitext(dst)[0]
        with zipfile.ZipFile(dst) as z:
            for n in z.namelist():
                p = os.path.normpath(os.path.join(root, n))
                if not p.startswith(root) or "__MACOSX" in n: continue
                if n.endswith("/"): os.makedirs(p, exist_ok=True); continue
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with z.open(n) as s, open(p, "wb") as d: d.write(s.read())
    return os.path.getsize(dst)

def main():
    dry, init = "--dry" in sys.argv, "--init" in sys.argv
    m = json.load(open(MAP)) if os.path.exists(MAP) else {"risorse": {}}
    res = resources()
    report = {"nuovi": [], "ricaricati": [], "ignorati": [], "invariati": 0}
    for st, rid, title, e in plan(m, res):
        if st == "ignoto": report["ignorati"].append(f"{title} ({e['tipo']}, id {rid})"); continue
        if st == "noto":
            if init or e.get("solo_registrato_senza_data"): report["invariati"] += 1; continue
            url, fn, lm, size = head(rid)
            if lm and lm != e.get("last_modified"):
                report["ricaricati"].append(f"{e['L']} {title} -> Lessons/{e['path']}")
                if not dry:
                    e.update(old_lm=e.get("last_modified", ""), url=url, last_modified=lm)
                    e["size"] = download(e); e.pop("old_lm", None)
            else: report["invariati"] += 1
            continue
        # nuovo
        if init:
            if os.path.exists(os.path.join(LESSONS, e["path"])) or True:
                m["risorse"][rid] = e; report["invariati"] += 1
            continue
        report["nuovi"].append(f"{e['L']} {title} -> Lessons/{e['path']}")
        if not dry:
            e["size"] = download(e); m["risorse"][rid] = e
    if not dry:
        with open(MAP + ".tmp", "w") as f: json.dump(m, f, indent=1, ensure_ascii=False)
        os.replace(MAP + ".tmp", MAP)
    print(json.dumps(report, indent=1, ensure_ascii=False))

if __name__ == "__main__":
    main()
