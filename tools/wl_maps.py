#!/usr/bin/env python3
"""Find and fill gaps in the watchlist maps: dossier, relations (ecosystem), themes and group drivers.

  python3 tools/wl_maps.py --gaps [--json]     which watchlist names lack a dossier, links or a theme, or
                                               have a business file newer than their dossier
  python3 tools/wl_maps.py --apply FILE.json…  merge new entries; prints what changed

FILE.json is a list of: {"symbol": "...", "dossier": {field: text}, "links": [{entity, type, ticker, link,
watch, weight, source, verified}], "themes": [{theme, exposure, kind, stance, strength, evidence,
evidence_date, source_url, flips_if, indicators}], "driver": "one line"}
weight: heavy (10% or more of revenue or costs, or a parent) or normal. Heavy links are looked up by the
briefs (daily, evening or weekly); normal ones get check = match: they route news that names the entity. verified: yes only with a dated source.

Rules it keeps: nothing is deleted. A filled dossier field is replaced only if it is n/f, or if the entry
says "update": true. Existing link rows keep their text; a symbol is added to a row for the same entity,
type and verified value, otherwise a new row is made.
"""
import csv, datetime, io, json, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = lambda f: os.path.join(ROOT, "wl", f)
TYPES = "parent global_peer india_peer customer supplier input theme data group shareholder competitor credit partner".split()
KINDS = "demand supply cost policy capital technology sentiment".split()
TODAY = datetime.date.today().isoformat()
split = lambda s: [x.strip() for x in re.split(r"[;,]", s or "") if x.strip()]
key = lambda s: re.sub(r"[^a-z0-9]", "", re.sub(r"\b(ltd|limited|inc|plc|corp|corporation|co|company|the)\b", "", unicodedata.normalize("NFKD", s).lower()))
clean = lambda s: re.sub(r"\s+", " ", str(s or "")).strip()


def load(f):
    with open(W(f), encoding="utf-8", newline="") as h:
        r = csv.DictReader(h)
        return r.fieldnames, list(r)


def save(f, cols, rows):
    b = io.StringIO()
    w = csv.DictWriter(b, cols, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    with open(W(f), "w", encoding="utf-8", newline="") as h:
        h.write(b.getvalue())


def master():
    out, g = {}, None
    for l in open(W("WL-Master.md"), encoding="utf-8"):
        m = re.match(r"### (G\d+)\. ", l)
        g = m[1] if m else g
        m = re.match(r"- (\S+) \| (.*?) \| (\w+)\s*$", l)
        if m:
            out[m[1]] = {"name": m[2], "tier": m[3], "group": g}
    return out


def gaps():
    M = master()
    dos = {r["symbol"]: r for r in load("WL-Dossier.csv")[1]}
    links, ver = {}, {}
    for r in load("WL-Ecosystem.csv")[1]:
        if r["type"] in ("theme", "data"):
            continue
        for s in split(r["wl_symbols"]):
            links[s] = links.get(s, 0) + 1
            ver[s] = ver.get(s, 0) + (r["verified"] == "yes")
    th = {s for r in load("WL-Themes.csv")[1] for s in split(r["wl_symbols"])}
    sym = {v: k for k, v in json.load(open(os.path.join(ROOT, "symbols.json"))).items()}
    built = json.load(open(os.path.join(ROOT, "built.json")))
    ready = set(os.path.splitext(x)[0] for x in os.listdir(os.path.join(ROOT, "f")))
    out = []
    for s, m in M.items():
        n = []
        if s not in dos:
            n.append("dossier")
        if ver.get(s, 0) < 2 or links.get(s, 0) < 4:
            n.append("links")
        if s not in th:
            n.append("theme")
        slug = sym.get(s)
        if s in dos and slug in ready and (built.get(slug, {}).get("built") or "") > (dos[s]["built"] or ""):
            n.append("refresh")
        if n:
            out.append({"symbol": s, **m, "slug": slug, "file": f"f/{slug}.html" if slug in ready else None, "needs": n})
    first = lambda x: (x["tier"] != "H", set(x["needs"]) == {"refresh"}, "dossier" not in x["needs"])
    return sorted(out, key=first)


def apply(files):
    M = master()
    dc, D = load("WL-Dossier.csv")
    ec, E = load("WL-Ecosystem.csv")
    tc, T = load("WL-Themes.csv")
    drv = open(W("WL-Drivers.md"), encoding="utf-8").read()
    n0 = (len(D), len(E), len(T))
    dos = {r["symbol"]: r for r in D}
    ix = {(key(r["entity"]), r["type"], r["verified"]): r for r in E}
    tx = {key(r["theme"]): r for r in T}
    cnt = dict(dossier_new=0, dossier_fields=0, links_new=0, links_joined=0, theme_new=0, theme_joined=0, drivers=0)
    errs = []
    entries = [e for f in files for e in json.load(open(f, encoding="utf-8"))]
    for e in entries:
        s = e.get("symbol")
        if s not in M:
            errs.append(f"{s}: not on the watchlist")
            continue
        d = {k: clean(v) for k, v in (e.get("dossier") or {}).items() if k in dc and k not in ("symbol", "built")}
        if d:
            if s not in dos:
                r = {c: d.get(c) or "n/f" for c in dc}
                r.update(symbol=s, built=TODAY)
                D.append(r)
                dos[s] = r
                cnt["dossier_new"] += 1
            else:
                r, ch = dos[s], 0
                for k, v in d.items():
                    if k == "sources":
                        continue
                    if v and v != "n/f" and v != r[k] and (e.get("update") or (r[k] or "").strip().lower() in ("", "n/f")):
                        r[k] = v
                        ch += 1
                if ch:
                    r["sources"] = clean(r["sources"] + " | " + d.get("sources", ""))
                    r["built"] = TODAY
                    cnt["dossier_fields"] += ch
        for l in e.get("links") or []:
            ent, ty, v = clean(l.get("entity")), l.get("type"), "yes" if l.get("verified") in ("yes", True) else "seed"
            if not ent or ty not in TYPES or not clean(l.get("link")) or key(ent) == key(M[s]["name"]):
                errs.append(f"{s}: bad link {ent!r} {ty!r}")
                continue
            if v == "yes" and not re.search(r"20\d\d|FY\d\d", clean(l.get("source"))):
                v = "seed"
            heavy = ty == "parent" or l.get("weight") == "heavy"
            check = "match" if not heavy else "weekly" if v == "seed" else "daily" if ty == "parent" or M[s]["tier"] == "H" else "evening"
            r = ix.get((key(ent), ty, v))
            if r:
                if s in split(r["wl_symbols"]):
                    continue
                r["wl_symbols"] = ";".join(split(r["wl_symbols"]) + [s])
                r["link"] = clean(r["link"] + f"; {s}: " + clean(l["link"]))
                if clean(l.get("source")):
                    r["source"] = clean((r["source"] + " | " if r["source"] else "") + f"{s}: " + clean(l["source"]))
                rank = ["match", "weekly", "evening", "daily"]
                if rank.index(check) > (rank.index(r["check"]) if r["check"] in rank else 0):
                    r["check"] = check
                cnt["links_joined"] += 1
            else:
                r = dict(entity=ent, type=ty, ticker=clean(l.get("ticker")), wl_symbols=s, link=clean(l["link"]),
                         watch=clean(l.get("watch")), check=check, source=clean(l.get("source")), verified=v, added=TODAY)
                E.append(r)
                ix[(key(ent), ty, v)] = r
                cnt["links_new"] += 1
        for t in e.get("themes") or []:
            n = clean(t.get("theme"))
            if not n:
                continue
            r = tx.get(key(n))
            ex = f"{s}: " + clean(t.get("exposure"))
            if r:
                if s in split(r["wl_symbols"]):
                    continue
                r["wl_symbols"] = ";".join(split(r["wl_symbols"]) + [s])
                r["exposure"] = clean((r["exposure"] + " | " if r["exposure"] else "") + ex)
                cnt["theme_joined"] += 1
            else:
                kind = t.get("kind") if t.get("kind") in KINDS else ""
                stance = t.get("stance") if t.get("stance") in ("tailwind", "headwind", "mixed") else "not assessed"
                st = str(t.get("strength") or "")
                r = {c: clean(t.get(c)) for c in tc}
                r.update(theme=n, kind=kind, stance=stance, strength=st if st in "123" else "", wl_symbols=s,
                         exposure=ex, status="active", updated=TODAY)
                T.append(r)
                tx[key(n)] = r
                cnt["theme_new"] += 1
        line = clean(e.get("driver"))
        if line:
            m = re.search(rf"^## {M[s]['group']}\. .*?(?=^## |\Z)", drv, re.M | re.S)
            if not m:
                title = re.search(rf"^### {M[s]['group']}\. .*$", open(W("WL-Master.md"), encoding="utf-8").read(), re.M)[0][4:]
                num = int(M[s]["group"][1:])
                later = [x for x in re.finditer(r"^## G(\d+)\. .*$", drv, re.M) if int(x[1]) > num]
                i = later[0].start() if later else len(drv.rstrip()) + 1
                drv = drv[:i].rstrip("\n") + f"\n\n## {title}\n- {TODAY} map ({s}): {line}\n\n" + drv[i:]
                cnt["drivers"] += 1
            elif f"map ({s})" not in m[0]:
                i = m.start() + len(m[0].rstrip())
                drv = drv[:i] + f"\n- {TODAY} map ({s}): {line}" + drv[i:]
                cnt["drivers"] += 1
    assert len(D) >= n0[0] and len(E) >= n0[1] and len(T) >= n0[2]
    # keep the daily list within what a run can check
    daily = [r for r in E if r["check"] == "daily"]
    for r in reversed([r for r in daily if r["added"] == TODAY]):
        if len(daily) <= 120:
            break
        r["check"] = "evening"
        daily.remove(r)
    save("WL-Dossier.csv", dc, D)
    save("WL-Ecosystem.csv", ec, E)
    save("WL-Themes.csv", tc, T)
    with open(W("WL-Drivers.md"), "w", encoding="utf-8") as h:
        h.write(drv)
    print("entries", len(entries), cnt, "| rows now", len(D), len(E), len(T), "| daily links", len(daily))
    for x in errs:
        print("SKIPPED", x)


if __name__ == "__main__":
    if "--gaps" in sys.argv:
        g = gaps()
        if "--json" in sys.argv:
            print(json.dumps(g, ensure_ascii=False))
        else:
            for x in g:
                print(x["symbol"], x["group"], x["tier"], x["file"] or "no business file", ",".join(x["needs"]))
            print(len(g), "names need work")
    elif "--apply" in sys.argv:
        apply([a for a in sys.argv[1:] if not a.startswith("--")])
    else:
        print(__doc__)
