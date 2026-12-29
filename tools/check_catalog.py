import sys
rows = [l.rstrip("\n").split("\t") for l in open(sys.argv[1], encoding="utf-8")]
assert len(rows) > 1000 and all(len(r) == 5 for r in rows), "catalog looks wrong"
