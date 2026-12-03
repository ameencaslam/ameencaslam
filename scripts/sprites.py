"""Hand-drawn sprites. One character per pixel; '.' is transparent."""
import math

from pixel import Canvas, dither, ramp

# ------------------------------------------------------------------ portrait (built procedurally, 32x32)

P = {
    "k": "#1a1424", "h": "#2c2550", "H": "#463b7e", "j": "#7a6fc0", "s": "#f8d3b8", "S": "#e6a98e",
    "b": "#f4a3a6", "e": "#231b3d", "i": "#4f74c9", "I": "#86b4f0", "w": "#ffffff", "m": "#b0506a",
    "c": "#86b596", "C": "#5b8273", "d": "#acd6b8", "p": "#f29ab8", "q": "#b65d86", "t": "#f3e3c3",
}


def portrait(blink=False):
    """A soft, slightly sleepy dev in a sage hoodie with pink headphones round the neck."""
    cv = Canvas(32, 32)
    # hoodie / shoulders
    for y in range(23, 32):
        half = 6 + (y - 23) * 1.25
        for x in range(32):
            if abs(x + 0.5 - 16) <= half:
                t = (x + 0.5 - (16 - half)) / (2 * half)
                cv.set(x, y, "d" if t < 0.18 else ("C" if t > 0.78 else "c"))
    for y in range(26, 32):  # hoodie strings + zip shadow
        if y < 30:
            cv.set(13, y, "t")
        if y < 29:
            cv.set(18, y, "t")
        cv.set(16, y, "C")
    # neck
    for y in range(19, 25):
        for x in range(13, 19):
            cv.set(x, y, "S" if y < 22 or x > 16 else "s")
    # headphones resting on the neck
    for x in range(10, 22):
        y = 24 + int(round(0.06 * (x - 15.5) ** 2))
        cv.set(x, y - 1, "p")
    for (x, y) in ((9, 22), (9, 23), (10, 22), (10, 23), (21, 22), (21, 23), (22, 22), (22, 23)):
        cv.set(x, y, "q" if x in (9, 22) else "p")
    # head
    for y in range(4, 22):
        for x in range(6, 26):
            if ((x + 0.5 - 16) / 7.4) ** 2 + ((y + 0.5 - 13.2) / 8.2) ** 2 <= 1:
                cv.set(x, y, "S" if x >= 22 and y > 12 else "s")
    # ears
    for (x, y) in ((8, 13), (8, 14), (23, 13), (23, 14)):
        cv.set(x, y, "S")
    # hair: dome + jagged bangs + side locks
    bangs = [3, 5, 7, 8, 6, 9, 10, 8, 7, 9, 10, 8, 6, 8, 9, 7, 5, 6, 4, 3]
    for y in range(1, 17):
        for x in range(6, 26):
            inside = ((x + 0.5 - 16) / 9.2) ** 2 + ((y + 0.5 - 10.6) / 9.0) ** 2 <= 1
            if not inside:
                continue
            line = bangs[x - 6] + 1
            side = (x <= 8 or x >= 23) and y <= 15
            if y < line or side:
                t = (x - 6) / 20 + (y - 1) / 30
                cv.set(x, y, "H" if t < 0.6 else "h")
    for (x, y) in ((11, 3), (12, 3), (13, 3), (10, 4), (11, 4), (9, 5), (17, 2), (18, 2)):
        cv.set(x, y, "j")
    for (x, y) in ((19, 0), (20, 0), (20, 1), (21, 1)):  # ahoge (cowlick)
        cv.set(x, y, "h")
    # eyes
    for ex in (10, 18):
        if blink:
            for x in range(ex, ex + 4):
                cv.set(x, 15, "e")
            cv.set(ex if ex == 10 else ex + 3, 14, "e")
            continue
        for x in range(ex, ex + 4):
            cv.set(x, 12, "e")
        for y in range(13, 16):
            for x in range(ex, ex + 4):
                cv.set(x, y, "e" if y == 13 else ("i" if y == 14 else "I"))
        cv.set(ex + 1, 13, "w")
        cv.set(ex + 1, 14, "w")
    # brows peek under bangs
    cv.set(10, 10, "h"), cv.set(11, 10, "h"), cv.set(20, 10, "h"), cv.set(21, 10, "h")
    # blush, nose, smile
    for (x, y) in ((9, 17), (10, 17), (21, 17), (22, 17)):
        cv.set(x, y, "b")
    cv.set(16, 16, "S")
    for (x, y) in ((14, 18), (15, 19), (16, 19), (17, 18)):
        cv.set(x, y, "m")
    # outline: ink anywhere a filled pixel touches empty space
    filled = dict(cv.px)
    for (x, y) in list(filled):
        for (a, b) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + a, y + b)
            if 0 <= n[0] < 32 and 0 <= n[1] < 32 and n not in filled:
                cv.px[n] = "k"
    return {k: P[v] if v in P else v for k, v in cv.px.items()}


# ------------------------------------------------------------------ quest icons (16x16)

ICONS = {
    "eye": ([
        "................",
        "kk............kk",
        "k..............k",
        "....kkkkkkkk....",
        "..kkwwwwwwwwkk..",
        ".kwwwwiiiiwwwwk.",
        "kwwwwiIIIIiwwwwk",
        "kwwwiIIppIIiwwwk",
        "kwwwiIIppIIiwwwk",
        "kwwwwiIIIIiwwwwk",
        ".kwwwwiiiiwwwwk.",
        "..kkwwwwwwwwkk..",
        "....kkkkkkkk....",
        "k..............k",
        "kk............kk",
        "................",
    ], {"k": "#9fd4a8", "w": "#f6ead4", "i": "#5b7fd6", "I": "#2f3f8c", "p": "#0f0d1c"}),
    "key": ([
        "................",
        "..kkkkkkkkkkkk..",
        ".kttttttttttttk.",
        ".kttttttttttttk.",
        ".kttkttttttkttk.",
        ".kttkttttttkttk.",
        ".ktttkttttktttk.",
        ".ktttkttttktttk.",
        ".kttttkttkttttk.",
        ".kttttkttkttttk.",
        ".ktttttkkttttLk.",
        ".kLLLLLLLLLLLLk.",
        ".kDDDDDDDDDDDDk.",
        ".kDDDDDDDDDDDDk.",
        "..kkkkkkkkkkkk..",
        "................",
    ], {"k": "#0f0d1c", "t": "#8fc7f2", "L": "#5a8fc4", "D": "#34598c"}),
    "clip": ([
        "......kkkk......",
        ".....kmmmmk.....",
        "..kkkkmMMmkkkk..",
        "..kbbkkkkkkbbk..",
        "..kbppppppppbk..",
        "..kbppppppppbk..",
        "..kbpkkppkkpbk..",
        "..kbpkwppkwpbk..",
        "..kbppppppppbk..",
        "..kbprppppprbk..",
        "..kbppkkkkppbk..",
        "..kbppppppppbk..",
        "..kbpllllllpbk..",
        "..kbppppppppbk..",
        "..kbbbbbbbbbbk..",
        "..kkkkkkkkkkkk..",
    ], {"k": "#0f0d1c", "b": "#c98a5a", "p": "#f6ead4", "m": "#9aa3c4", "M": "#d7dcf0", "w": "#ffffff", "r": "#f29ab8", "l": "#a99cc4"}),
    "bubble": ([
        "................",
        "..kkkkkkkkkkkk..",
        ".kwwwwwwwwwwwwk.",
        "kwwwwwwwwwwwwwwk",
        "kwwwwwwwwwwwwwwk",
        "kwwwwwwwwwwwwwwk",
        "kwwwwwwwwwwwwwwk",
        "kwwwwwwwwwwwwwwk",
        "kwwwwwwwwwwwwwwk",
        "kwwwwwwwwwwwwwwk",
        ".kwwwwwwwwwwwwk.",
        "..kkkwwkkkkkkk..",
        "....kwwk........",
        "....kwk.........",
        "....kk..........",
        "................",
    ], {"k": "#0f0d1c", "w": "#f6ead4"}),
    "maze": ([
        "kkkkkkkkkkkkkkkk",
        "k....k.........k",
        "k.kk.k.kkkkkkk.k",
        "k.k..k.k.....k.k",
        "k.k.kk.k.kkk.k.k",
        "k.k....k.k.....k",
        "k.kkkkkk.k.kkkkk",
        "k........k.....k",
        "kkkkk.kkkkkkkk.k",
        "k...k.k......k.k",
        "k.k.k.k.kkkk.k.k",
        "k.k...k.k..k...k",
        "k.kkkkk.k.kkkkkk",
        "k.......k......g",
        "kkkkkkkkkkkkkkkk",
        "................",
    ], {"k": "#5b8273", "g": "#fbc57a"}),
    "toolbox": ([
        "................",
        "......kkkk......",
        ".....k....k.....",
        ".....k....k.....",
        "..kkkkkkkkkkkk..",
        ".krrrrrrrrrrrrk.",
        ".kRRRRRRRRRRRRk.",
        ".kkkkkkggkkkkkk.",
        ".krrrrrggrrrrrk.",
        ".krrrrrrrrrrrrk.",
        ".krrrrrrrrrrrrk.",
        ".kRRRRRRRRRRRRk.",
        ".kkkkkkkkkkkkkk.",
        "................",
        "................",
        "................",
    ], {"k": "#0f0d1c", "r": "#e0707a", "R": "#a84860", "g": "#fbc57a"}),
}


ROBOT = ([
    ".......y........",
    ".......k........",
    "....kkkkkkkk....",
    "...kmmmmmmmmk...",
    "..kmMMMMMMMMmk..",
    "..kmMggMMggMmk..",
    "..kmMggMMggMmk..",
    "kkkmMMMMMMMMmkkk",
    "kmkmMMMwwMMMmkmk",
    "kkkmMMMMMMMMmkkk",
    "..kmmmmmmmmmmk..",
    "...kkkkkkkkkk...",
    "....kccccccck...",
    "...kcccbbcccck..",
    "...kccccccccck..",
    "...kkkkkkkkkkk..",
], {"y": "#fbc57a", "k": "#0f0d1c", "m": "#c9c2e0", "M": "#231f45", "g": "#9feaf9", "w": "#9feaf9", "c": "#86b596", "b": "#fbc57a"})

# ------------------------------------------------------------------ inventory items (12x12)

ITEMS = {
    "rune": ([  # typescript: a carved rune tablet
        "..kkkkkkkk..",
        ".kbbbbbbbbk.",
        "kbBBBBBBBBbk",
        "kbBwwwBwwBbk",
        "kbBBwBBwBBbk",
        "kbBBwBBBwBbk",
        "kbBBwBwwBBbk",
        "kbBBBBBBBBbk",
        "kbBBBBBBBBbk",
        ".kbbbbbbbbk.",
        "..kkkkkkkk..",
        "............",
    ], {"k": "#0f0d1c", "b": "#2a5a9c", "B": "#3f7fd0", "w": "#e6f0ff"}),
    "circle": ([  # mcp / agents: a summoning circle
        "....kppk....",
        "..kp....pk..",
        ".p...yy...p.",
        ".p..y..y..p.",
        "k..y....y..k",
        "p.y..oo..y.p",
        "p.y..oo..y.p",
        "k..y....y..k",
        ".p..y..y..p.",
        ".p...yy...p.",
        "..kp....pk..",
        "....kppk....",
    ], {"p": "#c9b8ff", "k": "#8f84c8", "y": "#9feaf9", "o": "#ffffff"}),
    "sprout": ([  # node: a hexagonal seed sprouting
        ".....kk.....",
        "...kkggkk...",
        ".kkggggggkk.",
        "kggglggggggk",
        "kgglllggggGk",
        "kggggllgggGk",
        "kggggglgggGk",
        "kgggggggGGGk",
        ".kkggggGGkk.",
        "...kkGGkk...",
        ".....kk.....",
        "............",
    ], {"k": "#1e3a1a", "g": "#5fa04e", "G": "#3e7a33", "l": "#bfe8a8"}),
    "serpent": ([  # python: blue + gold snake curled into an S
        "....bbbb....",
        "...bBbbbb...",
        "...bbbbbb...",
        "....bbb.....",
        "..bbbb......",
        ".bbbbbbyyy..",
        ".bbb..yyyyy.",
        "..b..yyyyy..",
        ".....yyy....",
        "...yyyyyy...",
        "...yyyyYy...",
        "....yyyy....",
    ], {"b": "#4b8bd4", "B": "#ffffff", "y": "#ffd35a", "Y": "#ffffff"}),
    "torch": ([
        ".....y......",
        "....yoy.....",
        "....yoo.....",
        "...yorroy...",
        "...orrrro...",
        "....orro....",
        "...kkkkkk...",
        "....kwwk....",
        ".....ww.....",
        ".....ww.....",
        ".....ww.....",
        ".....kk.....",
    ], {"y": "#fff1a8", "o": "#ffa24a", "r": "#ee4c2c", "k": "#5a3a3a", "w": "#a87454"}),
    "lens": ([
        "...kkkk.....",
        "..krggbk....",
        ".krwggbbk...",
        ".kwrggbbk...",
        ".krrggbbk...",
        "..krrbbk....",
        "...kkkkk....",
        "......kk....",
        ".......hh...",
        "........hh..",
        ".........hh.",
        "..........h.",
    ], {"k": "#c9c2e0", "r": "#ff6b6b", "g": "#6be08a", "b": "#6ba8ff", "w": "#ffffff", "h": "#a87454"}),
    "boat": ([
        "............",
        ".....r......",
        ".....rr.....",
        ".....rrr....",
        ".....rrrr...",
        ".....k......",
        "..wwwwwwww..",
        "...wWWWWw...",
        "....wwww....",
        "bbbbbbbbbbbb",
        ".BB..BB..BB.",
        "............",
    ], {"r": "#ff4b4b", "k": "#f6ead4", "w": "#f6ead4", "W": "#c9bfd8", "b": "#6ba8ff", "B": "#3f6fc4"}),
    "compass": ([
        "...kkkkkk...",
        "..koooooook.",
        ".kooowwoook.",
        ".koowwbwook.",
        ".kowwbbwwok.",
        ".kowbbrrwok.",
        ".kowwrrwwok.",
        ".koowrwwook.",
        ".kooowwoook.",
        "..koooooook.",
        "...kkkkkk...",
        "............",
    ], {"k": "#0f0d1c", "o": "#f79b3a", "w": "#f6ead4", "b": "#3499cd", "r": "#e0707a"}),
    "scroll": ([
        "............",
        ".kkkkkkkkkk.",
        "kYyyyyyyyyYk",
        ".kyyyyyyyyk.",
        ".kykkykkkyk.",
        ".kyykykyyyk.",
        ".kyykykkkyk.",
        ".kykkyyykyk.",
        ".kyyyykkkyk.",
        ".kyyyyyyyyk.",
        "kYyyyyyyyyYk",
        ".kkkkkkkkkk.",
    ], {"k": "#3a2f1a", "y": "#f7df1e", "Y": "#c9b010"}),
    "brick": ([
        "............",
        "............",
        "kkkkkkkkkkkk",
        "kooooookoook",
        "kOOOOOOkOOOk",
        "kkkkkkkkkkkk",
        "koookooooook",
        "kOOOkOOOOOOk",
        "kkkkkkkkkkkk",
        "kooooookoook",
        "kOOOOOOkOOOk",
        "kkkkkkkkkkkk",
    ], {"k": "#5a2a1a", "o": "#f06a35", "O": "#b8441e"}),
    "brush": ([
        "..........kk",
        ".........kwk",
        "........kwk.",
        ".......kwk..",
        "......kwk...",
        ".....kgk....",
        "....kggk....",
        "...kbbk.....",
        "..kbbbk.....",
        ".kbBbk......",
        ".kbbk.......",
        "..kk........",
    ], {"k": "#0f0d1c", "w": "#c98a5a", "g": "#c9c2e0", "b": "#7a5cff", "B": "#c3b5ff"}),
    "bottle": ([
        "....kkkk....",
        "....kccK....",
        ".....kk.....",
        "....kggk....",
        "...kg..gk...",
        "..kg..y..gk.",
        "..kg.yy..gk.",
        "..kg.yyyygk.",
        "..kg..yy.gk.",
        "..kg..y..gk.",
        "...kggggk...",
        "....kkkk....",
    ], {"k": "#0f0d1c", "c": "#a87454", "K": "#a87454", "g": "#9feaf9", "y": "#fff1a8"}),
    "crystal": ([
        ".....kk.....",
        "....kwrk....",
        "...kwrrrk...",
        "..kwrrrrrk..",
        ".kwrrrrrrRk.",
        ".kwrrrrrRRk.",
        ".kwrrrrRRRk.",
        "..kwrrRRRk..",
        "...kwRRRk...",
        "....kRRk....",
        ".....kk.....",
        "............",
    ], {"k": "#0f0d1c", "w": "#ffd2c4", "r": "#f05033", "R": "#a8301e"}),
    "quill": ([
        "..........bb",
        "........bbBb",
        ".......bBbb.",
        "......bBbb..",
        ".....bBbb...",
        "....bBbb....",
        "...bBbb.....",
        "...kbb......",
        "..kk........",
        ".kk.........",
        "kk..........",
        "k...........",
    ], {"b": "#3aa0f0", "B": "#bfe3ff", "k": "#0f0d1c"}),
    "mirror": ([
        "...kkkkk....",
        "..kmmmmmk...",
        ".kmwmmmmmk..",
        ".kmmwmmmmk..",
        ".kmmmmmmmk..",
        ".kmmmmmmmk..",
        "..kmmmmmk...",
        "...kkkkk....",
        ".....hh.....",
        ".....hh.....",
        ".....hh.....",
        ".....kk.....",
    ], {"k": "#0f0d1c", "m": "#8fe0c8", "w": "#ffffff", "h": "#f29ab8"}),
}


# ------------------------------------------------------------------ garden plants (4x4)

PLANTS = {
    0: ["....", "....", "....", "nNnn"],
    1: ["....", "....", ".gl.", "nNnn"],
    2: ["....", ".g..", "gGg.", "nNnn"],
    3: [".p..", ".g..", "lGg.", "nNnn"],
    4: [".P..", "PyP.", ".Pg.", "nNnn"],
}

WALKER_A = [
    "..kkkk..",
    ".kHhhhk.",
    ".khhhhk.",
    ".ksshhk.",
    "..kssk..",
    ".kcccck.",
    "kscccCsk",
    ".kcccck.",
    ".kpkkpk.",
    ".kk..kk.",
]
WALKER_B = [
    "..kkkk..",
    ".kHhhhk.",
    ".khhhhk.",
    ".ksshhk.",
    "..kssk..",
    ".kcccck.",
    "kscccCsk",
    ".kcccck.",
    "..kppk..",
    "..kkkk..",
]
BUTTERFLY_A = ["p.p", ".k.", "p.p"]
BUTTERFLY_B = [".p.", "pkp", "..."]
