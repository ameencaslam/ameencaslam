"""Tiny pixel-art toolkit for building crisp, animated SVGs (stdlib only)."""
import base64
import math
import random
from pathlib import Path
from xml.sax.saxutils import escape

FONT_DIR = Path(__file__).parent / "fonts"

# 4x4 ordered-dither matrix: the classic SNES / Game Boy gradient look.
BAYER4 = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def dither(x, y, t):
    """True when a pixel at (x, y) should take the 'next' colour for blend t (0..1)."""
    return t > (BAYER4[y % 4][x % 4] + 0.5) / 16


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def hexc(c):
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(v))) for v in c)


def mix(a, b, t):
    a, b = rgb(a), rgb(b)
    return hexc([a[i] + (b[i] - a[i]) * t for i in range(3)])


def ramp(colors, t, x, y):
    """Pick a colour from a list of stops at position t (0..1), dithered between neighbours."""
    t = max(0.0, min(0.9999, t)) * (len(colors) - 1)
    i = int(t)
    return colors[i + 1] if dither(x, y, t - i) and i + 1 < len(colors) else colors[i]


class Canvas:
    """A sparse pixel buffer. Each pixel is a hex colour; None means transparent."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = {}

    def set(self, x, y, c):
        x, y = int(x), int(y)
        if c and 0 <= x < self.w and 0 <= y < self.h:
            self.px[(x, y)] = c

    def get(self, x, y):
        return self.px.get((int(x), int(y)))

    def clear(self, x, y):
        self.px.pop((int(x), int(y)), None)

    def rect(self, x, y, w, h, c):
        for j in range(int(y), int(y + h)):
            for i in range(int(x), int(x + w)):
                self.set(i, j, c)

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def disc(self, cx, cy, r, c):
        for j in range(int(cy - r - 1), int(cy + r + 2)):
            for i in range(int(cx - r - 1), int(cx + r + 2)):
                if (i - cx + 0.5) ** 2 + (j - cy + 0.5) ** 2 <= r * r:
                    self.set(i, j, c)

    def blit(self, spr, x, y, pal, flip=False):
        """Draw a sprite given as a list of strings; '.' and ' ' are transparent."""
        w = max(len(r) for r in spr)
        for j, row in enumerate(spr):
            for i, ch in enumerate(row):
                if ch in ". ":
                    continue
                c = pal.get(ch)
                if c:
                    self.set(x + (w - 1 - i if flip else i), y + j, c)

    def svg(self, cls=None, attrs=""):
        return paths(self.px, cls, attrs)


def paths(px, cls=None, attrs=""):
    """Merge pixels into one <path> per colour using horizontal runs (keeps files small)."""
    by_color = {}
    for (x, y), c in px.items():
        by_color.setdefault(c, {}).setdefault(y, []).append(x)
    out = []
    for c in sorted(by_color):
        d = []
        for y in sorted(by_color[c]):
            xs = sorted(by_color[c][y])
            start = prev = xs[0]
            for x in xs[1:] + [None]:
                if x is not None and x == prev + 1:
                    prev = x
                    continue
                d.append("M%d %dh%dv1h-%dz" % (start, y, prev - start + 1, prev - start + 1))
                if x is not None:
                    start = prev = x
        out.append('<path fill="%s" d="%s"/>' % (c, "".join(d)))
    inner = "".join(out)
    if cls or attrs:
        return '<g%s %s>%s</g>' % (' class="%s"' % cls if cls else "", attrs, inner)
    return inner


def sprite_px(spr, pal, x=0, y=0, flip=False):
    c = Canvas(10_000, 10_000)
    c.blit(spr, x, y, pal, flip)
    return c.px


# ---------------------------------------------------------------- fonts / text

FONTS = {
    # family alias -> (file, weight)
    "PX": ("pixelify.woff2", 400),
    "PXB": ("pixelify-bold.woff2", 700),
    "SILK": ("silkscreen.woff2", 400),
    "SILKB": ("silkscreen-bold.woff2", 700),
    "JP": ("dotgothic.woff2", 400),
}


def font_css(*names):
    css = []
    for n in names:
        f, wt = FONTS[n]
        data = base64.b64encode((FONT_DIR / f).read_bytes()).decode()
        css.append("@font-face{font-family:'%s';src:url(data:font/woff2;base64,%s) format('woff2');font-weight:%d}" % (n, data, wt))
    return "".join(css)


def text(x, y, s, size, fill, font="PX", anchor="start", shadow=None, extra="", ls=None):
    """Pixel-font text with an optional hard drop-shadow (offset in the same units)."""
    fam = "'%s',monospace" % font
    lsp = ' letter-spacing="%s"' % ls if ls is not None else ""
    body = escape(s)
    out = ""
    if shadow:
        sc, off = shadow if isinstance(shadow, tuple) else (shadow, max(1, size / 12))
        out += '<text x="%s" y="%s" font-family="%s" font-size="%s" fill="%s" text-anchor="%s"%s>%s</text>' % (
            _n(x + off), _n(y + off), fam, _n(size), sc, anchor, lsp, body)
    out += '<text x="%s" y="%s" font-family="%s" font-size="%s" fill="%s" text-anchor="%s"%s %s>%s</text>' % (
        _n(x), _n(y), fam, _n(size), fill, anchor, lsp, extra, body)
    return out


def _n(v):
    return ("%.2f" % v).rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


def svg_doc(w, h, body, css="", vb=None, title="", desc=""):
    vb = vb or "0 0 %s %s" % (w, h)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="%s" height="%s" viewBox="%s" '
        'shape-rendering="crispEdges" role="img" aria-label="%s">'
        "<title>%s</title><desc>%s</desc><style>%s"
        "text{text-rendering:optimizeSpeed;-webkit-font-smoothing:none}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
        "</style>%s</svg>" % (w, h, vb, escape(title), escape(title), escape(desc), css, body)
    )


# ---------------------------------------------------------------- window frames

THEME = {
    "ink": "#0f0d1c",
    "frame": "#f3e3c3",       # warm parchment border
    "frame_sh": "#b79f86",
    "fill0": "#231f45",       # night-indigo window fill (top)
    "fill1": "#2f2550",       # dusk-plum window fill (bottom)
    "text": "#f6ead4",
    "muted": "#a99cc4",
    "gold": "#fbc57a",
    "rose": "#f29ab8",
    "sage": "#9fd4a8",
    "sky": "#8fc7f2",
}


def window(cv, x, y, w, h, fill=None):
    """A JRPG-style window: ink outline, parchment border, dithered indigo fill, notched corners."""
    T = THEME
    f0, f1 = fill or (T["fill0"], T["fill1"])
    for j in range(h):
        for i in range(w):
            cv.set(x + i, y + j, f1 if dither(i, j, j / max(1, h - 1)) else f0)
    # outline + border
    for i in range(w):
        for (yy, c) in ((y, T["ink"]), (y + 1, T["frame"]), (y + 2, T["ink"]),
                        (y + h - 1, T["ink"]), (y + h - 2, T["frame_sh"]), (y + h - 3, T["ink"])):
            cv.set(x + i, yy, c)
    for j in range(h):
        for (xx, c) in ((x, T["ink"]), (x + 1, T["frame"]), (x + 2, T["ink"]),
                        (x + w - 1, T["ink"]), (x + w - 2, T["frame_sh"]), (x + w - 3, T["ink"])):
            cv.set(xx, y + j, c)
    # notched (pixel-rounded) corners
    for (cx, cy, sx, sy) in ((x, y, 1, 1), (x + w - 1, y, -1, 1), (x, y + h - 1, 1, -1), (x + w - 1, y + h - 1, -1, -1)):
        for (k, m) in ((0, 0), (1, 0), (0, 1)):
            cv.clear(cx + sx * k, cy + sy * m)
        cv.set(cx + sx, cy + sy, T["ink"])
        cv.set(cx + sx * 2, cy + sy * 2, T["frame"] if sy > 0 and sx > 0 else T["frame_sh"])
    # tiny highlight sparkle on the top-left border
    cv.set(x + 4, y + 1, "#ffffff")


def rng(seed):
    return random.Random(seed)


def blink_css(name, period, on_from, on_to):
    """Keyframes that show something only between percentages on_from..on_to."""
    return "@keyframes %s{0%%,%s%%{opacity:0}%s%%,%s%%{opacity:1}%s%%,100%%{opacity:0}}" % (
        name, on_from - 0.01, on_from, on_to, on_to + 0.01)
