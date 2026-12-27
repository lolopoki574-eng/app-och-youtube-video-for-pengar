"""Pip och vännerna som linjeteckningar i SVG. Varje figur ritas i en ruta på 200 x 220.
color=False ger en målarbild (vita ytor), color=True ger figuren i filmens färger."""
import math

INK = '#1d1d24'


class Pen:
    def __init__(self, color):
        self.color = color

    def f(self, c):
        return c if self.color else '#fff'

    def e(self, cx, cy, rx, ry, c='#fff', rot=0, w=3.2):
        t = f' transform="rotate({rot} {cx} {cy})"' if rot else ''
        return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{self.f(c)}" stroke="{INK}" stroke-width="{w}"{t}/>'

    def p(self, d, c='#fff', w=3.2):
        return f'<path d="{d}" fill="{self.f(c)}" stroke="{INK}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'

    def line(self, d, w=3.2):
        return f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'

    def eyes(self, y, dx, r=9, iris=None):
        out = ''
        for x in (100 - dx, 100 + dx):
            if iris and self.color:
                out += f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*1.15}" fill="{iris}" stroke="{INK}" stroke-width="2"/>'
                out += f'<circle cx="{x}" cy="{y+1}" r="{r*.55}" fill="{INK}"/>'
            else:
                out += f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*1.15}" fill="{INK}"/>'
            out += f'<circle cx="{x-r*.3}" cy="{y-r*.4}" r="{r*.34}" fill="#fff"/><circle cx="{x+r*.3}" cy="{y+r*.4}" r="{r*.16}" fill="#fff"/>'
        return out

    def cheeks(self, y, dx):
        if self.color:
            return ''.join(f'<ellipse cx="{x}" cy="{y}" rx="9" ry="5.5" fill="#ff6f7d" opacity=".45"/>' for x in (100 - dx, 100 + dx))
        return ''.join(self.line(f'M{x-6} {y+3}l3 -6M{x} {y+3}l3 -6M{x+6} {y+3}l3 -6', 1.6) for x in (100 - dx - 1, 100 + dx - 1))


def _body(p, body, belly, feet):
    """Kroppen som lejonet, grisen, kon och katten delar."""
    s = p.e(78, 205, 18, 10, feet) + p.e(122, 205, 18, 10, feet)
    s += p.e(54, 154, 11, 25, body, 38) + p.e(146, 154, 11, 25, body, -38)
    s += p.e(100, 160, 43, 47, body) + p.e(100, 170, 25, 30, belly)
    return s


def chick(p):
    y, o = '#ffd42a', '#ff8c1a'
    s = ''
    for x in (76, 124):
        s += p.p(f'M{x} 186 l-16 24 q8 6 13 -1 q4 9 11 1 q8 5 9 -4 z', o)
    s += p.p('M92 45 q-20 -24 -8 -32 q10 0 12 22 q-2 -30 10 -30 q10 4 2 30 q10 -18 18 -12 q2 12 -18 24 z', y)
    s += p.p('M36 122 q-34 -12 -31 -32 q14 -4 40 14 z', y) + p.p('M164 122 q34 -12 31 -32 q-14 -4 -40 14 z', y)
    s += p.e(100, 118, 70, 76, y) + p.e(100, 156, 38, 32, '#fff0a8')
    s += p.line('M62 70 q10 -9 22 -4') + p.line('M138 70 q-10 -9 -22 -4')
    s += p.eyes(92, 27, 13) + p.cheeks(119, 45)
    s += p.p('M86 116 q14 22 28 0 q-14 6 -28 0 z', '#d9303c')
    s += p.p('M80 112 q20 -22 40 0 q-20 14 -40 0 z', o)
    return s


def frog(p):
    g, l = '#5fcf3a', '#e8f59a'
    s = ''
    for x in (68, 132):
        s += p.p(f'M{x-20} 208 q-4 -12 8 -8 q4 -12 12 -2 q8 -10 12 2 q12 -4 8 8 q-20 8 -40 0 z', g)
    s += p.e(50, 158, 10, 26, g, 38) + p.e(150, 158, 10, 26, g, -38)
    s += p.e(100, 165, 40, 40, g) + p.e(100, 172, 24, 28, l)
    s += p.e(64, 48, 25, 25, g) + p.e(136, 48, 25, 25, g) + p.e(100, 92, 66, 50, g)
    s += p.eyes(48, 36, 13)
    s += p.line('M90 78 h1 M110 78 h1', 5) + p.cheeks(102, 45)
    s += p.p('M68 100 q32 8 64 0 q-4 34 -32 34 q-28 0 -32 -34 z', '#b3202c')
    s += p.p('M82 126 q18 -16 36 0 q-18 12 -36 0 z', '#ff7d8c')
    return s


def pig(p):
    c, d, b = '#ff8fbe', '#f4659f', '#ffd3e4'
    s = _body(p, c, b, d)
    s += p.p('M46 68 q-12 -42 6 -46 q22 4 32 28 z', d) + p.p('M154 68 q12 -42 -6 -46 q-22 4 -32 28 z', d)
    s += p.e(100, 90, 62, 54, c) + p.eyes(78, 28, 10) + p.cheeks(100, 45)
    s += p.p('M84 116 q16 26 32 0 q-16 6 -32 0 z', '#b3202c')
    s += p.e(100, 102, 22, 16, d) + p.e(92, 102, 3.5, 6, '#a53265') + p.e(108, 102, 3.5, 6, '#a53265')
    return s


def elephant(p):
    c, i = '#8db9ee', '#f4a9b8'
    s = ''
    for x in (74, 126):
        s += p.e(x, 203, 21, 14, c) + p.line(f'M{x-10} 214 q3 -7 6 0 M{x-2} 216 q3 -7 6 0 M{x+6} 214 q3 -7 6 0', 2)
    s += p.e(52, 156, 11, 25, c, 38) + p.e(148, 156, 11, 25, c, -38)
    s += p.e(100, 162, 44, 45, c) + p.e(100, 172, 26, 28, '#cfe2fb')
    s += p.e(40, 82, 36, 46, c, -12) + p.e(160, 82, 36, 46, c, 12)
    s += p.e(38, 84, 23, 32, i, -12) + p.e(162, 84, 23, 32, i, 12)
    s += p.line('M93 30 q-4 -12 -10 -16 M100 28 v-18 M107 30 q4 -12 10 -16')
    s += p.e(100, 80, 52, 52, c) + p.eyes(68, 24, 10) + p.cheeks(92, 36)
    s += p.p('M112 112 q14 16 26 -4 q-12 4 -26 4 z', '#b3202c')
    s += p.p('M88 82 q12 -8 24 0 q-2 30 0 42 q3 13 15 8 q10 8 -1 17 q-30 12 -35 -16 q1 -27 -3 -51 z', c)
    s += p.line('M93 105 q7 3 14 0 M94 117 q7 3 13 0', 2)
    return s


def lion(p):
    c, m, l = '#ffb52e', '#f4761d', '#ffe9b0'
    s = _body(p, c, l, c)
    pts = [(100 + 68 * math.cos(2 * math.pi * k / 14), 90 + 66 * math.sin(2 * math.pi * k / 14)) for k in range(14)]
    d = f'M{pts[0][0]:.1f} {pts[0][1]:.1f}'
    for k in range(1, 15):
        x, y = pts[k % 14]
        d += f' A18 18 0 0 1 {x:.1f} {y:.1f}'
    s += p.p(d + 'z', m)
    s += p.e(58, 46, 14, 14, c) + p.e(142, 46, 14, 14, c) + p.e(100, 92, 49, 47, c)
    s += p.eyes(80, 22, 9) + p.cheeks(102, 34) + p.e(100, 108, 24, 18, l)
    s += p.p('M92 99 q8 -5 16 0 q-3 8 -8 9 q-5 -1 -8 -9 z', '#8a3b16')
    s += p.p('M90 112 q10 4 20 0 q-2 14 -10 14 q-8 0 -10 -14 z', '#b3202c')
    return s


def cow(p):
    w, k, m = '#ffffff', '#3a3450', '#ffb9c2'
    s = _body(p, w, w, k)
    s += p.p('M58 52 q-24 -12 -16 -34 q6 18 30 22 z', '#f0d9a0') + p.p('M142 52 q24 -12 16 -34 q-6 18 -30 22 z', '#f0d9a0')
    s += p.e(36, 76, 22, 12, w, 20) + p.e(164, 76, 22, 12, w, -20)
    s += p.e(100, 92, 55, 56, w)
    s += p.p('M70 45 q30 -18 60 0 q-8 18 -20 10 q-10 16 -22 2 q-14 6 -18 -12 z', k)
    s += p.p('M128 150 q16 2 13 24 q-18 6 -20 -8 q-4 -12 7 -16 z', k)
    s += p.eyes(84, 25, 10) + p.e(100, 122, 38, 24, m) + p.cheeks(102, 44)
    s += p.e(87, 117, 4, 6, '#b3606c') + p.e(113, 117, 4, 6, '#b3606c')
    s += p.line('M88 133 q12 8 24 0')
    return s


def cat(p):
    k, w, i = '#3d3566', '#ffffff', '#f79ab8'
    s = p.p('M136 190 q52 0 46 -50 q-2 -12 -12 -8 q-6 4 -2 14 q4 30 -32 28 z', k)
    s += _body(p, k, w, w)
    s += p.p('M48 70 l-4 -58 l48 30 z', k) + p.p('M152 70 l4 -58 l-48 30 z', k)
    s += p.p('M55 52 l-2 -28 l24 16 z', i) + p.p('M145 52 l2 -28 l-24 16 z', i)
    s += p.e(100, 90, 60, 52, k)
    s += p.p('M100 62 q6 26 30 40 q-4 32 -30 34 q-26 -2 -30 -34 q24 -14 30 -40 z', w)
    s += p.eyes(84, 26, 12, '#7fd13b') + p.cheeks(108, 42)
    s += p.p('M94 100 q6 -4 12 0 l-6 7 z', i)
    s += p.p('M89 113 q11 4 22 0 q-3 15 -11 15 q-8 0 -11 -15 z', '#b3202c')
    s += p.line('M68 108 l-42 -8 M68 115 l-42 4 M132 108 l42 -8 M132 115 l42 4', 1.8)
    return s


def sheep(p):
    w, f = '#fffaf0', '#ffd9bd'
    s = p.e(78, 207, 17, 10, f) + p.e(122, 207, 17, 10, f)

    def cloud(cx, cy, rx, ry, n, c):
        pts = [(cx + rx * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n)) for k in range(n)]
        r = math.pi * (rx + ry) / 2 / n * 1.2
        d = f'M{pts[0][0]:.1f} {pts[0][1]:.1f}'
        for k in range(1, n + 1):
            x, y = pts[k % n]
            d += f' A{r:.1f} {r:.1f} 0 0 1 {x:.1f} {y:.1f}'
        return p.p(d + 'z', c)
    s += p.e(52, 160, 12, 22, f, 38) + p.e(148, 160, 12, 22, f, -38)
    s += cloud(100, 164, 46, 40, 13, w)
    s += p.e(42, 84, 24, 11, f, -18) + p.e(158, 84, 24, 11, f, 18)
    s += p.e(100, 94, 47, 48, f)
    s += cloud(100, 49, 42, 22, 11, w)
    s += p.eyes(88, 21, 10) + p.cheeks(110, 32)
    s += p.p('M93 103 q7 -5 14 0 l-7 7 z', '#d97a6c')
    s += p.p('M88 116 q12 4 24 0 q-3 16 -12 16 q-9 0 -12 -16 z', '#b3202c')
    return s


FIGURES = {'chick': chick, 'frog': frog, 'pig': pig, 'elephant': elephant,
           'lion': lion, 'cow': cow, 'cat': cat, 'sheep': sheep}


def group(name, color=False):
    return FIGURES[name](Pen(color))


def svg(name, color=False, cls=''):
    return f'<svg class="{cls}" viewBox="-6 -2 212 228" xmlns="http://www.w3.org/2000/svg">{group(name, color)}</svg>'
