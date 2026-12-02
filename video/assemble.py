"""Lays the scene frames and the four gameplay clips end to end into one numbered frame folder,
writes the caption timings and builds the sound track (music + effects on the real game events).
usage: python assemble.py <scenes_dir> <capture_dir> <out_dir>"""
import json, pathlib, shutil, sys, wave
import numpy as np
scn, cap, out = map(pathlib.Path, sys.argv[1:4])
frames = out / "frames"; shutil.rmtree(frames, ignore_errors=True); frames.mkdir(parents=True)
FPS, SR = 30, 44100
# (folder, first frame, last frame, caption)
CLIPS = [("L1", 12, 185, "Real gravity bends every shot"),
         ("L3", 20, 197, "Asteroids orbit and collide"),
         ("L5", 20, 155, "A black hole warps space"),
         ("L6", 28, 298, "6 levels  ·  18/18 stars  ·  one prompt")]
n = 0
for f in sorted(scn.glob("s*.png")): shutil.copy(f, frames / f"v{n:05d}.png"); n += 1
scene_end = n
captions, events = [], []
for name, a, b, cap_text in CLIPS:
    start = n
    for i in range(a, b + 1): shutil.copy(cap / name / f"f{i:05d}.png", frames / f"v{n:05d}.png"); n += 1
    captions.append((start / FPS + .15, n / FPS - .1, cap_text))
    for e in json.loads((cap / name / "events.json").read_text()):
        if a <= e[0] <= b: events.append(((start + e[0] - a) / FPS, e[1], e[2] if len(e) > 2 else 0))
dur = n / FPS
(out / "timeline.json").write_text(json.dumps({"frames": n, "duration": dur, "scene_end": scene_end / FPS, "captions": captions, "events": events}, indent=1))

# ---- sound ----
t = np.arange(int(dur * SR)) / SR
mix = np.zeros_like(t)
def add(start, sig):
    i = int(start * SR); j = min(len(mix), i + len(sig)); mix[i:j] += sig[: j - i]
def tone(f, d, vol, kind="sine", decay=6.0):
    tt = np.arange(int(d * SR)) / SR; ph = 2 * np.pi * f * tt
    w = np.sin(ph) if kind == "sine" else (2 * (tt * f % 1) - 1) if kind == "saw" else np.sign(np.sin(ph)) * .5
    return w * np.exp(-tt * decay) * vol * np.minimum(1, tt * 400)
rng = np.random.default_rng(3)
BPM = 124; beat = 60 / BPM
music_start = 2.05                                      # the beat drops when the prompt is sent
# A-minor progression, bass + arpeggio + kick + hats
prog = [(110.0, [220, 261.6, 329.6]), (87.3, [174.6, 220, 261.6]), (130.8, [261.6, 329.6, 392]), (98.0, [196, 246.9, 293.7])]
k = 0; tb = music_start
while tb < dur - .2:
    bar = int(k // 8) % 4; root, chord = prog[bar]
    if k % 2 == 0:  # kick on every beat
        kt = np.arange(int(.25 * SR)) / SR; add(tb, np.sin(2 * np.pi * (50 + 90 * np.exp(-kt * 30)) * kt) * np.exp(-kt * 9) * .55)
        add(tb, tone(root, beat * .9, .16, "saw", 5))
    add(tb + .002, rng.standard_normal(int(.04 * SR)) * np.exp(-np.arange(int(.04 * SR)) / SR * 90) * .07)   # hat
    add(tb, tone(chord[k % 3] * 2, beat * .5, .06, "sine", 7))
    k += 1; tb += beat / 2
# a soft pad under the hook
for f in (220, 261.6, 329.6):
    pad = np.sin(2 * np.pi * f * t[: int(2.1 * SR)]) * .035 * np.minimum(1, t[: int(2.1 * SR)] * 2)
    add(0, pad)
# typing clicks while the prompt types, a whoosh on send
for i in range(40): add(.55 + i * 1.35 / 40, rng.standard_normal(int(.012 * SR)) * .05)
sw = np.arange(int(.5 * SR)) / SR; add(2.0, rng.standard_normal(len(sw)) * np.sin(np.pi * sw / .5) * .12)
# ticks for the build checklist
for i in range(6): add(scene_end / FPS - 5.0 + .3 + i * .55, tone(1320, .12, .08, "sine", 30))
for at, kind, val in events:
    if kind == "launch":
        d = .45; tt = np.arange(int(d * SR)) / SR
        add(at, np.sin(2 * np.pi * (180 * tt + 900 * tt * tt)) * np.exp(-tt * 5) * .16 + rng.standard_normal(len(tt)) * np.exp(-tt * 9) * .05)
    elif kind == "star":
        f = 880 * (1.12 ** val); add(at, tone(f, .35, .15, "sine", 8)); add(at + .07, tone(f * 1.5, .4, .12, "sine", 7))
    elif kind == "win":
        for i, f in enumerate((523, 659, 784, 1047)): add(at + i * .08, tone(f, .5, .13, "sq", 5))
mix = np.tanh(mix * 1.4) * .8
st = np.stack([mix, mix], 1)
with wave.open(str(out / "audio.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype("<i2").tobytes())
print("frames", n, "duration", round(dur, 2), "events", len(events))
