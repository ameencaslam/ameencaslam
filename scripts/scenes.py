"""Hand-built pixel landscapes: the dusk header and the night-time footer."""
import math

from pixel import Canvas, dither, mix, ramp, rng, paths, font_css, text, svg_doc, sprite_px

INK = "#140f22"

# ------------------------------------------------------------------ sprites

DEV_SIT = [  # you, sitting under the tree, laptop on knees, facing the sunset (left)
    "....kkkkk...",
    "...kHHhhhk..",
    "..kHhhhhhhk.",
    "..khhhhhhPk.",
    "..ksshhhhPk.",
    "..kwsshhhPk.",
    "...kssbhkk..",
    "....ksk.....",
    "...kccCk....",
    "..kcccCCk...",
    ".lgkcccCk...",
    ".lgkccCCk...",
    ".lgsscCCk...",
    ".lllkkCCk...",
    "kpppppppppk.",
    ".kkk..kkkkk.",
]
DEV_PAL = {"k": INK, "h": "#2c2550", "H": "#5a4c8c", "P": "#f29ab8", "s": "#f3c2a2", "b": "#e58e8e",
           "c": "#86b596", "C": "#5b8273", "l": "#6d7396", "g": "#aef0ff", "p": "#3b3466", "w": "#aee4ec"}

DEV_SLEEP = [  # footer: dozing by the campfire, leaning on the tree
    "...kkkk.....",
    "..kHhhhk....",
    ".kHhhhhhk...",
    ".khhhhhPk...",
    ".kshhhhPk...",
    ".kssshhhk...",
    "..kssk......",
    ".kcccck.....",
    "kcccccCk....",
    "kcccccCCk...",
    "kccccccCk...",
    "kpppppppppk.",
    ".kppppppppppk",
    "..kkkk..kkkk.",
]

CAT = [
    "k.k....",
    "kkk....",
    "kekk...",
    "kkkk...",
    ".kkkk..",
    ".kkkkk.",
    ".kkkkk.",
]
CAT_TAIL_A = [".......", ".......", ".......", ".......", "......k", "......k", "......."]
CAT_TAIL_B = [".......", ".......", ".......", "......k", "......k", ".......", "......."]

LANTERN = [
    "...kk...",
    "..kggk..",
    ".kgGGgk.",
    "kggggggk",
    "..kggk..",
    ".kgLLgk.",
    ".kLLLLk.",
    ".kgLLgk.",
    "kggggggk",
    "..kggk..",
    "..kgGk..",
    "..kgGk..",
    ".kggGgk.",
    "kggggGGk",
]
LANTERN_PAL = {"k": "#191629", "g": "#4b4566", "G": "#615a80", "L": "#ffd27a"}

BIRD_A = ["k...k", ".k.k.", "..k.."]
BIRD_B = [".....", "kk.kk", "..k.."]


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ pieces

def cloud(cv, blobs, pal):
    """Anime sunset cloud: union of ellipses, lit from below, dark top rim."""
    mask = set()
    for (cx, cy, rx, ry) in blobs:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1:
                    mask.add((x, y))
    cols = {}
    for (x, y) in mask:
        cols.setdefault(x, []).append(y)
    for x, ys in cols.items():
        top, bot = min(ys), max(ys)
        for y in ys:
            if y == bot:
                c = pal[0]
            elif y == top and bot - top > 1:
                c = pal[4]
            else:
                t = (y - top) / max(1, bot - top)
                c = ramp(pal[3:0:-1], t, x, y)
            cv.set(x, y, c)


def thick_line(cv, pts, w0, w1, col, hi):
    n = len(pts) - 1
    for k in range(n):
        (x0, y0), (x1, y1) = pts[k], pts[k + 1]
        steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for s in range(steps + 1):
            t = s / steps
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            w = w0 + (w1 - w0) * ((k + t) / n)
            for d in range(int(-w / 2), int(w / 2) + 1):
                cv.set(x + d, y, col)
            cv.set(x - int(w / 2), y, hi)


def blossom(cv, cx, cy, r, pal, seed):
    """One sakura cluster: lumpy disc, lit from the sun (upper left), speckled petals."""
    R = rng(seed)
    for y in range(int(cy - r - 2), int(cy + r + 3)):
        for x in range(int(cx - r - 2), int(cx + r + 3)):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            ang = math.atan2(dy, dx)
            rr = r * (0.86 + 0.14 * math.sin(ang * 5 + seed) + 0.06 * math.sin(ang * 11 + seed * 3))
            d = math.hypot(dx, dy)
            if d > rr:
                continue
            s = (-0.75 * dx - 0.65 * dy) / max(1, r)       # light from upper-left
            t = 0.5 + 0.55 * s - 0.25 * (d / rr) ** 3 * (1 if s < 0 else 0)
            if R.random() < 0.10:
                t += R.choice((-0.28, 0.28))
            cv.set(x, y, ramp(pal, t, x, y))


# ------------------------------------------------------------------ header

SKY_DUSK = ["#141230", "#1c1940", "#291f52", "#3b2662", "#552b6e", "#763274", "#993c77",
            "#bd4b76", "#dd6470", "#f0846b", "#f7a56c", "#fbc47b", "#fddc98"]
BLOS = ["#5e2a55", "#93427a", "#c8638f", "#ee93b3", "#ffc6da", "#fff0f5"]
CLOUD = ["#ffe2b0", "#f7ac98", "#d98aa0", "#a46a9c", "#6f4c8c"]
GRASS = ["#141c2b", "#1b2834", "#22363d"]


def header(cfg):
    W, H, HZ, LAKE = 208, 96, 60, 82
    SX, SY, SR = 128, 54, 12
    R = rng(11)
    cv = Canvas(W, H)

    # sky
    for y in range(HZ):
        for x in range(W):
            cv.set(x, y, ramp(SKY_DUSK, (y / (HZ - 1)) ** 0.9, x, y))
    # static stars in the darker upper sky
    for _ in range(46):
        x, y = R.randrange(W), R.randrange(0, 24)
        if 4 < x < 108 and 6 < y < 40:
            continue
        cv.set(x, y, mix("#ffffff", "#c9b8ff", R.random()) if R.random() < 0.6 else "#8f84c8")

    # sun halo + sun with retro stripes
    for y in range(SY - SR - 8, HZ):
        for x in range(SX - SR - 8, SX + SR + 9):
            d = math.hypot(x + 0.5 - SX, y + 0.5 - SY)
            if SR < d <= SR + 8:
                t = 1 - (d - SR) / 8
                if dither(x, y, t * 0.75):
                    cv.set(x, y, mix(cv.get(x, y), "#ffe7b0", 0.35 + 0.25 * t))
    for y in range(SY - SR, SY + SR + 1):
        dy = y - SY
        if dy in (3, 6, 7, 10, 11):
            continue
        for x in range(SX - SR, SX + SR + 1):
            if math.hypot(x + 0.5 - SX, y + 0.5 - SY) <= SR:
                cv.set(x, y, ramp(["#fffbea", "#fff0c4", "#ffd896", "#ffbd7e"], (dy + SR) / (2 * SR), x, y))

    # far mountains (hazy lilac), with a sunlit rim near the sun
    def far(x):
        return HZ - max(1, 7 + 5 * math.sin(x * 0.047 + 0.4) + 3 * math.sin(x * 0.13 + 2.1) + 1.4 * math.sin(x * 0.37))
    for x in range(W):
        top = int(far(x))
        for y in range(top, HZ):
            t = (y - top) / max(1, HZ - top)
            cv.set(x, y, ramp(["#8a5f98", "#6e4f8c", "#56437c"], t, x, y))
        near_sun = max(0, 1 - abs(x - SX) / 60)
        cv.set(x, top, mix("#8a5f98", "#ffb38a", 0.25 + 0.6 * near_sun))
    # mid mountains: a big left peak and a soft right shoulder; tiny pines on the slopes
    def mid(x):
        a = 22 - abs(x - 36) * 0.42 + 2.2 * math.sin(x * 0.29)
        b = 11 - abs(x - 176) * 0.22 + 1.5 * math.sin(x * 0.41)
        return HZ - max(0, a, b)
    for x in range(W):
        top = int(mid(x))
        if top >= HZ:
            continue
        for y in range(top, HZ):
            t = (y - top) / max(1, HZ - top)
            cv.set(x, y, ramp(["#4a3a72", "#3a2f63", "#2f2858"], t, x, y))
        cv.set(x, top, "#7d5a8e" if x < 60 else "#5d4782")
    for x in range(2, W, 3):
        top = int(mid(x))
        if top < HZ - 2 and R.random() < 0.55:
            h = R.choice((3, 4, 5))
            base = min(HZ - 1, top + R.randrange(2, 6))
            for k in range(h):
                for d in range(-(k // 2), k // 2 + 1):
                    cv.set(x + d, base - h + 1 + k, "#2a2452")
    # thin cloud streak in front of the sun (very anime)
    cloud(cv, [(SX - 6, SY + 1, 26, 1.1), (SX + 14, SY - 3, 14, 0.9)], ["#ffe9c0", "#f9c09a", "#e79a9f", "#c97b9a", "#c97b9a"])

    # static high clouds
    cloud(cv, [(108, 16, 9, 1.6), (117, 15, 6, 2.0), (124, 16, 5, 1.3)], CLOUD)

    above = dict(cv.px)

    # lake: mirrored sky + mountains, darkened with depth, wobbled per row
    lake = set()
    for y in range(HZ, LAKE + 4):
        k = y - HZ
        sy = HZ - 1 - int(k * 1.5)
        dx = int(round(1.2 * math.sin(y * 2.1)))
        for x in range(W):
            src = above.get((min(W - 1, max(0, x + dx)), max(0, sy)), "#2a2050")
            c = mix(src, "#1f1c4a", 0.22 + 0.42 * k / (LAKE - HZ))
            cv.set(x, y, c)
            lake.add((x, y))
    for x in range(W):  # glowing waterline, brightest under the sun
        t = max(0, 1 - abs(x - SX) / 34)
        if t > 0 and dither(x, 1, t):
            cv.set(x, HZ, "#ffe7b0" if t > 0.5 else "#fbbf7c")
    # the sun's reflection: classic stacked horizontal bars that shrink with depth
    for y in range(HZ + 1, LAKE):
        k = y - HZ
        if k % 2 == 0 and k > 2:
            continue
        half = (SR + 1) * (1 - k / 24) * (0.75 + 0.35 * R.random())
        if half < 1:
            continue
        off = R.randint(-1, 1)
        for x in range(int(SX - half) + off, int(SX + half) + off + 1):
            cv.set(x, y, ramp(["#fff6d8", "#ffe0a0", "#fbbf7c", "#f29a72"], k / 22, x, y))

    # reeds on the left shore
    for x in (40, 42, 43, 46, 48, 49, 52, 55, 57, 60, 61, 150, 153, 155):
        h = R.randint(5, 11)
        base = LAKE + 1
        for k in range(h):
            cv.set(x + (1 if k > h * 0.7 and x % 2 else 0), base - k, "#1d2a35" if k < h - 2 else "#24363b")
        if R.random() < 0.6:
            cv.set(x, base - h, "#5a3a3a")
            cv.set(x, base - h - 1, "#5a3a3a")

    # foreground grass shore across the bottom
    def ground(x):
        g = LAKE + 1 + 1.3 * math.sin(x * 0.09) + math.sin(x * 0.23 + 1)
        hill = 16 * smooth((x - 138) / 58)
        return int(g - hill)
    for x in range(W):
        top = ground(x)
        for y in range(top, H):
            t = (y - top) / 10
            cv.set(x, y, ramp(GRASS[::-1], t, x, y))
        rim = "#e9866f" if x < 190 and top < LAKE - 2 else "#3f6a55"
        cv.set(x, top, rim if (x + top) % 3 else "#4f8763")
        if R.random() < 0.45:  # grass blades
            for k in range(R.randint(1, 3)):
                cv.set(x, top - 1 - k, "#22363d" if k else "#2f5049")
    # wildflowers
    for _ in range(26):
        x = R.randrange(W)
        y = ground(x) + R.randint(1, 8)
        cv.set(x, y, R.choice(("#ffd9e6", "#fff4d0", "#c9b8ff", "#f29ab8")))

    # sakura tree on the hill
    tx = 182
    base = ground(tx)
    thick_line(cv, [(tx, base), (tx - 1, base - 7), (tx - 2, base - 14), (tx - 3, base - 20), (tx - 5, base - 26)], 4, 1.4, "#2a1a2c", "#6a3a4e")
    thick_line(cv, [(tx - 2, base - 13), (tx - 9, base - 19), (tx - 17, base - 22)], 2, 1, "#2a1a2c", "#6a3a4e")
    thick_line(cv, [(tx - 2, base - 17), (tx + 7, base - 25), (tx + 15, base - 30)], 2, 1, "#2a1a2c", "#6a3a4e")
    thick_line(cv, [(tx - 4, base - 23), (tx - 6, base - 33), (tx - 3, base - 41)], 1.6, 1, "#2a1a2c", "#6a3a4e")
    clusters = [(196, 47, 7), (163, 49, 6), (171, 43, 9), (181, 33, 10), (194, 37, 9), (186, 46, 7),
                (172, 31, 6), (202, 30, 6), (184, 22, 7), (204, 41, 5)]
    sway = [(158, 46, 4), (200, 21, 5), (206, 50, 4)]
    for i, (x, y, r) in enumerate(sorted(clusters, key=lambda c: -c[2])):
        blossom(cv, x, y, r, BLOS, i + 3)
    for _ in range(40):  # little drips of petals hanging under the canopy
        x = R.randint(160, 206)
        y = R.randint(48, 56)
        if cv.get(x, y - 1) in BLOS:
            cv.set(x, y, R.choice(BLOS[2:5]))
    sway_cv = Canvas(W, H)
    for i, (x, y, r) in enumerate(sway):
        blossom(sway_cv, x, y, r, BLOS, 40 + i)

    # you + the cat, under the tree
    dev_x, dev_y = tx - 16, ground(tx - 12) - len(DEV_SIT) + 1
    cv.blit(DEV_SIT, dev_x, dev_y, DEV_PAL)
    cat_x, cat_y = dev_x - 9, ground(dev_x - 6) - len(CAT) + 1
    cv.blit(CAT, cat_x, cat_y, {"k": INK, "e": "#ffd27a"})

    # stone lantern on the shore
    lx, ly = 18, ground(21) - len(LANTERN) + 1
    cv.blit(LANTERN, lx, ly, LANTERN_PAL)

    # pixel frame with notched corners
    for x in range(W):
        cv.set(x, 0, INK), cv.set(x, H - 1, INK)
    for y in range(H):
        cv.set(0, y, INK), cv.set(W - 1, y, INK)
    for (cx, cy, sx, sy) in ((0, 0, 1, 1), (W - 1, 0, -1, 1), (0, H - 1, 1, -1), (W - 1, H - 1, -1, -1)):
        cv.clear(cx, cy), cv.clear(cx + sx, cy), cv.clear(cx, cy + sy)
        cv.set(cx + sx, cy + sy, INK)

    fg_px = {p for p in cv.px if p not in lake or cv.px[p] in ("#1d2a35", "#24363b", "#5a3a3a")}
    fg_px |= {(x, y) for (x, y) in cv.px if y >= ground(x) - 3}

    # ---------------------------------------------------------- animated layers
    css = []
    body = [cv.svg()]

    # soft god-rays fanning up from the sun, slowly breathing
    rays = Canvas(W, H)
    for y in range(4, HZ):
        for x in range(W):
            ang = math.atan2(SY - y, x - SX)
            d = math.hypot(x - SX, y - SY)
            if d < SR + 2 or d > 120 or (6 < x < 112 and 4 < y < 41):
                continue
            band = (math.sin(ang * 9) + 1) / 2
            if band > 0.82 and dither(x, y, 0.42 * (1 - d / 120)):
                rays.set(x, y, mix(cv.get(x, y) or "#ffffff", "#ffe7b0", 0.35))
    body.append(rays.svg("rays"))
    css.append(".rays{animation:rays 9s ease-in-out infinite alternate}@keyframes rays{from{opacity:.25}to{opacity:.85}}")

    # drifting clouds
    c1, c2 = Canvas(W + 40, H), Canvas(W + 40, H)
    cloud(c1, [(150, 31, 16, 2.4), (166, 29, 11, 3.4), (180, 31, 13, 2.2), (192, 33, 8, 1.4)], CLOUD)
    cloud(c2, [(14, 48, 12, 1.4), (27, 46.5, 9, 2.4), (40, 48, 12, 1.6), (52, 49, 6, 1.0)], CLOUD)
    body.append(c2.svg("cl a"))
    body.append(c1.svg("cl b"))
    css.append(".cl{animation:drift 70s steps(36) infinite alternate}.cl.b{animation-duration:90s;animation-delay:-30s}"
               "@keyframes drift{from{transform:translateX(-9px)}to{transform:translateX(9px)}}")

    # twinkling stars
    tw = []
    for i in range(14):
        x, y = R.randrange(4, W - 4), R.randrange(2, 22)
        if 4 < x < 108 and 6 < y < 40:
            x += 104
        if x >= W - 3:
            continue
        g = Canvas(W, H)
        g.set(x, y, "#ffffff")
        if i % 3 == 0:
            for (a, b) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                g.set(x + a, y + b, "#bdb0ff")
        tw.append('<g class="tw" style="animation-delay:-%.1fs;animation-duration:%.1fs">%s</g>' % (R.random() * 5, 2.5 + R.random() * 3, g.svg()))
    body.extend(tw)
    css.append(".tw{animation:tw 4s steps(1) infinite}@keyframes tw{0%,100%{opacity:1}45%{opacity:.25}55%{opacity:.6}70%{opacity:.1}}")

    # shooting star
    ss = Canvas(W, H)
    for k in range(7):
        ss.set(150 + k, 6 - k // 2, mix("#ffffff", "#8f84c8", k / 7))
    body.append(ss.svg("shoot"))
    css.append(".shoot{opacity:0;animation:shoot 17s linear infinite 4s}"
               "@keyframes shoot{0%,88%{opacity:0;transform:translate(0,0)}89%{opacity:1}94%{opacity:0;transform:translate(-40px,18px)}100%{opacity:0}}")

    # birds
    birds = []
    for i, (bx, by, dur, delay) in enumerate(((212, 24, 62, 0), (220, 27, 62, -1.2), (228, 22, 62, -0.6), (215, 37, 80, -40))):
        a = paths(sprite_px(BIRD_A, {"k": "#2a1f45"}, bx, by))
        b = paths(sprite_px(BIRD_B, {"k": "#2a1f45"}, bx, by))
        birds.append('<g class="bird" style="animation-duration:%ss;animation-delay:%ss"><g class="fa">%s</g><g class="fb">%s</g></g>' % (dur, delay, a, b))
    body.extend(birds)
    css.append(".bird{animation:fly 62s linear infinite}@keyframes fly{from{transform:translateX(0)}to{transform:translateX(-250px)}}"
               ".fa{animation:flap .8s steps(1) infinite}.fb{animation:flap .8s steps(1) infinite reverse;opacity:0}"
               "@keyframes flap{0%{opacity:1}50%{opacity:0}}"
               ".fb{animation-name:flapb}@keyframes flapb{0%{opacity:0}50%{opacity:1}}")

    # shimmering sun glitter on the lake (3 alternating frames)
    for f in range(3):
        g = Canvas(W, H)
        for y in range(HZ + 1, LAKE):
            k = y - HZ
            half = int((SR + 1) * (1 - k / 24)) + 2
            if half > 1 and R.random() < 0.6:
                x0 = SX + R.choice((-1, 1)) * R.randint(half - 3, half)
                for x in range(x0, x0 + R.randint(1, 2)):
                    g.set(x, y, "#fff3cf")
        for _ in range(12):  # little ripples across the lake (only on open water)
            x0, y = R.randrange(W), R.randrange(HZ + 2, LAKE)
            for x in range(x0, x0 + R.randint(2, 5)):
                if (x, y) in lake and cv.get(x, y) and (x, y) not in fg_px:
                    g.set(x, y, mix(cv.get(x, y), "#ffffff", 0.2))
        body.append('<g class="sh" style="animation-delay:-%ss">%s</g>' % (f * 0.8, g.svg()))
    css.append(".sh{opacity:0;animation:sh 2.4s steps(1) infinite}@keyframes sh{0%{opacity:1}33.3%{opacity:0}}")

    # swaying blossoms
    body.append(sway_cv.svg("sway"))
    css.append(".sway{animation:sway 3.2s steps(1) infinite}@keyframes sway{0%,100%{transform:translate(0,0)}50%{transform:translate(1px,0)}}")

    # cat tail flick + blink
    ta = paths(sprite_px(CAT_TAIL_A, {"k": INK}, cat_x, cat_y))
    tb = paths(sprite_px(CAT_TAIL_B, {"k": INK}, cat_x, cat_y))
    body.append('<g class="ta">%s</g><g class="tb">%s</g>' % (ta, tb))
    body.append('<rect class="blink" x="%d" y="%d" width="1" height="1" fill="%s"/>' % (cat_x + 1, cat_y + 2, INK))
    css.append(".ta{animation:tail 2.6s steps(1) infinite}.tb{animation:tail 2.6s steps(1) infinite -1.3s}"
               "@keyframes tail{0%{opacity:1}50%{opacity:0}}"
               ".blink{opacity:0;animation:blink 5s steps(1) infinite}@keyframes blink{0%,93%{opacity:0}94%,97%{opacity:1}98%{opacity:0}}")

    # laptop glow
    glow = Canvas(W, H)
    for (gx, gy) in ((1, 11), (1, 12), (2, 12), (2, 11)):
        glow.set(dev_x + gx + 1, dev_y + gy, "#d8fbff")
    for (gx, gy) in ((2, 5), (3, 5), (2, 4)):
        glow.set(dev_x + gx, dev_y + gy, "#cfe9f2")
    body.append(glow.svg("lap"))
    css.append(".lap{animation:lap 3s steps(3) infinite alternate}@keyframes lap{from{opacity:.2}to{opacity:.9}}")

    # lantern glow
    lg = Canvas(W, H)
    cxl, cyl = lx + 3.5, ly + 6.5
    for y in range(int(cyl - 9), int(cyl + 10)):
        for x in range(int(cxl - 9), int(cxl + 10)):
            d = math.hypot(x + 0.5 - cxl, y + 0.5 - cyl)
            if 3 < d < 9 and dither(x, y, (1 - d / 9) * 0.55) and not (lx <= x < lx + 8 and ly <= y < ly + 14 and cv.get(x, y) in LANTERN_PAL.values()):
                lg.set(x, y, "#ffd27a")
    for (x, y) in ((lx + 3, ly + 6), (lx + 4, ly + 6)):
        lg.set(x, y, "#fff6d8")
    body.append(lg.svg("lg"))
    css.append(".lg{animation:flick 1.8s steps(1) infinite}@keyframes flick{0%{opacity:.55}20%{opacity:.8}40%{opacity:.5}60%{opacity:.9}80%{opacity:.65}}")

    # fireflies
    for i in range(13):
        fx = R.choice((R.randint(28, 70), R.randint(130, 170), R.randint(4, 205)))
        fy = R.randint(64, 90)
        g = Canvas(W, H)
        g.set(fx, fy, "#f2ffb0")
        if i % 3 == 0:
            g.set(fx + 1, fy, "#7fae5a")
        dx, dy = R.choice((-4, -3, 3, 4)), R.choice((-3, -2, 2))
        body.append('<g class="ff" style="animation-delay:-%.1fs;animation-duration:%.1fs"><g class="ffm%d">%s</g></g>' % (
            R.random() * 6, 3 + R.random() * 3, i, g.svg()))
        css.append("@keyframes ffm%d{0%%,100%%{transform:translate(0,0)}50%%{transform:translate(%dpx,%dpx)}}.ffm%d{animation:ffm%d %.1fs steps(6) infinite}" % (
            i, dx, dy, i, i, 8 + R.random() * 6))
    css.append(".ff{animation:ff 4s steps(4) infinite}@keyframes ff{0%,100%{opacity:0}30%,60%{opacity:1}}")

    # falling sakura petals
    for i in range(20):
        px0, py0 = R.randint(158, 206), R.randint(26, 54)
        dx, dy = -R.randint(40, 120), R.randint(24, 46)
        g = Canvas(W, H)
        col = R.choice(("#ffd9e6", "#f4a8c4", "#ffeef4"))
        g.set(px0, py0, col)
        if R.random() < 0.5:
            g.set(px0 + 1, py0, mix(col, "#c8638f", 0.4))
        dur = 9 + R.random() * 9
        kf = "@keyframes pt%d{0%%{transform:translate(0,0);opacity:0}6%%{opacity:1}" % i
        for s in (25, 50, 75):
            kf += "%d%%{transform:translate(%dpx,%dpx)}" % (s, dx * s / 100 + R.randint(-4, 4), dy * s / 100 + R.choice((-2, 2)))
        kf += "92%%{opacity:1}100%%{transform:translate(%dpx,%dpx);opacity:0}}" % (dx, dy)
        css.append(kf + ".pt%d{animation:pt%d %.1fs linear infinite -%.1fs}" % (i, i, dur, R.random() * dur))
        body.append(g.svg("pt%d" % i))

    # ---------------------------------------------------------- text
    grad = ('<defs><linearGradient id="ng" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="#fff8e6"/><stop offset=".6" stop-color="#ffe0b0"/><stop offset="1" stop-color="#f7a56c"/></linearGradient></defs>')
    body.append(grad)
    body.append(text(9, 15, cfg["tagline_jp"], 6, "#fbc47b", "JP", shadow=("#2a1f45", 0.6)))
    body.append(text(8, 30, cfg["name"], 14.5, "url(#ng)", "PXB", shadow=("#2a1f45", 1), ls=0.4))
    body.append(text(9, 38.5, cfg["subtitle"], 5, "#f6d9c4", "PX", shadow=("#2a1f45", 0.5)))

    css.insert(0, font_css("PX", "PXB", "JP"))
    return svg_doc(832, 384, "".join(body), "".join(css), vb="0 0 %d %d" % (W, H),
                   title="%s — a quiet sunset by the lake" % cfg["name"],
                   desc="Animated pixel-art header: a sakura tree, a lake at dusk, fireflies and drifting petals.")


# ------------------------------------------------------------------ footer

SKY_NIGHT = ["#09081a", "#0e0d26", "#141233", "#1b1840", "#24204e", "#2f285c", "#3d3168"]


def footer(cfg):
    W, H, HZ, LAKE = 208, 64, 40, 54
    R = rng(23)
    cv = Canvas(W, H)
    for y in range(HZ):
        for x in range(W):
            cv.set(x, y, ramp(SKY_NIGHT, y / (HZ - 1), x, y))
    # milky way: a soft diagonal band of dithered dust
    for y in range(HZ):
        for x in range(W):
            d = abs((y - 4) - (x - 40) * 0.22)
            if d < 7 and dither(x + y // 4, y, (1 - d / 7) * 0.22):
                cv.set(x, y, mix(cv.get(x, y), "#5d54a0", 0.3))
    for _ in range(90):
        x, y = R.randrange(W), R.randrange(HZ - 6)
        cv.set(x, y, R.choice(("#ffffff", "#d9d0ff", "#8f84c8", "#8f84c8")))
    # crescent moon
    MX, MY, MR = 168, 13, 7
    for y in range(MY - MR - 5, MY + MR + 6):
        for x in range(MX - MR - 5, MX + MR + 6):
            d = math.hypot(x + 0.5 - MX, y + 0.5 - MY)
            if MR < d < MR + 4 and dither(x, y, (1 - (d - MR) / 4) * 0.4):
                cv.set(x, y, mix(cv.get(x, y), "#fff3d6", 0.18))
            if d <= MR and math.hypot(x + 0.5 - MX - 3.2, y + 0.5 - MY + 2.2) > MR - 0.6:
                cv.set(x, y, ramp(["#fffaf0", "#fff0c8", "#f3d79a"], (x - MX + MR) / (2 * MR), x, y))
    # mountains
    for x in range(W):
        top = int(HZ - max(1, 6 + 4 * math.sin(x * 0.06 + 2) + 2 * math.sin(x * 0.17)))
        for y in range(top, HZ):
            cv.set(x, y, ramp(["#2c2756", "#221e47", "#1a1739"], (y - top) / max(1, HZ - top), x, y))
        cv.set(x, top, "#3f3870")
    above = dict(cv.px)
    for y in range(HZ, LAKE + 5):
        k = y - HZ
        dx = int(round(1.2 * math.sin(y * 2.3)))
        for x in range(W):
            src = above.get((min(W - 1, max(0, x + dx)), max(0, HZ - 1 - int(k * 1.7))), "#141233")
            cv.set(x, y, mix(src, "#08071a", 0.35 + 0.3 * k / (LAKE - HZ)))
    for y in range(HZ + 1, LAKE):  # moon path on the water
        k = y - HZ
        if k % 2 == 0:
            continue
        half = 5 * (1 - k / 16) * (0.7 + 0.4 * R.random())
        for x in range(int(MX - half), int(MX + half) + 1):
            cv.set(x, y, ramp(["#f6ecc8", "#c9bd98", "#7c7398"], k / 14, x, y))

    def ground(x):
        return int(LAKE + 1 + 1.2 * math.sin(x * 0.1) + 0.8 * math.sin(x * 0.27))
    for x in range(W):
        top = ground(x)
        for y in range(top, H):
            cv.set(x, y, ramp(["#141c2b", "#0f1522"], (y - top) / 8, x, y))
        cv.set(x, top, "#25383f")
        if R.random() < 0.4:
            cv.set(x, top - 1, "#1b2834")

    # campfire + logs, and you dozing with the cat
    fx = 40
    fy = ground(fx)
    for (x, y, c) in ((fx - 3, fy - 1, "#4a2d2a"), (fx - 2, fy - 1, "#6a3f33"), (fx - 1, fy - 1, "#4a2d2a"), (fx, fy - 1, "#6a3f33"),
                      (fx + 1, fy - 1, "#4a2d2a"), (fx + 2, fy - 1, "#6a3f33"), (fx - 2, fy - 2, "#5a3630"), (fx + 1, fy - 2, "#5a3630")):
        cv.set(x, y, c)
    for (x, y, c) in ((fx - 5, fy - 1, "#55506e"), (fx + 4, fy - 1, "#55506e"), (fx - 5, fy, "#3d3a55"), (fx + 4, fy, "#3d3a55")):
        cv.set(x, y, c)
    dev_x, dev_y = fx + 7, ground(fx + 12) - len(DEV_SLEEP) + 1
    cv.blit(DEV_SLEEP, dev_x, dev_y, DEV_PAL)
    cat_x, cat_y = dev_x + 13, ground(dev_x + 15) - 4
    cv.blit(["..k.k.", ".kkkkk", "kkkkkk", "kkkkkk"], cat_x, cat_y, {"k": INK})

    # frame
    for x in range(W):
        cv.set(x, 0, INK), cv.set(x, H - 1, INK)
    for y in range(H):
        cv.set(0, y, INK), cv.set(W - 1, y, INK)
    for (cx, cy, sx, sy) in ((0, 0, 1, 1), (W - 1, 0, -1, 1), (0, H - 1, 1, -1), (W - 1, H - 1, -1, -1)):
        cv.clear(cx, cy), cv.clear(cx + sx, cy), cv.clear(cx, cy + sy)
        cv.set(cx + sx, cy + sy, INK)

    css, body = [], [cv.svg()]
    # fire: three flickering frames
    frames = [
        ["..y..", ".yoy.", ".yor.", "yorry", "orrro"],
        [".y...", "..y..", ".yoy.", "yoorr", "orrro"],
        ["...y.", ".y.o.", ".yoy.", "yoory", "rorro"],
    ]
    for i, f in enumerate(frames):
        body.append('<g class="fire" style="animation-delay:-%ss">%s</g>' % (i * 0.3, paths(sprite_px(f, {"y": "#fff1a8", "o": "#ffb347", "r": "#e8553b"}, fx - 2, fy - 7))))
    css.append(".fire{opacity:0;animation:fire .9s steps(1) infinite}@keyframes fire{0%{opacity:1}33.3%{opacity:0}}")
    fg = Canvas(W, H)
    for y in range(fy - 16, fy + 4):
        for x in range(fx - 14, fx + 15):
            d = math.hypot(x - fx, (y - fy + 4) * 1.3)
            if 4 < d < 14 and dither(x, y, (1 - d / 14) * 0.5) and cv.get(x, y) not in DEV_PAL.values():
                fg.set(x, y, "#ff9a4a")
    body.append(fg.svg("fglow"))
    css.append(".fglow{animation:flick 1.3s steps(1) infinite}@keyframes flick{0%{opacity:.25}25%{opacity:.4}50%{opacity:.2}75%{opacity:.45}}")
    # smoke + sparks rising
    for i in range(5):
        g = Canvas(W, H)
        g.set(fx + R.randint(-1, 1), fy - 8, R.choice(("#6a6290", "#55507a", "#ffcf7a")))
        body.append('<g class="smk" style="animation-delay:-%.1fs">%s</g>' % (i * 1.1, g.svg()))
    css.append(".smk{animation:smk 5.5s steps(18) infinite}@keyframes smk{0%{transform:translate(0,0);opacity:0}10%{opacity:1}50%{transform:translate(2px,-9px)}100%{transform:translate(-1px,-20px);opacity:0}}")
    # zzz
    for i in range(3):
        body.append('<g class="z" style="animation-delay:-%ss">%s</g>' % (i * 1.4, text(dev_x + 7, dev_y + 1, "z", 4, "#c9b8ff", "PX")))
    css.append(".z{animation:z 4.2s linear infinite;opacity:0}@keyframes z{0%{transform:translate(0,0);opacity:0}15%{opacity:1}100%{transform:translate(5px,-12px);opacity:0}}")
    # twinkle + fireflies
    for i in range(12):
        x, y = R.randrange(4, W - 4), R.randrange(2, 30)
        body.append('<rect class="tw" style="animation-delay:-%.1fs" x="%d" y="%d" width="1" height="1" fill="#ffffff"/>' % (R.random() * 4, x, y))
    css.append(".tw{animation:tw 3.4s steps(1) infinite}@keyframes tw{0%,100%{opacity:1}50%{opacity:.15}}")
    for i in range(9):
        x, y = R.randint(70, 200), R.randint(44, 60)
        body.append('<rect class="ff" style="animation-delay:-%.1fs" x="%d" y="%d" width="1" height="1" fill="#e8ff9a"/>' % (R.random() * 4, x, y))
    css.append(".ff{animation:ff 3.6s steps(4) infinite}@keyframes ff{0%,100%{opacity:0}40%,60%{opacity:1}}")

    body.append(text(W - 10, 50 - 22, cfg["footer_line"], 6.5, "#fff1d6", "PXB", anchor="end", shadow=("#0b0a1c", 0.7)))
    body.append(text(W - 10, 50 - 13, cfg["footer_jp"], 5, "#fbc47b", "JP", anchor="end", shadow=("#0b0a1c", 0.5)))
    css.insert(0, font_css("PX", "PXB", "JP"))
    return svg_doc(832, 256, "".join(body), "".join(css), vb="0 0 %d %d" % (W, H),
                   title="Thanks for stopping by", desc="Pixel-art night scene with a campfire, a crescent moon and a sleeping cat.")
