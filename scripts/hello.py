"""Draws profile/assets/hello.svg: a dotted HELLO with one lit dot per visitor.

The "Hello" issues in this repository are the only record. Every run counts them
again from scratch, so a missed run fixes itself and deleting an issue takes its
dot away. Reads `gh issue list --json author,title` output on stdin and prints
the count. Standard library only.
"""
import json
import sys
from pathlib import Path

OUT = Path(__file__).parent.parent / "profile" / "assets" / "hello.svg"
W, H, STEP = 1280, 342, 22
LETTERS = {
    "H": "##...## ##...## ##...## ##...## ####### ####### ##...## ##...## ##...## ##...##",
    "E": "####### ####### ##..... ##..... ######. ######. ##..... ##..... ####### #######",
    "L": "##..... ##..... ##..... ##..... ##..... ##..... ##..... ##..... ####### #######",
    "O": ".#####. ####### ##...## ##...## ##...## ##...## ##...## ##...## ####### .#####.",
}
DIGITS = ["###,#.#,#.#,#.#,###", ".#.,##.,.#.,.#.,###", "###,..#,###,#..,###", "###,..#,###,..#,###", "#.#,#.#,###,..#,..#",
          "###,#..,###,..#,###", "###,#..,###,#.#,###", "###,..#,..#,..#,..#", "###,#.#,###,#.#,###", "###,#.#,###,..#,###"]


def is_hello(title):
    return title.strip().lower() == "hello"


def visitors(issues):
    """Everyone who said hello, once each. Bots don't count."""
    return {i["author"]["login"].lower() for i in issues
            if is_hello(i["title"]) and i.get("author") and not i["author"].get("is_bot")}


def word():
    """Every dot of the word, left to right, so the letters fill in order."""
    pts = [(n * 9 + c, r) for n, ch in enumerate("HELLO")
           for r, row in enumerate(LETTERS[ch].split()) for c, on in enumerate(row) if on == "#"]
    return sorted(pts)


def path(pts, x, y, step, size, colour, cls=""):
    d = "".join(f"M{x + c * step} {y + r * step}h0" for c, r in pts)
    return (f'<path fill="none" stroke="{colour}" stroke-width="{size}" stroke-linecap="round" d="{d}"{cls}/>') if d else ""


def draw(count):
    pts, x, y = word(), 72, 72
    lit, unlit = pts[:count], pts[count:]
    body = path(unlit, x, y, STEP, 15, "#1B3A57")
    body += path(lit[:-1], x, y, STEP, 16, "#4DA3FF")
    body += path(lit[-1:], x, y, STEP, 18, "#FFFFFF")
    if unlit:  # the dot the next visitor gets
        body += path(unlit[:1], x, y, STEP, 15, "#FFFFFF", ' class="next"')
    digits = [(i * 4 + c, r) for i, ch in enumerate(str(count)) for r, row in enumerate(DIGITS[int(ch)].split(","))
              for c, on in enumerate(row) if on == "#"]
    step = 14 if count < 1000 else 10  # four digits need the smaller size to clear the O
    dx = W - 72 - (len(str(count)) * 4 - 2) * step
    body += path(digits, dx, y + 9 * STEP - 4 * step, step, step * 0.7, "#FFFFFF")
    label = f"HELLO in dots. Visitors who have lit one so far: {count}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
            f'aria-label="{label}"><style>@media (prefers-reduced-motion:no-preference){{'
            f'.next{{animation:p 1.6s ease-in-out infinite}}@keyframes p{{50%{{opacity:.1}}}}}}</style>'
            f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" fill="#080E12" stroke="#1D3247"/>{body}</svg>\n')


if __name__ == "__main__":
    n = len(visitors(json.load(sys.stdin)))
    OUT.write_text(draw(n), encoding="utf-8", newline="\n")
    print(n)
