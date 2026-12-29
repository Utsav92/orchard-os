"""Cuts build/demo/*.mov into a keynote-style film with headlines and original music."""
import math, os, random, struct, subprocess, sys, wave
from PIL import Image, ImageChops, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 30
PW, PH, PX, PY = 442, 960, 1240, 60
FADE = 0.4
OUT = os.path.expanduser("~/Desktop/OrchardOS_demo.mp4")

# clip, [(start, end)], seconds to hold the last frame, headline, subline, accent
SCENES = [
    ("lock", [(2.0, 5.4)], 0.4, "Meet\nOrchard OS.", "A phone-style home,\nbuilt in Blood.", (120, 150, 255)),
    ("home", [(1.4, 7.4)], 0, "35 live apps.", "Public APIs.\nNo keys needed.", (255, 100, 160)),
    ("weather", [(2.9, 3.9), (7.6, 15.8)], 0.4, "Weather,\nanywhere.", "Type a city.\nGet the week.", (80, 180, 255)),
    ("crypto", [(3.0, 5.9)], 1.4, "Markets\nat a glance.", "Live prices\nin one card.", (255, 160, 60)),
    ("books", [(3.2, 4.4), (10.7, 13.9)], 0.4, "Find a book.", "Titles and authors,\nin glass cards.", (210, 150, 100)),
    ("news", [(3.2, 4.4), (11.6, 15.0)], 0.4, "Today's\nheadlines.", "Loaded live.", (255, 95, 85)),
    ("calc", [(3.4, 12.5)], 0, "Math,\nin glass.", "128 × 4,\nanswered.", (255, 160, 20)),
    ("notes", [(3.6, 14.0)], 0.4, "Jot it down.", "Saved on the phone\nas you type.", (255, 210, 60)),
    ("library", [(0.8, 2.8), (6.6, 14.8)], 0.4, "2,859 APIs\nto explore.", "Search the\npublic-apis list.", (140, 120, 255)),
    ("light", [(2.4, 11.7)], 0.8, "Light\nor dark.", "One tap\nin Settings.", (90, 220, 200)),
]


def font(size, weight):
    f = ImageFont.truetype("/System/Library/Fonts/SFNS.ttf", size)
    f.set_variation_by_name(weight)
    return f


HEAD, SUB, SMALL, HUGE = font(104, "Bold"), font(42, "Regular"), font(22, "Regular"), font(150, "Bold")
FOOT = "An original project running in the iOS Simulator. Not made or endorsed by Apple."


def backdrop(accent):
    glow = Image.new("RGB", (192, 108))
    px = glow.load()
    for y in range(108):
        for x in range(192):
            d = math.hypot(x - 146, y - 54) / 105
            k = max(0, 1 - d) ** 2 * 0.55
            px[x, y] = tuple(int(6 + c * k) for c in accent)
    return glow.resize((W, H), Image.BICUBIC)


def rounded(size, radius):
    big = Image.new("L", (size[0] * 3, size[1] * 3))
    ImageDraw.Draw(big).rounded_rectangle((0, 0, big.width - 1, big.height - 1), radius * 3, fill=255)
    return big.resize(size, Image.LANCZOS)


MASK = rounded((PW, PH), 62)


def phone_body(bg):
    d = ImageDraw.Draw(bg)
    d.rounded_rectangle((PX - 16, PY - 16, PX + PW + 15, PY + PH + 15), 78, fill=(28, 28, 32), outline=(120, 122, 130), width=2)
    d.rounded_rectangle((PX - 5, PY - 5, PX + PW + 4, PY + PH + 4), 67, fill=(0, 0, 0))
    return bg


def clip_frames(name, pieces, hold):
    last = None
    for start, end in pieces:
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f"build/demo/{name}.mov", "-vf",
                              f"fps={FPS},tpad=stop_mode=clone:stop_duration=30,trim={start}:{end},scale={PW}:{PH}",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        while True:
            raw = p.stdout.read(PW * PH * 3)
            if len(raw) < PW * PH * 3:
                break
            last = Image.frombytes("RGB", (PW, PH), raw)
            yield last
        p.wait()
    for _ in range(int(hold * FPS)):
        yield last


def words(accent, head, sub, index):
    layer = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(layer)
    lines = head.count("\n") + 1
    y = 300 - (lines - 1) * 40
    d.text((170, y - 60), f"{index:02d}", font=SUB, fill=accent + (255,))
    d.multiline_text((165, y), head, font=HEAD, fill=(245, 245, 247, 255), spacing=8)
    d.multiline_text((170, y + lines * 122 + 40), sub, font=SUB, fill=(150, 150, 158, 255), spacing=14)
    d.text((170, H - 80), FOOT, font=SMALL, fill=(105, 105, 112, 255))
    return layer


def scene(i, s):
    name, pieces, hold, head, sub, accent = s
    bg = phone_body(backdrop(accent))
    text = words(accent, head, sub, i + 1)
    for n, shot in enumerate(clip_frames(name, pieces, hold)):
        frame = bg.copy()
        frame.paste(shot, (PX, PY), MASK)
        t = min(1, n / (FPS * 0.7))
        ease = 1 - (1 - t) ** 3
        alpha = text.getchannel("A").point(lambda a: int(a * ease))
        frame.paste(text, (0, int(26 * (1 - ease))), alpha)
        yield frame


def card(title, subtitle, seconds):
    bg = backdrop((60, 70, 150))
    layer = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(layer)
    d.text((W / 2, 480), title, font=HUGE, fill=(245, 245, 247, 255), anchor="mm")
    d.multiline_text((W / 2, 640), subtitle, font=SUB, fill=(160, 160, 170, 255), anchor="mm", align="center", spacing=16)
    d.text((W / 2, H - 70), FOOT, font=SMALL, fill=(105, 105, 112, 255), anchor="mm")
    for n in range(int(seconds * FPS)):
        t = min(1, n / FPS)
        ease = 1 - (1 - t) ** 3
        frame = bg.copy()
        frame.paste(layer, (0, int(24 * (1 - ease))), layer.getchannel("A").point(lambda a: int(a * ease)))
        yield frame


def parts():
    yield card("Orchard OS", "Glass, colour and 35 live apps.", 3.2)
    for i, s in enumerate(SCENES):
        yield scene(i, s)
    yield card("Orchard OS", "Lock screen  ·  Home  ·  35 live apps  ·  Calculator\nNotes  ·  Settings  ·  API Library", 4.5)


def crossfaded():
    """Joins the parts, dissolving the end of each into the start of the next."""
    n, tail = int(FADE * FPS), []
    for part in parts():
        head = 0
        buf = []
        for frame in part:
            if head < len(tail):
                frame = Image.blend(tail[head], frame, (head + 1) / (len(tail) + 1))
                head += 1
            buf.append(frame)
            if len(buf) > n:
                yield buf.pop(0)
        tail = buf
    yield from tail


def music(path, seconds):
    """A soft original pad with a slow arpeggio."""
    rate = 44100
    total = int(seconds * rate)
    mix = [0.0] * total
    chords = [(48, 55, 64, 71), (45, 52, 60, 67), (41, 48, 57, 64), (43, 50, 59, 66)]
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)

    def note(at, length, midi, level, attack, decay):
        f = 2 * math.pi * hz(midi) / rate
        start = int(at * rate)
        for i in range(min(int(length * rate), total - start)):
            t = i / rate
            env = min(1, t / attack) * min(1, (length - t) / attack) * math.exp(-t * decay)
            mix[start + i] += level * env * (math.sin(f * i) + 0.18 * math.sin(2 * f * i))

    bar = 0
    while bar * 4 < seconds:
        chord = chords[bar % 4]
        for m in chord:
            note(bar * 4, 4.6, m, 0.055, 0.9, 0.08)
        for step in range(8):
            note(bar * 4 + step * 0.5, 1.2, chord[(step * 3) % 4] + 12, 0.05, 0.012, 3.2)
        bar += 1
    peak = max(map(abs, mix)) or 1
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(struct.pack("<h", int(v / peak * 0.6 * 32767 * min(1, (total - i) / (2.5 * rate))))
                               for i, v in enumerate(mix)))


silent = "build/demo/silent.mp4"
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                        "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", silent],
                       stdin=subprocess.PIPE)
count = 0
for frame in crossfaded():
    enc.stdin.write(frame.tobytes())
    count += 1
enc.stdin.close()
assert enc.wait() == 0
music("build/demo/music.wav", count / FPS)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", "build/demo/music.wav", "-c:v", "copy", "-c:a", "aac",
                "-b:a", "160k", "-shortest", "-movflags", "+faststart", OUT], check=True)
print(OUT, round(count / FPS, 1), "seconds")
