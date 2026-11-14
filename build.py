import argparse

from fontTools.ttLib import TTFont

parser = argparse.ArgumentParser()
parser.add_argument("output", help="output filename")
args = parser.parse_args()

font = TTFont()
font.importXML("KiriGo.ttx")
font.recalcTimestamp = False

with open("KiriGo.G_P_O_S_.bin", "rb") as f:
    font["GPOS"].data = f.read()

font.save(args.output, reorderTables=False)
