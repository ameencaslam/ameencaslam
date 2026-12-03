"""JRPG-style windows: dialogue, status, quest cards, inventory and the contribution garden."""
import datetime as dt
import math

from pixel import (THEME as T, Canvas, dither, mix, ramp, rng, paths, font_css, text, svg_doc,
                   sprite_px, window)
import sprites

SCALE = 4  # every pixel-art unit is drawn as a 4x4 block at the native size


def doc(w, h, body, css, fonts, title, desc=""):
    return svg_doc(w * SCALE, h * SCALE, body, font_css(*fonts) + css, vb="0 0 %d %d" % (w, h), title=title, desc=desc)


def width_of(s, size):
    return len(s) * size * 0.56


def wrap(s, size, maxw):
    words, lines, cur = s.split(), [], ""
    for w in words:
        nxt = (cur + " " + w).strip()
        if width_of(nxt, size) > maxw and cur:
            lines.append(cur)
            cur = w
        else:
            cur = nxt
    return lines + ([cur] if cur else [])


def heading(x, y, label, jp=None, color=None):
    out = text(x, y, "✦ " + label, 4.2, color or T["gold"], "SILKB", shadow=(T["ink"], 0.45), ls=0.3)
    if jp:
        out += text(x + len("✦ " + label) * (4.2 * 0.84 + 0.3) + 3, y, jp, 3.6, T["muted"], "JP")
    return out


STAR = ["...y...", "..yyy..", "yyyWyyy", ".yyyyy.", "..yyy..", ".yy.yy.", ".y...y."]


def star_icon(cv, x, y, c):
    cv.blit(STAR, x, y, {"y": c, "W": mix(c, "#ffffff", 0.6)})


# ------------------------------------------------------------------ dialogue

def dialogue(cfg):
    W, H = 208, 60
    cv = Canvas(W, H)
    window(cv, 0, 0, W, H)
    # portrait frame with a little dusk sky behind the character
    px, py, ps = 7, 9, 36
    for j in range(ps):
        for i in range(ps):
            cv.set(px + i, py + j, ramp(["#3b2662", "#763274", "#bd4b76", "#f0846b", "#fbc47b"], j / (ps - 1), i, j))
    for i in range(ps + 2):
        cv.set(px - 1 + i, py - 1, T["frame"]), cv.set(px - 1 + i, py + ps, T["frame_sh"])
    for j in range(ps + 2):
        cv.set(px - 1, py - 1 + j, T["frame"]), cv.set(px + ps, py - 1 + j, T["frame_sh"])
    # sun peeking + a sakura sprig in the portrait background
    for j in range(py + 22, py + 30):
        for i in range(px + 26, px + 36):
            if math.hypot(i - (px + 31), j - (py + 28)) < 5:
                cv.set(i, j, "#ffe7b0")
    for (i, j, c) in ((2, 4, "#ffc6da"), (3, 4, "#ee93b3"), (3, 3, "#ffc6da"), (4, 5, "#c8638f"), (5, 4, "#ffc6da"),
                      (1, 6, "#ee93b3"), (6, 7, "#ffc6da"), (29, 3, "#ffc6da"), (30, 4, "#ee93b3"), (31, 3, "#ffc6da")):
        cv.set(px + i, py + j, c)
    face = sprites.portrait()
    for (x, y), c in face.items():
        cv.set(px + 2 + x, py + 4 + y, c)

    body = [cv.svg()]
    css = []
    # eye blink overlay
    closed = sprites.portrait(blink=True)
    diff = {(px + 2 + x, py + 4 + y): c for (x, y), c in closed.items() if face.get((x, y)) != c}
    body.append(paths(diff, "eyes"))
    css.append(".eyes{opacity:0;animation:eb 5.5s steps(1) infinite 1.2s}@keyframes eb{0%,92%{opacity:0}93%,96%{opacity:1}97%{opacity:0}}")

    # name plate
    tag = Canvas(W, H)
    window(tag, 50, 6, 36, 11, fill=("#b65d86", "#93427a"))
    body.append(tag.svg())
    body.append(text(68, 13.6, cfg["name_short"], 4.6, "#fff1f6", "PXB", anchor="middle", shadow=("#5e2a55", 0.4), ls=0.4))
    body.append(text(90, 13.4, "the developer", 3.4, T["muted"], "PX"))

    # typewriter lines, revealed with SMIL clip animations (works inside <img>)
    x0, y0, lh, size = 52, 26.5, 8.4, 4.8
    t = 0.6
    clips = []
    for i, line in enumerate(cfg["dialogue"]):
        w = width_of(line, size) * 1.05 + 4
        dur = max(0.6, len(line) * 0.038)
        n = max(1, len(line))
        vals = ";".join("%.1f" % (w * k / n) for k in range(n + 1))
        clips.append('<clipPath id="tw%d"><rect x="%d" y="%d" height="%d" width="0">'
                     '<animate attributeName="width" values="%s" dur="%.2fs" begin="%.2fs" fill="freeze" calcMode="discrete"/>'
                     '</rect></clipPath>' % (i, x0 - 1, y0 + i * lh - 6, 8, vals, dur, t))
        body.append('<g clip-path="url(#tw%d)">%s</g>' % (i, text(x0, y0 + i * lh, line, size, T["text"], "PX", shadow=(T["ink"], 0.4))))
        t += dur + 0.35
    body.insert(1, "<defs>%s</defs>" % "".join(clips))
    # blinking "next" arrow once the text has finished
    arrow = Canvas(W, H)
    for (a, b) in ((0, 0), (1, 0), (2, 0), (3, 0), (4, 0), (1, 1), (2, 1), (3, 1), (2, 2)):
        arrow.set(W - 12 + a, H - 9 + b, T["gold"])
    body.append('<g opacity="0">%s<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.5;.5;1" dur="1s" begin="%.2fs" repeatCount="indefinite"/></g>'
                % (arrow.svg(), t))
    body.append('<g opacity="0">%s<animate attributeName="opacity" values="0;1" dur=".01s" begin="%.2fs" fill="freeze"/></g>' %
                (text(W - 14, H - 6, "press ▼", 3.2, T["muted"], "PX", anchor="end"), t))
    return doc(W, H, "".join(body), "".join(css), ("PX", "PXB"), "A hello from %s" % cfg["name"],
               " ".join(cfg["dialogue"]))


# ------------------------------------------------------------------ status

LANG_COLORS = {"SQL": "#e38c00", "Python": "#3572A5", "JavaScript": "#f1e05a", "HTML": "#e34c26", "CSS": "#663399",
               "TypeScript": "#3178c6", "Jupyter Notebook": "#DA5B0B", "Shell": "#89e051", "Java": "#b07219",
               "C++": "#f34b7d", "C": "#555555", "Dart": "#00B4AB", "Kotlin": "#A97BFF"}


def level_of(d):
    """A playful level: experience from yearly contributions, stars and public repos."""
    xp = d["contrib_year"] + d["stars"] * 10 + d["repos"] * 5
    lv = int(math.sqrt(xp))
    return lv, xp - lv * lv, (lv + 1) ** 2 - lv * lv


REDACT_CSS = (".redact{animation:redact 3.2s steps(1) infinite}"
              "@keyframes redact{0%,100%{opacity:1}48%{opacity:.82}50%{opacity:1}52%{opacity:.9}}")


def redacted(cv, x, y, w):
    """A blacked-out bar, slightly ragged like marker ink, with a glint."""
    for i in range(w):
        for j in range(4):
            edge = (i in (0, w - 1)) and j in (0, 3)
            if not edge:
                cv.set(x + i, y + j, "#08070f" if (i * 7 + j * 3) % 11 else "#16132a")
    cv.set(x + 2, y + 1, "#3a3260")


def bar(cv, x, y, w, frac, c, bg="#17142c"):
    for i in range(w):
        for j in range(4):
            cv.set(x + i, y + j, bg)
    fill = max(1 if frac > 0 else 0, round((w - 2) * frac))
    for i in range(fill):
        for j in range(1, 3):
            cv.set(x + 1 + i, y + j, mix(c, "#ffffff", 0.35) if j == 1 else c)
    for i in range(1, w - 1, 6):  # segment notches
        if i > 1:
            cv.set(x + i, y + 1, mix(cv.get(x + i, y + 1), "#000000", 0.25))
            cv.set(x + i, y + 2, mix(cv.get(x + i, y + 2), "#000000", 0.25))


STAT_ICONS = {
    "book": ["kkkk.", "kwwk.", "kwwk.", "kwwk.", "kkkk."],
    "heart": [".r.r.", "rrrrr", "rrrrr", ".rrr.", "..r.."],
    "leaf": ["...gg", "..ggg", ".ggg.", "ggg..", "g...."],
    "flame": ["..y..", ".yo..", ".oor.", "orrro", ".rrr."],
}


def status(cfg, d):
    W, H = 208, 74
    cv = Canvas(W, H)
    window(cv, 0, 0, W, H)
    body, css = [], []
    lv, xp_in, xp_need = level_of(d)

    # left: identity
    rows = [("NAME", cfg["name"]), ("CLASS", cfg["class"]), ("GUILD", None), ("TITLE", cfg["title"]),
            ("SINCE", "on github since " + d["since"].lower())]
    for i, (k, v) in enumerate(rows):
        y = 21 + i * 7.2
        body.append(text(8, y, k, 3, T["gold"], "SILK"))
        if v is None:  # where you work stays off the record
            red = Canvas(W, H)
            redacted(red, 27, int(y) - 3, 26)
            body.append(red.svg("redact"))
            body.append(text(56, y, cfg["guild_note"], 3.4, T["muted"], "PX"))
            continue
        body.append(text(27, y, v, 4, T["text"], "PX", shadow=(T["ink"], 0.35)))
    css.append(REDACT_CSS)

    # level badge
    lvc = Canvas(W, H)
    window(lvc, 7, 57, 76, 12, fill=("#2a2552", "#352a5c"))
    bar(lvc, 31, 61, 48, xp_in / xp_need, "#9fd4a8")
    body.append(lvc.svg())
    body.append(text(11, 65, "LV", 3, T["gold"], "SILK"))
    body.append(text(18, 65.6, str(lv), 5, "#fff1d6", "PXB", shadow=(T["ink"], 0.4)))
    body.append(text(79, 70.5, "EXP %d/%d" % (xp_in, xp_need), 2.6, T["muted"], "SILK", anchor="end"))

    # divider
    for y in range(14, H - 6):
        if y % 2:
            cv.set(92, y, "#4a3f78")
    for y in range(14, H - 6):
        if y % 2:
            cv.set(140, y, "#4a3f78")

    # middle: numbers
    stats = [("star", "STARS", d["stars"], T["gold"]), ("book", "REPOS", d["repos"], "#c9c2e0"),
             ("leaf", "CONTRIB · YEAR", d["contrib_year"], T["sage"]), ("flame", "BEST STREAK", d["longest"], "#ffa24a"),
             ("heart", "FOLLOWERS", d["followers"], T["rose"])]
    ic = Canvas(W, H)
    pal = {"k": "#c9c2e0", "w": "#5a4f8c", "r": "#f29ab8", "g": "#9fd4a8", "y": "#fff1a8", "o": "#ffa24a"}
    for i, (icon, label, val, col) in enumerate(stats):
        y = 16 + i * 11
        if icon == "star":
            star_icon(ic, 97, y, T["gold"])
        else:
            ic.blit(STAT_ICONS[icon], 98, y + 1, pal)
        body.append(text(106, y + 5.2, str(val), 5, col, "PXB", shadow=(T["ink"], 0.4)))
        body.append(text(106, y + 9.3, label, 2.5, T["muted"], "SILK"))
    body.append(ic.svg())

    # right: language affinity
    # blend public-repo bytes with the rough private-work mix from the config
    pub_total = sum(v for _, v in d["languages"]) or 1
    share = {k: v / pub_total for k, v in d["languages"]}
    wk = cfg.get("work_languages") or {}
    ww = cfg.get("work_weight", 0) if wk else 0
    wk_total = sum(wk.values()) or 1
    mixed = {k: (1 - ww) * share.get(k, 0) + ww * wk.get(k, 0) / wk_total for k in set(share) | set(wk)}
    langs = sorted(mixed.items(), key=lambda kv: -kv[1])[:5]
    total = 1
    body.append(text(146, 19, "AFFINITY", 3, T["gold"], "SILK"))
    if ww:
        body.append(text(201, 19, "public + work", 2.6, T["muted"], "PX", anchor="end"))
    bc = Canvas(W, H)
    for i, (name, v) in enumerate(langs):
        y = 23 + i * 9.4
        frac = v / total
        top = langs[0][1] / total
        body.append(text(146, y + 3.2, name, 3.4, T["text"], "PX"))
        body.append(text(201, y + 3.2, "%d%%" % round(frac * 100), 3, T["muted"], "PX", anchor="end"))
        bar(bc, 146, int(y + 4.6), 56, frac / top, LANG_COLORS.get(name, "#9fd4a8"))
    body.append(bc.svg())

    head = heading(8, 10.5, "STATUS", "ステータス")
    quest = text(W - 8, 10.5, "▸ now: " + cfg["current_quest"], 3.2, T["sage"], "PX", anchor="end")
    css.append(".cur{animation:cur 1s steps(1) infinite}@keyframes cur{50%{opacity:0}}")
    return doc(W, H, cv.svg() + "".join(body) + head + quest, "".join(css), ("PX", "PXB", "SILK", "SILKB", "JP"),
               "%s — status window" % cfg["name"],
               "Level %d. %d stars, %d public repos, %d contributions in the last year." % (lv, d["stars"], d["repos"], d["contrib_year"]))


# ------------------------------------------------------------------ banner (section title strip)

def banner(label, jp, sub=""):
    W, H = 208, 16
    cv = Canvas(W, H)
    window(cv, 0, 0, W, H)
    body = cv.svg() + heading(7, 10, label, jp)
    if sub:
        body += text(W - 8, 10, sub, 3.2, T["muted"], "PX", anchor="end")
    return doc(W, H, body, "", ("PX", "SILKB", "JP"), label.title())


# ------------------------------------------------------------------ quest cards

def quest_card(q, stars):
    W, H = 100, 40
    cv = Canvas(W, H)
    window(cv, 0, 0, W, H)
    # icon slot
    sx, sy = 5, 7
    for j in range(22):
        for i in range(22):
            cv.set(sx + i, sy + j, "#17142c" if dither(i, j, 0.25) else "#1d1938")
    for i in range(22):
        cv.set(sx + i, sy, "#4a3f78"), cv.set(sx + i, sy + 21, "#4a3f78")
        cv.set(sx, sy + i, "#4a3f78"), cv.set(sx + 21, sy + i, "#4a3f78")
    spr, pal = sprites.ICONS[q["icon"]]
    icon = paths(sprite_px(spr, pal, sx + 3, sy + 3))
    body = [cv.svg(), '<g class="bob">%s</g>' % icon]
    css = [".bob{animation:bob 2.4s steps(1) infinite}@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-1px)}}"]
    # icon-specific life
    if q["icon"] == "eye":
        scan = Canvas(W, H)
        for i in range(16):
            scan.set(sx + 3 + i, sy + 4, "#ff6b8a")
        body.append(scan.svg("scan"))
        css.append(".scan{animation:scan 2.2s steps(9) infinite alternate}@keyframes scan{from{transform:translateY(0)}to{transform:translateY(9px)}}")
    elif q["icon"] == "bubble":
        for k, hgt in enumerate((3, 5, 7, 5, 3, 6, 4)):
            b = Canvas(W, H)
            for j in range(hgt):
                b.set(sx + 5 + k, sy + 10 - j, "#5b8273" if k % 2 else "#86b596")
            body.append('<g class="eq" style="animation-delay:-%.2fs">%s</g>' % (k * 0.17, b.svg()))
        css.append(".eq{transform-box:fill-box;transform-origin:bottom;animation:eq .9s steps(3) infinite alternate}"
                   "@keyframes eq{from{transform:scaleY(1)}to{transform:scaleY(.35)}}")
    elif q["icon"] == "maze":
        dot = Canvas(W, H)
        dot.set(sx + 4, sy + 4, "#f29ab8")
        body.append(dot.svg("walk"))
        css.append(".walk{animation:walk 6s steps(1) infinite}@keyframes walk{0%{transform:translate(0,0)}12%{transform:translate(0,2px)}"
                   "25%{transform:translate(0,4px)}37%{transform:translate(2px,4px)}50%{transform:translate(4px,6px)}"
                   "62%{transform:translate(6px,6px)}75%{transform:translate(6px,8px)}87%{transform:translate(8px,10px)}100%{transform:translate(0,0)}}")
    elif q["icon"] == "key":
        for k, (a, b) in enumerate(((1, 2), (19, 4), (18, 17), (2, 16))):
            body.append('<rect class="spark" style="animation-delay:-%ss" x="%d" y="%d" width="1" height="1" fill="#bfe3ff"/>' % (k * 0.5, sx + a, sy + b))
        css.append(".spark{animation:spark 2s steps(1) infinite}@keyframes spark{50%{opacity:0}}")
    else:
        body.append('<rect class="spark" x="%d" y="%d" width="1" height="1" fill="#fff1a8"/>' % (sx + 19, sy + 2))
        css.append(".spark{animation:spark 1.6s steps(1) infinite}@keyframes spark{50%{opacity:0}}")

    # text
    tx = 31
    room = W - tx - (18 if stars else 6)
    tsize = min(5, room / (len(q["title"]) * 0.64))
    body.append(text(tx, 12.5, q["title"], tsize, T["text"], "PXB", shadow=(T["ink"], 0.45)))
    for i, line in enumerate(wrap(q["desc"], 3.25, W - tx - 6)[:3]):
        body.append(text(tx, 18.6 + i * 4.4, line, 3.25, "#cfc3e6", "PX"))
    # tags
    tg = Canvas(W, H)
    x = tx
    for tag in q["tags"]:
        w = int(len(tag) * 2.6 * 0.86) + 5
        for i in range(w):
            for j in range(5):
                if (i, j) in ((0, 0), (w - 1, 0), (0, 4), (w - 1, 4)):
                    continue
                tg.set(x + i, 31 + j, "#3b3270" if j < 4 else "#2a2552")
        body.append(text(x + 2, 34.8, tag, 2.6, T["sage"], "SILK"))
        x += w + 2
    body.insert(1, tg.svg())
    # quest type + stars
    kind = {"play": "▶ PLAY", "live": "◆ LIVE", "code": "◇ CODE", "app": "◆ APP"}[q["kind"]]
    body.append(text(W - 5, 35, kind, 2.8, T["gold"] if q["kind"] != "code" else T["muted"], "SILKB", anchor="end"))
    if stars:
        st = Canvas(W, H)
        star_icon(st, W - 11 - len(str(stars)) * 2.4 - 6, 6, T["gold"])
        body.append(st.svg())
        body.append(text(W - 5, 10.6, str(stars), 3.6, T["gold"], "PXB", anchor="end"))
    return doc(W, H, "".join(body), "".join(css), ("PX", "PXB", "SILK", "SILKB"), q["title"], q["desc"])


# ------------------------------------------------------------------ inventory

def inventory(items):
    W, H = 208, 66
    cv = Canvas(W, H)
    window(cv, 0, 0, W, H)
    body, css = [], []
    pitch, slot, x0, y0 = 20, 18, 8, 16
    pos = []
    for i, it in enumerate(items):
        col, row = i % 6, i // 6
        sx, sy = x0 + col * pitch, y0 + row * (slot + 6)
        pos.append((sx, sy))
        for j in range(slot):
            for k in range(slot):
                edge = j in (0, slot - 1) or k in (0, slot - 1)
                cv.set(sx + k, sy + j, "#4a3f78" if edge else ("#1d1938" if dither(k, j, 0.3) else "#221d40"))
        for (a, b) in ((0, 0), (slot - 1, 0), (0, slot - 1), (slot - 1, slot - 1)):
            cv.clear(sx + a, sy + b)
        spr, pal = sprites.ITEMS[it["sprite"]]
        for (x, y), c in sprite_px(spr, pal, sx + 3, sy + 3).items():
            cv.set(x, y, c)
    # description pane
    dx, dy, dw, dh = 132, 14, 70, 46
    window(cv, dx, dy, dw, dh, fill=("#1b1834", "#211c3e"))
    body.append(cv.svg())
    for i, it in enumerate(items):
        sx, sy = pos[i]
        body.append(text(sx + slot / 2, sy + slot + 3.6, it["short"], 2.4, T["muted"], "SILK", anchor="middle"))

    n, per = len(items), 3.0
    total = n * per
    # selection cursor that hops slot to slot
    cur = Canvas(W, H)
    for k in range(slot + 2):
        for (x, y) in ((k, 0), (k, slot + 1), (0, k), (slot + 1, k)):
            if 2 < k < slot - 1 and (x in (0, slot + 1) or y in (0, slot + 1)):
                continue
            cur.set(x, y, T["gold"])
    frames = []
    for i, (sx, sy) in enumerate(pos):
        a, b = 100 * i / n, 100 * (i + 1) / n
        frames.append("%.3f%%,%.3f%%{transform:translate(%dpx,%dpx)}" % (a, b - 0.001, sx - 1, sy - 1))
    css.append(".cursor{animation:cursor %ss steps(1) infinite}@keyframes cursor{%s}" % (total, "".join(frames)))
    css.append(".pulse{animation:pulse .8s steps(1) infinite}@keyframes pulse{50%{opacity:.35}}")
    body.append('<g class="cursor"><g class="pulse">%s</g></g>' % cur.svg())
    # matching descriptions
    for i, it in enumerate(items):
        a, b = 100 * i / n, 100 * (i + 1) / n
        css.append("@keyframes d%d{0%%,%.3f%%{opacity:0}%.3f%%,%.3f%%{opacity:1}%.3f%%,100%%{opacity:0}}" % (i, max(0, a - 0.001), a, b - 0.01, b))
        g = [text(dx + 5, dy + 10, it["name"], 4.4, T["text"], "PXB", shadow=(T["ink"], 0.4)),
             text(dx + 5, dy + 15.2, it["tech"], 3, it["color"], "SILKB")]
        for j, line in enumerate(wrap(it["flavor"], 3.25, dw - 10)[:4]):
            g.append(text(dx + 5, dy + 22 + j * 4.6, line, 3.25, "#cfc3e6", "PX"))
        g.append(text(dx + dw - 5, dy + dh - 4.5, it["slot"], 2.5, T["muted"], "SILK", anchor="end"))
        body.append('<g style="opacity:0;animation:d%d %ss steps(1) infinite">%s</g>' % (i, total, "".join(g)))
    head = heading(8, 10.5, "INVENTORY", "持ち物")
    hint = text(W - 8, 10.5, "%d items · auto-browsing" % n, 3, T["muted"], "PX", anchor="end")
    return doc(W, H, "".join(body) + head + hint, "".join(css), ("PX", "PXB", "SILK", "SILKB", "JP"),
               "Inventory — tools and languages",
               "; ".join("%s (%s)" % (it["name"], it["tech"]) for it in items))


# ------------------------------------------------------------------ contribution garden

FLOWER_COLORS = [("#ffc6da", "#ee93b3"), ("#fff4d0", "#f3d27a"), ("#d9c8ff", "#a48ce0"), ("#ffb38a", "#e0707a"), ("#ffffff", "#c9c2e0")]


def garden(d):
    weeks = d["weeks"]  # list of weeks; each a list of (date, count, level) Sun..Sat
    nW = len(weeks)
    pitch = 4
    gx, gy = 16, 19
    W = gx + nW * pitch + 8
    H = 76
    cv = Canvas(W, H)
    window(cv, 0, 0, W, H)
    body, css = [], []
    # garden bed (slightly darker soil band behind every row)
    for j in range(7 * pitch + 2):
        for i in range(nW * pitch + 2):
            cv.set(gx - 1 + i, gy - 1 + j, "#1a1630" if dither(i, j, 0.35) else "#1e1a37")
    blooms = []
    for wi, week in enumerate(weeks):
        for (date, count, lvl) in week:
            wd = (dt.date.fromisoformat(date).weekday() + 1) % 7  # Sunday = 0
            x, y = gx + wi * pitch, gy + wd * pitch
            seed = int(date.replace("-", ""))
            petal, shade = FLOWER_COLORS[seed % len(FLOWER_COLORS)]
            pal = {"n": "#3a2f4a", "N": "#4a3b58", "g": "#5f9e6e", "G": "#3f7a57", "l": "#86b596",
                   "p": petal, "P": petal, "y": "#ffd35a"}
            if lvl == 4:
                pal["P"] = petal
                pal["g"] = "#5f9e6e"
            spr = sprites.PLANTS[lvl]
            if lvl == 3:
                pal["p"] = shade
            cv.blit(spr, x, y, pal, flip=bool(seed % 2) and lvl in (1, 2))
            if lvl == 0:  # empty days still look like a living field: pebbles, clover, little blades
                r = (seed * 2654435761) % 97
                if r < 18:
                    cv.set(x + r % 3, y + 2, "#2f4a45")
                elif r < 26:
                    cv.set(x + 1, y + 2, "#4a3b58"), cv.set(x + 2, y + 2, "#3a2f4a")
                elif r < 30:
                    cv.set(x + 1, y + 2, "#3f7a57"), cv.set(x + 2, y + 1, "#3f7a57")
            if lvl == 4:
                blooms.append((x, y, petal))
    # month labels
    last, last_wi = None, -9
    for wi, week in enumerate(weeks):
        m = dt.date.fromisoformat(week[-1][0]).strftime("%b").lower()
        if m != last and wi - last_wi >= 4 and wi < nW - 2:
            body.append(text(gx + wi * pitch, gy - 2.4, m, 2.6, T["muted"], "SILK"))
            last, last_wi = m, wi
    for wd, lab in ((1, "mon"), (3, "wed"), (5, "fri")):
        body.append(text(gx - 2, gy + wd * pitch + 3.2, lab, 2.4, T["muted"], "SILK", anchor="end"))

    # path below the garden with you, watering the flowers
    py = gy + 7 * pitch + 6
    for i in range(3, W - 3):
        for j in range(3):
            cv.set(i, py + 8 + j, ("#3a2f4a" if dither(i, j, 0.5) else "#2e2640") if j else "#4a3b58")
    for i in range(4, W - 4, 7):
        cv.set(i, py + 7, "#5f9e6e"), cv.set(i + 1, py + 6, "#86b596")
    body.insert(0, cv.svg())

    pal = {"k": "#1a1424", "h": "#2c2550", "H": "#463b7e", "s": "#f8d3b8", "c": "#86b596", "C": "#5b8273", "p": "#3b3466"}
    wa = paths(sprite_px(sprites.WALKER_A, pal, 0, py - 2))
    wb = paths(sprite_px(sprites.WALKER_B, pal, 0, py - 2))
    can = Canvas(W, H)
    for (a, b) in ((8, py + 4), (9, py + 4), (10, py + 4), (8, py + 5), (9, py + 5), (10, py + 5), (11, py + 3), (12, py + 2)):
        can.set(a, b, "#8fc7f2")
    body.append('<g class="walker"><g class="wa">%s</g><g class="wb">%s</g>%s</g>' % (wa, wb, can.svg()))
    css.append(".walker{animation:walker 46s steps(230) infinite}@keyframes walker{from{transform:translateX(-24px)}to{transform:translateX(%dpx)}}" % (W + 2))
    css.append(".wa{animation:st .5s steps(1) infinite}.wb{animation:st .5s steps(1) infinite -.25s}@keyframes st{50%{opacity:0}}")

    # butterflies + a few blooms that sway
    R = rng(5)
    for k in range(3):
        bx, by = R.randint(gx, W - 30), R.randint(gy - 4, gy + 20)
        a = paths(sprite_px(sprites.BUTTERFLY_A, {"p": ("#ffc6da", "#fff4d0", "#d9c8ff")[k], "k": "#1a1424"}, bx, by))
        b = paths(sprite_px(sprites.BUTTERFLY_B, {"p": ("#ffc6da", "#fff4d0", "#d9c8ff")[k], "k": "#1a1424"}, bx, by))
        dx, dy = R.randint(-30, 30), R.randint(-6, 6)
        css.append("@keyframes bf%d{0%%,100%%{transform:translate(0,0)}25%%{transform:translate(%dpx,%dpx)}50%%{transform:translate(%dpx,%dpx)}75%%{transform:translate(%dpx,%dpx)}}"
                   % (k, dx // 3, dy, dx, -dy, dx // 2, dy // 2))
        body.append('<g style="animation:bf%d %ds steps(40) infinite"><g class="wa">%s</g><g class="wb">%s</g></g>' % (k, 18 + k * 5, a, b))
    for (x, y, c) in blooms[-12:]:
        body.append('<rect class="tw" style="animation-delay:-%.1fs" x="%d" y="%d" width="1" height="1" fill="#ffffff"/>' % (R.random() * 3, x + 1, y + 1))
    css.append(".tw{animation:tw 3s steps(1) infinite;opacity:0}@keyframes tw{0%,80%{opacity:0}85%,95%{opacity:.8}}")

    # header + legend + numbers
    body.append(heading(8, 10.5, "CONTRIBUTION GARDEN", "花道"))
    body.append(text(W - 8, 10.5, "%d blooms in the last year" % d["contrib_year"], 3.4, T["text"], "PX", anchor="end"))
    lg = Canvas(W, H)
    lx = W - 44
    for lvl in range(5):
        lg.blit(sprites.PLANTS[lvl], lx + lvl * 6, H - 11, {"n": "#3a2f4a", "N": "#4a3b58", "g": "#5f9e6e", "G": "#3f7a57", "l": "#86b596",
                                                             "p": "#ee93b3", "P": "#ffc6da", "y": "#ffd35a"})
    body.append(lg.svg())
    body.append(text(lx - 2, H - 7.6, "seed", 2.4, T["muted"], "SILK", anchor="end"))
    body.append(text(lx + 31, H - 7.6, "bloom", 2.4, T["muted"], "SILK"))
    body.append(text(8, H - 7.4, "current streak %d day%s  ·  longest %d days  ·  best day %d" % (
        d["current"], "" if d["current"] == 1 else "s", d["longest"], d["best_day"]), 3, T["sage"], "PX"))
    return doc(W, H, "".join(body), "".join(css), ("PX", "PXB", "SILK", "SILKB", "JP"),
               "Contribution garden",
               "%d contributions in the last year; current streak %d days; longest %d days." % (d["contrib_year"], d["current"], d["longest"]))


# ------------------------------------------------------------------ main quest (private work, told carefully)

def main_quest(cfg):
    q = cfg["main_quest"]
    W, H = 208, 60
    cv = Canvas(W, H)
    window(cv, 0, 0, W, H, fill=("#2a2147", "#33264f"))
    body, css = [], []
    # icon slot with the little agent
    sx, sy = 7, 16
    for j in range(26):
        for i in range(26):
            edge = i in (0, 25) or j in (0, 25)
            cv.set(sx + i, sy + j, T["gold"] if edge and (i + j) % 2 == 0 else ("#4a3f78" if edge else ("#17142c" if dither(i, j, 0.25) else "#1d1938")))
    spr, pal = sprites.ROBOT
    body.append(cv.svg())
    body.append('<g class="bob">%s</g>' % paths(sprite_px(spr, pal, sx + 5, sy + 6)))
    css.append(".bob{animation:bob 2.4s steps(1) infinite}@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-1px)}}")
    eyes = Canvas(W, H)
    for (a, b) in ((4, 5), (5, 5), (8, 5), (9, 5), (4, 6), (5, 6), (8, 6), (9, 6)):
        eyes.set(sx + 5 + a + 1, sy + 6 + b, "#231f45")
    body.append('<g class="bob"><g class="eyes">%s</g></g>' % eyes.svg())
    css.append(".eyes{opacity:0;animation:eyes 4s steps(1) infinite}@keyframes eyes{0%,90%{opacity:0}91%,95%{opacity:1}96%{opacity:0}}")
    # orbiting sparks = the other agents on the team
    for k in range(4):
        a = k * math.pi / 2
        x, y = sx + 13 + 10 * math.cos(a), sy + 13 + 10 * math.sin(a)
        body.append('<rect class="orb" style="animation-delay:-%.2fs" x="%d" y="%d" width="1" height="1" fill="%s"/>' % (
            k * 0.6, x, y, ("#9feaf9", "#ffc6da", "#fbc57a", "#9fd4a8")[k]))
    css.append(".orb{animation:orb 2.4s steps(1) infinite}@keyframes orb{50%{opacity:.15}}")

    body.append(text(8, 11, "★ MAIN QUEST", 4.2, T["gold"], "SILKB", shadow=(T["ink"], 0.45), ls=0.3))
    dot = Canvas(W, H)
    dot.rect(64, 8, 2, 2, "#9fd4a8")
    body.append(dot.svg("live"))
    css.append(".live{animation:live 1.2s steps(1) infinite}@keyframes live{50%{opacity:.2}}")
    body.append(text(68, 10.6, q["status"], 3.4, T["sage"], "PX"))
    # "classified" stamp
    st = Canvas(W, H)
    sw = 46
    for i in range(sw):
        for j in range(10):
            if i in (0, sw - 1) or j in (0, 9) or i in (1, sw - 2) and j in (1, 8) or j in (1, 8) and i in (1, sw - 2):
                st.set(W - 8 - sw + i, 4 + j, "#e0707a")
    body.append('<g opacity=".92">%s%s</g>' % (st.svg(), text(W - 8 - sw / 2, 11, "CLASSIFIED", 3.6, "#e0707a", "SILKB", anchor="middle", ls=0.3)))

    tx = 38
    body.append(text(tx, 22, q["title"], 5.4, T["text"], "PXB", shadow=(T["ink"], 0.45)))
    for i, line in enumerate(wrap(q["desc"], 3.5, W - tx - 8)[:3]):
        body.append(text(tx, 28.5 + i * 4.8, line, 3.5, "#d9cdee", "PX"))
    # codename line: always blacked out
    yy = 28.5 + 3 * 4.8 + 1
    body.append(text(tx, yy, "codename", 2.8, T["muted"], "SILK"))
    red = Canvas(W, H)
    redacted(red, tx + 25, int(yy) - 3, 30)
    body.append(red.svg("redact"))
    css.append(REDACT_CSS)
    body.append(text(tx + 58, yy, q["vault_note"], 3.2, T["muted"], "PX"))
    # tags
    tg = Canvas(W, H)
    x = tx
    tag_text = []
    for tag in q["tags"]:
        w = int(len(tag) * 2.6 * 0.86) + 5
        for i in range(w):
            for j in range(5):
                if (i, j) in ((0, 0), (w - 1, 0), (0, 4), (w - 1, 4)):
                    continue
                tg.set(x + i, H - 11 + j, "#3b3270" if j < 4 else "#2a2552")
        tag_text.append(text(x + 2, H - 7.2, tag, 2.6, T["sage"], "SILK"))
        x += w + 2
    body.append(tg.svg())
    body.extend(tag_text)
    body.append(text(W - 8, H - 7, q["role"], 3, T["gold"], "SILKB", anchor="end"))
    return doc(W, H, "".join(body), "".join(css), ("PX", "PXB", "SILK", "SILKB"),
               "Main quest: " + q["title"], q["desc"])


# ------------------------------------------------------------------ buttons (replace the badge row)

def button(label, icon):
    W, H = 72, 15
    cv = Canvas(W, H)
    window(cv, 0, 0, W, H, fill=("#2f2550", "#3a2c5e"))
    body = [cv.svg()]
    if icon == "chest":
        spr = ["..kkkkkk..", ".kyyyyyyk.", "kyyyyyyyyk", "kkkkggkkkk", "kbbbggbbbk", "kbbbbbbbbk", "kkkkkkkkkk"]
        body.append(paths(sprite_px(spr, {"k": "#0f0d1c", "y": "#c98a5a", "b": "#a8704a", "g": "#fbc57a"}, 6, 4)))
    else:  # a little paper-plane / follow arrow
        spr = ["kk........", "kwkk......", "kwwwkk....", "kwwwwwkk..", "kwwwwwwwkk", "kwwwkk....", "kwwk......", "kk........"]
        body.append(paths(sprite_px(spr, {"k": "#0f0d1c", "w": "#f6ead4"}, 6, 3)))
    body.append(text(20, 9.8, label, 4.2, T["text"], "PXB", shadow=(T["ink"], 0.4)))
    body.append('<g class="nudge">%s</g>' % text(W - 7, 9.8, "▸", 4.4, T["gold"], "PXB", anchor="end"))
    css = ".nudge{animation:nudge 1s steps(1) infinite}@keyframes nudge{50%{transform:translateX(1px)}}"
    return doc(W, H, "".join(body), css, ("PXB",), label)
