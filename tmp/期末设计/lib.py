"""Extensions of the midterm diagram engine for the design report.

Adds package, component and deployment diagrams, object-level sequence diagrams with
activation bars, and row-based automatic placement for class and ER diagrams.
"""
from pathlib import Path
from math import hypot, atan2, cos, sin, pi
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / '期中修订'))

import diagram  # noqa: E402
from diagram import (Canvas, Node, ClassDiagram, ERDiagram, Flow, Sequence, anchors, route, longest_mid,  # noqa: E402,F401
                     tw, wrap, STYLE, INK, SUB, EDGE, BLUE, BLUE_BG, TEAL, TEAL_BG, GREY, GREY_BG, WARN, WARN_BG,
                     VIOLET, VIOLET_BG, WHITE, draw_legend)

diagram.OUT = HERE / 'figures'

STYLE.update({
    'boundary': (BLUE, BLUE_BG, '«boundary»'),
    'control': (BLUE, BLUE_BG, '«control»'),
    'adapter': (BLUE, BLUE_BG, '«adapter»'),
    'svc': (BLUE, BLUE_BG, '«service»'),
    'entity': (TEAL, TEAL_BG, '«entity»'),
    'iface': (VIOLET, VIOLET_BG, '«interface»'),
    'type': (VIOLET, VIOLET_BG, '«dataType»'),
    'repo': (BLUE, BLUE_BG, '«repository»'),
    'gateway': (GREY, GREY_BG, '«gateway»'),
    'util': (GREY, GREY_BG, '«utility»'),
    'enum': (VIOLET, VIOLET_BG, '«enumeration»'),
    'other': (GREY, GREY_BG, '«伙伴子系统»'),
})


def place(d, rows, w=None, top=18, gap=54, margin=14, bottom=18, gaps=None):
    """Place already created boxes row by row; a row item is a key or (key, x)."""
    w = w or d.c.w
    y = top
    for r, row in enumerate(rows):
        keys = [k if isinstance(k, str) else k[0] for k in row]
        ns = [d.nodes[k] for k in keys]
        tot = sum(n.w for n in ns)
        if len(ns) == 1:
            xs = [(w - tot) / 2]
        else:
            sp = (w - 2 * margin - tot) / (len(ns) - 1)
            xs, x = [], margin
            for n in ns:
                xs.append(x)
                x += n.w + sp
            if sp < 8:
                print('  !! row too tight', keys, round(sp, 1))
        for k, n, x in zip(row, ns, xs):
            n.x = x if isinstance(k, str) else k[1]
            n.y = y
        y += max(n.h for n in ns) + ((gaps[r] if gaps and r < len(gaps) else gap) if r < len(rows) - 1 else 0)
    d.c.h = y + bottom
    return y


class Tech(ClassDiagram):
    """Design class diagram: typed attributes, method signatures, English class names."""

    def __init__(self, w=900):
        super().__init__(w, 100)

    def c_(self, key, title, cn, attrs=(), ops=(), style='svc', w=None):
        return self.cls(key, 0, 0, title, attrs, ops, style, w=w, note=cn)


class ER(ERDiagram):
    def __init__(self, w=900):
        super().__init__(w, 100)

    def t(self, name, cn, rows, w=None, logical=False, key=None):
        """rows: 'PK id String' strings; the key part may be '-'."""
        fs = []
        for r in rows:
            k, rest = r.split(None, 1)
            n, ty = rest, ''
            if '(' not in rest and '/' not in rest and '=' not in rest and ' ' in rest:
                n, ty = rest.rsplit(None, 1)
            elif '/' in rest and rest.split()[-1] in ('String', 'Json', 'Float', 'Int', 'DateTime'):
                n, ty = rest.rsplit(None, 1)
            fs.append(('' if k == '-' else k, n, ty))
        return self.table(key or name, 0, 0, name, cn, fs, w=w, logical=logical)

    def link(self, a, b, ca='one', cb='many', label_off=None, fr=(.5, .5), **k):
        if label_off:  # vertical straight link: put the label beside the line
            A, B = self.nodes[a], self.nodes[b]
            x = A.x + fr[0] * A.w if fr[0] is not None else B.x + fr[1] * B.w
            up, lo = (A, B) if A.y < B.y else (B, A)
            k['label_at'] = (x + label_off[0], (up.y + up.h + lo.y) / 2 + label_off[1])
        super().link(a, b, ca, cb, fr=fr, **k)

    def legend(self, y=None):
        c = self.c
        y = y or c.h + 6
        x = 30
        for kind, text in [('one', '恰好一个'), ('zero_one', '零或一个'), ('zero_many', '零或多个'), ('one_many', '一或多个')]:
            c.path([(x, y), (x + 40, y)], stroke='#5F7690', sw=1.4)
            self._card([(x + 40, y), (x, y)], True, kind)
            c.text(x + 48, y, text, 11.5, SUB, anchor='start')
            x += 48 + tw(text, 11.5) + 26
        c.path([(x, y), (x + 40, y)], stroke='#5F7690', sw=1.4, dash='6 4')
        c.text(x + 48, y, '按标识引用（无外键约束）', 11.5, SUB, anchor='start')
        c.h = y + 18


# ---------------------------------------------------------------------------
# package / component / deployment diagrams
# ---------------------------------------------------------------------------
class Arch:
    def __init__(self, w=900, h=600):
        self.c = Canvas(w, h)
        self.nodes = {}
        self.boxes = []
        self.edges = []
        self.free = []

    # boxes ---------------------------------------------------------------
    def layer(self, x, y, w, h, title, key=None, side=False, dash=None, stereo=None):
        n = Node(x, y, w, h)
        if key:
            self.nodes[key] = n
        self.boxes.append(('layer', n, title, side, dash, stereo))
        return n

    def pkg(self, key, x, y, w, h, title, rows=(), stereo=None, dash=None, size=12, outer=False):
        """UML package: folder with a tab; *outer* packages keep the title in the tab."""
        n = Node(x, y, w, h)
        self.nodes[key] = n
        self.boxes.append(('pkg', n, title, list(rows), stereo, dash, size, outer))
        return n

    def comp(self, key, x, y, w, h, title, rows=(), stereo='«component»', dash=None, size=11.5, bold=1.6):
        n = Node(x, y, w, h)
        self.nodes[key] = n
        self.boxes.append(('comp', n, title, list(rows), stereo, dash, size, bold))
        return n

    def node3d(self, key, x, y, w, h, title, stereo='«device»', dash=None):
        n = Node(x, y, w, h)
        self.nodes[key] = n
        self.boxes.append(('node', n, title, stereo, dash))
        return n

    def box(self, key, x, y, w, h, title, rows=(), stereo=None, dash=None, size=11.5, r=3, icon=None):
        n = Node(x, y, w, h)
        self.nodes[key] = n
        self.boxes.append(('box', n, title, list(rows), stereo, dash, size, r, icon))
        return n

    def cyl(self, key, x, y, w, h, title, rows=()):
        n = Node(x, y, w, h)
        self.nodes[key] = n
        self.boxes.append(('cyl', n, title, list(rows)))
        return n

    # edges ---------------------------------------------------------------
    def dep(self, a, b, label=None, sides=('b', 't'), fr=(.5, .5), via=None, label_at=None, mid=None, off=(0, 0), size=11.5):
        self.edges.append(('dep', a, b, label, sides, fr, via, label_at, mid, off, size))

    def link(self, a, b, label=None, sides=('b', 't'), fr=(.5, .5), via=None, label_at=None, mid=None, off=(0, 0), arrow=None, dash=None, size=11.5):
        self.edges.append(('link', a, b, label, sides, fr, via, label_at, mid, off, size, arrow, dash))

    def asm(self, a, b, label, sides=('b', 't'), fr=(.5, .5), via=None, label_at=None, mid=None, off=(0, 0), size=11.5, t=.5):
        """Assembly connector: a requires the interface that b provides (socket at a's side, ball at b's)."""
        self.edges.append(('asm', a, b, label, sides, fr, via, label_at, mid, off, size, t))

    def lolli(self, a, side, frac, label, kind='provide', length=26, off=(0, 0), size=11.5, anchor=None):
        self.edges.append(('lolli', a, side, frac, label, kind, length, off, size, anchor))

    def text(self, x, y, s, size=11.5, bold=False, anchor='middle'):
        self.free.append(('text', x, y, s, size, bold, anchor))

    def note(self, x, y, w, text, size=11.5):
        self.free.append(('note', x, y, w, text, size))

    # drawing ---------------------------------------------------------------
    def _rows(self, x, y, w, rows, size, centre=False):
        for r in rows:
            for part in wrap(r, w, size):
                self.c.text(x + (w / 2 if centre else 0), y, part, size, SUB, anchor='middle' if centre else 'start')
                y += size * 1.42
        return y

    def _box(self, b):
        c, kind, n = self.c, b[0], b[1]
        if kind == 'layer':
            _, n, title, side, dash, stereo = b
            c.rect(n.x, n.y, n.w, n.h, fill=WHITE, stroke=INK, sw=1.3, r=2, dash=dash)
            if side:
                c.path([(n.x + 34, n.y), (n.x + 34, n.y + n.h)], stroke=INK, sw=1)
                chars = title
                size = 13
                y0 = n.cy - (len(chars) - 1) * 16 / 2
                for i, ch in enumerate(chars):
                    c.text(n.x + 17, y0 + i * 16, ch, size, INK, True)
            else:
                c.text(n.x + 10, n.y + 14, (stereo + ' ' if stereo else '') + title, 13, INK, True, anchor='start')
        elif kind == 'pkg':
            _, n, title, rows, stereo, dash, size, outer = b
            if outer:
                tw_ = tw(title, 13, True) + 24
                c.rect(n.x, n.y - 21, tw_, 21, fill=WHITE, stroke=INK, sw=1.5, dash=dash)
                c.rect(n.x, n.y, n.w, n.h, fill=WHITE, stroke=INK, sw=1.5, dash=dash)
                c.text(n.x + 12, n.y - 10.5, title, 13, INK, True, anchor='start')
            else:
                tab = min(n.w * .42, 78)
                c.rect(n.x, n.y - 11, tab, 11, fill=WHITE, stroke=INK, sw=1.3, dash=dash)
                c.rect(n.x, n.y, n.w, n.h, fill=WHITE, stroke=INK, sw=1.3, dash=dash)
                y = n.y + 15
                if stereo:
                    c.text(n.cx, y - 2, stereo, 10.5, SUB)
                    y += 14
                tl = wrap(title, n.w - 10, 13, True)
                for t in tl:
                    c.text(n.cx, y, t, 13, INK, True)
                    y += 17
                self._rows(n.x + 6, y + 1, n.w - 12, rows, size - 1.2, centre=True)
        elif kind == 'comp':
            _, n, title, rows, stereo, dash, size, bold = b
            c.rect(n.x, n.y, n.w, n.h, fill=WHITE, stroke=INK, sw=bold, dash=dash)
            ix, iy = n.x + n.w - 21, n.y + 6
            c.rect(ix, iy, 13, 15, fill=WHITE, stroke=INK, sw=1.1)
            for k in (2.6, 8.6):
                c.rect(ix - 4, iy + k, 8, 3.8, fill=WHITE, stroke=INK, sw=1.1)
            y = n.y + 14
            if stereo:
                c.text(n.cx - 4, y - 1, stereo, 10.5, SUB)
                y += 15
            for t in wrap(title, n.w - 34, 13, True):
                c.text(n.cx - 2, y, t, 13, INK, True)
                y += 17
            self._rows(n.x + 7, y + 2, n.w - 14, rows, size - .8, centre=True)
        elif kind == 'node':
            _, n, title, stereo, dash = b
            d = 11
            c.poly([(n.x, n.y), (n.x + d, n.y - d), (n.x + n.w + d, n.y - d), (n.x + n.w, n.y)], fill=WHITE, stroke=INK, sw=1.4)
            c.poly([(n.x + n.w, n.y), (n.x + n.w + d, n.y - d), (n.x + n.w + d, n.y + n.h - d), (n.x + n.w, n.y + n.h)],
                   fill=WHITE, stroke=INK, sw=1.4)
            c.rect(n.x, n.y, n.w, n.h, fill=WHITE, stroke=INK, sw=1.4, dash=dash)
            c.text(n.x + 10, n.y + 14, stereo, 10.5, SUB, anchor='start')
            c.text(n.x + 14 + tw(stereo, 10.5), n.y + 14, title, 13, INK, True, anchor='start')
        elif kind == 'box':
            _, n, title, rows, stereo, dash, size, r, icon = b
            c.rect(n.x, n.y, n.w, n.h, fill=WHITE, stroke=INK, sw=1.3, r=r, dash=dash)
            tl = wrap(title, n.w - 12, 12.5, True)
            wrapped = [p for q in rows for p in wrap(q, n.w - 12, size - .5)]
            tot = (13 if stereo else 0) + 16.5 * len(tl) + (len(wrapped) * (size - .5) * 1.42 + 2 if wrapped else 0)
            y = n.cy - tot / 2 + 8
            if stereo:
                c.text(n.cx, y - 1, stereo, 10.5, SUB)
                y += 13.5
            for t in tl:
                c.text(n.cx, y, t, 12.5, INK, True)
                y += 16.5
            self._rows(n.x + 6, y, n.w - 12, rows, size - .5, centre=True)
        elif kind == 'cyl':
            _, n, title, rows = b
            ry = 8
            c.rect(n.x, n.y + ry, n.w, n.h - 2 * ry, fill=WHITE, stroke='none', sw=0)
            c.ellipse(n.cx, n.y + n.h - ry, n.w / 2, ry, WHITE, INK, 1.3)
            c.rect(n.x + .7, n.y + ry, n.w - 1.4, n.h - 2 * ry, fill=WHITE, stroke='none', sw=0)
            c.path([(n.x, n.y + ry), (n.x, n.y + n.h - ry)], stroke=INK, sw=1.3)
            c.path([(n.x + n.w, n.y + ry), (n.x + n.w, n.y + n.h - ry)], stroke=INK, sw=1.3)
            c.ellipse(n.cx, n.y + ry, n.w / 2, ry, WHITE, INK, 1.3)
            wrapped = [p for q in rows for p in wrap(q, n.w - 12, 11)]
            tot = 16 + len(wrapped) * 15.6
            y = n.y + ry * 2 + (n.h - 3 * ry - tot) / 2 + 8
            c.text(n.cx, y, title, 12.5, INK, True)
            self._rows(n.x + 6, y + 16, n.w - 12, rows, 11, centre=True)

    def _edge(self, e, labels):
        c = self.c
        kind = e[0]
        if kind == 'lolli':
            _, a, side, frac, label, k, length, off, size, anc = e
            n = self.nodes[a]
            x, y = n.anchor(side, frac)
            dx, dy = {'t': (0, -1), 'b': (0, 1), 'l': (-1, 0), 'r': (1, 0)}[side]
            ex, ey = x + dx * length, y + dy * length
            c.path([(x, y), (ex, ey)], stroke=INK, sw=1.4)
            if k == 'provide':
                c.circle(ex + dx * 6, ey + dy * 6, 6, WHITE, INK, 1.5)
            else:
                self._socket(ex + dx * 8, ey + dy * 8, atan2(dy, dx), 8)
            lx, ly = ex + dx * 16, ey + dy * 16
            an = anc or {'t': 'middle', 'b': 'middle', 'l': 'end', 'r': 'start'}[side]
            if side in 'tb':
                ly += dy * 5
            rows = label.split('\n')
            for i, r in enumerate(rows):
                yy = ly + off[1] + (i - (len(rows) - 1) / 2) * 15 + (dy * (len(rows) - 1) * 7.5)
                c.text(lx + off[0], yy, r, size, INK, anchor=an)
            return
        a, b, label, sides, fr, via, label_at, mid, off, size = e[1:11]
        A, B = self.nodes[a], self.nodes[b]
        pa, pb = anchors(A, B, sides, fr)
        pts = route(pa, sides[0], pb, sides[1], via, mid)
        (mx, my), horiz = longest_mid(pts)
        if kind == 'dep':
            c.path(pts, stroke=INK, sw=1.25, dash='6 4')
            c.head(pts[-1], pts[-2], 'open', color=INK, size=9)
        elif kind == 'link':
            arrow, dash = e[11], e[12]
            c.path(pts, stroke=INK, sw=1.35, dash=dash)
            if arrow in ('end', 'both'):
                c.head(pts[-1], pts[-2], 'filled', color=INK, size=9)
            if arrow in ('start', 'both'):
                c.head(pts[0], pts[1], 'filled', color=INK, size=9)
        else:
            t = e[11]
            seg = max(zip(pts, pts[1:]), key=lambda s: hypot(s[1][0] - s[0][0], s[1][1] - s[0][1]))
            (x0, y0), (x1, y1) = seg
            px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            ang = atan2(y1 - y0, x1 - x0)
            c.path(pts, stroke=INK, sw=1.35)
            c.circle(px, py, 9.5, WHITE)
            c.circle(px + 1.5 * cos(ang), py + 1.5 * sin(ang), 5.5, WHITE, INK, 1.5)
            self._socket(px + 1.5 * cos(ang), py + 1.5 * sin(ang), ang, 9.5)
            c.path([(px + 7 * cos(ang), py + 7 * sin(ang)), (px + 10 * cos(ang), py + 10 * sin(ang))], stroke=INK, sw=1.35)
            mx, my = px, py
            if horiz and label:
                my -= 8
        if label:
            rows = label.split('\n')
            lw = max(tw(r, size) for r in rows)
            if label_at:
                lx, ly = label_at
            elif horiz:
                lx, ly = mx, my - 11 - (len(rows) - 1) * 7
            else:
                lx, ly = (mx, my) if kind != 'asm' else (mx + 15 + lw / 2, my)
            for i, r in enumerate(rows):
                labels.append((lx + off[0], ly + off[1] + (i - (len(rows) - 1) / 2) * size * 1.3, r, size))

    def _socket(self, x, y, ang, r):
        """Half circle open towards *ang*."""
        a0, a1 = ang + pi / 2, ang + 3 * pi / 2
        pts = [(x + r * cos(a0 + (a1 - a0) * i / 14), y + r * sin(a0 + (a1 - a0) * i / 14)) for i in range(15)]
        self.c.path(pts, stroke=INK, sw=1.5)

    def render(self, name):
        for b in self.boxes:
            self._box(b)
        labels = []
        for e in self.edges:
            self._edge(e, labels)
        for x, y, s, size in labels:
            self.c.label(x, y, s, size, INK, pad=2)
        for f in self.free:
            if f[0] == 'text':
                _, x, y, s, size, bold, anchor = f
                self.c.text(x, y, s, size, INK, bold, anchor)
            else:
                _, x, y, w, text, size = f
                rows = wrap(text, w - 18, size)
                h = len(rows) * size * 1.4 + 14
                self.c.poly([(x, y), (x + w - 12, y), (x + w, y + 12), (x + w, y + h), (x, y + h)], fill=WHITE, stroke=INK, sw=1)
                self.c.path([(x + w - 12, y), (x + w - 12, y + 12), (x + w, y + 12)], stroke=INK, sw=1)
                for i, r in enumerate(rows):
                    self.c.text(x + 9, y + 7 + size * .75 + i * size * 1.4, r, size, INK, anchor='start')
        return self.c.save(name)


# ---------------------------------------------------------------------------
# object-level sequence diagram with activation bars
# ---------------------------------------------------------------------------
class Seq(Sequence):
    """parts: (key, 'Name' or 'Name\\n中文', kind); kinds: actor boundary control service entity ext partner store."""
    KIND = {'actor': None, 'boundary': '«boundary»', 'control': '«control»', 'service': '«service»', 'entity': '«entity»',
            'ext': '«external»', 'partner': '«伙伴子系统»', 'store': '«database»', 'module': '«module»'}

    def __init__(self, parts, w=900, margin=None, weights=None):
        self.parts = parts
        self.w = w
        n = len(parts)
        widths = [self._bw(p) for p in parts]
        m0, m1 = widths[0] / 2 + 8, widths[-1] / 2 + 8
        if margin:
            m0 = m1 = margin
        ws = weights or [1] * (n - 1)
        span = w - m0 - m1
        xs, x = [m0], m0
        for k in ws:
            x += span * k / sum(ws)
            xs.append(x)
        for i in range(n - 1):
            if xs[i + 1] - xs[i] < (widths[i] + widths[i + 1]) / 2 + 4:
                print('  !! heads overlap', parts[i][1], parts[i + 1][1])
        self.x = {p[0]: xs[i] for i, p in enumerate(parts)}
        self.ops = []

    def _bw(self, p):
        rows = p[1].split('\n')
        st = self.KIND.get(p[2])
        return max([tw(rows[0], 12, True)] + [tw(r, 11) for r in rows[1:]] + ([tw(st, 10)] if st else [])) + 16

    def ref(self, a, b, text):
        self.ops.append(('ref', a, b, text))

    def render(self, name):
        HEAD = 78
        y = HEAD + 10
        ys = []
        for op in self.ops:
            ys.append(y)
            y += {'msg': 33, 'self': 40, 'fs': 32, 'fe': 26, 'fx': 14, 'note': 36, 'ref': 44}[op[0]]
        H = y + 18
        c = Canvas(self.w, H)
        # activation intervals
        bars, open_ = [], {}
        first = self.parts[0][0]
        last = {}
        for op, yy in zip(self.ops, ys):
            if op[0] == 'msg':
                _, a, b, text, ret = op
                t = yy + 23
                last[a] = last[b] = t
                if ret:
                    if a in open_:
                        bars.append((a, open_.pop(a), t))
                else:
                    if b != first and b not in open_:
                        open_[b] = t
                    if a != first and a not in open_:
                        open_[a] = t - 8
            elif op[0] == 'self':
                a = op[1]
                last[a] = yy + 32
                if a != first and a not in open_:
                    open_[a] = yy + 6
        for k, t0 in open_.items():
            bars.append((k, t0, last.get(k, t0) + 8))
        for p in self.parts:
            k, title, kind = p
            x = self.x[k]
            c.path([(x, HEAD - 8), (x, H - 8)], stroke=INK, sw=.9, dash='5 4')
        for k, t0, t1 in bars:
            c.rect(self.x[k] - 4.5, t0, 9, max(t1 - t0, 10), fill=WHITE, stroke=INK, sw=1.1)
        for p in self.parts:
            k, title, kind = p
            x = self.x[k]
            rows = title.split('\n')
            st = self.KIND.get(kind)
            bw = self._bw(p)
            if kind == 'actor':
                c.circle(x, 18, 7, WHITE, INK, 1.5)
                c.path([(x, 25), (x, 43)], stroke=INK, sw=1.5)
                c.path([(x - 12, 32), (x + 12, 32)], stroke=INK, sw=1.5)
                c.path([(x - 9, 55), (x, 43), (x + 9, 55)], stroke=INK, sw=1.5)
                c.label(x, 63, rows[0], 12, INK, bold=True, pad=2)
                continue
            n = (1 if st else 0) + len(rows)
            bh = 14.5 * n + 12
            c.rect(x - bw / 2, HEAD - 8 - bh, bw, bh, fill=WHITE, stroke=INK, sw=1.4, dash='6 3' if kind in ('ext', 'partner') else None)
            yy = HEAD - 8 - bh + 13
            if st:
                c.text(x, yy, st, 10, INK)
                yy += 14.5
            for i, r in enumerate(rows):
                c.text(x, yy, r, 12 if i == 0 else 11, INK, i == 0)
                yy += 14.5
        stack, frames = [], []
        xs = list(self.x.values())
        fx0, fx1 = max(3, min(xs) - 34), min(self.w - 3, max(xs) + 40)
        for op, y in zip(self.ops, ys):
            if op[0] == 'fs':
                stack.append({'kind': op[1], 'guard': op[2], 'y0': y, 'els': [], 'd': len(stack)})
            elif op[0] == 'fe':
                stack[-1]['els'].append((y, op[1]))
            elif op[0] == 'fx':
                f = stack.pop()
                f['y1'] = y + 7
                frames.append(f)
        assert not stack, 'unclosed fragment'
        for f in sorted(frames, key=lambda f: f['d']):
            d = f['d'] * 8
            x0, x1 = fx0 + d, fx1 - d
            c.rect(x0, f['y0'] + 4, x1 - x0, f['y1'] - f['y0'] - 4, fill='none', stroke=INK, sw=1.1)
            tag = f['kind']
            tw_ = tw(tag, 11.5, True) + 16
            c.poly([(x0, f['y0'] + 4), (x0 + tw_, f['y0'] + 4), (x0 + tw_, f['y0'] + 15), (x0 + tw_ - 7, f['y0'] + 22), (x0, f['y0'] + 22)],
                   fill=WHITE, stroke=INK, sw=1.1)
            c.text(x0 + 7, f['y0'] + 13, tag, 11.5, INK, True, anchor='start')
            g = f['guard']
            c.label(x0 + tw_ + 10 + tw(g, 11.5, True) / 2, f['y0'] + 14, g, 11.5, INK, bold=True, pad=2)
            for ey, g in f['els']:
                c.path([(x0, ey + 4), (x1, ey + 4)], stroke=INK, sw=1, dash='6 4')
                c.label(x0 + 10 + tw(g, 11.5, True) / 2, ey + 15, g, 11.5, INK, bold=True, pad=2)
        no = 0
        for op, y in zip(self.ops, ys):
            if op[0] == 'msg':
                no += 1
                _, a, b, text, ret = op
                xa, xb = self.x[a], self.x[b]
                k = 1 if xb > xa else -1
                xa += 5 * k * (a != first)
                xb -= 5 * k * (b != first)
                yy = y + 23
                s = f'{no}. {text}'
                half = tw(s, 12) / 2 + 1
                if 2 * half > abs(xb - xa) - 4:
                    print(f'  !! {name} label too wide by {2 * half - abs(xb - xa) + 4:.0f}: {s}')
                mx = min(max((xa + xb) / 2, half + 2), self.w - half - 2)
                c.label(mx, yy - 11, s, 12, INK, pad=0)
                c.path([(xa, yy), (xb, yy)], stroke=INK, sw=1.3, dash='6 4' if ret else None)
                c.head((xb, yy), (xa, yy), 'open' if ret else 'filled', color=INK, size=8.5)
            elif op[0] == 'self':
                no += 1
                _, a, text = op
                x = self.x[a]
                y0 = y + 11
                s = f'{no}. {text}'
                left = x + 38 + tw(s, 12) > self.w - 4
                k = -1 if left else 1
                x5 = x + 5 * k * (a != first)
                c.path([(x5, y0), (x + 29 * k, y0), (x + 29 * k, y0 + 17), (x5, y0 + 17)], stroke=INK, sw=1.3)
                c.head((x5, y0 + 17), (x + 29 * k, y0 + 17), 'filled', color=INK, size=8)
                c.label(x + (36 + tw(s, 12) / 2) * k, y0 + 8.5, s, 12, INK, pad=2)
            elif op[0] in ('note', 'ref'):
                _, a, *rest = op
                if op[0] == 'ref':
                    b, text = rest
                else:
                    text, b = rest
                xa = self.x[a]
                xb = self.x[b] if b else xa
                pad_ = 26 if op[0] == 'ref' else 50
                x0, x1 = min(xa, xb) - pad_, max(xa, xb) + pad_
                wt = tw(text, 11.5) + (56 if op[0] == 'ref' else 22)
                if x1 - x0 < wt:
                    m = (x0 + x1) / 2
                    x0, x1 = m - wt / 2, m + wt / 2
                sh = max(0, 4 - x0) - max(0, x1 - self.w + 4)
                x0, x1 = x0 + sh, x1 + sh
                hh = 34 if op[0] == 'ref' else 23
                c.rect(x0, y + 6, x1 - x0, hh, fill=WHITE, stroke=INK, sw=1.1, r=0)
                if op[0] == 'ref':
                    c.poly([(x0, y + 6), (x0 + 30, y + 6), (x0 + 30, y + 15), (x0 + 24, y + 21), (x0, y + 21)], fill=WHITE, stroke=INK, sw=1.1)
                    c.text(x0 + 6, y + 13.5, 'ref', 11, INK, True, anchor='start')
                c.text((x0 + x1) / 2 + (12 if op[0] == 'ref' else 0), y + 6 + hh / 2 + 1, text, 11.5, INK)
        return c.save(name)
