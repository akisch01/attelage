"""Rebuilds the images of the README and of the social posts: python tools/draw/assets.py"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
OUT = os.path.join(ROOT, "assets")
W, H, N = 136, 88, 8
ORDER = ["donkey", "cat", "robot", "dragon", "rocket", "penguin", "owl", "frog"]
SHEETS = {n: Image.open(os.path.join(ROOT, "attelage", "companions", n, "sheet.png")).convert("RGBA") for n in ORDER}
INK, NIGHT, CARD, SOFT, GOLD, WHITE = (43, 29, 38), (30, 34, 56), (44, 50, 78), (168, 176, 206), (255, 206, 92), (248, 248, 252)
CARDS = [(58, 88, 116), (92, 78, 124), (60, 104, 92), (124, 76, 74)]


def font(size, bold=True):
    for f in (["Poppins-Bold.ttf", "Inter-Bold.ttf", "DejaVuSans-Bold.ttf"] if bold else ["Poppins-Medium.ttf", "Poppins-Regular.ttf", "Inter-Regular.ttf", "DejaVuSans.ttf"]):
        for root, _d, files in os.walk("/usr/share/fonts"):
            if f in files:
                return ImageFont.truetype(os.path.join(root, f), size)
    return ImageFont.load_default(size)


def frame(name, row, i, z):
    return SHEETS[name].crop((i % N * W, row * H, (i % N + 1) * W, (row + 1) * H)).resize((W * z, H * z), 0)


def save(frames, path, ms):
    # One palette for the whole film: no flicker, small file.
    sample = Image.new("RGB", (frames[0].width, frames[0].height * 2))
    sample.paste(frames[0], (0, 0))
    sample.paste(frames[len(frames) // 2], (0, frames[0].height))
    pal = sample.quantize(255, dither=0)
    q = [f.quantize(palette=pal, dither=0) for f in frames]
    q[0].save(path, save_all=True, append_images=q[1:], duration=ms, loop=0, optimize=False)


def strip(name):
    """working, waiting, done, error, idle: one transparent GIF per companion."""
    out = []
    for row, turns in ((0, 2), (1, 1), (2, 2), (3, 1), (4, 1)):
        for i in range(N * turns):
            f = frame(name, row, i, 2)
            base = Image.new("RGB", f.size, (1, 2, 3))
            base.paste(f, (0, 0), f)
            p = base.quantize(255, dither=0)
            key = p.getpixel((0, 0)) if f.getpixel((0, 0))[3] == 0 else None
            flat = Image.new("P", f.size, 255)
            flat.putpalette(p.getpalette()[:765] + [0, 0, 0])
            flat.paste(p, (0, 0), f.getchannel("A"))
            out.append((flat, {0: 90, 1: 190, 2: 105, 3: 200, 4: 280}[row], key))
    out[0][0].save(os.path.join(OUT, name + ".gif"), save_all=True, append_images=[o[0] for o in out[1:]],
                   duration=[o[1] for o in out], loop=0, transparency=255, disposal=2, optimize=False)


def card(d, box, color):
    d.rounded_rectangle(box, 26, fill=color)


def hero():
    fw, fh, z = 1280, 640, 2
    frames = []
    for k in range(16):
        im = Image.new("RGB", (fw, fh), NIGHT)
        d = ImageDraw.Draw(im)
        d.text((fw / 2, 62), "Attelage", font=font(64), fill=WHITE, anchor="mm")
        d.text((fw / 2, 122), "Your AI works. Your companion tells you when it needs you.", font=font(25, False), fill=SOFT, anchor="mm")
        for j, n in enumerate(ORDER):
            x, y = 36 + j % 4 * 306, 168 + j // 4 * 226
            card(d, (x, y, x + 290, y + 206), CARDS[(j + j // 4) % 4])
            f = frame(n, 0, k, z)
            im.paste(f, (x + 9, y + 14), f)
        frames.append(im)
    save(frames, os.path.join(OUT, "hero.gif"), 90)
    frames[4].save(os.path.join(OUT, "social-preview.png"))


def post(lang, name):
    words = {"fr": (("Mon IA travaille.", "Mon compagnon me prévient."), ("Elle travaille", "Elle attend ma réponse", "Elle a fini", "Une erreur"),
                    "Windows · macOS · Linux    Open source"),
             "en": (("My AI is working.", "My companion calls me."), ("Working", "Waiting for me", "Done", "Error"), "Windows · macOS · Linux    Open source")}[lang]
    fw, fh, z = 1080, 1080, 3
    frames = []
    for k in range(16):
        im = Image.new("RGB", (fw, fh), NIGHT)
        d = ImageDraw.Draw(im)
        d.text((fw / 2, 80), words[0][0], font=font(58), fill=WHITE, anchor="mm")
        d.text((fw / 2, 152), words[0][1], font=font(58), fill=GOLD, anchor="mm")
        for j, (n, row, slow) in enumerate((("donkey", 0, 1), ("cat", 1, 2), ("dragon", 2, 1), ("penguin", 3, 2))):
            x, y = 50 + j % 2 * 500, 214 + j // 2 * 366
            card(d, (x, y, x + 480, y + 346), CARDS[j])
            f = frame(n, row, k // slow, z)
            im.paste(f, (x + 36, y + 14), f)
            d.text((x + 240, y + 312), words[1][j], font=font(30), fill=WHITE, anchor="mm")
        d.text((fw / 2, 976), "Claude Code · Codex · Gemini · Antigravity · Copilot · Cortex · OpenCode", font=font(26, False), fill=WHITE, anchor="mm")
        d.text((fw / 2, 1024), words[2], font=font(26, False), fill=SOFT, anchor="mm")
        frames.append(im)
    save(frames, os.path.join(OUT, name + ".gif"), 95)
    frames[4].save(os.path.join(OUT, name + ".png"))


def states(lang):
    words = {"en": ("Working", "Waiting for you", "Done", "Error", "Idle"), "fr": ("Au travail", "T'attend", "Terminé", "Erreur", "Au repos")}[lang]
    cw, z, frames = 290, 2, []
    for k in range(16):
        im = Image.new("RGB", (5 * (cw + 12) + 12, 260), NIGHT)
        d = ImageDraw.Draw(im)
        for row, word in enumerate(words):
            x = 12 + row * (cw + 12)
            card(d, (x, 12, x + cw, 248), CARDS[(0, 1, 2, 3, 0)[row]])
            f = frame("donkey", row, k if row in (0, 2) else k // 2, z)
            im.paste(f, (x + 9, 20), f)
            d.text((x + cw / 2, 222), word, font=font(24), fill=WHITE, anchor="mm")
        frames.append(im)
    save(frames, os.path.join(OUT, "states-%s.gif" % lang), 100)


def icon():
    im = Image.new("RGB", (1024, 1024), CARDS[0])
    f = SHEETS["donkey"].crop((W * 4, H, W * 5, H * 2)).crop((2, 14, 48, 60))
    f.paste((0, 0, 0, 0), (38, 0, 46, 17))  # the speech bubble
    f = f.resize((920, 920), 0)
    im.paste(f, (104, 104), f)
    im.save(os.path.join(ROOT, ".claude-plugin", "icon.png"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for n in ORDER:
        strip(n)
    hero()
    post("fr", "post-fr")
    post("en", "post-en")
    states("en")
    states("fr")
    icon()
