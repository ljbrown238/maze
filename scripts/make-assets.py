#!/usr/bin/env python3
"""Generate og.png and favicon.ico for Maze Mice. Needs Pillow.

Usage: python3 scripts/make-assets.py

og.png       One real, loop-free maze. The mouse's trail spells MAZE MICE and
             leaves through the exit, so the border is green (solved).
favicon.ico  Black maze walls and a red mouse on a transparent background, on
             a 16-unit grid, so the walls are crisp at 16, 32 and 48 px.
"""
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
BLACK, WHITE = (0, 0, 0), (255, 255, 255)
GREEN, RED, PINK = (34, 227, 107), (255, 45, 45), (255, 138, 138)

# ---- og.png ---------------------------------------------------------------

W, H, SS = 1200, 630, 3            # output size, supersampling
COLS, ROWS, C, T = 29, 15, 40, 6   # grid, cell size, wall thickness
LIFT = 1.022                       # wall tops scale from the centre: height
LETTER, LINK = (150, 184, 255), (35, 71, 155)

# Strokes as polylines of (col, row) in a 5x6 cell box. None contains a loop.
GLYPHS = {
    "M": [[(0, 5), (0, 0), (4, 0), (4, 5)], [(2, 0), (2, 3)]],
    "A": [[(0, 5), (0, 0), (4, 0), (4, 5)], [(4, 3), (1, 3)]],
    "Z": [[(0, 0), (4, 0), (4, 1), (3, 1), (3, 2), (2, 2), (2, 3), (1, 3),
           (1, 4), (0, 4), (0, 5), (4, 5)]],
    "E": [[(4, 0), (0, 0), (0, 5), (4, 5)], [(0, 2), (3, 2)]],
    "I": [[(0, 0), (4, 0)], [(2, 0), (2, 5)], [(0, 5), (4, 5)]],
    "C": [[(4, 0), (0, 0), (0, 5), (4, 5)]],
}
EXIT_ROW = 13


def edges_of(line):
    """Split a polyline into unit edges between neighbouring cells."""
    out = []
    for (x0, y0), (x1, y1) in zip(line, line[1:]):
        dx, dy = (x1 > x0) - (x1 < x0), (y1 > y0) - (y1 < y0)
        while (x0, y0) != (x1, y1):
            out.append(frozenset([(x0, y0), (x0 + dx, y0 + dy)]))
            x0, y0 = x0 + dx, y0 + dy
    return out


def carve(forced, rng):
    """Grow a perfect maze outward from the forced passages, depth first."""
    passages = set(forced)
    seen = {cell for edge in forced for cell in edge}
    stack = sorted(seen)
    rng.shuffle(stack)
    while stack:
        x, y = stack[-1]
        opts = [(x + dx, y + dy) for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0))
                if 0 <= x + dx < COLS and 0 <= y + dy < ROWS
                and (x + dx, y + dy) not in seen]
        if not opts:
            stack.pop()
            continue
        nxt = rng.choice(opts)
        passages.add(frozenset([(x, y), nxt]))
        seen.add(nxt)
        stack.append(nxt)
    # Every cell reached with exactly cells - 1 passages: a tree, no loops.
    assert len(seen) == COLS * ROWS and len(passages) == COLS * ROWS - 1
    return passages


def make_og(path):
    letters, links = [], []
    for top, word in ((1, "MAZE"), (8, "MICE")):
        for i, ch in enumerate(word):
            left = 3 + 6 * i
            for stroke in GLYPHS[ch]:
                letters.append([(left + x, top + y) for x, y in stroke])
            if i:
                links.append([(left - 2, top + 5), (left, top + 5)])
    links.append([(3, 6), (3, 8)])                          # MAZE down to MICE
    links.append([(25, EXIT_ROW), (28, EXIT_ROW)])          # MICE to the exit
    passages = carve([e for line in letters + links for e in edges_of(line)],
                     random.Random(7))

    x0, y0 = (W - COLS * C - T) / 2, (H - ROWS * C - T) / 2

    def centre(cell):
        return x0 + (cell[0] + .5) * C + T / 2, y0 + (cell[1] + .5) * C + T / 2

    # Walls as (rect, is_border), in floor coordinates.
    walls = []
    for y in range(ROWS):
        for x in range(COLS):
            if x < COLS - 1 and frozenset([(x, y), (x + 1, y)]) not in passages:
                walls.append(((x0 + (x + 1) * C, y0 + y * C, T, C + T), False))
            if y < ROWS - 1 and frozenset([(x, y), (x, y + 1)]) not in passages:
                walls.append(((x0 + x * C, y0 + (y + 1) * C, C + T, T), False))
    mw, mh = COLS * C + T, ROWS * C + T
    gap0, gap1 = EXIT_ROW * C + T, (EXIT_ROW + 1) * C
    for rect in ((x0, y0, mw, T), (x0, y0 + mh - T, mw, T), (x0, y0, T, mh),
                 (x0 + mw - T, y0, T, gap0), (x0 + mw - T, y0 + gap1, T, mh - gap1)):
        walls.append((rect, True))

    img = Image.new("RGB", (W * SS, H * SS), BLACK)
    d = ImageDraw.Draw(img)

    def disc(draw, at, r, fill):
        draw.ellipse([(at[0] - r) * SS, (at[1] - r) * SS,
                      (at[0] + r) * SS, (at[1] + r) * SS], fill=fill)

    def trail(draw, lines, colour, width):
        for line in lines:
            pts = [centre(p) for p in line]
            draw.line([(px * SS, py * SS) for px, py in pts], fill=colour, width=width * SS)
            for p in pts:
                disc(draw, p, width / 2, colour)

    mouse = (x0 + mw - T / 2, centre((0, EXIT_ROW))[1])
    d.line([v * SS for v in (*centre((28, EXIT_ROW)), *mouse)], fill=LINK, width=12 * SS)
    trail(d, links, LINK, 12)
    # A soft glow on the floor under the letters, then the letters.
    glow = Image.new("RGB", img.size, BLACK)
    trail(ImageDraw.Draw(glow), letters, (30, 62, 150), 30)
    glow = glow.resize((W // 2, H // 2)).filter(ImageFilter.GaussianBlur(9)).resize(img.size)
    img = Image.composite(img, glow, img.convert("L").point(lambda v: 255 if v else 0))
    d = ImageDraw.Draw(img)
    trail(d, letters, LETTER, 20)

    # Walls: side faces first, then the tops, which are all at one height.
    def up(px, py):
        return W / 2 + (px - W / 2) * LIFT, H / 2 + (py - H / 2) * LIFT

    def poly(points, fill):
        d.polygon([(px * SS, py * SS) for px, py in points], fill=fill)

    for (x, y, w, h), border in walls:
        c = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
        for i in range(4):
            a, b = c[i], c[(i + 1) % 4]
            shade = .34 if i % 2 else .22
            base = GREEN if border else (150, 165, 200)
            poly([a, b, up(*b), up(*a)], tuple(int(v * shade) for v in base))
    for border in (False, True):
        for (x, y, w, h), is_border in walls:
            if is_border == border:
                poly([up(x, y), up(x + w, y), up(x + w, y + h), up(x, y + h)],
                     GREEN if border else (112, 122, 146))

    # The mouse, in the exit.
    halo = Image.new("L", img.size, 0)
    disc(ImageDraw.Draw(halo), mouse, 20, 190)
    halo = halo.resize((W // 2, H // 2)).filter(ImageFilter.GaussianBlur(6)).resize(img.size)
    img.paste(RED, (0, 0), halo)
    d = ImageDraw.Draw(img)
    disc(d, mouse, 14, RED)
    disc(d, (mouse[0] - 5, mouse[1] - 5), 3.2, PINK)

    img.resize((W, H), Image.LANCZOS).save(path, optimize=True)


# ---- favicon.ico ----------------------------------------------------------

# On a 16-unit grid: outer wall 2, corridor 2, inner wall 2, room 4, and back.
# Rectangles are (x, y, w, h). Transparent background, black walls, red mouse.
ICON_WALLS = [
    (0, 0, 16, 2), (0, 0, 2, 16), (0, 14, 16, 2), (14, 0, 2, 12),  # exit: right
    (4, 4, 2, 8), (4, 10, 8, 2), (10, 4, 2, 8),                    # room, open top
    (10, 4, 6, 2),                                                 # blocks one way
]
ICON_DOT = 1.8                     # mouse radius


def make_icon(size):
    ss = 16                        # supersampling, for the round dot only
    u = size // 16 * ss
    img = Image.new("RGBA", (size * ss, size * ss), (*BLACK, 0))
    d = ImageDraw.Draw(img)
    for x, y, w, h in ICON_WALLS:
        d.rectangle([x * u, y * u, (x + w) * u - 1, (y + h) * u - 1], fill=(*BLACK, 255))
    icon = img.resize((size, size), Image.BOX)
    mask = Image.new("L", img.size, 0)
    lo, hi = (8 - ICON_DOT) * u, (8 + ICON_DOT) * u - 1
    ImageDraw.Draw(mask).ellipse([lo, lo, hi, hi], fill=255)
    dot = Image.new("RGBA", icon.size, (*RED, 0))
    dot.putalpha(mask.resize(icon.size, Image.BOX))
    return Image.alpha_composite(icon, dot)


def make_favicon(path):
    icons = [make_icon(s) for s in (48, 32, 16)]
    icons[0].save(path, sizes=[i.size for i in icons], append_images=icons[1:])


if __name__ == "__main__":
    make_og(ROOT / "og.png")
    make_favicon(ROOT / "favicon.ico")
    print("wrote", ROOT / "og.png", "and", ROOT / "favicon.ico")
