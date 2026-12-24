"""Nightly deepening of finished business files. Run from anywhere; the clone is this file's parent folder.
  deepen.py next N WORK          pick N files, copy them to WORK/base and WORK/f, save the desk report's text in WORK/desk, print "SYMBOL slug" lines
  deepen.py added WORK SLUG...   write WORK/added.txt: every passage added or changed in those files
  deepen.py publish WORK SLUG... check, apply map links, mark as deepened, commit, push main and gh-pages
Order: files that lack a block of tools/CONNECTIONS.md (names held first), then files last deepened 90 or more days ago."""
import datetime, difflib, glob, html, json, os, re, shutil, subprocess as sp, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = R + "/tools/deepened.json"
rd = lambda p: open(p, encoding="utf-8", newline="").read()
today = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5, minutes=30)).date()

def g(*a, ok=True):
    r = sp.run(["git", "-C", R, *a], capture_output=True, text=True)
    if ok and r.returncode: sys.exit("git " + a[0] + ": " + r.stderr)
    return r

def desk(s, w):
    """exact text of the desk report the file links to, one block a line, in WORK/desk/<slug>.txt"""
    m = re.search(r'https://niveshak-research-desk[^"#?]+?/studies/[^"/]+/', rd(f"{R}/f/{s}.html"))
    if not m: return print("# no desk link:", s, file=sys.stderr)
    r = sp.run(["curl", "-sSfL", "-m", "60", m.group(0) + "final-report.html"], capture_output=True)
    if r.returncode: return print("# desk report not downloaded:", s, file=sys.stderr)
    t = re.sub(r"(?is)<(script|style|svg)\b.*?</\1>", " ", r.stdout.decode("utf-8", "replace"))
    t = re.sub(r"(?i)</t[dh]>", " | ", t); t = re.sub(r"(?i)</(p|tr|li|h\d|div|section|table)>|<br[^>]*>", "\n", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    open(f"{w}/desk/{s}.txt", "w", encoding="utf-8").write("\n".join(x for x in (re.sub(r"\s+", " ", l).strip() for l in t.split("\n")) if x) + "\n")

def nxt(n, w):
    sym, d, b = (json.loads(rd(x)) for x in (R + "/symbols.json", P, R + "/built.json"))
    held = set(re.findall(r"^[-* ]*([A-Z0-9&]+) \|[^\n|]*\| *H", rd(R + "/wl/WL-Master.md"), re.M))
    ready = [s for s in sym if os.path.exists(f"{R}/f/{s}.html") and not b.get(s, {}).get("wip")]
    sys.path.insert(0, R + "/tools"); from check_file import lacking
    new = sorted((s for s in ready if lacking(rd(f"{R}/f/{s}.html"))), key=lambda s: (sym[s] not in held, d.get(s, "")))
    old = sorted((s for s in ready if s in d and s not in new and (today - datetime.date.fromisoformat(d[s])).days >= 90), key=lambda s: d[s])
    for x in ("base", "f", "out", "desk"): os.makedirs(f"{w}/{x}", exist_ok=True)
    for s in (new + old)[:n]:
        for x in ("base", "f"): shutil.copy(f"{R}/f/{s}.html", f"{w}/{x}/")
        desk(s, w); print(sym[s], s)
    print(f"# {len(new)} lack a block of tools/CONNECTIONS.md, {len(old)} due again", file=sys.stderr)

def lines(p):
    t = re.sub(r"(</(p|tr|li|h\d|div)>)", r"\1\n", rd(p))
    return [x for x in (re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", l))).strip() for l in t.split("\n")) if x]

def added(w, slugs):
    out = []
    for s in slugs:
        a, c = lines(f"{w}/base/{s}.html"), lines(f"{w}/f/{s}.html")
        out += [f"\n#### {s}"] + ["+ " + x for x in c if x not in set(a)] + ["- " + x for x in a if x not in set(c)]
    open(w + "/added.txt", "w", encoding="utf-8").write("\n".join(out)); print(w + "/added.txt", len(out), "lines")

def publish(w, slugs):
    sym = json.loads(rd(R + "/symbols.json")); good = []
    for s in slugs:
        c = sp.run([sys.executable, R + "/tools/check_file.py", f"{w}/f/{s}.html"], capture_output=True, text=True)
        short = len(rd(f"{w}/f/{s}.html")) < 0.97 * len(rd(f"{w}/base/{s}.html"))
        if c.returncode or short: print("HELD", s, "shorter than before" if short else c.stdout)
        else: good.append(s)
    L = []
    for s in good:
        p = f"{w}/out/{sym[s]}.json"
        if os.path.exists(p): e = json.loads(rd(p)); L.append({"symbol": sym[s], "links": e.get("links") or []})
    json.dump(L, open(w + "/links.json", "w"), ensure_ascii=False)
    for _ in range(3):
        g("fetch", "-q", "origin"); g("reset", "-q", "--hard", "origin/main")
        raw = rd(R + "/built.json"); b, d, done = json.loads(raw), json.loads(rd(P)), []
        for s in good:
            if rd(f"{R}/f/{s}.html") != rd(f"{w}/base/{s}.html") or b.get(s, {}).get("wip"):
                print("HELD, changed or claimed by another job:", s); continue
            if rd(f"{w}/f/{s}.html") != rd(f"{w}/base/{s}.html"):
                shutil.copy(f"{w}/f/{s}.html", f"{R}/f/{s}.html")
                b.setdefault(s, {})["built"] = str(today); b[s].setdefault("checked", "")
            d[s] = str(today); done.append(s)
        if not done: return print("nothing to publish")
        open(R + "/built.json", "w", encoding="utf-8").write(json.dumps(b, ensure_ascii=False, indent=0) + ("\n" if raw.endswith("\n") else ""))
        open(P, "w", encoding="utf-8").write(json.dumps(d, indent=0, sort_keys=True) + "\n")
        if L: print(sp.run([sys.executable, "tools/wl_maps.py", "--apply", w + "/links.json"], cwd=R, capture_output=True, text=True).stdout[-600:])
        g("add", "f", "built.json", "tools/deepened.json", "wl/WL-Ecosystem.csv")
        g("commit", "-qm", os.environ.get("MSG") or "Deepen files: " + ", ".join(done))
        if g("push", "origin", "main", ok=False).returncode == 0:
            if g("push", "origin", "main:gh-pages", ok=False).returncode:
                g("fetch", "-q", "origin"); g("push", "origin", "origin/main:refs/heads/gh-pages")
            print("published", len(done), done); return print(g("ls-remote", "origin").stdout)
    sys.exit("PUSH FAILED three times")

a = sys.argv[1:]
if a[:1] == ["next"]: nxt(int(a[1]), a[2])
elif a[:1] == ["added"]: added(a[1], a[2:])
elif a[:1] == ["publish"]: publish(a[1], a[2:])
else: sys.exit(__doc__)
