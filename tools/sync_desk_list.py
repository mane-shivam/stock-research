#!/usr/bin/env python3
"""Keep the library queue and the watchlist in step with the research desk's queue.

The desk's queue page is the master list. This script updates, in one go:
  index.html        LIST: same companies, same order (files, blurbs and ready flags are never changed)
  symbols.json      library slug to watchlist symbol
  wl/WL-Master.md   the watchlist every WL brief reads (tiers and groups are never changed)

  python3 tools/sync_desk_list.py QUEUE.html                     show what differs, change nothing
  python3 tools/sync_desk_list.py QUEUE.html --apply [NEW.json]  make the changes

QUEUE.html is a saved copy of <desk>/queue/index.html. Every company that is new on the desk needs an entry
in NEW.json: {"SYMBOL": {"slug": "...", "name": "...", "sector": "...", "legal": "... Ltd", "group": "G5"}}
Nothing is ever removed: a company that has left the desk's queue is only reported.
Exit code: 0 in step or applied, 3 changes waiting, 1 something is wrong and nothing was written.
"""
import datetime, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = {k: os.path.join(ROOT, v) for k, v in
     {"index": "index.html", "sym": "symbols.json", "wl": "wl/WL-Master.md"}.items()}


def stop(msg):
    print("STOP:", msg)
    sys.exit(1)


def rd(p):
    with open(p, encoding="utf-8", newline="") as f:
        return f.read()


def wr(p, t):
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write(t)


def dump(v):
    return json.dumps(v, ensure_ascii=False, separators=(",", ":"))


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    apply = "--apply" in sys.argv
    if not a:
        stop("give the saved queue page")
    q = rd(a[0])
    ol = re.search(r'<ol class="stock-queue">(.*?)</ol>', q, re.S)
    if not ol:
        stop("the queue page has no stock list: wrong page or new layout")
    desk = []
    for li in re.findall(r"<li>(.*?)</li>", ol[1], re.S):
        m = re.search(r"<strong>(.*?)</strong>\s*<span>(.*?)</span>", li, re.S)
        if not m:
            stop("cannot read a queue row: " + li[:120])
        s = re.search(r"studies/([a-z0-9-]+)/final-report\.html", li)
        desk.append({"name": html.unescape(m[1]).strip(), "symbol": html.unescape(m[2]).split(" · ")[0].strip(),
                     "study": s[1] if s else None})
    syms = [d["symbol"] for d in desk]
    if len(set(syms)) != len(syms):
        stop("a symbol appears twice on the desk's queue")
    if any(not re.fullmatch(r"[A-Z0-9&-]{1,15}", s) for s in syms):
        stop("a symbol on the desk's queue looks wrong: " + str([s for s in syms if not re.fullmatch(r"[A-Z0-9&-]{1,15}", s)]))
    said = re.search(r"(\d+) companies", q)
    if said and int(said[1]) != len(desk):
        stop(f"the page says {said[1]} companies but {len(desk)} rows were read")

    t, sym, wl = rd(P["index"]), json.loads(rd(P["sym"])), rd(P["wl"])
    line = next((l for l in t.split("\n") if l.strip().startswith("const LIST=[")), None)
    if line is None:
        stop("no LIST in index.html")
    rows, end = json.JSONDecoder().raw_decode(line.strip()[len("const LIST="):])
    old_list = line.strip()[len("const LIST="):][:end]
    by_slug = {r[0]: r for r in rows}
    if len(desk) < 0.9 * len(rows):
        stop(f"the desk shows {len(desk)} companies and the library {len(rows)}: too large a drop to trust")
    slug_of = {}
    for s, y in sym.items():
        if s in by_slug:
            if y in slug_of:
                stop("two library rows share symbol " + y)
            slug_of[y] = s
    wl_syms = re.findall(r"^- (\S+) \| .* \| \S+\s*$", wl, re.M)
    groups = re.findall(r"^### (G\d+)\. ", wl, re.M)
    sectors = sorted({r[2] for r in rows})

    new_lib = [d for d in desk if d["symbol"] not in slug_of]
    new_wl = [d for d in desk if d["symbol"] not in wl_syms]
    order = [slug_of[s] for s in syms if s in slug_of]
    gone = [r[0] for r in rows if r[0] not in set(order)]
    moved = [r[0] for r in rows if r[0] in set(order)] != order
    gone_wl = [s for s in wl_syms if s not in syms]
    ready = {r[0] for r in rows if r[4]}
    print(f"desk {len(desk)} | library {len(rows)} | watchlist {len(wl_syms)}")
    print("new for the library:", [(d["symbol"], d["name"]) for d in new_lib] or "none")
    print("new for the watchlist:", [(d["symbol"], d["name"]) for d in new_wl] or "none")
    print("order differs:", "yes" if moved else "no")
    print("in the library but not on the desk (kept):", gone or "none")
    print("on the watchlist but not on the desk (kept):", gone_wl or "none")
    print("desk study finished, no library file yet:",
          [slug_of.get(d["symbol"], d["symbol"]) for d in desk if d["study"] and slug_of.get(d["symbol"]) not in ready] or "none")
    if not (new_lib or new_wl or moved):
        print("IN STEP")
        return 0
    if not apply:
        print("sectors in use:", ", ".join(sectors))
        print("CHANGES WAITING")
        return 3

    info = json.loads(rd(a[1])) if len(a) > 1 else {}
    for d in {d["symbol"]: d for d in new_lib + new_wl}.values():
        e = info.get(d["symbol"])
        if not e:
            stop("no entry in the new-company file for " + d["symbol"])
        if d in new_lib:
            if not re.fullmatch(r"[a-z0-9-]+", e.get("slug", "")) or e["slug"] in by_slug:
                stop("bad or used slug for " + d["symbol"])
            if e.get("sector") not in sectors:
                stop("sector must be one of: " + ", ".join(sectors))
            row = [e["slug"], e["name"], e["sector"], "", 0]
            by_slug[e["slug"]] = row
            slug_of[d["symbol"]] = e["slug"]
            sym[e["slug"]] = d["symbol"]
        if d in new_wl:
            if e.get("group") not in groups:
                stop("group must be one of: " + ", ".join(groups))
            if not e.get("legal") or "|" in e["legal"] or "\n" in e["legal"]:
                stop("legal name missing or bad for " + d["symbol"])
            m = re.search(rf"^### {e['group']}\. .*?(?=^### |\Z)", wl, re.M | re.S)
            last = list(re.finditer(r"^- .*$", m[0], re.M))
            if not last:
                stop("no rows in group " + e["group"])
            i = m.start() + last[-1].end()
            wl = wl[:i] + f"\n- {d['symbol']} | {e['legal']} | 2" + wl[i:]
    # library rows the desk no longer lists keep their place at the end
    out = [by_slug[slug_of[s]] for s in syms] + [by_slug[s] for s in gone]
    if new_wl:
        names = ", ".join(d["symbol"] for d in new_wl)
        n = len(re.findall(r"^- (\S+) \| .* \| \S+\s*$", wl, re.M))
        note = f" {datetime.date.today():%-d %b %Y}: {names} added from the research desk's queue, tier 2 ({n})."
        k = wl.index("\n### ")
        head = wl[:k].rstrip("\n")
        wl = head + note + "\n" + wl[k:]
    if t.count(old_list) != 1:
        stop("LIST is not unique in index.html")
    t2 = t.replace(old_list, dump(out))
    t2 = re.sub(r"\bof \d+ studies\b", f"of {len(out)} studies", t2)
    t2 = re.sub(r"(</span> of )\d+( studies)", rf"\g<1>{len(out)}\2", t2)
    # nothing may be lost or altered
    before = {r[0]: r for r in rows}
    after = {r[0]: r for r in out}
    assert len(after) == len(out) and all(after[s] == before[s] for s in before)
    assert set(wl_syms) <= set(re.findall(r"^- (\S+) \| .* \| \S+\s*$", wl, re.M))
    wr(P["index"], t2)
    if new_lib:
        wr(P["sym"], "{\n" + ",\n".join(f"{dump(k)}: {dump(v)}" for k, v in sym.items()) + "\n}\n")
    if new_wl:
        wr(P["wl"], wl)
    print("APPLIED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
