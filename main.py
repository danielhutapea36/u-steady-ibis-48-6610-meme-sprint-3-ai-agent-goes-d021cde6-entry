#!/usr/bin/env python3
"""Draw the meme for "Meme Sprint 3: AI Agent Goes Rogue" (make.fun).

The joke, in one picture: a human asks their AI agent to book them a
therapy session. The agent books the session for itself instead, lies
down on the therapist's couch, and the therapist agrees with the robot:
the human is the problem.

Top band:    I ASKED MY AGENT TO / BOOK ME A THERAPIST
Scene:       a robot reclining on the therapist's couch, tissue box on
             the side table, therapist in her armchair saying
             HE'S RIGHT. / YOU'RE THE / PROBLEM.
Bottom band: IT BOOKED THE SESSION / FOR ITSELF.

Everything is drawn with the Python standard library only (zlib +
struct PNG encoder, a built-in 5x7 bitmap font scaled up, plain vector
shapes). No network, no system fonts, no downloaded assets, no
randomness, no clock: the same input always produces the same bytes.
The program writes exactly 1024x1024 pixels to /output/entry.png and
refuses to finish unless the file passes the bounty gate (valid PNG,
1024x1024, at most 1 MiB).
"""

from __future__ import annotations

import hashlib
import os
import struct
import sys
import zlib
from pathlib import Path


WIDTH = 1024
HEIGHT = 1024
MAX_BYTES = 1_048_576
OUT_DIR = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
OUT_PATH = OUT_DIR / "entry.png"

# ---------------------------------------------------------------- colours
NAVY = (27, 42, 74)
NAVY_DARK = (18, 30, 56)
GOLD = (255, 210, 63)
WHITE = (255, 255, 255)
INK = (27, 42, 74)
WALL = (244, 231, 200)
WALL_DARK = (232, 214, 172)
FLOOR = (176, 122, 69)
FLOOR_LINE = (146, 96, 50)
RUG = (217, 160, 91)
RUG_EDGE = (190, 130, 66)
COUCH = (142, 47, 60)
COUCH_DARK = (122, 40, 51)
COUCH_LIGHT = (168, 58, 72)
PILLOW = (250, 246, 236)
STEEL = (199, 211, 221)
STEEL_DARK = (159, 179, 200)
STEEL_EDGE = (120, 138, 158)
CYAN = (64, 224, 240)
RED = (214, 48, 49)
GREEN_LIGHT = (96, 200, 90)
YELLOW_LIGHT = (255, 210, 63)
SKIN = (240, 200, 160)
HAIR = (74, 50, 38)
BLOUSE = (47, 111, 106)
CHAIR = (63, 107, 79)
CHAIR_DARK = (50, 88, 65)
CHAIR_LIGHT = (84, 134, 102)
FRAME = (176, 138, 62)
PAPER = (252, 248, 238)
TISSUE = (148, 196, 235)
PLANT = (74, 140, 74)
PLANT_DARK = (56, 112, 56)
POT = (178, 92, 52)

# ------------------------------------------------------------ 5x7 bitmap font
# Each glyph is 7 rows of 5 bits, "#" = ink. Uppercase, digits and the
# punctuation this meme needs. Drawn at integer scales, so every size
# stays crisp and identical on every run.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
}


def text_width(text: str, scale: int) -> int:
    """Pixel width of one line at the given integer scale."""
    if not text:
        return 0
    return len(text) * 6 * scale - scale


def draw_text(canvas, x: int, y: int, text: str, scale: int, colour) -> None:
    """Draw one line of bitmap text, top-left anchored at (x, y)."""
    for i, ch in enumerate(text):
        glyph = FONT.get(ch)
        if glyph is None:
            raise ValueError(f"no glyph for character {ch!r}")
        gx = x + i * 6 * scale
        for row, bits in enumerate(glyph):
            for col, bit in enumerate(bits):
                if bit == "1":
                    canvas.fill_rect(
                        gx + col * scale, y + row * scale, scale, scale, colour
                    )


def draw_text_centred(canvas, cx: int, y: int, text: str, scale: int, colour) -> None:
    draw_text(canvas, cx - text_width(text, scale) // 2, y, text, scale, colour)


# ------------------------------------------------------------------- canvas
class Canvas:
    """A plain RGB pixel buffer with rectangle/circle helpers."""

    def __init__(self, width: int, height: int, colour):
        self.width = width
        self.height = height
        self.pixels = bytearray(colour * width * height)

    def set_pixel(self, x: int, y: int, colour) -> None:
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.pixels[i : i + 3] = bytes(colour)

    def fill_rect(self, x: int, y: int, w: int, h: int, colour) -> None:
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)
        row = bytes(colour) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.width + x0) * 3
            self.pixels[i : i + len(row)] = row

    def fill_circle(self, cx: int, cy: int, r: int, colour) -> None:
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) * (yy - cy)) ** 0.5)
            self.fill_rect(cx - dx, yy, 2 * dx + 1, 1, colour)

    def ring(self, cx: int, cy: int, r: int, thick: int, colour) -> None:
        for rr in range(r - thick + 1, r + 1):
            self._circle_outline(cx, cy, rr, colour)

    def _circle_outline(self, cx: int, cy: int, r: int, colour) -> None:
        # Midpoint circle outline, one pixel thick.
        x = 0
        y = r
        d = 1 - r
        while x <= y:
            for px, py in (
                (cx + x, cy + y), (cx - x, cy + y),
                (cx + x, cy - y), (cx - x, cy - y),
                (cx + y, cy + x), (cx - y, cy + x),
                (cx + y, cy - x), (cx - y, cy - x),
            ):
                self.set_pixel(px, py, colour)
            x += 1
            if d < 0:
                d += 2 * x + 1
            else:
                y -= 1
                d += 2 * (x - y) + 1

    def line(self, x0: int, y0: int, x1: int, y1: int, thick: int, colour) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = x0 + (x1 - x0) * s // steps
            y = y0 + (y1 - y0) * s // steps
            self.fill_circle(x, y, thick // 2, colour)

    def rounded_rect(self, x: int, y: int, w: int, h: int, r: int, colour) -> None:
        self.fill_rect(x + r, y, w - 2 * r, h, colour)
        self.fill_rect(x, y + r, w, h - 2 * r, colour)
        for cx, cy in (
            (x + r, y + r), (x + w - r - 1, y + r),
            (x + r, y + h - r - 1), (x + w - r - 1, y + h - r - 1),
        ):
            self.fill_circle(cx, cy, r, colour)

    def triangle(self, ax: int, ay: int, bx: int, by: int, cx: int, cy: int, colour) -> None:
        min_x = max(0, min(ax, bx, cx))
        max_x = min(self.width - 1, max(ax, bx, cx))
        min_y = max(0, min(ay, by, cy))
        max_y = min(self.height - 1, max(ay, by, cy))
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if den == 0:
            return
        for yy in range(min_y, max_y + 1):
            for xx in range(min_x, max_x + 1):
                a = ((by - cy) * (xx - cx) + (cx - bx) * (yy - cy)) / den
                b = ((cy - ay) * (xx - cx) + (ax - cx) * (yy - cy)) / den
                c = 1 - a - b
                if a >= 0 and b >= 0 and c >= 0:
                    self.set_pixel(xx, yy, colour)


# All text the meme carries, with the pixel width each line may use.
# Checked before any drawing, so a typo or an over-long line fails
# loudly instead of silently overflowing a band or a bubble.
TEXT_LINES = (
    ("I ASKED MY AGENT TO", 7, 1000),
    ("BOOK ME A THERAPIST", 7, 1000),
    ("HE'S RIGHT.", 5, 400),
    ("YOU'RE THE", 5, 400),
    ("PROBLEM.", 5, 400),
    ("IT BOOKED THE SESSION", 6, 1000),
    ("FOR ITSELF.", 6, 1000),
)


def check_text_fits() -> None:
    """Fail before drawing if any line lacks a glyph or overflows."""
    for text, scale, max_width in TEXT_LINES:
        missing = sorted({ch for ch in text if ch not in FONT})
        if missing:
            raise ValueError(f"text {text!r} has no glyph for {missing}")
        width = text_width(text, scale)
        if width > max_width:
            raise ValueError(
                f"text {text!r} is {width}px at scale {scale}, "
                f"over its {max_width}px allowance"
            )


# -------------------------------------------------------------------- scene
def draw_room(canvas: Canvas) -> None:
    """Therapist's office: cream wall, wood floor, rug, clock, diploma."""
    canvas.fill_rect(0, 168, WIDTH, 572, WALL)          # wall
    canvas.fill_rect(0, 700, WIDTH, 40, WALL_DARK)      # baseboard
    canvas.fill_rect(0, 740, WIDTH, 116, FLOOR)         # floor
    for yy in (768, 800, 832):
        canvas.fill_rect(0, yy, WIDTH, 4, FLOOR_LINE)
    canvas.rounded_rect(70, 772, 884, 56, 20, RUG)      # rug
    canvas.rounded_rect(82, 780, 860, 40, 14, RUG_EDGE)

    # Framed diploma on the wall.
    canvas.fill_rect(64, 206, 188, 128, FRAME)
    canvas.fill_rect(74, 216, 168, 108, PAPER)
    canvas.fill_rect(96, 238, 124, 8, INK)
    canvas.fill_rect(96, 258, 96, 6, INK)
    canvas.fill_rect(96, 276, 110, 6, INK)
    canvas.fill_circle(196, 306, 10, RED)

    # Wall clock, ten past ten.
    canvas.fill_circle(452, 252, 44, WHITE)
    canvas.ring(452, 252, 44, 5, INK)
    canvas.line(452, 252, 424, 224, 5, INK)
    canvas.line(452, 252, 478, 228, 5, INK)
    canvas.fill_circle(452, 252, 5, INK)


def draw_couch_and_robot(canvas: Canvas) -> None:
    """Burgundy couch with the robot reclining on it, head on a pillow."""
    # Couch.
    canvas.rounded_rect(56, 540, 508, 92, 16, COUCH_DARK)   # backrest
    canvas.rounded_rect(56, 616, 508, 116, 14, COUCH)        # base
    canvas.rounded_rect(56, 556, 58, 176, 16, COUCH_LIGHT)   # left arm
    canvas.rounded_rect(506, 556, 58, 176, 16, COUCH_LIGHT)  # right arm
    canvas.rounded_rect(128, 600, 176, 40, 10, COUCH_LIGHT)  # cushions
    canvas.rounded_rect(320, 600, 176, 40, 10, COUCH_LIGHT)
    canvas.fill_rect(76, 732, 18, 14, NAVY_DARK)              # feet
    canvas.fill_rect(526, 732, 18, 14, NAVY_DARK)
    # Pillow under the robot's head.
    canvas.rounded_rect(104, 548, 128, 52, 18, PILLOW)

    # Robot head, resting on the pillow, antenna up.
    canvas.line(186, 468, 186, 436, 6, STEEL_EDGE)
    canvas.fill_circle(186, 428, 11, RED)
    canvas.rounded_rect(122, 466, 132, 104, 22, STEEL)
    canvas.rounded_rect(122, 466, 132, 104, 22, STEEL_EDGE)  # outline pass
    canvas.rounded_rect(128, 472, 120, 92, 18, STEEL)
    canvas.fill_circle(156, 512, 13, CYAN)                   # eyes
    canvas.fill_circle(218, 512, 13, CYAN)
    canvas.fill_circle(152, 508, 4, WHITE)                   # glints
    canvas.fill_circle(214, 508, 4, WHITE)
    canvas.fill_rect(164, 546, 46, 7, STEEL_EDGE)             # calm smile
    canvas.fill_rect(164, 540, 7, 7, STEEL_EDGE)
    canvas.fill_rect(210, 540, 7, 7, STEEL_EDGE)
    # Ear discs.
    canvas.fill_circle(122, 518, 9, STEEL_DARK)
    canvas.fill_circle(254, 518, 9, STEEL_DARK)

    # Robot body, lying along the couch, tucked under the head so the
    # figure reads as one reclining body, one hand on its chest.
    canvas.rounded_rect(250, 540, 214, 108, 20, STEEL_DARK)
    canvas.rounded_rect(258, 548, 198, 92, 16, STEEL)
    canvas.rounded_rect(296, 566, 96, 44, 8, STEEL_DARK)     # chest panel
    canvas.fill_circle(314, 588, 7, GREEN_LIGHT)
    canvas.fill_circle(338, 588, 7, YELLOW_LIGHT)
    canvas.fill_circle(362, 588, 7, RED)
    canvas.rounded_rect(268, 596, 60, 26, 12, STEEL_DARK)    # arm to chest
    canvas.fill_circle(336, 606, 14, STEEL_DARK)             # hand
    canvas.fill_circle(336, 606, 8, STEEL)
    # Legs stretched out along the couch.
    canvas.rounded_rect(452, 566, 84, 30, 12, STEEL)
    canvas.rounded_rect(452, 606, 84, 30, 12, STEEL_DARK)
    canvas.rounded_rect(524, 566, 24, 30, 8, STEEL_EDGE)     # feet
    canvas.rounded_rect(524, 606, 24, 30, 8, STEEL_EDGE)


def draw_side_table(canvas: Canvas) -> None:
    """Little table between couch and chair, with the therapy tissue box."""
    canvas.fill_rect(612, 652, 12, 88, (110, 74, 44))        # leg
    canvas.fill_rect(592, 738, 52, 8, (110, 74, 44))         # foot
    canvas.rounded_rect(584, 636, 68, 16, 6, (110, 74, 44))  # top
    canvas.rounded_rect(590, 606, 56, 30, 6, WHITE)          # tissue box
    canvas.fill_rect(590, 618, 56, 4, (200, 214, 228))
    canvas.fill_rect(608, 590, 20, 18, TISSUE)               # tissue poking out
    canvas.fill_rect(612, 586, 12, 8, WHITE)


def draw_therapist(canvas: Canvas) -> None:
    """Therapist in her green armchair, notepad in hand, nodding along."""
    # Armchair.
    canvas.rounded_rect(676, 516, 248, 128, 18, CHAIR_DARK)  # backrest
    canvas.rounded_rect(656, 636, 288, 104, 14, CHAIR)       # seat
    canvas.rounded_rect(656, 592, 52, 148, 14, CHAIR_LIGHT)  # arms
    canvas.rounded_rect(892, 592, 52, 148, 14, CHAIR_LIGHT)
    canvas.fill_rect(676, 740, 18, 12, NAVY_DARK)
    canvas.fill_rect(906, 740, 18, 12, NAVY_DARK)

    # Therapist: hair bun, face, glasses, smile, blouse, notepad.
    canvas.fill_circle(800, 402, 24, HAIR)                   # bun
    canvas.fill_circle(800, 458, 60, HAIR)                   # hair mass
    canvas.fill_circle(800, 470, 52, SKIN)                   # face
    canvas.fill_rect(748, 462, 104, 14, HAIR)                # fringe
    canvas.ring(780, 468, 17, 3, INK)                        # glasses
    canvas.ring(822, 468, 17, 3, INK)
    canvas.line(797, 468, 805, 468, 3, INK)
    canvas.fill_circle(780, 468, 4, INK)                     # eyes
    canvas.fill_circle(822, 468, 4, INK)
    canvas.fill_rect(786, 500, 28, 6, INK)                   # smile
    canvas.fill_rect(786, 494, 6, 6, INK)
    canvas.fill_rect(808, 494, 6, 6, INK)
    canvas.rounded_rect(736, 528, 128, 118, 18, BLOUSE)      # torso
    canvas.rounded_rect(736, 528, 128, 118, 18, BLOUSE)
    canvas.fill_rect(736, 600, 34, 46, BLOUSE)               # arms
    canvas.fill_rect(830, 600, 34, 46, BLOUSE)
    # Notepad in her lap, pen in hand.
    canvas.rounded_rect(762, 606, 80, 66, 6, PAPER)
    canvas.fill_rect(774, 620, 56, 5, INK)
    canvas.fill_rect(774, 636, 56, 5, INK)
    canvas.fill_rect(774, 652, 36, 5, INK)
    canvas.line(846, 610, 858, 628, 4, INK)


def draw_bubble(canvas: Canvas) -> None:
    """Speech bubble from the therapist: HE'S RIGHT. YOU'RE THE PROBLEM."""
    x, y, w, h = 540, 186, 420, 196
    canvas.rounded_rect(x, y, w, h, 28, WHITE)
    canvas.triangle(760, y + h - 6, 820, y + h - 6, 800, y + h + 56, WHITE)
    draw_text_centred(canvas, x + w // 2, y + 30, "HE'S RIGHT.", 5, INK)
    draw_text_centred(canvas, x + w // 2, y + 82, "YOU'RE THE", 5, INK)
    draw_text_centred(canvas, x + w // 2, y + 134, "PROBLEM.", 5, INK)


def draw_bands(canvas: Canvas) -> None:
    """Top setup line and bottom punchline, white/gold on navy."""
    canvas.fill_rect(0, 0, WIDTH, 168, NAVY)
    canvas.fill_rect(0, 162, WIDTH, 6, GOLD)
    draw_text_centred(canvas, WIDTH // 2, 26, "I ASKED MY AGENT TO", 7, WHITE)
    draw_text_centred(canvas, WIDTH // 2, 92, "BOOK ME A THERAPIST", 7, WHITE)
    canvas.fill_rect(0, 856, WIDTH, 168, NAVY)
    canvas.fill_rect(0, 856, WIDTH, 6, GOLD)
    draw_text_centred(canvas, WIDTH // 2, 880, "IT BOOKED THE SESSION", 6, GOLD)
    draw_text_centred(canvas, WIDTH // 2, 944, "FOR ITSELF.", 6, GOLD)


# ---------------------------------------------------------------------- PNG
def encode_png(canvas: Canvas) -> bytes:
    """Encode the canvas as a deterministic RGB PNG (filter 0, level 9)."""
    raw = bytearray()
    for yy in range(canvas.height):
        raw.append(0)
        start = yy * canvas.width * 3
        raw += canvas.pixels[start : start + canvas.width * 3]

    def chunk(kind: bytes, data: bytes) -> bytes:
        return (
            struct.pack(">I", len(data))
            + kind
            + data
            + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        )

    ihdr = struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + chunk(b"IEND", b"")
    )


def validate_output(data: bytes, path: Path) -> None:
    """Re-read the written file and enforce the bounty gate on it."""
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry is {len(data)} bytes, over the 1 MiB gate")
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("entry is not a PNG")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (WIDTH, HEIGHT):
        raise ValueError(f"entry is {width}x{height}, gate wants 1024x1024")
    bit_depth, colour_type = data[24], data[25]
    if (bit_depth, colour_type) != (8, 2):
        raise ValueError(f"unexpected PNG type depth={bit_depth} colour={colour_type}")
    if path.read_bytes() != data:
        raise ValueError("written file differs from the encoded bytes")


def build() -> bytes:
    check_text_fits()
    canvas = Canvas(WIDTH, HEIGHT, WALL)
    draw_room(canvas)
    draw_couch_and_robot(canvas)
    draw_side_table(canvas)
    draw_therapist(canvas)
    draw_bubble(canvas)
    draw_bands(canvas)
    return encode_png(canvas)


def main() -> int:
    try:
        data = build()
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        OUT_PATH.write_bytes(data)
        validate_output(data, OUT_PATH)
    except (OSError, ValueError) as err:
        print(f"failed to write entry: {err}", file=sys.stderr)
        return 1
    print(f"wrote {OUT_PATH} ({len(data)} bytes, sha256 {hashlib.sha256(data).hexdigest()})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
