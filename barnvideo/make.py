import math, os, random, subprocess, wave, struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, S = 1280, 720, 30, 2          # S = supersampling
DUR = 27.0
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def font(px): return ImageFont.truetype(FONT, int(px * S))

BAL = [  # name, word, rgb, note(Hz)
    ("RÖD",  "ETT",  (238, 70, 70),   523.25),
    ("GUL",  "TVÅ",  (255, 200, 40),  587.33),
    ("BLÅ",  "TRE",  (70, 140, 240),  659.25),
    ("GRÖN", "FYRA", (70, 190, 100),  783.99),
    ("LILA", "FEM",  (170, 100, 220), 880.00),
]
XS = [180, 420, 660, 900, 1120]   # balloon x centres
T0 = 3.0; STEP = 3.4
t_in = [T0 + i * STEP for i in range(5)]
T_END_COUNT = T0 + 5 * STEP        # 20.0
random.seed(4)

def ease_out_back(x):
    x = max(0, min(1, x)); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def clamp01(x): return max(0.0, min(1.0, x))

# ---------- background ----------
bg = Image.new("RGB", (W * S, H * S))
d = ImageDraw.Draw(bg)
for y in range(H * S):
    k = y / (H * S)
    d.line([(0, y), (W * S, y)], fill=(int(120 + 100 * k), int(195 + 40 * k), int(250 - 10 * k)))
d.ellipse([(-200 * S, 560 * S), (700 * S, 1100 * S)], fill=(110, 200, 110))
d.ellipse([(400 * S, 600 * S), (1500 * S, 1150 * S)], fill=(90, 185, 100))
d.rectangle([(0, 690 * S), (W * S, H * S)], fill=(90, 185, 100))
for _ in range(40):  # flowers
    fx, fy = random.randint(0, W), random.randint(650, 715)
    r = random.randint(3, 5)
    d.ellipse([((fx - r) * S, (fy - r) * S), ((fx + r) * S, (fy + r) * S)], fill=(255, 255, 255))
    d.ellipse([((fx - 1.5) * S, (fy - 1.5) * S), ((fx + 1.5) * S, (fy + 1.5) * S)], fill=(255, 210, 60))
sun = (1130, 110)
d.ellipse([((sun[0] - 55) * S, (sun[1] - 55) * S), ((sun[0] + 55) * S, (sun[1] + 55) * S)], fill=(255, 230, 90))

def cloud(dr, cx, cy, s):
    for dx, dy, r in [(-40, 6, 28), (0, -8, 36), (42, 4, 30), (0, 14, 30)]:
        dr.ellipse([((cx + dx * s - r * s) * S, (cy + dy * s - r * s) * S),
                    ((cx + dx * s + r * s) * S, (cy + dy * s + r * s) * S)], fill=(255, 255, 255))
CLOUDS = [(150, 120, 1.1, 14), (620, 70, 0.8, 9), (980, 200, 1.0, 12)]

def tx(dr, x, y, s, size, fill, stroke=6, anchor="mm"):
    if size < 4: return
    dr.text((x * S, y * S), s, font=font(size), fill=fill, anchor=anchor,
            stroke_width=int(stroke * S), stroke_fill=(40, 40, 70))

def balloon(dr, cx, cy, r, col, tt, face=True, alpha_k=1.0):
    sway = math.sin(tt * 2 + cx) * 6
    # string
    pts = [(cx + sway * (j / 12) + math.sin(j * 0.9 + tt * 3) * 3, cy + r * 1.2 + j * 9) for j in range(13)]
    dr.line([(x * S, y * S) for x, y in pts], fill=(70, 70, 90), width=int(3 * S))
    bx, by = cx + sway, cy
    dr.polygon([((bx - 8) * S, (by + r * 1.25) * S), ((bx + 8) * S, (by + r * 1.25) * S),
                (bx * S, (by + r * 1.0) * S)], fill=tuple(int(c * 0.8) for c in col))
    dr.ellipse([((bx - r) * S, (by - r * 1.2) * S), ((bx + r) * S, (by + r * 1.2) * S)],
               fill=col, outline=(40, 40, 70), width=int(4 * S))
    dr.ellipse([((bx - r * 0.55) * S, (by - r * 0.85) * S), ((bx - r * 0.25) * S, (by - r * 0.45) * S)],
               fill=tuple(min(255, c + 70) for c in col))
    if face:
        for ex in (-0.33, 0.33):
            dr.ellipse([((bx + ex * r - 9) * S, (by - 14) * S), ((bx + ex * r + 9) * S, (by + 8) * S)], fill=(255, 255, 255))
            dr.ellipse([((bx + ex * r - 4) * S, (by - 8) * S), ((bx + ex * r + 4) * S, (by + 4) * S)], fill=(30, 30, 50))
        dr.arc([((bx - 24) * S, (by + 2) * S), ((bx + 24) * S, (by + 38) * S)], 20, 160,
               fill=(40, 40, 70), width=int(4 * S))

CONF = [(random.uniform(0, W), random.uniform(-H, 0), random.uniform(80, 200),
         random.choice([b[2] for b in BAL]), random.uniform(0, 6)) for _ in range(70)]

def frame(t):
    im = bg.copy(); dr = ImageDraw.Draw(im)
    for cx, cy, s, sp in CLOUDS:
        cloud(dr, (cx + t * sp) % (W + 300) - 100, cy, s)
    # title
    if t < T0 + 0.2:
        k = ease_out_back(t / 0.9)
        tx(dr, W / 2, 190 * k - 30 + (1 - k) * -250, "Räkna med", 92, (255, 255, 255))
        tx(dr, W / 2, 300 * k - 30 + (1 - k) * -300 + 0, "ballongerna!", 92, (255, 230, 90))
    # balloons
    for i, (nm, wd, col, hz) in enumerate(BAL):
        ti = t - t_in[i]
        if t >= T_END_COUNT + 1.0:   # finale: float up
            up = (t - (T_END_COUNT + 1.0)) ** 2 * 45
        else:
            up = 0
        if ti < 0 and t > 1.0:
            pass
        if ti < -0.0 and not (t < T0):
            continue
        if t < T0:   # title: teaser balloons drift up from the bottom
            kk = clamp01((t - 0.6 - i * 0.1) / 1.6)
            by = 760 - kk * (760 - 520) + math.sin(t * 2 + i) * 6
            if kk > 0: balloon(dr, XS[i], by, 52, col, t, face=False)
            continue
        k = ease_out_back(ti / 0.7)
        r = 78 * k
        if r < 4: continue
        y = 470 + math.sin(t * 2.2 + i) * 10 - up
        pulse = 1 + 0.08 * math.sin(max(0, ti) * 9) * math.exp(-max(0, ti) * 2)
        balloon(dr, XS[i], y, r * pulse, col, t)
        # colour name under balloon
        if ti > 0.6 and t < T_END_COUNT + 1.0 + 0.01:
            tx(dr, XS[i], 640, nm, 44, col if i != 1 else (255, 215, 60), stroke=5)
    # counter number
    for i in range(5):
        ti = t - t_in[i]
        if 0 <= ti < STEP:
            k = ease_out_back(ti / 0.5)
            col = BAL[i][2]
            cx, cy, rr = W / 2, 130, 90 * k
            if rr > 2:
                dr.ellipse([((cx - rr) * S, (cy - rr) * S), ((cx + rr) * S, (cy + rr) * S)],
                           fill=col, outline=(40, 40, 70), width=int(6 * S))
                tx(dr, cx, cy - 2, str(i + 1), 130 * k, (255, 255, 255), stroke=7)
            tx(dr, W / 2, 262, BAL[i][1], 64 * clamp01(k), (255, 255, 255), stroke=7)
    # finale text
    if T_END_COUNT <= t < T_END_COUNT + 1.0:
        k = ease_out_back((t - T_END_COUNT) / 0.6)
        tx(dr, W / 2, 130, "Fem ballonger!", 84 * clamp01(k), (255, 255, 255), stroke=8)
    if t >= T_END_COUNT + 1.0:
        k = ease_out_back((t - T_END_COUNT - 1.0) / 0.8)
        tx(dr, W / 2, 330, "Bra jobbat!", 120 * clamp01(k), (255, 230, 90), stroke=9)
        for x, y0, sp, col, ph in CONF:
            tt = t - T_END_COUNT - 1.0
            y = (y0 + tt * sp + 60) % (H + 120) - 60 if tt > 0 else -50
            xx = x + math.sin(tt * 2 + ph) * 25
            dr.rectangle([(xx * S, y * S), ((xx + 12) * S, (y + 8) * S)], fill=col)
    return im.resize((W, H), Image.BILINEAR)

# ---------- audio ----------
SR = 44100
N = int(DUR * SR)
audio = np.zeros(N)
def add(sig, start):
    i = int(start * SR)
    if i >= N: return
    n = min(len(sig), N - i); audio[i:i + n] += sig[:n]
def xylo(hz, dur=0.9, vol=0.35):
    t = np.arange(int(dur * SR)) / SR
    s = (np.sin(2 * np.pi * hz * t) + 0.35 * np.sin(2 * np.pi * hz * 3 * t) + 0.12 * np.sin(2 * np.pi * hz * 6 * t))
    return s * np.exp(-t * 5.5) * vol * np.minimum(1, t * 800)
def pad(hz, dur, vol=0.07):
    t = np.arange(int(dur * SR)) / SR
    env = np.minimum(1, t * 8) * np.minimum(1, (dur - t) * 8)
    return (np.sin(2 * np.pi * hz * t) + 0.3 * np.sin(2 * np.pi * hz * 2 * t)) * vol * env

beat = 60 / 108
penta = [261.63, 293.66, 329.63, 392.00, 440.00, 523.25]
pat = [0, 2, 4, 2, 3, 1, 2, 0, 4, 3, 2, 1, 2, 4, 5, 4]
bass = [130.81, 130.81, 174.61, 196.00]
for b in range(int(DUR / beat) + 1):
    t0 = b * beat
    add(xylo(penta[pat[b % 16]], 0.5, 0.12), t0)
    if b % 4 == 0:
        add(pad(bass[(b // 4) % 4], beat * 4, 0.10), t0)
for i, (_, _, _, hz) in enumerate(BAL):
    add(xylo(hz, 1.1, 0.5), t_in[i] + 0.05)
    add(xylo(hz * 2, 0.6, 0.18), t_in[i] + 0.05)
for j, hz in enumerate([523.25, 659.25, 783.99, 1046.5]):
    add(xylo(hz, 1.4, 0.45), T_END_COUNT + 1.0 + j * 0.14)
audio = np.tanh(audio * 1.2) * 0.8
audio[-int(0.8 * SR):] *= np.linspace(1, 0, int(0.8 * SR))
with wave.open(HERE + "/audio.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((audio * 32767).astype("<i2").tobytes())

# ---------- video ----------
p = subprocess.Popen(
    ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
     "-r", str(FPS), "-i", "-", "-i", HERE + "/audio.wav",
     "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-c:a", "aac", "-b:a", "160k",
     "-shortest", HERE + "/rakna-med-ballongerna.mp4"],
    stdin=subprocess.PIPE)
for f in range(int(DUR * FPS)):
    p.stdin.write(frame(f / FPS).tobytes())
p.stdin.close(); p.wait()
print("klart")
