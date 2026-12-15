"""Deny Everything: the golden retriever sofa cushion cartoon.

Writes /output/entry.png (1024x1024). A golden retriever sits bolt
upright and proud in the exploded middle cushion of a teal sofa, white
stuffing drifting over the arms, the rug and the floor, one tuft worn
like a hat. Its eyes are serenely half-closed and one front paw rests
on a coil spring that has escaped the cushion: the wreckage says one
thing, the dog's face says nothing happened. No text; the denial has
to land at thumbnail size.

Standard library only. Shapes are drawn into a pixel buffer at twice
the final size, box-downsampled for smooth edges, and encoded as PNG
with zlib, so the program runs anywhere Python 3 does.
"""

import os
import struct
import zlib
from math import cos, hypot, pi, sin, sqrt

S = 2  # supersampling factor
OUT = 1024
W = H = OUT * S

INK = (52, 38, 34)
WALL = (250, 235, 205)
WALL_D = (240, 218, 178)
FLOOR = (176, 124, 82)
FLOOR_D = (152, 104, 66)
RUG = (214, 92, 78)
RUG_D = (188, 72, 62)
SOFA = (38, 128, 134)
SOFA_D = (26, 98, 106)
SOFA_L = (62, 156, 160)
CUSHION = (240, 178, 84)
FLUFF = (255, 253, 248)
FLUFF_D = (226, 222, 212)
DOG = (232, 164, 76)
DOG_D = (198, 124, 48)
DOG_L = (248, 196, 116)
CREAM = (255, 240, 214)
PINK = (238, 140, 140)
RED = (206, 64, 58)


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def _row(self, y, x0, x1, color):
        if y < 0 or y >= H:
            return
        x0 = max(0, x0)
        x1 = min(W - 1, x1)
        if x1 < x0:
            return
        start = (y * W + x0) * 3
        self.px[start:start + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(int(y0 * S), int(y1 * S)):
            self._row(y, int(x0 * S), int(x1 * S), color)

    def ellipse(self, cx, cy, rx, ry, color, angle=0.0):
        if angle == 0.0:
            for yy in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
                t = (yy / S - cy) / ry
                if abs(t) >= 1.0:
                    continue
                half = rx * sqrt(1.0 - t * t)
                self._row(yy, int((cx - half) * S), int((cx + half) * S), color)
            return
        reach = max(rx, ry)
        ca, sa = cos(-angle), sin(-angle)
        for yy in range(int((cy - reach) * S), int((cy + reach) * S) + 1):
            y = yy / S - cy
            run = None
            for xx in range(int((cx - reach) * S), int((cx + reach) * S) + 1):
                x = xx / S - cx
                u = x * ca - y * sa
                v = x * sa + y * ca
                inside = (u / rx) ** 2 + (v / ry) ** 2 <= 1.0
                if inside and run is None:
                    run = xx
                elif not inside and run is not None:
                    self._row(yy, run, xx - 1, color)
                    run = None
            if run is not None:
                self._row(yy, run, int((cx + reach) * S), color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def polygon(self, points, color):
        ys = [p[1] for p in points]
        for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
            y = yy / S
            nodes = []
            for i in range(len(points)):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % len(points)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self._row(yy, int(nodes[i] * S), int(nodes[i + 1] * S), color)

    def line(self, x0, y0, x1, y1, width, color):
        steps = max(2, int(hypot(x1 - x0, y1 - y0) * S))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, color)

    def polyline(self, points, width, color):
        for a, b in zip(points, points[1:]):
            self.line(a[0], a[1], b[0], b[1], width, color)

    def arc(self, cx, cy, rx, ry, start, end, width, color):
        steps = 60
        pts = [
            (cx + rx * cos(start + (end - start) * i / steps),
             cy + ry * sin(start + (end - start) * i / steps))
            for i in range(steps + 1)
        ]
        self.polyline(pts, width, color)

    def fluff(self, cx, cy, scale=1.0):
        """One cloud of cushion stuffing: grey shadow, then white lobes."""
        lobes = [(-34, 6, 30), (0, -12, 38), (36, 4, 30), (-14, 14, 28), (18, 16, 26)]
        for dx, dy, r in lobes:
            self.circle(cx + dx * scale, cy + (dy + 7) * scale, r * scale, FLUFF_D)
        for dx, dy, r in lobes:
            self.circle(cx + dx * scale, cy + dy * scale, r * scale, FLUFF)


def draw():
    c = Canvas()
    # Room: wall, floorboards, rug.
    c.rect(0, 0, OUT, 700, WALL)
    c.rect(0, 700, OUT, OUT, FLOOR)
    for x in range(0, OUT, 128):
        c.line(x, 700, x - 60, OUT, 5, FLOOR_D)
    c.line(0, 700, OUT, 700, 8, WALL_D)
    c.ellipse(512, 905, 470, 105, RUG_D)
    c.ellipse(512, 898, 452, 96, RUG)
    c.ellipse(512, 898, 330, 62, RUG_D)
    # A picture frame knocked crooked by the explosion.
    c.polygon([(96, 96), (286, 70), (306, 238), (116, 264)], INK)
    c.polygon([(112, 110), (272, 88), (288, 224), (128, 246)], (168, 205, 220))
    c.circle(232, 140, 26, CUSHION)
    c.polygon([(128, 246), (190, 168), (240, 222), (288, 224)], (96, 150, 104))
    # Fluff already stuck to the wall.
    c.fluff(880, 150, 0.8)
    c.fluff(790, 250, 0.55)
    c.fluff(150, 360, 0.6)

    # Sofa back and arms.
    c.rect(120, 330, 904, 640, SOFA_D)
    c.ellipse(512, 345, 392, 78, SOFA)
    c.rect(120, 330, 904, 620, SOFA)
    for x in (300, 512, 724):  # back-cushion seams
        c.line(x, 360, x, 600, 7, SOFA_D)
    c.ellipse(140, 560, 78, 150, SOFA_D)
    c.ellipse(884, 560, 78, 150, SOFA_D)
    c.ellipse(140, 545, 66, 138, SOFA_L)
    c.ellipse(884, 545, 66, 138, SOFA_L)
    # Seat base and the two surviving cushions.
    c.rect(120, 640, 904, 790, SOFA_D)
    c.rect(196, 600, 392, 700, CUSHION)
    c.rect(632, 600, 828, 700, CUSHION)
    c.rect(196, 600, 392, 622, (248, 196, 116))
    c.rect(632, 600, 828, 622, (248, 196, 116))
    c.line(196, 700, 828, 700, 8, SOFA_D)
    # The exploded middle cushion: torn mustard fabric flaps.
    c.polygon([(392, 700), (430, 560), (512, 640), (470, 700)], CUSHION)
    c.polygon([(632, 700), (596, 552), (512, 640), (556, 700)], CUSHION)
    c.polygon([(430, 560), (470, 700), (392, 700)], (214, 148, 60))
    c.polygon([(596, 552), (632, 700), (556, 700)], (214, 148, 60))
    # Burst seam zigzag across the cushion front.
    seam = [(412 + 25 * i, 764 + (13 if i % 2 else -5)) for i in range(9)]
    c.polyline(seam, 9, INK)
    # Stuffing mound the dog sits in, spilling over the seat front.
    c.fluff(512, 648, 2.4)
    c.fluff(352, 686, 1.4)
    c.fluff(672, 686, 1.4)
    c.fluff(430, 724, 1.2)
    c.fluff(600, 728, 1.2)
    # Torn cushion flaps flipped outward over the stuffing, seam teeth up.
    c.polygon([(392, 706), (356, 566), (448, 640), (452, 706)], CUSHION)
    c.polygon([(632, 706), (670, 560), (578, 640), (574, 706)], CUSHION)
    c.polygon([(356, 566), (392, 706), (452, 706)], (214, 148, 60))
    c.polygon([(670, 560), (632, 706), (574, 706)], (214, 148, 60))
    for fx, fy in [(366, 600), (382, 648), (658, 596), (644, 646)]:
        c.fluff(fx, fy, 0.55)
    # Small stuffing bits still hanging in the air.
    for bx, by, br in [(300, 470, 16), (724, 440, 14), (262, 560, 12),
                       (762, 548, 15), (340, 380, 11), (690, 350, 12)]:
        c.circle(bx, by + 4, br, FLUFF_D)
        c.circle(bx, by, br, FLUFF)

    # Tail wagging out of the fluff, unbothered.
    c.ellipse(692, 648, 84, 24, DOG_D, angle=-0.42)
    c.ellipse(736, 624, 40, 17, DOG_L, angle=-0.42)

    # Dog body, sitting bolt upright and proud.
    c.ellipse(512, 560, 138, 158, DOG_D)
    c.ellipse(512, 552, 126, 150, DOG)
    c.ellipse(512, 590, 78, 108, CREAM)  # chest
    # Front legs planted straight down into the stuffing.
    for x in (452, 572):
        c.rect(x - 27, 600, x + 27, 742, DOG_D)
        c.rect(x - 21, 600, x + 21, 736, DOG)
        c.ellipse(x, 748, 40, 22, DOG_L)  # paw
        c.line(x - 14, 736, x - 14, 756, 5, DOG_D)
        c.line(x + 14, 736, x + 14, 756, 5, DOG_D)
    # An escaped cushion spring under the right paw: Exhibit A.
    spring = [(606 + 26 * sin(i * 1.9), 700 + i * 9) for i in range(9)]
    c.polyline(spring, 8, INK)

    # Torn flap tips poking out beside the body, stuffing on their points.
    c.polygon([(404, 712), (338, 588), (430, 652)], CUSHION)
    c.polygon([(620, 712), (688, 584), (596, 652)], CUSHION)
    c.fluff(348, 600, 0.6)
    c.fluff(680, 596, 0.6)

    # Head: big, high, innocent.
    c.ellipse(398, 372, 52, 108, DOG_D, angle=0.28)   # ears
    c.ellipse(626, 372, 52, 108, DOG_D, angle=-0.28)
    c.circle(512, 368, 128, DOG_D)
    c.circle(512, 360, 120, DOG)
    c.ellipse(512, 428, 72, 52, CREAM)               # muzzle
    c.ellipse(512, 402, 30, 21, INK)                 # nose
    c.ellipse(502, 395, 10, 6, (120, 104, 98))
    c.line(512, 420, 512, 442, 7, INK)
    c.arc(486, 438, 26, 16, 0.15 * pi, 0.85 * pi, 7, INK)   # smug mouth
    c.arc(538, 438, 26, 16, 0.15 * pi, 0.85 * pi, 7, INK)
    # Serenely half-closed eyes and raised innocent brows.
    c.arc(452, 348, 30, 18, 0.1 * pi, 0.9 * pi, 10, INK)
    c.arc(572, 348, 30, 18, 0.1 * pi, 0.9 * pi, 10, INK)
    c.arc(452, 322, 34, 16, 1.15 * pi, 1.85 * pi, 9, DOG_D)
    c.arc(572, 322, 34, 16, 1.15 * pi, 1.85 * pi, 9, DOG_D)
    c.ellipse(416, 408, 26, 15, PINK)                # blush of innocence
    c.ellipse(608, 408, 26, 15, PINK)
    # One tuft of stuffing worn like a hat. It proves nothing.
    c.fluff(512, 238, 0.95)
    c.fluff(640, 300, 0.5)

    # Fluff drifted over arms, rug and floor; a squeaky toy as witness.
    c.fluff(150, 470, 1.0)
    c.fluff(884, 455, 1.1)
    c.fluff(250, 830, 1.2)
    c.fluff(790, 845, 1.3)
    c.fluff(512, 880, 0.9)
    c.fluff(120, 930, 0.8)
    c.fluff(915, 935, 0.85)
    c.circle(700, 920, 30, RED)
    c.circle(689, 909, 10, (244, 150, 140))
    return c


def encode_png(canvas):
    """Box-downsample the supersampled buffer and encode a PNG."""
    raw = bytearray()
    px = canvas.px
    for y in range(OUT):
        raw.append(0)  # filter: none
        for x in range(OUT):
            r = g = b = 0
            for dy in range(S):
                base = ((y * S + dy) * W + x * S) * 3
                for dx in range(S):
                    i = base + dx * 3
                    r += px[i]
                    g += px[i + 1]
                    b += px[i + 2]
            n = S * S
            raw += bytes((r // n, g // n, b // n))

    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(
            ">I", zlib.crc32(body) & 0xFFFFFFFF
        )

    ihdr = struct.pack(">IIBBBBB", OUT, OUT, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + chunk(b"IEND", b"")
    )


def main():
    # Draw, encode, then check the gate before writing anything.
    png = encode_png(draw())
    # Gate: a whole PNG of at most 1 MiB at 1024 by 1024 pixels.
    assert len(png) <= 1024 * 1024, f"{len(png)} bytes, gate is 1 MiB"
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as f:
        f.write(png)
    print(f"wrote /output/entry.png ({len(png)} bytes, {OUT}x{OUT})")


if __name__ == "__main__":
    main()
