#!/usr/bin/env python3
"""Vietnamese font & charmap integration for Origin HeartGold (NDS Gen IV).

Maps the 102 Vietnamese accented characters not already in charmap_en.tsv to
codes 0x0002..0x0067 (unused Hiragana/Katakana slots inside the 512-entry
variable-width table and < 0x01FF for 9-bit compressed strings), restores the
32 existing accented Latin characters (0x015F..0x019C) + 0x016F (Ð) from the
USA ROM, synthesizes 2bpp 16x16 glyphs for all 102 new slots across fonts
0, 1, 2, 4, and updates font_widths.json.
"""
from __future__ import annotations

import json
import struct
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
WORK = TOOLS.parent
sys.path.insert(0, str(TOOLS))

import msgtool as m  # noqa: E402
import textmetrics as tm  # noqa: E402

# 102 Vietnamese accented characters not in vanilla charmap_en.tsv
# Assigned to 0x0002 .. 0x0067 (102 contiguous slots in the unused Kana range)
VN_NEW_CHARS = (
    # Lowercase (51 chars): 0x0002 .. 0x0034
    "ảạăắằẳẵặấầẩẫậđẻẽẹếềểễệỉĩịỏọốồổỗộơớờởỡợủũụưứừửữựỳỷỹỵ"
    # Uppercase (51 chars): 0x0035 .. 0x0067
    "ẢẠĂẮẰẲẴẶẤẦẨẪẬĐẺẼẸẾỀỂỄỆỈĨỊỎỌỐỒỔỖỘƠỚỜỞỠỢỦŨỤƯỨỪỬỮỰỲỶỸỴ"
)

assert len(VN_NEW_CHARS) == 102
VN_CODE_MAP = {0x0002 + i: ch for i, ch in enumerate(VN_NEW_CHARS)}
VN_CHAR_TO_CODE = {ch: code for code, ch in VN_CODE_MAP.items()}

# Decomposition table: char -> (base_char, hat_or_horn, tone)
# base_char: 'a','e','i','o','u','y','d','A','E','I','O','U','Y','D'
# hat_or_horn: None | 'circumflex' | 'breve' | 'horn' | 'stroke'
# tone: None | 'acute' | 'grave' | 'hook' | 'tilde' | 'dot'
VN_SPEC = {
    # a / ă / â
    "ả": ("a", None, "hook"),
    "ạ": ("a", None, "dot"),
    "ă": ("a", "breve", None),
    "ắ": ("a", "breve", "acute"),
    "ằ": ("a", "breve", "grave"),
    "ẳ": ("a", "breve", "hook"),
    "ẵ": ("a", "breve", "tilde"),
    "ặ": ("a", "breve", "dot"),
    "ấ": ("a", "circumflex", "acute"),
    "ầ": ("a", "circumflex", "grave"),
    "ẩ": ("a", "circumflex", "hook"),
    "ẫ": ("a", "circumflex", "tilde"),
    "ậ": ("a", "circumflex", "dot"),
    "đ": ("d", "stroke", None),
    # e / ê
    "ẻ": ("e", None, "hook"),
    "ẽ": ("e", None, "tilde"),
    "ẹ": ("e", None, "dot"),
    "ế": ("e", "circumflex", "acute"),
    "ề": ("e", "circumflex", "grave"),
    "ể": ("e", "circumflex", "hook"),
    "ễ": ("e", "circumflex", "tilde"),
    "ệ": ("e", "circumflex", "dot"),
    # i
    "ỉ": ("i", None, "hook"),
    "ĩ": ("i", None, "tilde"),
    "ị": ("i", None, "dot"),
    # o / ô / ơ
    "ỏ": ("o", None, "hook"),
    "ọ": ("o", None, "dot"),
    "ố": ("o", "circumflex", "acute"),
    "ồ": ("o", "circumflex", "grave"),
    "ổ": ("o", "circumflex", "hook"),
    "ỗ": ("o", "circumflex", "tilde"),
    "ộ": ("o", "circumflex", "dot"),
    "ơ": ("o", "horn", None),
    "ớ": ("o", "horn", "acute"),
    "ờ": ("o", "horn", "grave"),
    "ở": ("o", "horn", "hook"),
    "ỡ": ("o", "horn", "tilde"),
    "ợ": ("o", "horn", "dot"),
    # u / ư
    "ủ": ("u", None, "hook"),
    "ũ": ("u", None, "tilde"),
    "ụ": ("u", None, "dot"),
    "ư": ("u", "horn", None),
    "ứ": ("u", "horn", "acute"),
    "ừ": ("u", "horn", "grave"),
    "ử": ("u", "horn", "hook"),
    "ữ": ("u", "horn", "tilde"),
    "ự": ("u", "horn", "dot"),
    # y
    "ỳ": ("y", None, "grave"),
    "ỷ": ("y", None, "hook"),
    "ỹ": ("y", None, "tilde"),
    "ỵ": ("y", None, "dot"),
    # Uppercase
    "Ả": ("A", None, "hook"),
    "Ạ": ("A", None, "dot"),
    "Ă": ("A", "breve", None),
    "Ắ": ("A", "breve", "acute"),
    "Ằ": ("A", "breve", "grave"),
    "Ẳ": ("A", "breve", "hook"),
    "Ẵ": ("A", "breve", "tilde"),
    "Ặ": ("A", "breve", "dot"),
    "Ấ": ("A", "circumflex", "acute"),
    "Ầ": ("A", "circumflex", "grave"),
    "Ẩ": ("A", "circumflex", "hook"),
    "Ẫ": ("A", "circumflex", "tilde"),
    "Ậ": ("A", "circumflex", "dot"),
    "Đ": ("D", "stroke", None),
    "Ẻ": ("E", None, "hook"),
    "Ẽ": ("E", None, "tilde"),
    "Ẹ": ("E", None, "dot"),
    "Ế": ("E", "circumflex", "acute"),
    "Ề": ("E", "circumflex", "grave"),
    "Ể": ("E", "circumflex", "hook"),
    "Ễ": ("E", "circumflex", "tilde"),
    "Ệ": ("E", "circumflex", "dot"),
    "Ỉ": ("I", None, "hook"),
    "Ĩ": ("I", None, "tilde"),
    "Ị": ("I", None, "dot"),
    "Ỏ": ("O", None, "hook"),
    "Ọ": ("O", None, "dot"),
    "Ố": ("O", "circumflex", "acute"),
    "Ồ": ("O", "circumflex", "grave"),
    "Ổ": ("O", "circumflex", "hook"),
    "Ỗ": ("O", "circumflex", "tilde"),
    "Ộ": ("O", "circumflex", "dot"),
    "Ơ": ("O", "horn", None),
    "Ớ": ("O", "horn", "acute"),
    "Ờ": ("O", "horn", "grave"),
    "Ở": ("O", "horn", "hook"),
    "Ỡ": ("O", "horn", "tilde"),
    "Ợ": ("O", "horn", "dot"),
    "Ủ": ("U", None, "hook"),
    "Ũ": ("U", None, "tilde"),
    "Ụ": ("U", None, "dot"),
    "Ư": ("U", "horn", None),
    "Ứ": ("U", "horn", "acute"),
    "Ừ": ("U", "horn", "grave"),
    "Ử": ("U", "horn", "hook"),
    "Ữ": ("U", "horn", "tilde"),
    "Ự": ("U", "horn", "dot"),
    "Ỳ": ("Y", None, "grave"),
    "Ỷ": ("Y", None, "hook"),
    "Ỹ": ("Y", None, "tilde"),
    "Ỵ": ("Y", None, "dot"),
}

BASE_CODES = {
    "a": 0x0145, "d": 0x0148, "e": 0x0149, "i": 0x014D, "o": 0x0153, "u": 0x0159, "y": 0x015D,
    "A": 0x012B, "D": 0x012E, "E": 0x012F, "I": 0x0133, "O": 0x0139, "U": 0x013F, "Y": 0x0143,
}


def encode_glyph_2bpp(pix: list[list[int]], tw: int = 2, th: int = 2) -> bytes:
    """Inverse of msgtool.render_glyph: pack 16x16 pixel grid (values 0..3) into 64-byte 2bpp tile data."""
    out = bytearray(16 * tw * th)
    for t in range(tw * th):
        tx, ty = t % tw, t // tw
        for y in range(8):
            for x in range(8):
                v = pix[ty * 8 + y][tx * 8 + 7 - x] & 3
                idx = t * 16 + y * 2 + x // 4
                out[idx] |= v << ((x % 4) * 2)
    return bytes(out)


def _add_ink_with_shadow(pix: list[list[int]], points: list[tuple[int, int]], font_id: int):
    """Draw foreground pixels (1) and appropriate shadow pixels (2) for the given font style."""
    ink_set = set(points)
    for x, y in points:
        if 0 <= y < 16 and 0 <= x < 16:
            pix[y][x] = 1
    for x, y in points:
        if font_id in (0, 1):
            # Drop shadow at right, bottom, bottom-right
            shadows = [(x + 1, y), (x, y + 1), (x + 1, y + 1)]
        elif font_id == 2:
            # Left/top shadow
            shadows = [(x - 1, y), (x, y - 1)]
        else:
            # Font 4: outline shadow
            shadows = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
        for sx, sy in shadows:
            if 0 <= sy < 16 and 0 <= sx < 16 and (sx, sy) not in ink_set and pix[sy][sx] in (0, 3):
                pix[sy][sx] = 2


def _grid_from_rows(rows: list[str], default_val: int, w: int) -> list[list[int]]:
    ch_map = {" ": 0, "#": 1, "+": 2, ".": 3}
    pix = [[default_val if x < w else 0 for x in range(16)] for _ in range(16)]
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            pix[y][x] = ch_map[c]
    return pix


def _build_capital_d_stroke(font_id: int) -> tuple[bytes, int]:
    """Build a crisp Vietnamese uppercase Đ with a left-protruding crossbar and smooth unclipped corners."""
    if font_id in (0, 1):
        pix = _grid_from_rows([
            ".......",
            ".......",
            ".......",
            ".####+.",
            ".#++##+",
            ".#+..#+",
            ".#+..#+",
            "####.#+",
            "+###.#+",
            ".#+..#+",
            ".#+.##+",
            ".####++",
            ".+++++.",
            ".......",
            ".......",
            ".......",
        ], 3, 7)
        return encode_glyph_2bpp(pix), 7
    elif font_id == 2:
        pix = _grid_from_rows([
            "       ",
            "       ",
            "       ",
            "...... ",
            ".+++++.",
            ".+####+",
            ".+# .##",
            "++#..+#",
            "+###.+#",
            ".+# .+#",
            ".+#..+#",
            ".+#++##",
            ".+####+",
            "       ",
            "       ",
            "       ",
        ], 0, 7)
        return encode_glyph_2bpp(pix), 7
    else:
        # Font 4 (outline font)
        pix = _grid_from_rows([
            "        ",
            "        ",
            "        ",
            " +++++  ",
            "++####+ ",
            "+#++##++",
            "+#+ +##+",
            "+++++##+",
            "+####+#+",
            "+++++##+",
            "+#+ +##+",
            "+#++##++",
            "++####+ ",
            " +++++  ",
            "        ",
            "        ",
        ], 0, 8)
        return encode_glyph_2bpp(pix), 8


def _compact_uppercase(pix: list[list[int]], base_char: str, font_id: int) -> list[list[int]]:
    """Compact uppercase A, E, O, I, U, Y to 8px tall (y=4..11 in Font 0/1, y=5..12 in Font 2, y=4..12 in Font 4)
    so stacked circumflex/breve + tone marks or hook marks have a clean shadow separator row above the letter."""
    out = [row[:] for row in pix]
    bg = 3 if font_id in (0, 1) else 0
    w_lim = max((x + 1 for y in range(16) for x in range(16) if pix[y][x] != 0), default=6)
    for y in range(16):
        out[y] = [bg if x < w_lim and font_id in (0, 1) else 0 for x in range(16)]

    ch_map = {" ": 0, "#": 1, "+": 2, ".": 3}
    if font_id in (0, 1):
        if base_char == "A":
            rows = [
                ".###+.",
                "#+++#+",
                "#+..#+",
                "#+..#+",
                "#####+",
                "#+++#+",
                "#+..#+",
                "#+..#+",
                "++..++",
            ]
        elif base_char == "E":
            rows = [
                "#####+",
                "#+++++",
                "#+....",
                "#####+",
                "#+++++",
                "#+....",
                "#+....",
                "#####+",
                "++++++",
            ]
        elif base_char == "I":
            rows = [
                ".###+.",
                ".+#++.",
                "..#+..",
                "..#+..",
                "..#+..",
                "..#+..",
                "..#+..",
                ".###+.",
                ".++++.",
            ]
        elif base_char == "U":
            rows = [
                "#+..#+",
                "#+..#+",
                "#+..#+",
                "#+..#+",
                "#+..#+",
                "#+..#+",
                "#+..#+",
                "+###++",
                ".++++.",
            ]
        elif base_char == "Y":
            rows = [
                "#+..#+",
                "#+..#+",
                "#+..#+",
                "+#+#+.",
                ".+#++.",
                "..#+..",
                "..#+..",
                "..#+..",
                "..++..",
            ]
        else:  # O
            rows = [
                ".###+.",
                "#++##+",
                "#+..#+",
                "#+..#+",
                "#+..#+",
                "#+..#+",
                "#+.##+",
                ".###++",
                ".++++.",
            ]
        for dy, r in enumerate(rows):
            for x, c in enumerate(r):
                out[4 + dy][x] = ch_map[c]
    elif font_id == 2:
        if base_char == "A":
            rows = [
                " .++++.",
                ".+####+",
                ".+#  ##",
                ".+#++##",
                ".+#####",
                ".+# .+#",
                ".+# .+#",
                ".+# .+#",
            ]
        elif base_char == "E":
            rows = [
                ".++++++",
                ".+#####",
                ".+#++++",
                ".+####+",
                ".+#....",
                ".+#++++",
                ".+#####",
                "       ",
            ]
        else:  # O
            rows = [
                " .++++.",
                ".+####+",
                ".+# .##",
                ".+# .+#",
                ".+# .+#",
                ".+#..+#",
                ".+#++##",
                " .+### ",
            ]
        for dy, r in enumerate(rows):
            for x, c in enumerate(r):
                out[5 + dy][x] = ch_map[c]
    else:  # Font 4
        if base_char == "A":
            rows = [
                " +++++ ",
                "++###++",
                "+#+++#+",
                "+#+ +#+",
                "+#####+",
                "+#+++#+",
                "+#+ +#+",
                "+#+ +#+",
                "+++ +++",
            ]
        elif base_char == "E":
            rows = [
                "+++++++",
                "+#####+",
                "+#+++++",
                "+#####+",
                "+#+++++",
                "+#+    ",
                "+#+++++",
                "+#####+",
                "+++++++",
            ]
        else:  # O
            rows = [
                " +++++ ",
                "++###++",
                "+#+++#+",
                "+#+ +#+",
                "+#+ +#+",
                "+#+ +#+",
                "+#+++#+",
                "++###++",
                " +++++ ",
            ]
        for dy, r in enumerate(rows):
            for x, c in enumerate(r):
                out[4 + dy][x] = ch_map[c]
    return out


def build_vn_glyph(us_font: bytes, font_id: int, ch: str) -> tuple[bytes, int]:
    """Synthesize 16x16 2bpp glyph bytes and advance width for Vietnamese character `ch`."""
    if ch == "Đ":
        return _build_capital_d_stroke(font_id)

    base_char, mod, tone = VN_SPEC[ch]
    is_upper = base_char.isupper()
    stacked_top = mod in ("circumflex", "breve") and tone in ("acute", "grave", "hook", "tilde")

    if base_char == "i" and (mod is not None or tone in ("acute", "grave", "hook", "tilde")):
        pix, w = m.render_glyph(us_font, 0x018C)
        bg = 3 if font_id in (0, 1) else 0
        for y in range(6):
            for x in range(16):
                if pix[y][x] in (1, 2):
                    pix[y][x] = bg if font_id in (0, 1) and x < w else 0
    else:
        pix, w = m.render_glyph(us_font, BASE_CODES[base_char])

    if is_upper and (stacked_top or (mod is None and tone in ("hook", "acute", "grave", "tilde"))) and font_id in (0, 1):
        pix = _compact_uppercase(pix, base_char, font_id)
    elif is_upper and stacked_top and font_id == 4:
        pix = _compact_uppercase(pix, base_char, font_id)

    if font_id in (0, 1):
        for y in range(16):
            for x in range(w):
                if pix[y][x] == 0:
                    pix[y][x] = 3

    dx = 1 if font_id in (2, 4) else 0
    if base_char in ("i", "I"):
        cx = 1 + dx
    else:
        cx = 2 + dx

    ink_points: list[tuple[int, int]] = []

    # 1. Stroke on lowercase đ
    if mod == "stroke" and base_char == "d":
        ink_points.extend([(1 + dx, 4), (2 + dx, 4), (3 + dx, 4), (4 + dx, 4)])

    # 2. Horn on ơ, ư, Ơ, Ư
    if mod == "horn":
        if is_upper:
            hx = 4 + dx
            ink_points.extend([(hx + 1, 2), (hx + 1, 3), (hx, 3)])
            w = max(w, 6 + dx)
        else:
            hx = 4 + dx
            ink_points.extend([(hx + 1, 4), (hx + 1, 5), (hx, 5)])
            w = max(w, 6 + dx)

    # 3. Circumflex (^) or Breve (˘)
    if mod in ("circumflex", "breve"):
        if is_upper:
            hy = 1
        else:
            hy = 3
        if mod == "circumflex":
            ink_points.extend([(cx, hy), (cx - 1, hy + 1), (cx + 1, hy + 1)])
        else:
            ink_points.extend([(cx - 1, hy), (cx + 1, hy), (cx, hy + 1)])

    # 4. Tone marks
    if tone == "dot":
        if base_char == "y":
            ink_points.append((1 + dx, 14))
        else:
            ink_points.append((cx, 13))
    elif tone in ("acute", "grave", "hook", "tilde"):
        if stacked_top:
            ty = 0
            if is_upper:
                if tone == "acute":
                    ink_points.extend([(cx + 2, ty), (cx + 3, ty)])
                elif tone == "grave":
                    ink_points.extend([(cx - 2, ty), (cx - 1, ty)])
                elif tone == "hook":
                    ink_points.extend([(cx + 2, ty), (cx + 3, ty), (cx + 2, ty + 1)])
                elif tone == "tilde":
                    ink_points.extend([(cx - 1, ty), (cx + 1, ty), (cx + 2, ty)])
            else:
                if tone == "acute":
                    ink_points.extend([(cx + 1, ty), (cx + 2, ty), (cx + 1, ty + 1)])
                elif tone == "grave":
                    ink_points.extend([(cx - 2, ty), (cx - 1, ty), (cx - 1, ty + 1)])
                elif tone == "hook":
                    ink_points.extend([(cx, ty), (cx + 1, ty), (cx + 1, ty + 1)])
                elif tone == "tilde":
                    ink_points.extend([(cx - 1, ty + 1), (cx, ty), (cx + 1, ty + 1), (cx + 2, ty)])
        else:
            ty = 0 if is_upper else 2
            if tone == "acute":
                ink_points.extend([(cx + 1, ty), (cx + 2, ty), (cx, ty + 1)] if is_upper else [(cx + 1, ty), (cx, ty + 1)])
            elif tone == "grave":
                ink_points.extend([(cx - 1, ty), (cx, ty), (cx + 1, ty + 1)] if is_upper else [(cx - 1, ty), (cx, ty + 1)])
            elif tone == "hook":
                if is_upper:
                    ink_points.extend([(cx, ty), (cx + 1, ty), (cx + 1, ty + 1), (cx, ty + 2)])
                else:
                    ink_points.extend([(cx, ty), (cx + 1, ty + 1), (cx, ty + 2)])
            elif tone == "tilde":
                ink_points.extend([(cx - 1, ty + 1), (cx, ty), (cx + 1, ty + 1), (cx + 2, ty)])

    _add_ink_with_shadow(pix, ink_points, font_id)
    return encode_glyph_2bpp(pix), w


def update_charmaps():
    """Write the 102 Vietnamese codes (0x0002..0x0067) into charmap_en.tsv and charmap_zh_xzonn_gen4.tsv."""
    for path in (TOOLS / "charmap_en.tsv", TOOLS / "charmaps" / "charmap_zh_xzonn_gen4.tsv"):
        lines = path.read_text(encoding="utf-8").splitlines()
        out = []
        for line in lines:
            if line and not line.startswith("#") and "\t" in line:
                code_str = line.split("\t")[0]
                if len(code_str) == 4:
                    try:
                        code = int(code_str, 16)
                        if code in VN_CODE_MAP:
                            out.append(f"{code:04X}\t{VN_CODE_MAP[code]}")
                            continue
                    except ValueError:
                        pass
            out.append(line)
        path.write_text("\n".join(out) + "\n", encoding="utf-8")


def _patch_yes_no_narc(rom):
    """Replace the touch-screen YES / NO 4bpp graphics in a/1/5/2 member 1 with CÓ / KHÔNG."""
    import ndspy.lz10

    co_ink = [
        "................................",
        ".................##.............",
        "................##..............",
        "................................",
        "..........####..#####...........",
        ".........##..#.##...##..........",
        ".........#.....#.....#..........",
        ".........#.....#.....#..........",
        ".........#.....#.....#..........",
        ".........#.....#.....#..........",
        ".........#.....#.....#..........",
        ".........##..#.##...##..........",
        "..........####..#####...........",
        "................................",
        "................................",
        "................................",
    ]

    khong_ink = [
        "................................",
        "................##..............",
        "...............#..#.............",
        "................................",
        ".#...#.#..#...####..#...#..####.",
        ".#..#..#..#..##..##.##..#.##..#.",
        ".#.#...#..#..#....#.##..#.#.....",
        ".##....####..#....#.#.#.#.#.....",
        ".##....####..#....#.#.#.#.#.###.",
        ".#.#...#..#..#....#.#..##.#...#.",
        ".#..#..#..#..#....#.#..##.#...#.",
        ".#...#.#..#..##..##.#...#.##..#.",
        ".#...#.#..#...####..#...#..####.",
        "................................",
        "................................",
        "................................",
    ]

    def build_box(rows: list[str], selected: bool) -> list[list[int]]:
        bg = [2] * 8 + ([9] * 2 + [3] * 6 if selected else [3] * 2 + [4] * 6)
        ink = [[1 if rows[y][x] == "#" else 0 for x in range(32)] for y in range(16)]
        out = [[bg[y] for _ in range(32)] for y in range(16)]
        for y in range(16):
            for x in range(32):
                if ink[y][x]:
                    out[y][x] = 2
                else:
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            ny, nx = y + dy, x + dx
                            if 0 <= ny < 16 and 0 <= nx < 32 and ink[ny][nx]:
                                out[y][x] = 0xE
                                break
                        if out[y][x] == 0xE:
                            break
        return out

    def write_box_tiles(buf: bytearray, top_tids: list[int], bot_tids: list[int], box: list[list[int]]):
        for ti in range(4):
            for row_grp, tid in ((0, top_tids[ti]), (8, bot_tids[ti])):
                off = 48 + tid * 32
                for y in range(8):
                    for x in range(4):
                        p0 = box[row_grp + y][ti * 8 + x * 2] & 0xF
                        p1 = box[row_grp + y][ti * 8 + x * 2 + 1] & 0xF
                        buf[off + y * 4 + x] = p0 | (p1 << 4)

    narc = m.Narc.parse(m.get_file(rom, "a/1/5/2"))
    ncgr = bytearray(ndspy.lz10.decompress(narc.files[1]))
    write_box_tiles(ncgr, [7, 8, 9, 10], [22, 23, 24, 25], build_box(co_ink, False))
    write_box_tiles(ncgr, [37, 38, 39, 40], [52, 53, 54, 55], build_box(co_ink, True))
    write_box_tiles(ncgr, [11, 12, 13, 14], [26, 27, 28, 29], build_box(khong_ink, False))
    write_box_tiles(ncgr, [41, 42, 43, 44], [56, 57, 58, 59], build_box(khong_ink, True))
    files = list(narc.files)
    files[1] = ndspy.lz10.compress(bytes(ncgr))
    m.set_file(
        rom,
        "a/1/5/2",
        m.Narc(files, narc.btnf, narc.pad_byte, narc.pad_last, narc.bom_ver, narc.size_quirks).build(),
    )


def patch_rom_fonts(rom_path: Path, us_rom_path: Path):
    """Inject all 102 new Vietnamese glyphs + restore all US accented Latin glyphs (0x015F..0x01A2, 0x01AF, 0x01B4, 0x01B5) into `rom_path`."""
    rom = m.load_rom(str(rom_path))
    us_rom = m.load_rom(str(us_rom_path))
    narc = m.Narc.parse(m.get_file(rom, m.FONT_NARC_PATH))
    us_narc = m.Narc.parse(m.get_file(us_rom, m.FONT_NARC_PATH))
    files = list(narc.files)

    # Restore US accented range 0x015F..0x01A2 + ellipsis/quotes
    us_restore_codes = list(range(0x015F, 0x01A3)) + [0x01AF, 0x01B4, 0x01B5]

    for fi in (0, 1, 2, 4):
        d = bytearray(files[fi])
        u = bytes(us_narc.files[fi])
        hs, wo, cnt, mw, mh, tw, th = struct.unpack_from("<IIIBBBB", d, 0)
        uhs, uwo, ucnt, _, _, utw, uth = struct.unpack_from("<IIIBBBB", u, 0)
        gsz = 16 * tw * th
        assert gsz == 16 * utw * uth

        # 1. Restore US accented Latin glyphs + widths
        for c in us_restore_codes:
            if c <= cnt and c <= ucnt:
                d[hs + (c - 1) * gsz : hs + c * gsz] = u[uhs + (c - 1) * gsz : uhs + c * gsz]
                d[wo + c - 1] = u[uwo + c - 1]

        # 2. Synthesize & write the 102 Vietnamese glyphs (0x0002..0x0067) + 0x016F (Ð)
        for c, ch in VN_CODE_MAP.items():
            g_bytes, w = build_vn_glyph(u, fi, ch)
            d[hs + (c - 1) * gsz : hs + c * gsz] = g_bytes
            d[wo + c - 1] = w
        g_d, w_d = _build_capital_d_stroke(fi)
        d[hs + (0x016F - 1) * gsz : hs + 0x016F * gsz] = g_d
        d[wo + 0x016F - 1] = w_d

        files[fi] = bytes(d)

    new_font_narc = m.Narc(files, narc.btnf, narc.pad_byte, narc.pad_last, narc.bom_ver, narc.size_quirks).build()
    m.set_file(rom, m.FONT_NARC_PATH, new_font_narc)
    _patch_yes_no_narc(rom)
    rom.saveToFile(str(rom_path))


def update_font_widths(rom_path: Path):
    """Update font_widths.json so both vanilla_us and hack_v4 include the Vietnamese character widths."""
    res = tm.build_widths(str(rom_path), str(rom_path))
    tm.WIDTHS_PATH.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    rom_p = WORK / "rom" / "origin_hg_v4.0.3_en_rc8.nds"
    vi_p = WORK / "rom" / "origin_hg_v4.0.3_vi_test.nds"
    us_p = WORK / "rom" / "Pokemon - HeartGold Version (USA).nds"
    print("1. Updating charmap_en.tsv and charmap_zh_xzonn_gen4.tsv with 102 Vietnamese codes (0x0002..0x0067)...")
    update_charmaps()
    print("2. Patching fonts 0, 1, 2, 4 in", rom_p, "...")
    patch_rom_fonts(rom_p, us_p)
    if vi_p.exists():
        print("2b. Patching fonts 0, 1, 2, 4 in", vi_p, "...")
        patch_rom_fonts(vi_p, us_p)
    print("3. Regenerating font_widths.json...")
    update_font_widths(rom_p)
    print("Done!")
