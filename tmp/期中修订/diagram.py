"""SVG diagram engine for the midterm SRS (class / ER / sequence / activity / state / use case).

Each diagram is composed in logical pixels, written as an SVG inside a small HTML page and
rasterised by headless Chromium at 3x so that CJK text stays sharp in the Word document.
"""
from functools import lru_cache
from math import atan2, cos, sin, pi, hypot
from pathlib import Path
from html import escape
import subprocess, tempfile, os, re

from PIL import ImageFont, Image

HERE = Path(__file__).resolve().parent
OUT = HERE / 'figures'
OUT.mkdir(exist_ok=True)

FONT_R = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
FONT_B = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
FAMILY = "'Noto Sans CJK SC','Noto Sans SC',sans-serif"

INK = '#172841'; SUB = '#425872'; EDGE = '#5F7690'; BORDER = '#9FB4CA'
BLUE = '#214F87'; BLUE_BG = '#EBF2FA'; TEAL = '#006D70'; TEAL_BG = '#E5F4F2'
GREY = '#7C8A99'; GREY_BG = '#F3F5F7'; WARN = '#8C4D13'; WARN_BG = '#FFF3E6'
VIOLET = '#5B4A8B'; VIOLET_BG = '#F1EEF8'; WHITE = '#FFFFFF'; LANE_BG = '#F7F9FB'


@lru_cache(maxsize=None)
def _font(size, bold):
    return ImageFont.truetype(FONT_B if bold else FONT_R, int(size * 8), index=2)


def tw(text, size=13, bold=False):
    """Rendered width of *text* in logical px."""
    return _font(size, bold).getlength(text) / 8


def wrap(text, width, size=13, bold=False):
    """Balanced wrap: as few lines as greedy wrapping needs, but with even line lengths."""
    rows = _greedy(text, width, size, bold)
    if len(rows) < 2 or '\n' in text:
        return rows
    lo, hi = width * .5, width
    for _ in range(14):
        m = (lo + hi) / 2
        if len(_greedy(text, m, size, bold)) <= len(rows):
            hi = m
        else:
            lo = m
    return _greedy(text, hi + .5, size, bold)


def _greedy(text, width, size=13, bold=False):
    """Greedy wrap that honours explicit newlines and keeps latin words together."""
    lines = []
    for para in text.split('\n'):
        cur = ''
        tokens = []
        buf = ''
        for ch in para:
            if ch.isascii() and ch not in ' ':
                buf += ch
            else:
                if buf:
                    tokens.append(buf); buf = ''
                tokens.append(ch)
        if buf:
            tokens.append(buf)
        for t in tokens:
            if tw(cur + t, size, bold) <= width or not cur:
                cur += t
            else:
                lines.append(cur.rstrip())
                cur = t.lstrip()
        lines.append(cur)
    return lines


def _lum(hexcol):
    r, g, b = (int(hexcol[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return .2126 * r + .7152 * g + .0722 * b


def mono(svg):
    """Black-and-white rendering: every stroke and dark fill becomes black, every light fill white."""
    svg = re.sub(r'stroke="#[0-9A-Fa-f]{6}"', 'stroke="#000000"', svg)
    return re.sub(r'fill="(#[0-9A-Fa-f]{6})"',
                  lambda m: 'fill="#FFFFFF"' if _lum(m.group(1)) > .55 else 'fill="#000000"', svg)


class Canvas:
    def __init__(self, w, h, bg=WHITE):
        self.w, self.h = w, h
        self.el = []
        self.bg = bg

    # primitive helpers -------------------------------------------------
    def add(self, s):
        self.el.append(s)

    def rect(self, x, y, w, h, fill=WHITE, stroke=BORDER, sw=1.4, r=0, dash=None, opacity=None):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        o = f' fill-opacity="{opacity}"' if opacity is not None else ''
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" ry="{r}" '
                 f'fill="{fill}"{o} stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def ellipse(self, cx, cy, rx, ry, fill=WHITE, stroke=BLUE, sw=1.5):
        self.add(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def circle(self, cx, cy, r, fill=INK, stroke=None, sw=1.5):
        s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ''
        self.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{fill}"{s}/>')

    def poly(self, pts, fill=INK, stroke=None, sw=1.4):
        p = ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)
        s = f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"' if stroke else ''
        self.add(f'<polygon points="{p}" fill="{fill}"{s}/>')

    def path(self, pts, stroke=EDGE, sw=1.4, dash=None, fill='none'):
        p = ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)
        d = f' stroke-dasharray="{dash}"' if dash else ''
        self.add(f'<polyline points="{p}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"{d}/>')

    def text(self, x, y, s, size=13, fill=INK, bold=False, anchor='middle', italic=False):
        it = ' font-style="italic"' if italic else ''
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{700 if bold else 400}" '
                 f'fill="{fill}" text-anchor="{anchor}" dominant-baseline="central"{it}>{escape(s)}</text>')

    def lines(self, x, y, rows, size=13, fill=INK, bold=False, anchor='middle', gap=1.32):
        h = size * gap
        y0 = y - h * (len(rows) - 1) / 2
        for i, r in enumerate(rows):
            self.text(x, y0 + i * h, r, size, fill, bold, anchor)

    def label(self, x, y, s, size=12, fill=SUB, bg=WHITE, bold=False, pad=3):
        w = tw(s, size, bold)
        self.rect(x - w / 2 - pad, y - size * .72, w + 2 * pad, size * 1.44, fill=bg, stroke='none', sw=0)
        self.text(x, y, s, size, fill, bold)

    # arrow heads -------------------------------------------------------
    def head(self, tip, frm, kind='filled', color=EDGE, size=10):
        x, y = tip; u, v = frm
        a = atan2(y - v, x - u)
        l, r = a - pi / 7, a + pi / 7
        p1 = (x - size * cos(l), y - size * sin(l))
        p2 = (x - size * cos(r), y - size * sin(r))
        if kind == 'filled':
            self.poly([p1, tip, p2], fill=color)
        elif kind == 'open':
            self.path([p1, tip, p2], stroke=color, sw=1.5)
        elif kind == 'hollow':  # generalisation triangle
            s2 = size * 1.35
            p1 = (x - s2 * cos(a - pi / 6), y - s2 * sin(a - pi / 6))
            p2 = (x - s2 * cos(a + pi / 6), y - s2 * sin(a + pi / 6))
            self.poly([p1, tip, p2], fill=WHITE, stroke=color, sw=1.5)
        elif kind in ('diamond', 'odiamond'):
            s2 = size * 1.05
            b = (x - s2 * cos(a - pi / 6), y - s2 * sin(a - pi / 6))
            c = (x - 2 * s2 * cos(a) * cos(pi / 6), y - 2 * s2 * sin(a) * cos(pi / 6))
            d = (x - s2 * cos(a + pi / 6), y - s2 * sin(a + pi / 6))
            self.poly([tip, b, c, d], fill=INK if kind == 'diamond' else WHITE, stroke=INK, sw=1.3)

    # output -------------------------------------------------------------
    def svg(self):
        body = mono('\n'.join(self.el))
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" font-family="{FAMILY}">'
                f'<rect width="100%" height="100%" fill="{self.bg}"/>{body}</svg>')

    def save(self, name, scale=3):
        OUT.mkdir(exist_ok=True)
        html = (f'<!doctype html><html><head><meta charset="utf-8"><style>html,body{{margin:0;padding:0;'
                f'background:#fff}}svg{{display:block}}</style></head><body>{self.svg()}</body></html>')
        (OUT / f'{name}.svg').write_text(self.svg(), encoding='utf-8')
        with tempfile.TemporaryDirectory() as td:
            page = Path(td) / 'p.html'
            page.write_text(html, encoding='utf-8')
            target = OUT / f'{name}.png'
            cmd = ['chromium', '--headless', '--no-sandbox', '--disable-gpu', '--hide-scrollbars',
                   f'--force-device-scale-factor={scale}', f'--window-size={int(self.w)},{int(self.h)}',
                   f'--screenshot={target}', '--user-data-dir=' + td + '/ud', page.as_uri()]
            subprocess.run(cmd, check=True, capture_output=True, timeout=120)
        img = Image.open(target).convert('RGB')
        # line drawings need few colours: a 256-colour palette keeps text crisp at a fraction of the size
        img.convert('L').save(target, optimize=True)
        return target


# ---------------------------------------------------------------------------
# generic boxes and orthogonal edges
# ---------------------------------------------------------------------------
class Node:
    def __init__(self, x, y, w, h, shape='rect'):
        self.x, self.y, self.w, self.h, self.shape = x, y, w, h, shape

    @property
    def cx(self):
        return self.x + self.w / 2

    @property
    def cy(self):
        return self.y + self.h / 2

    def anchor(self, side, frac=.5):
        if self.shape == 'diamond' and frac == .5:
            return {'t': (self.cx, self.y), 'b': (self.cx, self.y + self.h),
                    'l': (self.x, self.cy), 'r': (self.x + self.w, self.cy)}[side]
        if side == 't':
            return (self.x + self.w * frac, self.y)
        if side == 'b':
            return (self.x + self.w * frac, self.y + self.h)
        if side == 'l':
            return (self.x, self.y + self.h * frac)
        return (self.x + self.w, self.y + self.h * frac)


def route(p, ps, q, qs, via=None, mid=None):
    """Orthogonal route between anchor p (side ps) and q (side qs).

    *mid* moves the middle channel (x for side-to-side, y for top/bottom routes)."""
    if via:
        return [p, *via, q]
    hp, hq = ps in 'lr', qs in 'lr'
    if mid is None and (abs(p[0] - q[0]) < .5 or abs(p[1] - q[1]) < .5):
        return [p, q]
    if hp and hq:
        mx = (p[0] + q[0]) / 2 if mid is None else mid
        return [p, (mx, p[1]), (mx, q[1]), q]
    if not hp and not hq:
        my = (p[1] + q[1]) / 2 if mid is None else mid
        return [p, (p[0], my), (q[0], my), q]
    if hp:
        return [p, (q[0], p[1]), q]
    return [p, (p[0], q[1]), q]


def _align(n, side, p):
    if side in 'lr':
        y = min(max(p[1], n.y + 8), n.y + n.h - 8)
        return (n.x if side == 'l' else n.x + n.w, y)
    x = min(max(p[0], n.x + 8), n.x + n.w - 8)
    return (x, n.y if side == 't' else n.y + n.h)


def anchors(A, B, sides, fr):
    """Anchor points; a None fraction aligns that end with the other end (straight edge)."""
    pa = A.anchor(sides[0], .5 if fr[0] is None else fr[0])
    pb = B.anchor(sides[1], .5 if fr[1] is None else fr[1])
    if fr[1] is None:
        pb = _align(B, sides[1], pa)
    elif fr[0] is None:
        pa = _align(A, sides[0], pb)
    return pa, pb


def longest_mid(pts):
    best, mid, horiz = -1, pts[0], True
    for a, b in zip(pts, pts[1:]):
        l = hypot(b[0] - a[0], b[1] - a[1])
        if l > best:
            best, mid, horiz = l, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), abs(b[1] - a[1]) < .5
    return mid, horiz


def end_offset(pts, at_start, along=15, perp=11, flip=False, text=''):
    """Point near an edge end, used for multiplicities.

    Horizontal ends get the text below the line, vertical ends to the right (flip swaps)."""
    if at_start:
        (x, y), (u, v) = pts[0], pts[1]
    else:
        (x, y), (u, v) = pts[-1], pts[-2]
    l = hypot(u - x, v - y) or 1
    dx, dy = (u - x) / l, (v - y) / l
    if abs(dy) < .01:  # horizontal
        off = (0, -perp if flip else perp)
        along += tw(text, 12) / 2 - 4
    else:
        half = tw(text, 12) / 2 + 5
        off = (-half if flip else half, 0)
    return (x + dx * along + off[0], y + dy * along + off[1])


# ---------------------------------------------------------------------------
# class diagram
# ---------------------------------------------------------------------------
STYLE = {
    'own': (BLUE, BLUE_BG, None),
    'focus': (TEAL, TEAL_BG, None),
    'value': (VIOLET, VIOLET_BG, '«值对象»'),
    'service': (WARN, WARN_BG, '«领域服务»'),
    'abstract': (BLUE, BLUE_BG, '«抽象»'),
    'ext': (GREY, GREY_BG, None),
}


class ClassDiagram:
    def __init__(self, w, h):
        self.c = Canvas(w, h)
        self.nodes = {}
        self.pending = []

    def cls(self, key, x, y, title, attrs=(), ops=(), style='own', w=None, note=None):
        stroke, fill, stereo = STYLE[style]
        size = 13
        lines_a = list(attrs)
        lines_o = list(ops)
        tw_max = max([tw(title, 15, True) + 10] + [tw(a, 13) for a in lines_a + lines_o] + [tw(note or '', 11)])
        w = w or max(150, tw_max + 26)
        head_h = 33 + (14 if stereo else 0) + (13 if note else 0)
        a_h = (len(lines_a) * 18 + 10) if lines_a else 10
        o_h = (len(lines_o) * 18 + 10) if lines_o else 0
        h = head_h + a_h + o_h
        self.nodes[key] = n = Node(x, y, w, h)
        dash = '5 3' if style == 'ext' else None
        self.pending.append(('cls', n, title, lines_a, lines_o, stroke, fill, stereo, head_h, a_h, dash, note, style))
        return n

    def _draw_cls(self, n, title, la, lo, stroke, fill, stereo, head_h, a_h, dash, note, style):
        c = self.c
        c.rect(n.x, n.y, n.w, n.h, fill=WHITE, stroke=stroke, sw=2.8 if style == 'focus' else 1.5, r=3, dash=dash)
        c.rect(n.x + 1.4, n.y + 1.4, n.w - 2.8, head_h - 1.4, fill=fill, stroke='none', sw=0, r=2)
        c.path([(n.x, n.y + head_h), (n.x + n.w, n.y + head_h)], stroke=stroke, sw=1.2)
        y = n.y + 16
        if stereo:
            c.text(n.cx, y - 1, stereo, 11, stroke)
            y += 14
        c.text(n.cx, y + 1, title, 15, INK if style != 'ext' else '#4A5866', True, italic=(style == 'abstract'))
        if note:
            c.text(n.cx, y + 17, note, 10.5, GREY)
        yy = n.y + head_h + 5 + 9
        for a in la:
            c.text(n.x + 9, yy, a, 13, SUB, anchor='start')
            yy += 18
        if lo:
            ys = n.y + head_h + a_h
            c.path([(n.x, ys), (n.x + n.w, ys)], stroke=stroke, sw=1)
            yy = ys + 5 + 9
            for o in lo:
                c.text(n.x + 9, yy, o, 13, SUB, anchor='start')
                yy += 18

    def rel(self, a, b, kind='assoc', sides=('r', 'l'), label=None, am=None, bm=None,
            fr=(.5, .5), via=None, label_at=None, am_flip=False, bm_flip=False, label_off=(0, 0), mid=None):
        self.pending.append(('rel', a, b, kind, sides, label, am, bm, fr, via, label_at, am_flip, bm_flip, label_off, mid))

    def note(self, x, y, w, text, size=11.5):
        self.pending.append(('note', x, y, w, text, size))

    def legend(self, x, y, items):
        self.pending.append(('legend', x, y, items))

    def render(self, name):
        c = self.c
        rels = [p for p in self.pending if p[0] == 'rel']
        # draw edges first, boxes later so that box outlines stay crisp
        labels = []
        for p in rels:
            _, a, b, kind, sides, label, am, bm, fr, via, label_at, am_flip, bm_flip, label_off, mid = p
            A, B = self.nodes[a], self.nodes[b]
            pa, pb = anchors(A, B, sides, fr)
            pts = route(pa, sides[0], pb, sides[1], via, mid)
            dash = '6 4' if kind in ('dep', 'ref') else None
            col = EDGE if kind != 'ref' else GREY
            c.path(pts, stroke=col, sw=1.45, dash=dash)
            if kind == 'comp':
                c.head(pts[0], pts[1], 'diamond', size=9)
            elif kind == 'agg':
                c.head(pts[0], pts[1], 'odiamond', size=9)
            elif kind == 'gen':
                c.head(pts[-1], pts[-2], 'hollow', color=INK, size=11)
            elif kind in ('dep', 'ref'):
                c.head(pts[-1], pts[-2], 'open', color=col, size=10)
            if am:
                labels.append(('m', end_offset(pts, True, along=24 if kind == 'comp' else 10, flip=am_flip, text=am), am))
            if bm:
                labels.append(('m', end_offset(pts, False, along=10 if kind != 'gen' else 22, flip=bm_flip, text=bm), bm))
            if label:
                (mx, my), horiz = longest_mid(pts)
                if horiz:
                    my -= 11
                if label_at:
                    mx, my = label_at
                labels.append(('l', (mx + label_off[0], my + label_off[1]), label))
        for p in self.pending:
            if p[0] == 'cls':
                self._draw_cls(*p[1:])
        for kind, (x, y), s in labels:
            if kind == 'm':
                c.label(x, y, s, 12, INK, pad=1.5)
            else:
                c.label(x, y, s, 12.5, BLUE, pad=2)
        for p in self.pending:
            if p[0] == 'note':
                _, x, y, w, text, size = p
                rows = wrap(text, w - 18, size)
                h = len(rows) * size * 1.4 + 14
                c.poly([(x, y), (x + w - 12, y), (x + w, y + 12), (x + w, y + h), (x, y + h)], fill='#FFFBEA', stroke='#C9B26A', sw=1.1)
                c.path([(x + w - 12, y), (x + w - 12, y + 12), (x + w, y + 12)], stroke='#C9B26A', sw=1.1)
                for i, r in enumerate(rows):
                    c.text(x + 9, y + 7 + size * .75 + i * size * 1.4, r, size, '#5C4B12', anchor='start')
            if p[0] == 'legend':
                _, x, y, items = p
                draw_legend(c, x, y, items)
        return c.save(name)


def draw_legend(c, x, y, items):
    """items: list of (kind, text). kinds: assoc comp gen dep ref ext value service focus."""
    cur = x
    for kind, text in items:
        if kind in ('assoc', 'comp', 'gen', 'dep', 'ref', 'flow', 'ret'):
            dash = '6 4' if kind in ('dep', 'ref', 'ret') else None
            c.path([(cur, y), (cur + 34, y)], stroke=EDGE, sw=1.4, dash=dash)
            if kind == 'comp':
                c.head((cur, y), (cur + 10, y), 'diamond', size=7)
            if kind == 'gen':
                c.head((cur + 34, y), (cur, y), 'hollow', color=INK, size=9)
            if kind in ('dep', 'ref', 'ret'):
                c.head((cur + 34, y), (cur, y), 'open', size=8)
            if kind == 'flow':
                c.head((cur + 34, y), (cur, y), 'filled', size=8)
            cur += 40
        elif kind in ('value', 'service'):
            continue
        else:
            stroke, fill, _ = STYLE[kind]
            c.rect(cur, y - 7, 22, 14, fill=WHITE, stroke=INK, sw=2.6 if kind == 'focus' else 1.2, r=2,
                   dash='4 2' if kind == 'ext' else None)
            cur += 28
        c.text(cur, y, text, 11.5, SUB, anchor='start')
        cur += tw(text, 11.5) + 22


# ---------------------------------------------------------------------------
# ER (logical data model) diagram, crow's foot notation
# ---------------------------------------------------------------------------
class ERDiagram:
    ROW = 18

    def __init__(self, w, h):
        self.c = Canvas(w, h)
        self.nodes = {}
        self.items = []

    def table(self, key, x, y, name, cn, fields, w=None, logical=False):
        """fields: list of (keys, name, type) where keys like 'PK', 'FK', 'UQ', 'PK,FK'"""
        tw_max = max([tw(name, 13.5, True) + tw(cn, 11.5) + 18] +
                     [tw(f[1], 12) + tw(f[2], 11) + 64 for f in fields])
        w = w or max(190, tw_max + 18)
        two = tw(name, 13.5, True) + tw(cn, 11.5) + 30 > w
        hh = 44 if two else 30
        h = hh + len(fields) * self.ROW + 8
        self.nodes[key] = n = Node(x, y, w, h)
        self.items.append(('t', n, name, cn, fields, logical, hh))
        return n

    def link(self, a, b, ca='one', cb='many', sides=('r', 'l'), fr=(.5, .5), via=None, label=None,
             label_at=None, dashed=False, mid=None):
        self.items.append(('l', a, b, ca, cb, sides, fr, via, label, label_at, dashed, mid))

    def _card(self, pts, at_start, kind):
        c = self.c
        if at_start:
            (x, y), (u, v) = pts[0], pts[1]
        else:
            (x, y), (u, v) = pts[-1], pts[-2]
        l = hypot(u - x, v - y) or 1
        dx, dy = (u - x) / l, (v - y) / l
        nx, ny = -dy, dx
        P = lambda a, b=0: (x + dx * a + nx * b, y + dy * a + ny * b)
        many = kind in ('many', 'zero_many', 'one_many')
        if many:
            c.path([P(0, 7), P(11), P(0, -7)], stroke=INK, sw=1.4)
            c.path([P(0), P(11)], stroke=INK, sw=1.4)
        if kind in ('one', 'one_many'):
            c.path([P(15, 6), P(15, -6)], stroke=INK, sw=1.5)
        if kind == 'one':
            c.path([P(9, 6), P(9, -6)], stroke=INK, sw=1.5)
        if kind == 'zero_one':
            c.path([P(9, 6), P(9, -6)], stroke=INK, sw=1.5)
        if kind in ('zero_one', 'zero_many'):
            cx, cy = P(21 if many else 19)
            c.circle(cx, cy, 4.2, fill=WHITE, stroke=INK, sw=1.3)

    def render(self, name):
        c = self.c
        for it in self.items:
            if it[0] != 'l':
                continue
            _, a, b, ca, cb, sides, fr, via, label, label_at, dashed, mid = it
            A, B = self.nodes[a], self.nodes[b]
            pa, pb = anchors(A, B, sides, fr)
            pts = route(pa, sides[0], pb, sides[1], via, mid)
            c.path(pts, stroke=EDGE, sw=1.4, dash='6 4' if dashed else None)
            self._card(pts, True, ca)
            self._card(pts, False, cb)
        for it in self.items:
            if it[0] != 't':
                continue
            _, n, tname, cn, fields, logical, hh = it
            stroke = GREY if logical else BLUE
            fill = GREY_BG if logical else BLUE_BG
            c.rect(n.x, n.y, n.w, n.h, fill=WHITE, stroke=stroke, sw=1.6, r=3, dash='5 3' if logical else None)
            c.rect(n.x + .8, n.y + .8, n.w - 1.6, hh - 1, fill=fill, stroke='none', sw=0, r=2)
            c.path([(n.x, n.y + hh), (n.x + n.w, n.y + hh)], stroke=stroke, sw=1.1)
            if hh > 30:
                c.text(n.x + 9, n.y + 14.5, tname, 13.5, INK, True, anchor='start')
                c.text(n.x + 9, n.y + 32, cn, 11.5, SUB, anchor='start')
            else:
                c.text(n.x + 9, n.y + 15.5, tname, 13.5, INK, True, anchor='start')
                c.text(n.x + n.w - 9, n.y + 15.5, cn, 11.5, SUB, anchor='end')
            y = n.y + hh + 4 + self.ROW / 2
            for keys, fname, ftype in fields:
                kcol = TEAL if 'PK' in keys else (BLUE if 'FK' in keys else VIOLET)
                if keys:
                    c.text(n.x + 9, y, keys, 10, kcol, True, anchor='start')
                c.text(n.x + 52, y, fname, 12, INK if 'PK' in keys else SUB, 'PK' in keys, anchor='start')
                c.text(n.x + n.w - 9, y, ftype, 11, GREY, anchor='end')
                y += self.ROW
        for it in self.items:
            if it[0] == 'l' and it[8]:
                _, a, b, ca, cb, sides, fr, via, label, label_at, dashed, mid = it
                A, B = self.nodes[a], self.nodes[b]
                pa, pb = anchors(A, B, sides, fr)
                pts = route(pa, sides[0], pb, sides[1], via, mid)
                (mx, my), horiz = longest_mid(pts)
                if horiz:
                    my -= 15
                if label_at:
                    mx, my = label_at
                c.label(mx, my, label, 10.5, BLUE, pad=2)
        return c.save(name)


# ---------------------------------------------------------------------------
# sequence diagram
# ---------------------------------------------------------------------------
class Sequence:
    def __init__(self, parts, w=900, gap=None):
        """parts: list of (key, title, kind) kind in actor/system/ext/partner"""
        self.parts = parts
        n = len(parts)
        w = {2: 600, 3: 760, 4: 860}.get(n, w)
        self.w = w
        margin = 70
        step = (w - 2 * margin) / (n - 1) if n > 1 else 0
        self.x = {k: margin + i * step for i, (k, _, _) in enumerate(parts)}
        self.ops = []

    def msg(self, a, b, text, ret=False):
        self.ops.append(('msg', a, b, text, ret))

    def ret(self, a, b, text):
        self.ops.append(('msg', a, b, text, True))

    def self_(self, a, text):
        self.ops.append(('self', a, text))

    def frag(self, kind, guard):
        self.ops.append(('fs', kind, guard))

    def els(self, guard):
        self.ops.append(('fe', guard))

    def end(self):
        self.ops.append(('fx',))

    def note(self, a, text, b=None):
        self.ops.append(('note', a, text, b))

    def render(self, name):
        # first pass to compute height
        y = 92
        ys = []
        for op in self.ops:
            ys.append(y)
            if op[0] == 'msg':
                y += 40
            elif op[0] == 'self':
                y += 46
            elif op[0] == 'fs':
                y += 34
            elif op[0] == 'fe':
                y += 30
            elif op[0] == 'fx':
                y += 16
            elif op[0] == 'note':
                y += 38
        H = y + 24
        c = Canvas(self.w, H)
        # lifelines
        for k, title, kind in self.parts:
            x = self.x[k]
            stroke, fill = {'actor': (BLUE, BLUE_BG), 'system': (TEAL, TEAL_BG), 'ext': (GREY, GREY_BG),
                            'partner': (VIOLET, VIOLET_BG)}[kind]
            c.path([(x, 62), (x, H - 14)], stroke='#B5C3D2', sw=1.2, dash='5 4')
            rows = wrap(title, 132, 13, True)
            bw = max(tw(r, 13, True) for r in rows) + 30
            bh = 18 * len(rows) + 16
            c.rect(x - bw / 2, 58 - bh, bw, bh, fill=fill, stroke=stroke, sw=2.6 if kind == 'system' else 1.4, r=4,
                   dash='6 3' if kind == 'partner' else None)
            c.lines(x, 58 - bh / 2, rows, 13, INK, True)
        # fragments
        stack = []
        frames = []
        xs = list(self.x.values())
        fx0, fx1 = min(xs) - 52, max(xs) + 52
        for op, y in zip(self.ops, ys):
            if op[0] == 'fs':
                depth = len(stack)
                stack.append({'kind': op[1], 'guard': op[2], 'y0': y, 'els': [], 'd': depth})
            elif op[0] == 'fe':
                stack[-1]['els'].append((y, op[1]))
            elif op[0] == 'fx':
                f = stack.pop()
                f['y1'] = y + 8
                frames.append(f)
        for f in sorted(frames, key=lambda f: f['d']):
            d = f['d'] * 9
            x0, x1 = fx0 + d, fx1 - d
            c.rect(x0, f['y0'] + 4, x1 - x0, f['y1'] - f['y0'] - 4, fill='none', stroke='#8FA3B8', sw=1.2)
            tag = f['kind']
            tw_ = tw(tag, 11.5, True) + 16
            c.poly([(x0, f['y0'] + 4), (x0 + tw_, f['y0'] + 4), (x0 + tw_, f['y0'] + 15), (x0 + tw_ - 7, f['y0'] + 22), (x0, f['y0'] + 22)],
                   fill='#EEF2F6', stroke='#8FA3B8', sw=1.1)
            c.text(x0 + 7, f['y0'] + 13, tag, 11.5, INK, True, anchor='start')
            c.text(x0 + tw_ + 8, f['y0'] + 13, f['guard'], 11.5, WARN, True, anchor='start')
            for ey, g in f['els']:
                c.path([(x0, ey + 6), (x1, ey + 6)], stroke='#8FA3B8', sw=1.1, dash='6 4')
                c.text(x0 + 10, ey + 17, g, 11.5, WARN, True, anchor='start')
        # messages
        no = 0
        for op, y in zip(self.ops, ys):
            if op[0] == 'msg':
                no += 1
                _, a, b, text, ret = op
                xa, xb = self.x[a], self.x[b]
                yy = y + 26
                col = TEAL if ret else BLUE
                c.path([(xa, yy), (xb, yy)], stroke=col, sw=1.5, dash='6 4' if ret else None)
                c.head((xb, yy), (xa, yy), 'open' if ret else 'filled', color=col, size=9)
                c.label((xa + xb) / 2, yy - 11, f'{no}. {text}', 12.5, INK, pad=2)
            elif op[0] == 'self':
                no += 1
                _, a, text = op
                x = self.x[a]
                y0 = y + 14
                text = f'{no}. {text}'
                left = x + 42 + tw(text, 12.5) > self.w - 8
                k = -1 if left else 1
                c.path([(x, y0), (x + 34 * k, y0), (x + 34 * k, y0 + 18), (x, y0 + 18)], stroke=BLUE, sw=1.5)
                c.head((x, y0 + 18), (x + 34 * k, y0 + 18), 'filled', color=BLUE, size=8)
                if left:
                    c.label(x - 42 - tw(text, 12.5) / 2, y0 + 9, text, 12.5, INK, pad=2)
                else:
                    c.text(x + 42, y0 + 9, text, 12.5, INK, anchor='start')
            elif op[0] == 'note':
                _, a, text, b = op
                xa = self.x[a]
                xb = self.x[b] if b else xa
                x0 = min(xa, xb) - 60
                x1 = max(xa, xb) + 60
                wtxt = tw(text, 11.5) + 24
                if x1 - x0 < wtxt:
                    m = (x0 + x1) / 2; x0, x1 = m - wtxt / 2, m + wtxt / 2
                c.rect(x0, y + 8, x1 - x0, 24, fill='#FFFBEA', stroke='#C9B26A', sw=1.1, r=2)
                c.text((x0 + x1) / 2, y + 20, text, 11.5, '#5C4B12')
        return c.save(name)


# ---------------------------------------------------------------------------
# activity / state diagrams (lane-based or free layout)
# ---------------------------------------------------------------------------
class Flow:
    """Activity diagrams with optional swimlanes, also used for state machines."""

    def __init__(self, w, h, lanes=None, lane_top=44, row_h=62, top=None, lane_ws=None):
        self.c = Canvas(w, h)
        self.w, self.h = w, h
        self.lanes = lanes or []
        self.lane_top = lane_top
        self.row_h = row_h
        self.top = top if top is not None else (lane_top + 34 if lanes else 30)
        self.nodes = {}
        self.items = []
        if self.lanes:
            ws = lane_ws or [(w - 20) / len(self.lanes)] * len(self.lanes)
            k = (w - 20) / sum(ws)
            self.lane_ws = [x * k for x in ws]
            self.lane_x = [10 + sum(self.lane_ws[:i]) for i in range(len(ws))]
        self.lane_w = (w - 20) / len(self.lanes) if self.lanes else w

    def pos(self, lane, row, dx=0):
        if self.lanes:
            x = self.lane_x[lane] + self.lane_ws[lane] / 2 + dx
            y = self.top + row * self.row_h
        else:
            x, y = lane, row
        return x, y

    def _place(self, key, lane, row, w, h, shape, dx=0):
        x, y = self.pos(lane, row, dx)
        n = Node(x - w / 2, y - h / 2, w, h, shape)
        self.nodes[key] = n
        return n

    def action(self, key, lane, row, text, w=None, kind='action', size=12.5, dx=0):
        if not w:
            w = min(self.lane_ws[lane] - 24, 210) if self.lanes else 170
        rows = wrap(text, w - 20, size)
        h = max(34, len(rows) * size * 1.36 + 14)
        n = self._place(key, lane, row, w, h, 'rect', dx)
        self.items.append(('action', n, rows, kind, size))
        return n

    def state(self, key, x, y, title, body=(), w=None, kind='state'):
        rows = list(body)
        w = w or max(130, tw(title, 13, True) + 30, *[tw(r, 11.5) + 22 for r in rows] or [0])
        h = 32 + (len(rows) * 16 + 8 if rows else 0)
        n = Node(x - w / 2, y - h / 2, w, h)
        self.nodes[key] = n
        self.items.append(('state', n, title, rows, kind))
        return n

    def start(self, key, lane, row, dx=0):
        n = self._place(key, lane, row, 20, 20, 'circle', dx)
        self.items.append(('start', n))
        return n

    def end(self, key, lane, row, dx=0):
        n = self._place(key, lane, row, 24, 24, 'circle', dx)
        self.items.append(('end', n))
        return n

    def decision(self, key, lane, row, text=None, size=30, dx=0):
        n = self._place(key, lane, row, size * 1.25, size, 'diamond', dx)
        self.items.append(('dec', n, text))
        return n

    def bar(self, key, lane, row, w=160):
        n = self._place(key, lane, row, w, 7, 'rect')
        self.items.append(('bar', n))
        return n

    def free(self, kind, key, x, y, *a, **k):
        """place start/end/decision at absolute coordinates (state diagrams)"""
        sizes = {'start': (20, 20, 'circle'), 'end': (24, 24, 'circle'), 'dec': (36, 28, 'diamond')}
        w, h, shape = sizes[kind]
        n = Node(x - w / 2, y - h / 2, w, h, shape)
        self.nodes[key] = n
        self.items.append((kind, n) if kind != 'dec' else ('dec', n, None))
        return n

    def flow(self, a, b, label=None, sides=('b', 't'), fr=(.5, .5), via=None, label_at=None, label_off=(0, 0), dashed=False, mid=None):
        self.items.append(('flow', a, b, label, sides, fr, via, label_at, label_off, dashed, mid))

    def text(self, x, y, s, size=11.5, fill=SUB, anchor='middle', bold=False):
        self.items.append(('text', x, y, s, size, fill, anchor, bold))

    def render(self, name):
        c = self.c
        if self.lanes:
            for i, lane in enumerate(self.lanes):
                x, lw = self.lane_x[i], self.lane_ws[i]
                c.rect(x, 10, lw, self.h - 20, fill=LANE_BG if i % 2 == 0 else WHITE, stroke='#C7D3DF', sw=1.1)
                c.rect(x, 10, lw, self.lane_top - 10 + 14, fill='#E6EDF5', stroke='#C7D3DF', sw=1.1)
                c.text(x + lw / 2, (10 + self.lane_top + 14) / 2, lane, 13.5, INK, True)
        labels = []
        for it in self.items:
            if it[0] != 'flow':
                continue
            _, a, b, label, sides, fr, via, label_at, label_off, dashed, mid = it
            A, B = self.nodes[a], self.nodes[b]
            pa, pb = anchors(A, B, sides, fr)
            pts = route(pa, sides[0], pb, sides[1], via, mid)
            c.path(pts, stroke=EDGE, sw=1.45, dash='6 4' if dashed else None)
            c.head(pts[-1], pts[-2], 'filled', color=EDGE, size=9)
            if label:
                if label_at:
                    mx, my = label_at
                else:
                    # place on first segment after leaving the source
                    (x0, y0), (x1, y1) = pts[0], pts[1]
                    if len(pts) > 2 and hypot(x1 - x0, y1 - y0) < 26:
                        (x0, y0), (x1, y1) = pts[1], pts[2]
                    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
                labels.append((mx + label_off[0], my + label_off[1], label))
        for it in self.items:
            k = it[0]
            if k == 'action':
                _, n, rows, kind, size = it
                stroke, fill = {'action': (BLUE, BLUE_BG), 'sys': (TEAL, TEAL_BG), 'ext': (GREY, GREY_BG),
                                'warn': (WARN, WARN_BG), 'partner': (VIOLET, VIOLET_BG)}[kind]
                c.rect(n.x, n.y, n.w, n.h, fill=fill, stroke=stroke, sw=1.4, r=11, dash='6 3' if kind == 'warn' else None)
                c.lines(n.cx, n.cy, rows, size, INK)
            elif k == 'state':
                _, n, title, rows, kind = it
                stroke, fill = {'state': (BLUE, BLUE_BG), 'good': (TEAL, TEAL_BG), 'bad': (WARN, WARN_BG),
                                'grey': (GREY, GREY_BG)}[kind]
                c.rect(n.x, n.y, n.w, n.h, fill=fill, stroke=stroke, sw=1.6, r=12)
                if rows:
                    c.text(n.cx, n.y + 16, title, 13, INK, True)
                    c.path([(n.x, n.y + 31), (n.x + n.w, n.y + 31)], stroke=stroke, sw=1)
                    for i, r in enumerate(rows):
                        c.text(n.cx, n.y + 31 + 12 + i * 16, r, 11.5, SUB)
                else:
                    c.text(n.cx, n.cy, title, 13, INK, True)
            elif k == 'start':
                n = it[1]; c.circle(n.cx, n.cy, 9, INK)
            elif k == 'end':
                n = it[1]; c.circle(n.cx, n.cy, 11, WHITE, INK, 1.6); c.circle(n.cx, n.cy, 6.5, INK)
            elif k == 'dec':
                n, text = it[1], it[2]
                c.poly([(n.cx, n.y), (n.x + n.w, n.cy), (n.cx, n.y + n.h), (n.x, n.cy)], fill=WHITE, stroke=INK, sw=1.4)
                if text:
                    c.text(n.x + n.w + 6, n.y - 4, text, 11.5, SUB, anchor='start')
            elif k == 'bar':
                n = it[1]; c.rect(n.x, n.y, n.w, n.h, fill=INK, stroke=INK, sw=0, r=2)
            elif k == 'text':
                _, x, y, s, size, fill, anchor, bold = it
                c.text(x, y, s, size, fill, bold, anchor)
        for x, y, s in labels:
            c.label(x, y, s, 11.5, WARN, pad=2)
        return c.save(name)


# ---------------------------------------------------------------------------
# use case diagram
# ---------------------------------------------------------------------------
class UseCase:
    def __init__(self, w, h):
        self.c = Canvas(w, h)
        self.w, self.h = w, h
        self.uc = {}
        self.actors = {}
        self.items = []

    def boundary(self, x, y, w, h, title, kind='own'):
        self.items.append(('bound', x, y, w, h, title, kind))

    def package(self, x, y, w, h, title):
        self.items.append(('pkg', x, y, w, h, title))

    def actor(self, key, x, y, name, kind='human'):
        self.actors[key] = (x, y)
        self.items.append(('actor', key, x, y, name, kind))

    def case(self, key, x, y, code, name, w=150, h=46, kind='own'):
        self.uc[key] = (x, y, w / 2, h / 2)
        self.items.append(('uc', key, x, y, w, h, code, name, kind))

    def assoc(self, actor, case, via=None, aim=None):
        self.items.append(('assoc', actor, case, via, aim))

    def note(self, x, y, text, size=11.5, fill=SUB, anchor='start'):
        self.items.append(('text', x, y, text, size, fill, anchor))

    def rel(self, a, b, kind='include', label_t=.5, label_off=(0, 0), via=None):
        self.items.append(('rel', a, b, kind, label_t, label_off, via))

    def _clip(self, key, frm):
        x, y, rx, ry = self.uc[key]
        dx, dy = frm[0] - x, frm[1] - y
        if dx == 0 and dy == 0:
            return (x, y)
        t = 1 / ((dx / rx) ** 2 + (dy / ry) ** 2) ** .5
        return (x + dx * t, y + dy * t)

    def _actor_pt(self, key, toward):
        x, y = self.actors[key]
        dx = toward[0] - x
        return (x + (16 if dx > 0 else -16), y + 2)

    def render(self, name):
        c = self.c
        for it in self.items:
            if it[0] == 'bound':
                _, x, y, w, h, title, kind = it
                stroke = BORDER if kind == 'own' else '#C2B6DC'
                fill = WHITE if kind == 'own' else '#FBFAFE'
                c.rect(x, y, w, h, fill=fill, stroke=stroke, sw=1.8, r=8, dash=None if kind == 'own' else '7 4')
                c.text(x + 14, y + 18, title, 14, BLUE if kind == 'own' else VIOLET, True, anchor='start')
        for it in self.items:
            if it[0] == 'pkg':
                _, x, y, w, h, title = it
                tw_ = tw(title, 12, True) + 18
                c.rect(x, y - 18, tw_, 18, fill='#EEF3F8', stroke='#AFC0D1', sw=1.1, r=2)
                c.rect(x, y, w, h, fill='#FAFCFE', stroke='#AFC0D1', sw=1.1, r=2)
                c.text(x + 9, y - 9, title, 12, BLUE, True, anchor='start')
        for it in self.items:
            if it[0] == 'assoc':
                _, a, k, via, aim = it
                ux, uy, rx, ry = self.uc[k]
                tgt = via[-1] if via else (ux, uy)
                pa = self._actor_pt(a, via[0] if via else (ux, uy))
                if aim == 'l':
                    end = (ux - rx, uy)
                elif aim == 'r':
                    end = (ux + rx, uy)
                else:
                    end = self._clip(k, tgt)
                c.path([pa, *(via or []), end], stroke='#7E92A8', sw=1.1)
            elif it[0] == 'text':
                _, x, y, text, size, fill, anchor = it
                c.text(x, y, text, size, fill, anchor=anchor)
            elif it[0] == 'rel':
                _, a, b, kind, t, off, via = it
                ax, ay, _, _ = self.uc[a]
                bx, by, _, _ = self.uc[b]
                p = self._clip(a, via[0] if via else (bx, by))
                q = self._clip(b, via[-1] if via else (ax, ay))
                pts = [p, *(via or []), q]
                col = {'include': TEAL, 'extend': WARN, 'flow': VIOLET}[kind]
                c.path(pts, stroke=col, sw=1.35, dash='6 4')
                c.head(pts[-1], pts[-2], 'open', color=col, size=9)
                # label
                seg = max(zip(pts, pts[1:]), key=lambda s: hypot(s[1][0] - s[0][0], s[1][1] - s[0][1]))
                lx = seg[0][0] + (seg[1][0] - seg[0][0]) * t + off[0]
                ly = seg[0][1] + (seg[1][1] - seg[0][1]) * t + off[1]
                txt = {'include': '«include»', 'extend': '«extend»', 'flow': '交接'}.get(kind)
                if txt:
                    c.label(lx, ly, txt, 10.5, col, pad=1.5)
        for it in self.items:
            if it[0] == 'uc':
                _, k, x, y, w, h, code, nm, kind = it
                stroke, fill = {'own': (BLUE, BLUE_BG), 'shared': (TEAL, TEAL_BG), 'partner': (VIOLET, VIOLET_BG)}[kind]
                c.ellipse(x, y, w / 2, h / 2, fill, stroke, 1.4)
                rows = wrap(nm, w - 26, 11.5)
                c.text(x, y - 7 * len(rows) - 1, code, 11, stroke, True)
                for i, r in enumerate(rows):
                    c.text(x, y + 6 + i * 14 - 7 * (len(rows) - 1), r, 11.5, INK)
            elif it[0] == 'actor':
                _, k, x, y, nm, kind = it
                col = INK if kind == 'human' else (GREY if kind == 'service' else VIOLET)
                c.circle(x, y - 22, 8, WHITE, col, 1.6)
                c.path([(x, y - 14), (x, y + 6)], stroke=col, sw=1.6)
                c.path([(x - 13, y - 7), (x + 13, y - 7)], stroke=col, sw=1.6)
                c.path([(x - 10, y + 20), (x, y + 6), (x + 10, y + 20)], stroke=col, sw=1.6)
                rows = nm.split('\n')
                for i, r in enumerate(rows):
                    c.text(x, y + 32 + i * 15, r, 12, col, True)
        return c.save(name)
