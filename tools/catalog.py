"""public-apis README -> catalog.tsv (category, name, description, auth, link)."""
import re, sys
src, out = sys.argv[1], sys.argv[2]
cat, rows = None, []
for line in open(src, encoding="utf-8"):
    if line.startswith("## "): cat = None
    if line.startswith("### "):
        cat = line[4:].strip()
        if cat == "APILayer APIs": cat = None   # sponsor block
        continue
    m = re.match(r"\|\s*\[([^\]]+)\]\((https?://[^)\s]+)[^)]*\)\s*\|(.*)", line)
    if cat and m:
        cells = [c.strip().strip("`") for c in m[3].split("|")]
        if len(cells) >= 2:
            rows.append([cat, m[1], cells[0], cells[1], m[2]])
with open(out, "w", encoding="utf-8") as f:
    for r in rows: f.write("\t".join(c.replace("\t", " ") for c in r) + "\n")
print(len(rows), "entries in", len({r[0] for r in rows}), "categories")
