# SPDX-License-Identifier: GPL-3.0-or-later

# Monospaced fonts must, by definition, not vary the advance widths of individual glyphs based on
# the selected font weight. Thus, we don't really need an `HVAR` table, but variable-weight CFF2
# fonts must unfortunately contain one to be well-formed. Otherwise, FontCreator interpolates the
# advance widths between the defined one in `htmx` (for the lowest weight) and 0 (for the highest
# weight), and the Windows Font Viewer refuses to open the font.
#
# OK then, let's create a minimal `HVAR` table with just a single dummy element that applies to all
# glyphs? The `DeltaSetIndexMap` type is documented to exactly support this use case:
#
# > If a given glyph ID is greater than mapCount - 1, then the last entry is used.
#
# (https://learn.microsoft.com/en-us/typography/opentype/otspec183/hvar)
#
# Except that fontTools then refuses to build the font because some internal representation expects
# a complete `<AdvWidthMap>` covering every single glyph.
#
# But since such a complete `HVAR` would just duplicate the `GlyphOrder` table, it makes sense to
# generate it procedurally in a separate build step. At least fontTools then compresses this map
# down to a single entry when compiled…

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

TEMPLATE = """\
<?xml version="1.0" encoding="UTF-8"?>
<ttFont ttLibVersion="4.69">

  <HVAR>
    <Version value="0x00010000"/>
    <VarStore Format="1">
      <Format value="1"/>
      <VarRegionList>
        <Region>
          <VarRegionAxis>
            <StartCoord value="0.0"/>
            <PeakCoord value="1.0"/>
            <EndCoord value="1.0"/>
          </VarRegionAxis>
        </Region>
      </VarRegionList>
      <VarData>
        <NumShorts value="1"/>
        <VarRegionIndex value="0"/>
        <Item value="[0]"/>
      </VarData>
    </VarStore>
    <AdvWidthMap>
{glyph_maps}
    </AdvWidthMap>
  </HVAR>

</ttFont>
"""


def generate(glyph_order_fn: Path, hvar_fn: Path):
    tree = ET.parse(glyph_order_fn)
    root = tree.getroot()
    glyphs = [e.attrib["name"] for e in root.findall("./GlyphOrder/GlyphID")]

    glyph_maps = "\n".join(
        f'      <Map glyph="{glyph}" outer="0" inner="0"/>' for glyph in glyphs
    )

    with hvar_fn.open("w") as f:
        f.write(TEMPLATE.format(glyph_maps=glyph_maps))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(f"Usage: {sys.argv[0]} GlyphOrder.ttx H_V_A_R_.ttx")

    generate(Path(sys.argv[1]), Path(sys.argv[2]))
