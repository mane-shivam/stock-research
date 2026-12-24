"""Which blocks of tools/CONNECTIONS.md each business file still lacks.  coverage.py [slug...]  (no slug: summary and the files that lack most)"""
import collections, json, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, R + "/tools")
from check_file import lacking, BLOCKS
a = sys.argv[1:]; S = a or [s for s in json.load(open(R + "/symbols.json")) if os.path.exists(f"{R}/f/{s}.html")]
M = {s: lacking(open(f"{R}/f/{s}.html", encoding="utf-8").read()) for s in S}
if a: [print(s, "complete" if not m else "lacks " + "; ".join(m)) for s, m in M.items()]
else:
    print(sum(not m for m in M.values()), "of", len(M), "files have all", len(BLOCKS), "blocks")
    for k, n in collections.Counter(x for m in M.values() for x in m).most_common(): print(f"{n:4} lack {k}")
