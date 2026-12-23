"""Shared pause marker for the research jobs (tools/limits.json). Services: stockscans, thewrap. Both restart at midnight IST.
  limits.py status              prints GO or PAUSED (which service, until when), requests counted today, the batch to resume
                                Only TheWrap pauses research. StockScans is an extra: when it is used up the answer is still GO,
                                with a line that says to work without it (owner, 23 Dec 2026)
  limits.py used N              add N TheWrap requests made by a research run to today's count
  limits.py hit SERVICE SLUG... that allowance is used up until 00:05 IST tomorrow. thewrap: pause all research, release the claims
                                on these unfinished companies and save them to be taken first after the restart.
                                stockscans: only noted, no pause and no claims released
  limits.py done SLUG...        finished, published or blocked companies: take them off the batch to resume
Every change is committed and pushed to main and gh-pages. Exit code of status: 0 GO, 3 PAUSED."""
import datetime as dt, json, os, re, subprocess as sp, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = R + "/tools/limits.json"
IST = dt.timezone(dt.timedelta(hours=5, minutes=30)); now = dt.datetime.now(IST)
rd = lambda p: open(p, encoding="utf-8", newline="").read()
def wr(p, t): open(p, "w", encoding="utf-8", newline="").write(t)
def g(*a, ok=True):
    r = sp.run(["git", "-C", R, *a], capture_output=True, text=True)
    if ok and r.returncode: sys.exit("git " + a[0] + ": " + r.stderr)
    return r
def load():
    d = json.loads(rd(F))
    if d["thewrap_requests"]["date"] != str(now.date()): d["thewrap_requests"] = {"date": str(now.date()), "n": 0}
    d["paused"] = {k: v for k, v in d["paused"].items() if dt.datetime.fromisoformat(v) > now}
    return d
def release(slugs):
    p = R + "/index.html"; t = rd(p)
    for s in slugs: t = re.sub(r'(\["%s","(?:[^"\\]|\\.)*","(?:[^"\\]|\\.)*",)"WIP [^"]*",0\]' % re.escape(s), r'\1"",0]', t)
    wr(p, t); p = R + "/built.json"; raw = rd(p); b = json.loads(raw)
    for s in slugs:
        if s in b: b[s].pop("wip", None)
    wr(p, json.dumps(b, ensure_ascii=False, indent=0) + ("\n" if raw.endswith("\n") else ""))
def change(msg, f):
    for _ in range(4):
        g("fetch", "-q", "origin"); g("reset", "-q", "--hard", "origin/main"); d = load(); f(d)
        wr(F, json.dumps(d, indent=1) + "\n"); g("add", "tools/limits.json", "index.html", "built.json")
        if not g("diff", "--cached", "--quiet", ok=False).returncode: return d
        g("commit", "-qm", msg)
        if not g("push", "origin", "main", ok=False).returncode: g("push", "origin", "main:gh-pages", ok=False); return d
    sys.exit("PUSH FAILED")
def show(d):
    p = d["paused"]
    print("PAUSED thewrap until " + p["thewrap"] if "thewrap" in p else "GO")
    if "stockscans" in p: print("stockscans used up until " + p["stockscans"] + ": work without it")
    print("thewrap requests counted today:", d["thewrap_requests"]["n"]); print("resume first:", " ".join(d["resume"]) or "none")
def main(a):
    if a[:1] == ["status"]:
        d = load(); show(d); return 3 if "thewrap" in d["paused"] else 0
    if a[:1] == ["used"]:
        show(change("Research run: request count", lambda d: d["thewrap_requests"].update(n=d["thewrap_requests"]["n"] + int(a[1]))))
    elif a[:1] == ["hit"] and a[1] in ("stockscans", "thewrap"):
        known = set(json.loads(rd(R + "/symbols.json"))); bad = [s for s in a[2:] if s not in known]
        if bad: sys.exit("unknown slug: " + " ".join(bad))
        until = dt.datetime.combine(now.date() + dt.timedelta(days=1), dt.time(0, 5), IST).isoformat()
        if a[1] == "stockscans":
            return show(change("StockScans allowance used up: noted, research goes on without it", lambda d: d["paused"].update(stockscans=until)))
        def f(d): d["paused"][a[1]] = until; d["resume"] += [s for s in a[2:] if s not in d["resume"]]; release(a[2:])
        show(change(f"Research paused until the {a[1]} allowance restarts", f))
    elif a[:1] == ["done"]:
        show(change("Research batch: progress", lambda d: d.update(resume=[s for s in d["resume"] if s not in a[1:]])))
    else: sys.exit(__doc__)
if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
