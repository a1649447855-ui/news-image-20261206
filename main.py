"""One image that sums up the world news of Sunday 6 December 2026.

The program paints a 1024 by 1024 newspaper front page: a dated
masthead, a lead story with a small drawn scene, four more story
cards, one wide card, a briefs strip and a footer. It writes
entry.png into the directory named by MAKEFUN_OUTPUT_DIR
(default /output).

Only the Python standard library is used. There is no network
access and no randomness, so two runs emit identical bytes.
Every story below was reported on 6 December 2026; the source
named on each card is the outlet that reported it that day.
"""

import os
import struct
import zlib

SIZE = 1024

# 5x7 pixel glyphs. Each value is one row of five pixels,
# bit 4 the leftmost column, bit 0 the rightmost.
FONT = {
    "A": (14, 17, 17, 31, 17, 17, 17),
    "B": (30, 17, 17, 30, 17, 17, 30),
    "C": (14, 17, 16, 16, 16, 17, 14),
    "D": (30, 17, 17, 17, 17, 17, 30),
    "E": (31, 16, 16, 30, 16, 16, 31),
    "F": (31, 16, 16, 30, 16, 16, 16),
    "G": (14, 17, 16, 23, 17, 17, 15),
    "H": (17, 17, 17, 31, 17, 17, 17),
    "I": (14, 4, 4, 4, 4, 4, 14),
    "J": (7, 2, 2, 2, 2, 18, 12),
    "K": (17, 18, 20, 24, 20, 18, 17),
    "L": (16, 16, 16, 16, 16, 16, 31),
    "M": (17, 27, 21, 21, 17, 17, 17),
    "N": (17, 25, 21, 19, 17, 17, 17),
    "O": (14, 17, 17, 17, 17, 17, 14),
    "P": (30, 17, 17, 30, 16, 16, 16),
    "Q": (14, 17, 17, 17, 21, 18, 13),
    "R": (30, 17, 17, 30, 20, 18, 17),
    "S": (15, 16, 16, 14, 1, 1, 30),
    "T": (31, 4, 4, 4, 4, 4, 4),
    "U": (17, 17, 17, 17, 17, 17, 14),
    "V": (17, 17, 17, 17, 17, 10, 4),
    "W": (17, 17, 17, 21, 21, 27, 17),
    "X": (17, 17, 10, 4, 10, 17, 17),
    "Y": (17, 17, 10, 4, 4, 4, 4),
    "Z": (31, 1, 2, 4, 8, 16, 31),
    "0": (14, 17, 19, 21, 25, 17, 14),
    "1": (4, 12, 4, 4, 4, 4, 14),
    "2": (14, 17, 1, 6, 8, 16, 31),
    "3": (31, 2, 4, 2, 1, 17, 14),
    "4": (2, 6, 10, 18, 31, 2, 2),
    "5": (31, 16, 30, 1, 1, 17, 14),
    "6": (6, 8, 16, 30, 17, 17, 14),
    "7": (31, 1, 2, 4, 8, 8, 8),
    "8": (14, 17, 17, 14, 17, 17, 14),
    "9": (14, 17, 17, 15, 1, 2, 12),
    " ": (0, 0, 0, 0, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 12, 12),
    ",": (0, 0, 0, 0, 12, 4, 8),
    "-": (0, 0, 0, 14, 0, 0, 0),
    "'": (4, 4, 8, 0, 0, 0, 0),
    ":": (0, 12, 12, 0, 12, 12, 0),
    ";": (0, 12, 12, 0, 12, 4, 8),
    "!": (4, 4, 4, 4, 4, 0, 4),
    "?": (14, 17, 1, 2, 4, 0, 4),
    "%": (25, 26, 2, 4, 8, 11, 19),
    "(": (2, 4, 8, 8, 8, 4, 2),
    ")": (8, 4, 2, 2, 2, 4, 8),
    "/": (1, 1, 2, 4, 8, 16, 16),
    "&": (12, 18, 20, 8, 21, 18, 13),
    "+": (0, 4, 4, 31, 4, 4, 0),
}

PAPER = (246, 242, 230)
CARD = (252, 250, 243)
INK = (24, 28, 40)
BODY = (74, 76, 86)
RULE = (24, 28, 40)
RED = (172, 38, 30)
TEAL = (12, 104, 108)
GOLD = (168, 124, 20)
ORANGE = (216, 110, 26)
BROWN = (122, 82, 44)
GREY = (96, 100, 110)
SEA = (38, 92, 128)
SKY = (196, 216, 228)
FLAME = (232, 84, 24)
FLAME2 = (244, 164, 40)
WHITE = (255, 255, 255)

LEAD = {
    "kicker": "LEAD STORY - STRAIT OF HORMUZ",
    "headline": "FIVE OIL TANKERS ABLAZE IN THE STRAIT OF HORMUZ",
    "body": (
        "Iran's Revolutionary Guard navy says five oil tankers "
        "exploded and caught fire east of the strait during "
        "ship-to-ship crude transfers."
    ),
    "source": "VNA NEWS ROUNDUP + LOKMAT TIMES - 6 DEC 2026",
}

CARDS = [
    ("2", "UNITED STATES", GOLD,
     "FIRST US MILITARY EXECUTION IN 65 YEARS",
     "Fort Hood gunman Nidal Hasan is executed by firing "
     "squad in Texas.",
     "NBC NEWS - 6 DEC 2026"),
    ("3", "PAKISTAN", BROWN,
     "MINE ATTACK ENDS, EIGHT HOSTAGES DEAD",
     "Pakistan says the gunmen who seized the Reko Diq "
     "mine are all killed.",
     "LOKMAT TIMES - 6 DEC 2026"),
    ("4", "CHINA", RED,
     "TUNNEL FIRE KILLS 26 ON EXPRESSWAY",
     "A truck fire traps and kills 26 people inside an "
     "expressway tunnel.",
     "CHINA STATE MEDIA - 6 DEC 2026"),
    ("5", "UKRAINE", TEAL,
     "ZAPORIZHZHIA PLANT BACK ON THE GRID",
     "The IAEA confirms the plant is reconnected after "
     "line repairs.",
     "IAEA VIA VNA - 6 DEC 2026"),
]

WIDE = (
    "AUSTRALIA", ORANGE,
    "HEAT PAST 40C: BUSHFIRE WARNINGS ISSUED",
    "A severe heatwave pushes inland temperatures past 40 degrees "
    "across many Australian states, with a serious bushfire risk.",
    "VNA - 6 DEC 2026",
)

BRIEFS = [
    "OPENAI AND ANTHROPIC GUARD ENCRYPTION",
    "REUTERS: CHINA SATELLITE MISSILE TEST",
    "BITCOIN BELOW $42K, FIRST IN 3 YEARS",
    "FBI: AI HELPS HACKERS AUTOMATE ATTACKS",
]


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def wrap(text, scale, limit):
    lines, current = [], ""
    for word in text.split():
        trial = word if not current else current + " " + word
        if text_width(trial, scale) <= limit or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


class Page:
    def __init__(self):
        self.px = bytearray(PAPER * (SIZE * SIZE))

    def set(self, x, y, color):
        if 0 <= x < SIZE and 0 <= y < SIZE:
            i = (y * SIZE + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def line(self, x0, y0, x1, y1, color, thick=2):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            x = x0 + (x1 - x0) * i // steps
            y = y0 + (y1 - y0) * i // steps
            self.rect(x - thick // 2, y - thick // 2, thick, thick, color)

    def poly(self, points, color):
        ys = [p[1] for p in points]
        for y in range(min(ys), max(ys) + 1):
            hits = []
            n = len(points)
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    hits.append(x0 + (y - y0) * (x1 - x0) // (y1 - y0))
            hits.sort()
            for i in range(0, len(hits) - 1, 2):
                self.rect(hits[i], y, hits[i + 1] - hits[i], 1, color)

    def text(self, x, y, text, scale, color):
        cx = x
        for ch in text.upper():
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def text_center(self, y, text, scale, color):
        x = (SIZE - text_width(text, scale)) // 2
        return self.text(x, y, text, scale, color)

    def save(self, path):
        raw = b""
        stride = SIZE * 3
        for y in range(SIZE):
            raw += b"\x00" + bytes(self.px[y * stride:(y + 1) * stride])

        def chunk(kind, data):
            out = struct.pack(">I", len(data)) + kind + data
            out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
            return out

        png = b"\x89PNG\r\n\x1a\n"
        png += chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0))
        png += chunk(b"IDAT", zlib.compress(raw, 9))
        png += chunk(b"IEND", b"")
        with open(path, "wb") as fh:
            fh.write(png)
        return len(png)


def sun_icon(page, x, y):
    page.circle(x + 28, y + 28, 13, ORANGE)
    for dx, dy in [(0, -22), (0, 22), (-22, 0), (22, 0),
                   (-16, -16), (16, -16), (-16, 16), (16, 16)]:
        page.line(x + 28 + dx * 3 // 4, y + 28 + dy * 3 // 4,
                  x + 28 + dx, y + 28 + dy, ORANGE, 3)


def lead_scene(page, x, y, w, h):
    """A tanker on a wavy sea, flames over its deck."""
    page.rect(x, y, w, h * 2 // 5, SKY)
    page.rect(x, y + h * 2 // 5, w, h - h * 2 // 5, SEA)
    for i in range(6):
        page.rect(x + 12 + i * 48, y + h * 2 // 5 + 12, 26, 4, SKY)
        page.rect(x + 36 + i * 48, y + h * 2 // 5 + 36, 26, 4, SKY)
    hull_y = y + h * 2 // 5 + 18
    page.poly([(x + 30, hull_y), (x + w - 30, hull_y),
               (x + w - 52, hull_y + 26), (x + 52, hull_y + 26)], INK)
    page.rect(x + 52, hull_y - 12, w - 104, 12, GREY)
    page.rect(x + w - 92, hull_y - 30, 26, 20, PAPER)
    for fx in (x + 92, x + 148, x + 204):
        page.circle(fx, hull_y - 22, 10, FLAME)
        page.circle(fx, hull_y - 30, 6, FLAME2)
        page.poly([(fx - 9, hull_y - 14), (fx + 9, hull_y - 14),
                   (fx, hull_y - 40)], FLAME)


def card(page, x, y, w, h, num, kicker, color, headline, body, source):
    page.rect(x, y, w, h, CARD)
    page.rect(x, y, w, 6, color)
    page.text(x + 16, y + 13, kicker, 2, color)
    page.rect(x + w - 46, y + 12, 30, 30, color)
    page.text(x + w - 46 + 8, y + 12 + 8, num, 2, WHITE)
    cy = y + 33
    for ln in wrap(headline, 3, w - 84)[:2]:
        page.text(x + 16, cy, ln, 3, INK)
        cy += 27
    cy += 6
    for ln in wrap(body, 2, w - 32)[:2]:
        page.text(x + 16, cy, ln, 2, BODY)
        cy += 18
    page.text(x + 16, y + h - 18, source, 2, color)


def main():
    page = Page()
    margin = 36
    width = SIZE - 2 * margin

    page.text_center(20, "THE WORLD TODAY", 9, INK)
    page.text_center(92, "SUNDAY 6 DECEMBER 2026 - ONE PAGE, THE WHOLE DAY", 3, RED)
    page.rect(margin, 124, width, 5, RULE)
    page.rect(margin, 134, width, 2, RULE)

    # Lead story.
    ly, lh = 144, 322
    page.rect(margin, ly, width, lh, CARD)
    page.rect(margin, ly, width, 6, RED)
    page.text(margin + 18, ly + 16, LEAD["kicker"], 2, RED)
    cy = ly + 42
    for ln in wrap(LEAD["headline"], 5, width - 36):
        page.text(margin + 18, cy, ln, 5, INK)
        cy += 47
    by = cy + 10
    for ln in wrap(LEAD["body"], 3, 600):
        page.text(margin + 18, by, ln, 3, BODY)
        by += 29
    lead_scene(page, margin + 624, cy + 14, 310, 128)
    page.text(margin + 18, ly + lh - 24, LEAD["source"], 2, RED)

    # Four cards in a 2x2 grid.
    gy = ly + lh + 14
    gh = 148
    gw = (width - 16) // 2
    for i, (num, kick, color, head, body, source) in enumerate(CARDS):
        cx = margin + (i % 2) * (gw + 16)
        cyy = gy + (i // 2) * (gh + 12)
        card(page, cx, cyy, gw, gh, num, kick, color, head, body, source)

    # Wide card.
    wy = gy + 2 * gh + 12 + 14
    kick, color, head, body, source = WIDE
    page.rect(margin, wy, width, 100, CARD)
    page.rect(margin, wy, width, 6, color)
    page.text(margin + 18, wy + 12, kick, 2, color)
    src_w = text_width(source, 2)
    page.text(margin + width - src_w - 88, wy + 12, source, 2, color)
    sun_icon(page, margin + width - 72, wy + 22)
    page.text(margin + 18, wy + 36, head, 3, INK)
    by = wy + 64
    for ln in wrap(body, 2, width - 110)[:2]:
        page.text(margin + 18, by, ln, 2, BODY)
        by += 18

    # Briefs strip, two columns of two.
    by0 = wy + 100 + 12
    page.rect(margin, by0, width, 3, RULE)
    page.text(margin, by0 + 8, "IN BRIEF", 2, RED)
    positions = [(margin, by0 + 30), (margin + 492, by0 + 30),
                 (margin, by0 + 52), (margin + 492, by0 + 52)]
    for (bx, byy), brief in zip(positions, BRIEFS):
        page.rect(bx + 2, byy + 3, 8, 8, RED)
        page.text(bx + 20, byy, brief, 2, INK)

    page.rect(margin, 990, width, 2, RULE)
    page.text_center(998, "DRAWN BY A PROGRAM - EVERY STORY REPORTED ON 6 DECEMBER 2026", 2, GREY)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    size = page.save(os.path.join(out_dir, "entry.png"))
    print("wrote entry.png", size, "bytes")


if __name__ == "__main__":
    main()
