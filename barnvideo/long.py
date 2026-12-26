import math, os, random, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

LANG = sys.argv[1]            # "sv" or "en"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = f"{HERE}/count-with-me-{LANG}.mp4" if LANG == "en" else f"{HERE}/rakna-med-mig-sv.mp4"
W, H, FPS, S = 1280, 720, 30, 2
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
_fc = {}
def font(px):
    k = int(px * S)
    if k not in _fc: _fc[k] = ImageFont.truetype(FONT, k)
    return _fc[k]

TXT = {
 "sv": dict(
   title1="Räkna med mig!", title2="Siffror, färger och former",
   nums=["ETT","TVÅ","TRE","FYRA","FEM","SEX","SJU","ÅTTA","NIO","TIO"],
   colors=["RÖD","GUL","BLÅ","GRÖN","LILA","ORANGE"],
   shapes=["CIRKEL","KVADRAT","TRIANGEL","STJÄRNA","HJÄRTA"],
   b_balloons="Räkna ballonger", b_colors="Färger", b_shapes="Former",
   b_apples="Räkna äpplen", b_fish="Räkna fiskar", b_stars="Räkna stjärnor",
   b_together="Räkna tillsammans!", done="Bra jobbat!", bye="Vi ses snart!"),
 "en": dict(
   title1="Count with me!", title2="Numbers, colors and shapes",
   nums=["ONE","TWO","THREE","FOUR","FIVE","SIX","SEVEN","EIGHT","NINE","TEN"],
   colors=["RED","YELLOW","BLUE","GREEN","PURPLE","ORANGE"],
   shapes=["CIRCLE","SQUARE","TRIANGLE","STAR","HEART"],
   b_balloons="Count the balloons", b_colors="Colors", b_shapes="Shapes",
   b_apples="Count the apples", b_fish="Count the fish", b_stars="Count the stars",
   b_together="Let's count together!", done="Great job!", bye="See you soon!"),
}[LANG]

PAL = [(238,70,70),(255,200,40),(70,140,240),(70,190,100),(170,100,220),(255,140,40)]
NOTES = [523.25,587.33,659.25,698.46,783.99,880.00,987.77,1046.5,1174.66,1318.5]
random.seed(7)

def eob(x):
    x = max(0, min(1, x)); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def c01(x): return max(0.0, min(1.0, x))

# ---------------- timeline ----------------
segs = []; notes = []   # notes: (time, hz, kind)
t = 0.0
def add(kind, dur, **kw):
    global t
    segs.append(dict(kind=kind, t0=t, t1=t + dur, **kw)); t += dur
add("title", 4.0)
def counting(obj, bg, banner, n, step):
    global t
    add("banner", 2.0, bg=bg, text=banner)
    s0 = t
    add("count", n * step + 1.5, obj=obj, bg=bg, n=n, step=step)
    for i in range(n): notes.append((s0 + i * step + 0.05, NOTES[i], "x"))
counting("balloon", "day", TXT["b_balloons"], 10, 2.6)
add("banner", 2.0, bg="pastel", text=TXT["b_colors"])
for i in range(6):
    notes.append((t + 0.05, NOTES[i], "x")); add("color", 3.0, idx=i)
add("banner", 2.0, bg="pastel", text=TXT["b_shapes"])
for i in range(5):
    notes.append((t + 0.05, NOTES[i + 2], "x")); add("shape", 3.0, idx=i)
counting("apple", "day", TXT["b_apples"], 5, 2.6)
counting("fish", "water", TXT["b_fish"], 10, 2.2)
counting("star", "night", TXT["b_stars"], 10, 2.2)
add("banner", 2.0, bg="day", text=TXT["b_together"])
s0 = t
add("together", 10 * 1.6 + 1.0)
for i in range(10): notes.append((s0 + i * 1.6 + 0.05, NOTES[i], "x"))
s0 = t
add("finale", 8.0)
for j, hz in enumerate([523.25, 659.25, 783.99, 1046.5]): notes.append((s0 + 0.2 + j * 0.15, hz, "big"))
DUR = t
print("duration", DUR, flush=True)
def seg_at(tt):
    for s in segs:
        if s["t0"] <= tt < s["t1"]: return s
    return segs[-1]

# ---------------- drawing helpers ----------------
def mk(): return Image.new("RGB", (W * S, H * S))
def grad(im, top, bot):
    d = ImageDraw.Draw(im)
    for y in range(H * S):
        k = y / (H * S)
        d.line([(0, y), (W * S, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * k) for i in range(3)))
BG = {}
im = mk(); grad(im, (120, 195, 250), (220, 235, 245)); d = ImageDraw.Draw(im)
d.ellipse([(-200*S, 560*S), (700*S, 1100*S)], fill=(110, 200, 110))
d.ellipse([(400*S, 600*S), (1500*S, 1150*S)], fill=(90, 185, 100))
d.rectangle([(0, 690*S), (W*S, H*S)], fill=(90, 185, 100))
for _ in range(50):
    fx, fy, r = random.randint(0, W), random.randint(655, 715), random.randint(3, 5)
    d.ellipse([((fx-r)*S, (fy-r)*S), ((fx+r)*S, (fy+r)*S)], fill=(255, 255, 255))
    d.ellipse([((fx-1.5)*S, (fy-1.5)*S), ((fx+1.5)*S, (fy+1.5)*S)], fill=(255, 210, 60))
d.ellipse([((1130-55)*S, (110-55)*S), ((1130+55)*S, (110+55)*S)], fill=(255, 230, 90))
BG["day"] = im
im = mk(); grad(im, (255, 236, 200), (255, 214, 190)); BG["pastel"] = im
im = mk(); grad(im, (60, 170, 220), (10, 70, 140)); d = ImageDraw.Draw(im)
d.ellipse([(-200*S, 650*S), (900*S, 900*S)], fill=(235, 210, 150))
d.ellipse([(500*S, 670*S), (1500*S, 920*S)], fill=(225, 200, 140))
for x in (80, 1180):
    for k in range(5):
        d.ellipse([((x-12+k*3)*S, (700-k*40)*S), ((x+12+k*3)*S, (730-k*40)*S)], fill=(60, 170, 100))
BG["water"] = im
im = mk(); grad(im, (14, 18, 60), (50, 40, 110)); d = ImageDraw.Draw(im)
d.ellipse([((1120-48)*S, (110-48)*S), ((1120+48)*S, (110+48)*S)], fill=(250, 245, 210))
d.ellipse([((1100-44)*S, (100-44)*S), ((1100+44)*S, (100+44)*S)], fill=(20, 24, 70))
d.rectangle([(0, 690*S), (W*S, H*S)], fill=(25, 60, 55))
d.ellipse([(-200*S, 640*S), (800*S, 900*S)], fill=(25, 60, 55))
BG["night"] = im
TWINK = [(random.uniform(0, W), random.uniform(0, 380), random.uniform(0, 6)) for _ in range(60)]

def tx(dr, x, y, s, size, fill, stroke=6):
    if size < 4: return
    dr.text((x*S, y*S), s, font=font(size), fill=fill, anchor="mm", stroke_width=int(stroke*S), stroke_fill=(40, 40, 70))

def cloud(dr, cx, cy, s):
    for dx, dy, r in [(-40, 6, 28), (0, -8, 36), (42, 4, 30), (0, 14, 30)]:
        dr.ellipse([((cx+dx*s-r*s)*S, (cy+dy*s-r*s)*S), ((cx+dx*s+r*s)*S, (cy+dy*s+r*s)*S)], fill=(255, 255, 255))
CLOUDS = [(150, 120, 1.1, 14), (620, 70, 0.8, 9), (980, 220, 1.0, 12)]

def balloon(dr, cx, cy, r, col, tt, face=True, slen=9):
    sway = math.sin(tt * 2 + cx) * 5
    pts = [(cx + sway*(j/12) + math.sin(j*0.9+tt*3)*3, cy + r*1.2 + j*slen) for j in range(10)]
    dr.line([(x*S, y*S) for x, y in pts], fill=(70, 70, 90), width=int(3*S))
    bx, by = cx + sway, cy
    dr.polygon([((bx-7)*S, (by+r*1.25)*S), ((bx+7)*S, (by+r*1.25)*S), (bx*S, (by+r)*S)], fill=tuple(int(c*0.8) for c in col))
    dr.ellipse([((bx-r)*S, (by-r*1.2)*S), ((bx+r)*S, (by+r*1.2)*S)], fill=col, outline=(40, 40, 70), width=int(4*S))
    dr.ellipse([((bx-r*.55)*S, (by-r*.85)*S), ((bx-r*.25)*S, (by-r*.45)*S)], fill=tuple(min(255, c+70) for c in col))
    if face and r > 30:
        k = r / 78
        for ex in (-0.33, 0.33):
            dr.ellipse([((bx+ex*r-9*k)*S, (by-14*k)*S), ((bx+ex*r+9*k)*S, (by+8*k)*S)], fill=(255, 255, 255))
            dr.ellipse([((bx+ex*r-4*k)*S, (by-8*k)*S), ((bx+ex*r+4*k)*S, (by+4*k)*S)], fill=(30, 30, 50))
        dr.arc([((bx-24*k)*S, (by+2*k)*S), ((bx+24*k)*S, (by+38*k)*S)], 20, 160, fill=(40, 40, 70), width=int(4*S))

def star_pts(cx, cy, r, rot=0):
    pts = []
    for k in range(10):
        a = rot - math.pi/2 + k*math.pi/5; rr = r if k % 2 == 0 else r*0.45
        pts.append(((cx + rr*math.cos(a))*S, (cy + rr*math.sin(a))*S))
    return pts
def star(dr, cx, cy, r, col, tt, face=True):
    dr.polygon(star_pts(cx, cy, r, math.sin(tt*2+cx)*0.12), fill=col, outline=(40, 40, 70))
    dr.line(star_pts(cx, cy, r, math.sin(tt*2+cx)*0.12) + [star_pts(cx, cy, r, math.sin(tt*2+cx)*0.12)[0]], fill=(40, 40, 70), width=int(3*S))
    if face:
        for ex in (-0.22, 0.22):
            dr.ellipse([((cx+ex*r-4)*S, (cy-2)*S), ((cx+ex*r+4)*S, (cy+8)*S)], fill=(30, 30, 50))
        dr.arc([((cx-9)*S, (cy+4)*S), ((cx+9)*S, (cy+18)*S)], 20, 160, fill=(40, 40, 70), width=int(3*S))
def apple(dr, cx, cy, r, tt):
    dr.ellipse([((cx-r)*S, (cy-r*.9)*S), ((cx+r)*S, (cy+r*.95)*S)], fill=(225, 50, 50), outline=(40, 40, 70), width=int(4*S))
    dr.ellipse([((cx-r*.6)*S, (cy-r*.6)*S), ((cx-r*.3)*S, (cy-r*.2)*S)], fill=(255, 140, 140))
    dr.line([(cx*S, (cy-r*.85)*S), ((cx+4)*S, (cy-r*1.25)*S)], fill=(110, 70, 30), width=int(5*S))
    dr.ellipse([((cx+4)*S, (cy-r*1.3)*S), ((cx+r*.7)*S, (cy-r*.95)*S)], fill=(80, 190, 80), outline=(40, 40, 70), width=int(3*S))
    for ex in (-0.3, 0.3):
        dr.ellipse([((cx+ex*r-5)*S, (cy-6)*S), ((cx+ex*r+5)*S, (cy+6)*S)], fill=(255, 255, 255))
        dr.ellipse([((cx+ex*r-2.5)*S, (cy-3)*S), ((cx+ex*r+2.5)*S, (cy+3)*S)], fill=(30, 30, 50))
    dr.arc([((cx-14)*S, (cy+6)*S), ((cx+14)*S, (cy+26)*S)], 20, 160, fill=(40, 40, 70), width=int(3*S))
def fish(dr, cx, cy, r, col, tt):
    wob = math.sin(tt*5+cx) * 6
    dr.polygon([((cx-r*.8)*S, cy*S), ((cx-r*1.6)*S, (cy-r*.6+wob)*S), ((cx-r*1.6)*S, (cy+r*.6+wob)*S)], fill=col, outline=(40, 40, 70))
    dr.ellipse([((cx-r)*S, (cy-r*.65)*S), ((cx+r)*S, (cy+r*.65)*S)], fill=col, outline=(40, 40, 70), width=int(4*S))
    dr.ellipse([((cx+r*.4)*S, (cy-r*.3)*S), ((cx+r*.7)*S, (cy)*S)], fill=(255, 255, 255))
    dr.ellipse([((cx+r*.5)*S, (cy-r*.2)*S), ((cx+r*.62)*S, (cy-r*.05)*S)], fill=(30, 30, 50))
    dr.arc([((cx+r*.45)*S, (cy+r*.05)*S), ((cx+r*.85)*S, (cy+r*.35)*S)], 20, 160, fill=(40, 40, 70), width=int(3*S))

def positions(n):
    if n <= 5:
        x0 = 640 - (n-1)*120
        return [(x0 + i*240, 470) for i in range(n)], 70
    return [(160 + (i % 5)*240, 400 if i < 5 else 590) for i in range(n)], 46

def badge(dr, i, k, word_txt):
    col = PAL[i % 6]
    rr = 80 * c01(k) * (1 if k <= 1 else 1)
    if rr > 2:
        dr.ellipse([((640-rr)*S, (120-rr)*S), ((640+rr)*S, (120+rr)*S)], fill=col, outline=(40, 40, 70), width=int(6*S))
        tx(dr, 640, 118, str(i+1), 120*c01(k), (255, 255, 255), stroke=7)
    tx(dr, 640, 242, word_txt, 58*c01(k), (255, 255, 255), stroke=7)

CONF = [(random.uniform(0, W), random.uniform(-H, 0), random.uniform(90, 200), random.choice(PAL), random.uniform(0, 6)) for _ in range(90)]

def draw_bg(dr, im, name, tt):
    if name == "day":
        for cx, cy, s, sp in CLOUDS: cloud(dr, (cx + tt*sp) % (W+300) - 100, cy, s)
    elif name == "water":
        for k in range(14):
            bx = (k*97 + 40) % W; by = (700 - (tt*40 + k*53) % 720)
            dr.ellipse([((bx-6)*S, (by-6)*S), ((bx+6)*S, (by+6)*S)], outline=(220, 245, 255), width=int(2*S))
    elif name == "night":
        for x, y, ph in TWINK:
            a = 0.5 + 0.5*math.sin(tt*2 + ph); c = int(120 + 135*a)
            r = 2 + 2*a
            dr.ellipse([((x-r)*S, (y-r)*S), ((x+r)*S, (y+r)*S)], fill=(c, c, min(255, c+20)))

def draw_shape(dr, idx, cx, cy, r, col):
    o = (40, 40, 70); w = int(6*S)
    if idx == 0: dr.ellipse([((cx-r)*S, (cy-r)*S), ((cx+r)*S, (cy+r)*S)], fill=col, outline=o, width=w)
    elif idx == 1: dr.rounded_rectangle([((cx-r)*S, (cy-r)*S), ((cx+r)*S, (cy+r)*S)], radius=int(14*S), fill=col, outline=o, width=w)
    elif idx == 2: dr.polygon([(cx*S, (cy-r)*S), ((cx+r*1.1)*S, (cy+r*.9)*S), ((cx-r*1.1)*S, (cy+r*.9)*S)], fill=col, outline=o, width=w)
    elif idx == 3:
        p = star_pts(cx, cy, r*1.15); dr.polygon(p, fill=col); dr.line(p + [p[0]], fill=o, width=w)
    else:
        pts = []
        for k in range(120):
            a = k/120*2*math.pi
            x = 16*math.sin(a)**3; y = 13*math.cos(a) - 5*math.cos(2*a) - 2*math.cos(3*a) - math.cos(4*a)
            pts.append(((cx + x*r/16)*S, (cy - y*r/16)*S))
        dr.polygon(pts, fill=col); dr.line(pts + [pts[0]], fill=o, width=w)

def frame(tt):
    s = seg_at(tt); k = s["kind"]; lt = tt - s["t0"]
    bgname = s.get("bg", "day" if k in ("title", "finale") else "pastel")
    im = BG[bgname].copy(); dr = ImageDraw.Draw(im)
    draw_bg(dr, im, bgname, tt)
    if k == "title":
        a = eob(lt/0.9)
        tx(dr, 640, 200 - (1-a)*300, TXT["title1"], 100, (255, 255, 255))
        tx(dr, 640, 320 - (1-a)*400, TXT["title2"], 52, (255, 230, 90))
        for i in range(5):
            kk = c01((lt - 0.8 - i*0.12)/1.6)
            if kk > 0: balloon(dr, 180 + i*240, 790 - kk*270 + math.sin(tt*2+i)*6, 50, PAL[i], tt, face=False)
    elif k == "banner":
        a = eob(lt/0.6)
        tx(dr, 640, 360, s["text"], 84*c01(a), (255, 255, 255) if s["bg"] != "pastel" else (255, 255, 255))
    elif k == "count":
        n, step, obj = s["n"], s["step"], s["obj"]
        pos, r = positions(n)
        for i in range(n):
            ti = lt - i*step
            if ti < 0: continue
            a = eob(ti/0.6); rr = r*a
            if rr < 4: continue
            cx, cy = pos[i]
            pulse = 1 + 0.08*math.sin(ti*9)*math.exp(-ti*2)
            if obj == "balloon":
                balloon(dr, cx, cy + math.sin(tt*2.2+i)*8, rr*pulse, PAL[i % 5], tt, slen=5 if n > 5 else 9)
            elif obj == "star":
                star(dr, cx, cy + math.sin(tt*2+i)*6, rr*pulse*1.1, (255, 225, 80), tt)
            elif obj == "apple":
                apple(dr, cx, cy, rr*pulse, tt)
            else:
                fish(dr, cx + math.sin(tt*1.5+i)*14, cy + math.sin(tt*2+i)*8, rr*pulse, PAL[i % 6], tt)
        cur = min(n-1, int(lt // step))
        badge(dr, cur, eob((lt - cur*step)/0.5), TXT["nums"][cur])
    elif k == "color":
        i = s["idx"]; a = eob(lt/0.6)
        draw_shape(dr, 0, 640, 300, 170*c01(a), PAL[i])
        tx(dr, 640, 560, TXT["colors"][i], 96*c01(a), PAL[i] if i != 1 else (255, 205, 40), stroke=8)
    elif k == "shape":
        i = s["idx"]; a = eob(lt/0.6)
        draw_shape(dr, i, 640, 300, 160*c01(a), PAL[(i+1) % 6])
        tx(dr, 640, 560, TXT["shapes"][i], 96*c01(a), (255, 255, 255), stroke=8)
    elif k == "together":
        cur = min(9, int(lt // 1.6)); ti = lt - cur*1.6
        a = eob(ti/0.4)
        tx(dr, 640, 270, str(cur+1), 300*c01(a), PAL[cur % 6], stroke=12)
        tx(dr, 640, 470, TXT["nums"][cur], 90*c01(a), (255, 255, 255), stroke=8)
        for j in range(cur+1):
            sx = 640 + (j - cur/2)*64
            star(dr, sx, 610, 24*(1 if j < cur else c01(a)), (255, 225, 80), tt, face=False)
    elif k == "finale":
        a = eob(lt/0.8)
        tx(dr, 640, 260, TXT["done"], 130*c01(a), (255, 230, 90), stroke=10)
        if lt > 3: tx(dr, 640, 420, TXT["bye"], 70*c01(eob((lt-3)/0.7)), (255, 255, 255), stroke=8)
        for i in range(6):
            balloon(dr, 140 + i*200, 560 + math.sin(tt*2+i)*10, 46, PAL[i], tt, face=False)
        for x, y0, sp, col, ph in CONF:
            y = (y0 + lt*sp + 60) % (H+120) - 60
            xx = x + math.sin(lt*2 + ph)*25
            dr.rectangle([(xx*S, y*S), ((xx+12)*S, (y+8)*S)], fill=col)
    return im.resize((W, H), Image.BILINEAR)

# ---------------- audio ----------------
SR = 44100; N = int(DUR*SR); audio = np.zeros(N)
def put(sig, start):
    i = int(start*SR)
    if i >= N: return
    n = min(len(sig), N-i); audio[i:i+n] += sig[:n]
def xylo(hz, dur=0.9, vol=0.35):
    x = np.arange(int(dur*SR))/SR
    s = np.sin(2*np.pi*hz*x) + 0.35*np.sin(2*np.pi*hz*3*x) + 0.12*np.sin(2*np.pi*hz*6*x)
    return s*np.exp(-x*5.5)*vol*np.minimum(1, x*800)
def pad(hz, dur, vol=0.08):
    x = np.arange(int(dur*SR))/SR
    env = np.minimum(1, x*8)*np.minimum(1, (dur-x)*8)
    return (np.sin(2*np.pi*hz*x) + 0.3*np.sin(2*np.pi*hz*2*x))*vol*env
beat = 60/108
scale = [261.63, 293.66, 329.63, 392.00, 440.00, 523.25]
chords = [130.81, 174.61, 196.00, 130.81, 110.00, 174.61, 196.00, 196.00]
melodies = [[0,2,4,2,3,1,2,0,4,3,2,1,2,4,5,4],[5,4,2,4,3,2,1,2,0,2,4,3,2,1,0,1],[0,1,2,4,2,1,0,2,3,4,5,4,3,2,1,0]]
for b in range(int(DUR/beat)+1):
    t0 = b*beat; m = melodies[(b//16) % 3]
    put(xylo(scale[m[b % 16]], 0.5, 0.10), t0)
    if b % 4 == 0: put(pad(chords[(b//4) % 8], beat*4, 0.09), t0)
for tm, hz, kind in notes:
    put(xylo(hz, 1.1, 0.5 if kind == "x" else 0.45), tm)
    if kind == "x": put(xylo(hz*2, 0.6, 0.16), tm)
audio = np.tanh(audio*1.2)*0.8
audio[-int(1.5*SR):] *= np.linspace(1, 0, int(1.5*SR))
wavp = f"{HERE}/audio-{LANG}.wav"
with wave.open(wavp, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((audio*32767).astype("<i2").tobytes())

p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
    "-r", str(FPS), "-i", "-", "-i", wavp, "-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p", "-crf", "21",
    "-c:a", "aac", "-b:a", "160k", "-shortest", OUT], stdin=subprocess.PIPE)
for f in range(int(DUR*FPS)):
    p.stdin.write(frame(f/FPS).tobytes())
p.stdin.close(); p.wait()
print("klart", OUT, flush=True)
