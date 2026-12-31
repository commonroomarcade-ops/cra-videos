"""make.py voice IDS | stills ID t1 t2 ... | full IDS      Renders the prediction videos."""
import base64, functools, http.server, json, os, subprocess, sys, threading, time
from pathlib import Path
import numpy as np
import soundfile as sf
from playwright.sync_api import sync_playwright

here = Path(__file__).parent
(here / "build").mkdir(exist_ok=True); (here / "final").mkdir(exist_ok=True)
FPS, SR = 30, 24000
CAST = {"narr": ("bf_emma", 1.14, 1.0), "pinky": ("af_heart", 1.12, 1.0), "crumbs": ("bm_george", 1.08, .94), "admiral": ("bm_fable", 1.1, 1.07),
        "tock": ("am_puck", 1.14, 1.07), "steam": ("bf_emma", 1.02, .97), "king": ("bm_lewis", .98, .86), "frost": ("am_michael", 1.02, .93), "prickle": ("bf_isabella", 1.08, 1.0)}


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


def serve():
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(here)))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s.server_address[1]


def browser(p, port):
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    page = b.new_page(viewport={"width": 1080, "height": 1920})
    page.on("pageerror", lambda e: print("PAGE ERROR", e))
    page.on("console", lambda m: print("console", m.text[:300]) if m.type == "error" and "404" not in m.text else None)
    page.goto(f"http://127.0.0.1:{port}/page.html"); page.wait_for_function("window.ready", timeout=60000)
    return b, page


def voice(metas):
    from kokoro_onnx import Kokoro
    k = Kokoro(str(here / "kokoro-full.onnx"), str(here / "voices.bin"))
    for m in metas:
        t, out, beats, spans = .12, [np.zeros(int(.12 * SR))], {}, []
        for l in m["lines"]:
            v, sp, pitch = CAST[l["who"]]
            if l.get("say"):
                a, sr = k.create(l["say"].replace("StudySprint", "Study Sprint"), voice=v, speed=sp * l.get("rate", 1) / pitch, lang="en-gb" if v[0] == "b" else "en-us")
                if pitch != 1:
                    n = int(len(a) / pitch); a = np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a)
                loud = np.where(abs(a) > .01)[0]; a = a[max(0, loud[0] - 200):loud[-1] + 900]
                a = a * .3 / max(.05, np.sqrt(np.mean(a[abs(a) > .01] ** 2)) * 2.2)
            else:
                a = np.zeros(int(l.get("hold", .1) * SR))
            d = len(a) / SR; beats[l["id"]] = [round(t, 3), round(t + d, 3)]; spans.append((l["who"], t, a))
            out += [a, np.zeros(int(l["gap"] * SR))]; t += d + int(l["gap"] * SR) / SR
        beats["total"] = round(t, 3); env = {}
        for who, s, a in spans:
            e = env.setdefault(who, [0.0] * (int(t * FPS) + 2))
            for i in range(int(len(a) / SR * FPS)):
                w = a[int(i * SR / FPS):int((i + 1) * SR / FPS)]; j = int(s * FPS) + i
                if len(w) and j < len(e): e[j] = round(min(1, float(np.sqrt(np.mean(w ** 2))) * 9), 2)
        beats["env"] = env
        sf.write(here / f"build/{m['id']}.wav", np.concatenate(out), SR); json.dump(beats, open(here / f"build/{m['id']}.json", "w"))
        print(m["id"], round(t, 1), "s", {a: b[0] for a, b in beats.items() if isinstance(b, list)})


# ---- sound: everything is synthesised here, so there is nothing to license
def tone(f, d, a, dec=5, harm=((1, 1), (4, .22), (9.2, .05)), att=.003):
    t = np.arange(int(d * SR)) / SR
    return a * sum(h * np.sin(2 * np.pi * f * m * t) * np.exp(-t * dec * (1 + .5 * i) / d) for i, (m, h) in enumerate(harm)) * np.minimum(1, t / att)


def noise(d, a, dec, lo=.0, seed=1):
    n = np.random.default_rng(seed).normal(size=int(d * SR)); t = np.arange(len(n)) / SR
    if lo: n = np.convolve(n, np.ones(int(lo)) / lo, "same")
    return a * n * np.exp(-t * dec)


def sweep(f0, f1, d, a):
    t = np.arange(int(d * SR)) / SR; f = f0 * (f1 / f0) ** (t / d)
    return a * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d)


def fx(kind, i=0):
    if kind == "tick": return tone(1250, .07, .13, 6, ((1, 1), (2.7, .4)))
    if kind == "soft": return tone(900, .05, .05, 6)
    if kind == "knock": return tone(420, .09, .13, 7, ((1, 1), (2.3, .5)))
    if kind == "pop": return sweep(380, 900, .09, .2)
    if kind == "ding": return np.concatenate([np.pad(tone(f, 1.1, .11, 5), (int(k * .07 * SR), int((2 - k) * .07 * SR))) for k, f in enumerate((784, 988, 1319))]).reshape(3, -1).sum(0)
    if kind == "buzz": return np.sign(np.sin(2 * np.pi * 118 * np.arange(int(.32 * SR)) / SR)) * .05
    if kind == "whoosh": w = noise(.45, .32, 0, 14, 3); return w * np.sin(np.pi * np.arange(len(w)) / len(w)) ** 2
    if kind == "fizz": w = noise(1.9, .10, .6, 2, 4); return w * np.minimum(1, np.arange(len(w)) / 2000)
    if kind == "thud": return tone(74, .35, .5, 7, ((1, 1), (2, .3))) + np.pad(noise(.08, .18, 40, 6), (0, int(.35 * SR) - int(.08 * SR)))
    if kind == "burst": return noise(.35, .5, 14, 3, 5) + np.pad(sweep(700, 120, .3, .25), (0, int(.35 * SR) - int(.3 * SR)))
    if kind == "up": return sweep(300, 760, .5, .16)
    if kind == "down": return sweep(760, 260, .55, .16)
    if kind == "pour": w = noise(1.3, .16, 0, 5, 6); return w * np.sin(np.pi * np.arange(len(w)) / len(w)) ** .5
    if kind == "quack": return sweep(620, 380, .13, .16) * np.sign(np.sin(2 * np.pi * 95 * np.arange(int(.13 * SR)) / SR))
    raise KeyError(kind)


KEYS = [(0, 104, [0, 5, 3, 4]), (2, 112, [0, 3, 4, 0]), (-3, 98, [0, 4, 5, 3]), (5, 108, [5, 3, 0, 4]), (-1, 118, [0, 5, 1, 4]), (3, 122, [0, 0, 3, 4]), (-5, 94, [5, 4, 3, 4]), (7, 116, [0, 3, 0, 4])]


def music(n, which):
    shift, bpm, prog = KEYS[which % len(KEYS)]; beat = 60 / bpm; m = np.zeros(n + SR * 3); scale = [0, 2, 4, 5, 7, 9, 11]
    note = lambda deg, octv=0: 261.63 * 2 ** ((shift + scale[deg % 7] + 12 * (deg // 7 + octv)) / 12)
    pats = [[0, 2, 4, 2, 7, 4, 2, 4], [0, 4, 2, 4, 7, 4, 9, 4], [0, 2, 4, 7, 4, 2, 4, 2], [7, 4, 2, 4, 0, 2, 4, 2]]; pat = pats[which % 4]
    add = lambda t0, s: m.__setitem__(slice(int(t0 * SR), int(t0 * SR) + len(s)), m[int(t0 * SR):int(t0 * SR) + len(s)] + s)
    k = 0
    while k * beat / 2 < n / SR:
        t0 = k * beat / 2; root = prog[(k // 8) % 4]
        add(t0, tone(note(root + pat[k % 8], 0), .42, .05 if k % 2 else .065, 6))
        if k % 4 == 0: add(t0, tone(note(root, -2), .6, .13, 4, ((1, 1), (2, .35))))
        if k % 4 == 2: add(t0, noise(.07, .035, 60, 0, k + 1))
        if k % 2 == 1: add(t0, noise(.03, .014, 110, 0, k + 2))
        if k % 16 == 14: add(t0, tone(note(root + 9, 0), .5, .035, 5))
        k += 1
    return m[:n]


def mix(vid, sfx, which, total):
    v, _ = sf.read(here / f"build/{vid}.wav"); n = int(total * SR); v = np.pad(v, (0, max(0, n - len(v))))[:n]
    m = music(n, which); e = np.convolve(abs(v), np.ones(2400) / 2400, "same"); m *= 1 - .5 * np.clip(e * 14, 0, 1)      # music dips under speech
    x = v * 1.0 + m * .95
    for i, (t, kind) in enumerate(sfx):
        s = fx(kind, i); a = int(max(0, t) * SR); b = min(n, a + len(s))
        if a < n: x[a:b] += s[:b - a]
    f = int(.12 * SR); x[-f:] *= np.linspace(1, .2, f)
    x = np.tanh(x * 1.15); sf.write(here / f"build/{vid}.mix.wav", x / max(1, abs(x).max() / .97), SR)


def main():
    cmd, args = sys.argv[1], sys.argv[2:]; port = serve()
    with sync_playwright() as p:
        b, page = browser(p, port)
        ids = page.evaluate("Object.keys(VIDEOS)")
        want = [i for i in ids if not args or any(i.startswith(a) for a in (args if cmd != "stills" else args[:1]))]
        if cmd == "voice":
            metas = [page.evaluate("i=>meta(i)", i) for i in want]; b.close(); return voice(metas)
        for vid in want:
            B = json.load(open(here / f"build/{vid}.json")); page.evaluate("async a=>{await load(a[0],a[1])}", [vid, B])
            grab = lambda t: base64.b64decode(page.evaluate("t=>{draw(t);return c.toDataURL('image/jpeg',.94).split(',')[1]}", t))
            if cmd == "stills":
                ts = [float(x) for x in args[1:]] or [0] + [min(B["total"] - .5, v[1] - .05) for k, v in B.items() if isinstance(v, list)]
                for i, t in enumerate(ts): (here / f"build/st{i:02d}.jpg").write_bytes(grab(t))
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-start_number", "0", "-i", str(here / "build/st%02d.jpg"), "-frames:v", "1", "-vf", f"trim=end_frame={len(ts)},scale=400:-1,tile={min(5, len(ts))}x{-(-len(ts) // 5)}", str(here / f"build/{vid}.sheet.jpg")], check=True)
                for f in (here / "build").glob("st*.jpg"): f.unlink()
                continue
            t0 = time.time(); m = page.evaluate("i=>meta(i)", vid); mix(vid, page.evaluate("sfx()"), m["music"], B["total"])
            tmp, out = here / f"build/{vid}.tmp.mp4", here / f"final/{vid}.mp4"
            ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(FPS), "-i", "-", "-i", str(here / f"build/{vid}.mix.wav"), "-vf", "scale=out_range=tv:out_color_matrix=bt709,format=yuv420p",
                                   "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-af", "loudnorm=I=-14.5:TP=-1.5", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(tmp)], stdin=subprocess.PIPE)
            for i in range(int(B["total"] * FPS)): ff.stdin.write(grab(i / FPS))
            ff.stdin.close()
            if ff.wait() == 0: tmp.rename(out); print(vid, round(B["total"], 1), "s in", round(time.time() - t0), "s", flush=True)
        b.close()


if __name__ == "__main__": main()
