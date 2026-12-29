"""Fetches each app's default request and runs the reply through the Blood parser."""
import subprocess, tempfile, urllib.request, os
here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "core")
def blood(*args):
    r = subprocess.run(["blood", "run", "core.main", "--", *args], cwd=here, capture_output=True, text=True)
    return r.stdout.strip() or "ERR " + r.stderr.strip()[-300:]
bad = 0
for line in blood().splitlines():
    name, url = line.split("\t")
    try:
        body = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "OrchardOS/1.0"}), timeout=15).read()
    except Exception as e:
        print(f"NET  {name}: {e}"); bad += 1; continue
    with tempfile.NamedTemporaryFile(delete=False) as f: f.write(body)
    out = blood(name, f.name); os.unlink(f.name)
    ok = not any(s in out for s in ("Unreadable reply", "No results", "ERR"))
    bad += not ok
    print(("OK  " if ok else "BAD ") + f" {name}: {out[:110]}")
print("problems:", bad)
