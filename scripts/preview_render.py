# SPDX-License-Identifier: GPL-3.0-or-later

import sys
import xml.etree.ElementTree as ET
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import NamedTuple

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._f_v_a_r import NamedInstance


class Row(NamedTuple):
    num: int
    chars: str | Sequence[str]


@dataclass
class Font:
    font: TTFont
    upm: int
    descent: int
    location: NamedInstance

    def at_size(self, size: float):
        return FontSize(self, size)


@dataclass
class FontSize:
    font: Font
    size: float
    descent: float

    def __init__(self, font: Font, size: float):
        self.font = font
        self.size = size
        self.descent = self.scale(font.descent)

    def scale(self, v: float):
        return (v * self.size) / self.font.upm


COLUMN_COUNT = 33  # ½ the number of Cyrillic glyphs
MINOR_GRID_INTERVAL = 500
ROWS = [
    Row(
        1,
        "、。，．・：；？！゛゜´｀¨＾￣＿ヽヾゝゞ〃仝々〆〇ー―‐／＼～∥｜…‥‘’“”（）〔〕［］｛｝〈〉《》「」『』【】＋－±×÷＝≠＜＞≦≧∞∴♂♀°′″℃￥＄￠￡％＃＆＊＠§☆★○●◎◇",
    ),
    Row(2, ["◆□■△▲▽▼※〒→←↑↓〓∈∋⊆⊇⊂⊃∪∩∧∨￢⇒⇔", "∀∃∠⊥⌒∂∇≡≒≪≫√∽∝∵∫∬Å‰♯♭♪†‡¶◯"]),
    Row(
        3,
        [
            "ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺ０１２３４",
            "ａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ５６７８９",
        ],
    ),
    Row(
        4,
        "ぁあぃいぅうぇえぉおかがきぎくぐけげこごさざしじすずせぜそぞただちぢっつづてでとどなにぬねのはばぱひびぴふぶぷへべぺほぼぽまみむめもゃやゅゆょよらりるれろゎわゐゑをん",
    ),
    Row(
        5,
        "ァアィイゥウェエォオカガキギクグケゲコゴサザシジスズセゼソゾタダチヂッツヅテデトドナニヌネノハバパヒビピフブプヘベペホボポマミムメモャヤュユョヨラリルレロヮワヰヱヲンヴヵヶ",
    ),
    Row(6, ["ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ", "αβγδεζηθικλμνξοπρστυφχψω"]),
    Row(7, "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯабвгдеёжзийклмнопрстуфхцчшщъыьэюя"),
    Row(8, "─│┌┐┘└├┬┤┴┼━┃┏┓┛┗┣┳┫┻╋┠┯┨┷┿┝┰┥┸╂"),
    Row(
        9,
        [
            "ABCDEFGHIJKLMNOPQRSTUVWXYZ!\"#$%&'()*+,-./0123456789:;<=>?@[\\]^_`",
            "abcdefghijklmnopqrstuvwxyz{|}~",
        ],
    ),
    Row(10, ["｡｢｣､･ｦｧｨｩｪｫｬｭｮｯｰｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉﾊﾋﾌﾍﾎﾏﾐﾑﾒﾓﾔﾕﾖﾗﾘﾙﾚﾛﾜﾝﾞﾟ"]),
    Row(
        12,
        "─━│┃┄┅┆┇┈┉┊┋┌┍┎┏┐┑┒┓└┕┖┗┘┙┚┛├┝┞┟┠┡┢┣┤┥┦┧┨┩┪┫┬┭┮┯┰┱┲┳┴┵┶┷┸┹┺┻┼┽┾┿╀╁╂╃╄╅╆╇╈╉╊╋",
    ),
    Row(
        13,
        "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩ㍉㌔㌢㍍㌘㌧㌃㌶㍑㍗㌍㌦㌣㌫㍊㌻㎜㎝㎞㎎㎏㏄㎡㍻〝〟№㏍℡㊤㊥㊦㊧㊨㈱㈲㈹㍾㍽㍼≒≡∫∮∑√⊥∠∟⊿∵∩∪",
    ),
    Row(
        16,
        "亜啞娃阿哀愛挨姶逢葵茜穐悪握渥旭葦芦鰺梓圧斡扱宛姐虻飴絢綾鮎或粟袷安庵按暗案闇鞍杏以伊位依偉囲夷委威尉惟意慰易椅為畏異移維緯胃萎衣謂違遺医井亥域育郁磯一壱溢逸稲茨芋鰯允印咽員因姻引飲淫胤蔭",
    ),
]


def row_chunks(row: Row):
    if not isinstance(row.chars, str):
        return list(row.chars)
    return [
        row.chars[index : index + COLUMN_COUNT]
        for index in range(0, len(row.chars), COLUMN_COUNT)
    ]


SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)


def element(parent: ET.Element, name: str, **attributes):
    return ET.SubElement(
        parent,
        f"{{{SVG_NS}}}{name}",
        {key.replace("_", "-"): str(value) for key, value in attributes.items()},
    )


def font_glyph_names(font: Font, text: str):
    cmap = font.font.getBestCmap()
    if not cmap:
        raise ValueError("no usable cmap")
    glyph_names: list[str] = []

    for char in text:
        glyph_name = cmap.get(ord(char))
        if glyph_name is None:
            raise ValueError(f"Font has no glyph for {char!r} (U+{ord(char):04X})")
        glyph_names.append(glyph_name)

    return glyph_names


def text_advance(font: Font, text: str):
    metrics = font.font["hmtx"].metrics
    return sum(metrics[glyph_name][0] for glyph_name in font_glyph_names(font, text))


def text_ascent(font: Font, text: str):
    glyph_set = font.font.getGlyphSet(location=font.location.coordinates)
    ascent: int | None = None

    for glyph_name in font_glyph_names(font, text):
        pen = BoundsPen(glyph_set)
        glyph_set[glyph_name].draw(pen)
        if pen.bounds is None:
            continue
        glyph_ascent = pen.bounds[3]
        ascent = max(ascent, glyph_ascent) if ascent is not None else glyph_ascent

    if ascent is None:
        raise ValueError(f"Text has no visible glyphs: {text!r}")

    return ascent


def add_font_glyphs(parent: ET.Element, font: Font, text: str):
    glyph_set = font.font.getGlyphSet(location=font.location.coordinates)
    metrics = font.font["hmtx"].metrics
    cursor = 0

    for char, glyph_name in zip(text, font_glyph_names(font, text)):
        pen = SVGPathPen(glyph_set)
        glyph_set[glyph_name].draw(pen)
        path = pen.getCommands()
        if path:
            e = element(parent, "path", d=path, transform=f"translate({cursor})")
            element(e, "title", text=char)
        cursor += metrics[glyph_name][0]


def add_font_text(
    svg: ET.Element,
    font: Font,
    text: str,
    left: float,
    baseline: float,
    size: float,
    max_width: float,
):
    glyph_names = font_glyph_names(font, text)
    metrics = font.font["hmtx"].metrics
    advance = sum(metrics[name][0] for name in glyph_names)
    scale = min(size / font.upm, max_width / advance if advance else size / font.upm)
    group = element(
        svg,
        "g",
        transform=f"translate({left} {baseline}) scale({scale} {-scale})",
    )
    add_font_glyphs(group, font, text)


def render(svg_fn: Path, font: Font):
    name_table = font.font["name"]

    family_names = [r.toUnicode() for r in name_table.names if r.nameID == 16]
    if len(family_names) == 0:
        raise TypeError("no usable family name")

    title_size = font.at_size(36)
    body_size = font.at_size(20)
    grid_line_height = body_size.size + body_size.descent

    row_lines = [(f"{row.num:02}区", row_chunks(row)) for row in ROWS]
    label_width = max(text_advance(font, label) for label, _ in row_lines)
    separator_x = body_size.scale(label_width) + 8
    glyphs_left = separator_x + 8
    glyphs_width = max(
        text_advance(font, line) for _, lines in row_lines for line in lines
    )
    glyphs_right = glyphs_left + body_size.scale(glyphs_width)

    # SVG structure
    svg = ET.Element(f"{{{SVG_NS}}}svg")
    style = element(svg, "style")
    style.text = """
rect { fill: white; }
path { fill: black; }
line { stroke: #888; stroke-width: 1.5; }
#border line { stroke: #fbb; stroke-width: 3; }
#border #h line:nth-child(2n) { stroke: #fdd; }

@media (prefers-color-scheme: dark) {
    rect { fill: black; }
    path { fill: white; }
    #border line { stroke: #400; }
    #border #h line:nth-child(2n) { stroke: #200; }
}"""
    grid_lines = element(svg, "g", id="border")
    grid_lines_v = element(grid_lines, "g")
    grid_lines_h = element(grid_lines, "g", id="h")

    # Names and weight
    y = 0
    for i, name in enumerate(family_names):
        y += title_size.scale(text_ascent(font, name))
        add_font_text(svg, font, name, 0, y, title_size.size, glyphs_right)
        if i == 0:
            subfamily = name_table.getDebugName(font.location.subfamilyNameID)
            weight_str = f"{subfamily} ({int(font.location.coordinates['wght'])})"
            w = body_size.scale(text_advance(font, weight_str))
            left = glyphs_right - w
            add_font_text(svg, font, weight_str, left, y, body_size.size, glyphs_right)

        y += title_size.descent
    y += title_size.descent

    # Grid
    grid_top = y
    body_scale = body_size.scale(1)
    grid_group = element(svg, "g", transform=f"scale({body_scale} {-body_scale})")
    for row_index, (label, lines) in enumerate(row_lines):
        for index, line in enumerate(lines):
            if index == 0:
                ku_top = y
                ku_bottom = y + ((len(lines) + 1) * grid_line_height)
                ku_baseline = ku_top + ((ku_bottom - ku_top) / 2)
                label_group = element(
                    grid_group,
                    "g",
                    transform=f"translate(0 {-ku_baseline / body_scale:.2f})",
                )
                add_font_glyphs(label_group, font, label)

            y += grid_line_height
            line_group = element(
                grid_group,
                "g",
                transform=f"translate({glyphs_left / body_scale} {-y / body_scale:.2f})",
            )
            add_font_glyphs(line_group, font, line)
            element(
                grid_lines_v,
                "line",
                x1=glyphs_left,
                y1=f"{y:.2f}",
                x2=glyphs_right,
                y2=f"{y:.2f}",
            )

        if row_index < len(row_lines) - 1:
            y += body_size.descent + 2
            element(
                svg,
                "line",
                x1=0,
                y1=f"{y:.2f}",
                x2=glyphs_right,
                y2=f"{y:.2f}",
            )

    # Horizontal lines
    y += body_size.descent
    for advance in range(0, glyphs_width, MINOR_GRID_INTERVAL):
        x = glyphs_left + body_size.scale(advance)
        element(grid_lines_h, "line", x1=x, y1=f"{grid_top:.2f}", x2=x, y2=f"{y:.2f}")

    # Vertical line between 区 label and text
    element(
        svg,
        "line",
        x1=separator_x,
        y1=f"{grid_top:.2f}",
        x2=separator_x,
        y2=f"{y:.2f}",
    )

    svg.set("viewBox", f"0 0 {glyphs_right} {y:.2f}")

    ET.indent(svg, space="\t")
    with svg_fn.open("wb") as f:
        ET.ElementTree(svg).write(f, encoding="utf-8", xml_declaration=True)
        f.write(b"\n")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(f"Usage: {sys.argv[0]} font.otf fvar_id output.svg")

    font = TTFont(Path(sys.argv[1]))
    try:
        upm = getattr(font["head"], "unitsPerEm", None)
        if not isinstance(upm, int) or upm <= 0:
            raise ValueError("no valid unitsPerEm value")

        descent = getattr(font["hhea"], "descent", None)
        if not isinstance(descent, int):
            raise TypeError("no valid descent value")

        location = font["fvar"].instances[int(sys.argv[2])]

        render(Path(sys.argv[3]), Font(font, upm, -descent, location))
    finally:
        font.close()
