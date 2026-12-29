"""Records one simulator clip per feature into build/demo/."""
import os, signal, subprocess, sys, time

D = os.environ.get("DEVICE", "69C5DE57-6AEC-41B1-AC91-829A04A4AB57")
APP = "dev.orchard.os"

def sim(*a, **kw):
    return subprocess.run(["xcrun", "simctl", *a], capture_output=True, text=True, **kw)

def typed(text):
    return ";".join("k:" + text[:i] for i in range(1, len(text) + 1))

def scroll(dy, n):
    return ";".join([f"s:{dy}"] * n)

HOME = "w:0.5;t:200,400;w:1.6"
CLIPS = {
    "lock": ("w:2.5;t:200,400;w:3", 9),
    "home": (f"{HOME};{scroll(9, 70)};w:1.2;{scroll(-9, 70)};w:2", 14),
    "weather": (f"{HOME};t:60,250;w:3.5;t:150,191;w:1.5;{typed('Mumbai')};w:0.6;e;w:12", 28),
    "crypto": (f"{HOME};t:248,250;w:5", 11),
    "books": (f"{HOME};t:342,250;w:4;{scroll(8, 40)};w:2", 13),
    "news": (f"{HOME};t:248,354;w:5;{scroll(8, 40)};w:2", 14),
    "calc": (f"{HOME};t:67,803;w:1.5;t:57,729;w:.35;t:153,729;w:.35;t:153,551;w:.35;t:248,461;w:.35;t:57,640;w:.35;t:343,640;w:2.5", 13),
    "notes": (f"{HOME};t:156,803;w:1.5;t:200,191;w:1.8;{typed('Buy milk and apples')};w:2.5", 15),
    "library": (f"{HOME};t:245,803;w:2;{scroll(9, 50)};w:1;t:200,191;w:1.8;{typed('weather')};w:3", 17),
    "light": (f"{HOME};t:335,803;w:2;t:200,205;w:2.5;t:35,85;w:3", 14),
}

data = sim("get_app_container", D, APP, "data").stdout.strip()
for name in sys.argv[1:] or CLIPS:
    script, seconds = CLIPS[name]
    sim("terminate", D, APP)
    try:
        os.remove(data + "/Documents/state.txt")
    except FileNotFoundError:
        pass
    rec = subprocess.Popen(["xcrun", "simctl", "io", D, "recordVideo", "--codec", "h264", "--force",
                            f"build/demo/{name}.mov"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.5)
    sim("launch", D, APP, env={**os.environ, "SIMCTL_CHILD_ORCHARD_SCRIPT": script})
    time.sleep(seconds)
    rec.send_signal(signal.SIGINT)
    rec.wait(timeout=30)
    print(name, os.path.getsize(f"build/demo/{name}.mov"))
sim("terminate", D, APP)
try:
    os.remove(data + "/Documents/state.txt")
except FileNotFoundError:
    pass
