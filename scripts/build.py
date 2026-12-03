"""Builds every image in ../assets.

    python scripts/build.py            # fetch live GitHub data, then draw
    python scripts/build.py --offline  # redraw from the cached data.json

Only the Python standard library is used. A GitHub Action runs this daily so
the status window, quest stars and the contribution garden stay current.
"""
import datetime as dt
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import panels  # noqa: E402
import scenes  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
CACHE = Path(__file__).parent / "data.json"
USER = os.environ.get("GH_USER", "ameencaslam")

# ------------------------------------------------------------------ everything you might want to edit

CFG = {
    "name": "Ameen Aslam",
    "name_short": "AMEEN",
    "tagline_jp": "~ のんびり開発中 ~",
    "subtitle": "full-stack AI engineer · maker of cozy things",
    "class": "Full-Stack AI Engineer",
    "title": "Gardener of Code",
    "guild_note": "(private guild)",
    "current_quest": "building AI automation at work",
    # Language bars blend public repos with a rough, hand-set mix for private work GitHub can't see.
    "work_languages": {"TypeScript": 85, "CSS": 10, "JavaScript": 5},
    "work_weight": 0.5,  # share of the bars given to private work (0 = public repos only)
    "dialogue": [
        "Oh! A traveler. Welcome to my little corner of GitHub.",
        "I build things for the web, front to back, with a dash of AI,",
        "and I like making tools that make the day a little easier.",
        "Pull up a cushion — the tea is still warm. ✿",
    ],
    # Private work: kept deliberately general.
    "main_quest": {
        "title": "AI Automation Platform",
        "status": "in progress · at work",
        "desc": "AI agents that take everyday work off people's plates and automate it "
                "end to end, with humans kept in the loop.",
        "vault_note": "company work: the code stays in the vault",
        "tags": ["ai agents", "automation", "full-stack", "typescript"],
        "role": "FULL-STACK AI",
    },
    "footer_line": "thanks for stopping by, traveler",
    "footer_jp": "おつかれさま · またね ✿",
}

QUESTS = [
    {"repo": "deepfake-detection-project-v4", "title": "Deepfake Detection", "icon": "eye", "kind": "app",
     "desc": "Xception, EfficientNet, Swin & friends team up to catch faked faces.",
     "tags": ["pytorch", "streamlit"]},
    {"repo": "type-void", "title": "TYPE VOID", "icon": "key", "kind": "play",
     "desc": "A synesthetic typing rush: build combos, trigger sounds, light up the void.",
     "tags": ["js", "web audio"]},
    {"repo": "ClipBoy", "title": "ClipBoy", "icon": "clip", "kind": "code",
     "desc": "A minimalist clipboard manager with a drag-and-drop overlay for Windows.",
     "tags": ["electron", "js"]},
    {"repo": "word-by-word-tts", "title": "Word-by-Word TTS", "icon": "bubble", "kind": "live",
     "desc": "Read-aloud that highlights every word as it is spoken. Made for accessibility.",
     "tags": ["js", "web speech"]},
    {"repo": "maze-3d", "title": "Maze 3D", "icon": "maze", "kind": "play",
     "desc": "Get pleasantly lost in a three-dimensional maze, right in the browser.",
     "tags": ["js", "3d"]},
    {"repo": "assignment-toolbox", "title": "Assignment Toolbox", "icon": "toolbox", "kind": "live",
     "desc": "Browser-only kit: snippet sheet packer, PlantUML & Graphviz HQ export.",
     "tags": ["html", "js"]},
]

ITEMS = [
    {"sprite": "serpent", "short": "python", "name": "Serpent Charm", "tech": "PYTHON", "color": "#ffd35a", "slot": "language",
     "flavor": "Coils around any problem. Trains models while you nap."},
    {"sprite": "torch", "short": "pytorch", "name": "Deep Torch", "tech": "PYTORCH", "color": "#ffa24a", "slot": "framework",
     "flavor": "A steady flame for neural spells. Lights up dark datasets."},
    {"sprite": "lens", "short": "opencv", "name": "Seer's Lens", "tech": "OPENCV", "color": "#6be08a", "slot": "library",
     "flavor": "Gives your code eyes. Frames, faces, and everything between."},
    {"sprite": "boat", "short": "streamlit", "name": "Paper Boat", "tech": "STREAMLIT", "color": "#ff6b6b", "slot": "framework",
     "flavor": "Floats a script downstream and it arrives as an app."},
    {"sprite": "rune", "short": "typescript", "name": "Rune Tablet", "tech": "TYPESCRIPT", "color": "#6ba8ff", "slot": "language",
     "flavor": "Carved types keep the spells from misfiring at runtime."},
    {"sprite": "circle", "short": "mcp", "name": "Summoning Circle", "tech": "MCP · AI AGENTS", "color": "#c9b8ff", "slot": "arcana",
     "flavor": "Calls agents and hands them real tools. Mind the wording of the spell."},
    {"sprite": "scroll", "short": "js", "name": "Spark Scroll", "tech": "JAVASCRIPT", "color": "#f7df1e", "slot": "language",
     "flavor": "Makes the web dance. Mostly on purpose."},
    {"sprite": "brick", "short": "html", "name": "Builder's Brick", "tech": "HTML", "color": "#f06a35", "slot": "language",
     "flavor": "The sturdy bones of every page you have ever loved."},
    {"sprite": "brush", "short": "css", "name": "Silk Brush", "tech": "CSS", "color": "#a48cff", "slot": "language",
     "flavor": "Paint and soft edges. Turns boxes into places."},
    {"sprite": "bottle", "short": "electron", "name": "Bottled Spark", "tech": "ELECTRON", "color": "#9feaf9", "slot": "framework",
     "flavor": "Web magic, corked and carried to the desktop."},
    {"sprite": "sprout", "short": "node", "name": "Evergreen Seed", "tech": "NODE.JS", "color": "#7fc86a", "slot": "runtime",
     "flavor": "Plant it on a server and it grows APIs all year round."},
    {"sprite": "crystal", "short": "git", "name": "Save Crystal", "tech": "GIT", "color": "#f05033", "slot": "tool",
     "flavor": "Touch it often. Every commit is a save point."},
]

# ------------------------------------------------------------------ data


def get(url, accept="application/vnd.github+json"):
    headers = {"User-Agent": "pixel-profile-builder", "Accept": accept}
    tok = os.environ.get("GITHUB_TOKEN")
    if tok and "api.github.com" in url:
        headers["Authorization"] = "Bearer " + tok
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return r.read().decode("utf-8")


def contributions(login):
    """Public contribution calendar (the same one on your profile page; no token needed)."""
    html = get("https://github.com/users/%s/contributions" % login, "text/html")
    tips = {}
    for m in re.finditer(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', html):
        n = re.match(r"\s*(\d+) contribution", m.group(2))
        tips[m.group(1)] = int(n.group(1)) if n else 0
    days = []
    for m in re.finditer(r"<td[^>]*ContributionCalendar-day[^>]*>", html):
        tag = m.group(0)
        date = re.search(r'data-date="([^"]+)"', tag)
        lvl = re.search(r'data-level="(\d)"', tag)
        did = re.search(r'id="([^"]+)"', tag)
        if date and lvl and did:
            days.append((date.group(1), tips.get(did.group(1), 0), int(lvl.group(1))))
    days.sort()
    if not days:
        raise RuntimeError("no contribution data found")
    return days


def streaks(days):
    today = dt.date.today().isoformat()
    longest = run = 0
    for _, c, _ in days:
        run = run + 1 if c else 0
        longest = max(longest, run)
    cur = 0
    seq = [c for (d, c, _) in days if d <= today]
    if seq and seq[-1] == 0:
        seq = seq[:-1]  # today isn't over yet
    for c in reversed(seq):
        if not c:
            break
        cur += 1
    return cur, longest


def fetch():
    user = json.loads(get("https://api.github.com/users/%s" % USER))
    repos = json.loads(get("https://api.github.com/users/%s/repos?per_page=100&type=owner" % USER))
    own = [r for r in repos if not r["fork"]]
    langs = {}
    for r in own:  # if any repo fails (e.g. rate limit), the whole fetch fails and the cache is used instead
        for k, v in json.loads(get(r["languages_url"])).items():
            langs[k] = langs.get(k, 0) + v
    days = contributions(USER)
    cur, longest = streaks(days)
    weeks, week = [], []
    for day in days:
        wd = (dt.date.fromisoformat(day[0]).weekday() + 1) % 7
        if wd == 0 and week:
            weeks.append(week)
            week = []
        week.append(day)
    if week:
        weeks.append(week)
    return {
        "login": user["login"],
        "since": dt.date.fromisoformat(user["created_at"][:10]).strftime("%b %Y"),
        "followers": user["followers"],
        "repos": user["public_repos"],
        "stars": sum(r["stargazers_count"] for r in own),
        "repo_stars": {r["name"]: r["stargazers_count"] for r in repos},
        "languages": sorted(langs.items(), key=lambda kv: -kv[1]),
        "contrib_year": sum(c for _, c, _ in days),
        "best_day": max(c for _, c, _ in days),
        "current": cur,
        "longest": longest,
        "weeks": weeks,
        "updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    }


def main():
    offline = "--offline" in sys.argv
    data = None
    if not offline:
        try:
            data = fetch()
            CACHE.write_text(json.dumps(data, indent=1), encoding="utf-8")
            print("fetched live data:", data["contrib_year"], "contributions,", data["stars"], "stars")
        except Exception as e:
            print("live fetch failed, using cache:", e)
    if data is None:
        data = json.loads(CACHE.read_text(encoding="utf-8"))

    ASSETS.mkdir(exist_ok=True)
    out = {
        "header.svg": scenes.header(CFG),
        "about.svg": panels.dialogue(CFG),
        "status.svg": panels.status(CFG, data),
        "quests.svg": panels.banner("QUEST LOG", "クエスト", "side quests below · click a card to visit"),
        "main-quest.svg": panels.main_quest(CFG),
        "btn-repos.svg": panels.button("all my repos", "chest"),
        "btn-follow.svg": panels.button("follow along", "plane"),
        "inventory.svg": panels.inventory(ITEMS),
        "garden.svg": panels.garden(data),
        "footer.svg": scenes.footer(CFG),
    }
    for q in QUESTS:
        out["quest-%s.svg" % q["repo"].lower()] = panels.quest_card(q, data["repo_stars"].get(q["repo"], 0))
    for name, svg in out.items():
        (ASSETS / name).write_text(svg, encoding="utf-8")
        print("  %-42s %6.1f KB" % (name, len(svg.encode()) / 1024))


if __name__ == "__main__":
    main()
