"""Draws the contribution graph on my profile: a running total for the last 12 months,
with a cat that climbs it, sits at the top and floats back down.

Usage: python graph.py OUT_DIR   (needs GITHUB_TOKEN; run daily by .github/workflows/snake.yml)
"""
import json, os, sys, urllib.request
from pathlib import Path

import cat

USER = "Ashil07"
ROWS, STEP, SIZE, PAD, TOP = 13, 22, 18, 12, 86
THEMES = {
    "dark": dict(empty="#161b22", text="#e6edf3", muted="#8b949e", fill=["#006d32", "#1a8a3c", "#26a641", "#39d353"]),
    "light": dict(empty="#ebedf0", text="#1f2328", muted="#59636e", fill=["#9be9a8", "#40c463", "#30a14e", "#216e39"]),
}
FONT = {
    "0": "01110 10001 10011 10101 11001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00110 01000 10000 11111", "3": "11110 00001 00001 01110 00001 00001 11110",
    "4": "10001 10001 10001 11111 00001 00001 00001", "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "01110 10000 10000 11110 10001 10001 01110", "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00001 01110",
    "A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01111 10000 10000 10000 10000 10000 01111", "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "11111 00100 00100 00100 00100 00100 11111", "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001", "N": "10001 11001 10101 10101 10011 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110", "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110", " ": " ".join(["00000"] * 7),
}


def weekly_counts(token):
    query = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
        weeks{contributionDays{contributionCount}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"u": USER}}).encode(),
        headers={"Authorization": f"Bearer {token}", "User-Agent": "profile-graph"},
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        body = json.load(res)
    if body.get("errors"):
        raise SystemExit(f"GitHub returned an error: {body['errors']}")
    weeks = body["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks]


def ground_under(heights, x):
    """The top of the highest column under the cat when she stands at x."""
    first, last = int((x - 18 - PAD) // STEP), int((x + 20 - PAD) // STEP)
    level = max(heights[max(first, 0):last + 1] or [heights[-1]])
    return TOP + (ROWS - level) * STEP - (STEP - SIZE) / 2


def text(value, x, y, scale, color):
    path = "".join(
        f"M{x + (i * 6 + cx) * scale:g} {y + cy * scale:g}h{scale - .6:g}v{scale - .6:g}h-{scale - .6:g}z"
        for i, ch in enumerate(value)
        for cy, row in enumerate(FONT[ch].split())
        for cx, bit in enumerate(row) if bit == "1"
    )
    return f'<path fill="{color}" d="{path}"/>'


def draw(weeks, theme):
    total = sum(weeks)
    width = len(weeks) * STEP - (STEP - SIZE) + PAD * 2
    height = TOP + ROWS * STEP + PAD
    label = f"My GitHub contributions over the last 12 months as a running total: {total}"
    heights, running = [], 0
    for count in weeks:
        running += count
        heights.append(-(-running * ROWS // total) if total else 0)  # round up, so any activity shows
    cat_css, cat_art = cat.on_graph(lambda x: ground_under(heights, x), PAD + 32, width - PAD - 32, height)
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="{label}"><style>'
        ".wave{animation:p 5s ease-in-out infinite}@keyframes p{0%,30%,100%{opacity:1}12%{opacity:.45}}"
        + cat_css + "@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>",
        text(f"{total} CONTRIBUTIONS", PAD, 12, 4, theme["text"]),
        text("LAST 12 MONTHS", PAD + (len(f"{total} CONTRIBUTIONS") * 6 + 4) * 4, 19, 3, theme["muted"]),
    ]
    for col, filled in enumerate(heights):
        out.append(f'<g class="wave" style="animation-delay:{col * .05:.2f}s">')
        for level in range(ROWS):
            shade = theme["empty"]
            if level < filled:
                shade = theme["fill"][3 if level == filled - 1 else min(level * 4 // ROWS, 2)]
            out.append(
                f'<rect x="{PAD + col * STEP}" y="{TOP + (ROWS - 1 - level) * STEP}" '
                f'width="{SIZE}" height="{SIZE}" rx="3" fill="{shade}"/>'
            )
        out.append("</g>")
    return "".join(out) + cat_art + "</svg>"


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    counts = weekly_counts(os.environ["GITHUB_TOKEN"])
    for name, theme in THEMES.items():
        (folder / f"graph-{name}.svg").write_text(draw(counts, theme), encoding="utf-8")
