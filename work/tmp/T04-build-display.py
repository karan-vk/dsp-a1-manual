#!/usr/bin/env python3
# T04: builds data/manual/display.json (FL tube V901 display data, pdfPages 23-24).
# Every value below was read from the page images (work/pages/full/p-23.png, p-24.png), not from OCR.
import json, os, collections
ROOT = '/Users/karan-vijayakumar/Downloads/dsp-a1'
OUT = os.path.join(ROOT, 'data/manual/display.json')
P23 = {"pdfPage": 23, "manualPage": 21}
P24 = {"pdfPage": 24, "manualPage": 22}
P58 = {"pdfPage": 58, "manualPage": 70}
P74 = {"pdfPage": 74, "manualPage": 86}
def src(base, bbox=None):
    d = dict(base)
    if bbox: d["bbox"] = [int(round(v)) for v in bbox]
    return d

# ---------------------------------------------------------------- PIN CONNECTION (p24), 7 blocks x 20 rows
pin_conn_text = """
F1 F1 F1 NP NP P26B P27B P28B P29B IC NP Fd Fd NP IC P30B P31B P32B P33B P34B
P35B P25B P24B P23B P22B P21B P20B P19B P18B P17B P16B 1GB 2GB 3GB 4GB 5GB 6GB 7GB 8GB 9GB
10GB 11GB 12GB 13GB 14GB 15GB 16GB P15B P14B P13B P12B P11B P10B P9B P8B NP P7B P6B NP P5B
P4B P3B P2B P1B NP NP F2 F2 F2 F2 F2 F2 NP NP P25A P24A P23A P22A P21A NP
P20A P19A NP P18A P17A P16A P15A P14A P13A P12A P11A P10A P9A P8A P7A P6A P5A P4A P3A P2A
P1A P26A P27A P28A P29A P30A P31A P32A P33A P34A P35A 16GA 15GA 14GA 13GA 12GA 11GA 10GA 9GA 8GA
7GA 6GA 5GA IC NP Fd Fd NP IC 4GA 3GA 2GA 1GA NP NP F1 F1 F1
""".split()
assert len(pin_conn_text) == 138, len(pin_conn_text)
BLOCK_X = [333, 615, 897, 1180, 1460, 1743, 2025, 2307]   # vertical rules of the 7 "Pin No. | Connection" blocks
ROW0_Y, ROW_H = 519, 50                                     # first data row top, row pitch (header row is 471-519)

def classify(c):
    if c in ('F1', 'F2'): return 'filament'
    if c == 'NP': return 'noPin'
    if c == 'IC': return 'internalConnection'
    if c == 'Fd': return 'undefinedFd'
    if c.endswith('GA') or c.endswith('GB'): return 'grid'
    if c.startswith('P'): return 'anode'
    raise ValueError(c)

pinConnection = []
for i, c in enumerate(pin_conn_text):
    pin = i + 1
    blk, row = divmod(i, 20)
    e = {"pin": pin, "connection": c, "type": classify(c),
         "edge": "lower" if pin <= 69 else "upper",
         "src": src(P24, [BLOCK_X[blk], ROW0_Y + ROW_H * row, BLOCK_X[blk + 1] - BLOCK_X[blk], ROW_H])}
    if e["type"] in ('grid', 'anode'):
        e["row"] = "A (upper character row + icons)" if c.endswith('A') else "B (lower character row)"
    pinConnection.append(e)
pin_of = collections.defaultdict(list)
for e in pinConnection: pin_of[e["connection"]].append(e["pin"])

# ---------------------------------------------------------------- ANODE CONNECTION (p24)
icons16GA = {
    14: ("dts (left)",  "left-hand 'dts' logo in the icon block at the left end of the display"),
    15: ("dts (right)", "right-hand 'dts' logo in the icon block at the left end of the display"),
    16: ("▷ (PHONO)",   "pointer ▷ beside the input name PHONO"),
    17: ("▷ (CD)",      "pointer ▷ beside the input name CD"),
    18: ("▷ (TUNER)",   "pointer ▷ beside the input name TUNER"),
    19: ("▷ (MD/TAPE1)", "pointer ▷ beside the input name MD/TAPE 1"),
    20: ("▷ (LD)",      "pointer ▷ beside the input name LD"),
    21: ("◁ (TV/DBS)",  "pointer ◁ beside the input name TV/DBS"),
    22: ("◁ (VCR 1)",   "pointer ◁ beside the input name VCR 1"),
    23: ("◁ (VCR 2)",   "pointer ◁ beside the input name VCR 2"),
    24: ("◁ (DVD/VCR3)", "pointer ◁ beside the input name DVD/VCR 3"),
    25: ("◁ (V-AUX)",   "pointer ◁ beside the input name V-AUX"),
    26: ("S1",          "segment S1: all ten input names at once (TV/DBS, VCR 1, VCR 2, DVD/VCR 3, V-AUX, LD, MD/TAPE 1, TUNER, CD, PHONO); see gridAssignment.s1Detail"),
    27: ("TAPE 2 MON",  "indicator TAPE 2 MON (tape 2 monitor)"),
    28: ("SLEEP",       "indicator SLEEP (sleep timer)"),
    29: ("DTS",         "the word DTS in the bottom line 'AC-3 DTS PCM' of the left icon block"),
    30: ("DD DIGITAL",  "Dolby double-D symbol followed by DIGITAL (Dolby Digital logo)"),
    31: ("DD PRO LOGIC", "Dolby double-D symbol followed by PRO LOGIC (Dolby Pro Logic logo)"),
    32: ("DSP",         "indicator DSP"),
    33: ("DIGITAL SOURCE", "indicator DIGITAL SOURCE"),
    34: ("AC-3",        "the word AC-3 in the bottom line 'AC-3 DTS PCM'"),
    35: ("PCM",         "the word PCM in the bottom line 'AC-3 DTS PCM'"),
}
# geometry of table A (P1A-P35A): 4 blocks of 10 rows
A_BLOCK_X = [271, 779, 1282, 1785, 2293]; A_ROW0, A_ROW_H = 1888, 50.0
B_BLOCK_X = [270, 577, 884, 1188, 1489];  B_ROW0, B_ROW_H = 2479, 50.3
def seg(n, row):  # anode number -> segment name per the SEGMENT DESIGNATION drawing
    r, c = divmod(n - 1, 5)
    return "%d-%d%s" % (c + 1, r + 1, row), c + 1, r + 1

rowsA = []
for n in range(1, 36):
    name, col, drow = seg(n, 'A')
    blk, r = divmod(n - 1, 10)
    cell16 = icons16GA[n][0] if n in icons16GA else "-"
    row = {"anode": "P%dA" % n,
           "cells": {"1GA~15GA": name, "16GA": cell16},
           "dot": {"column": col, "row": drow},
           "tubePin": pin_of["P%dA" % n][0],
           "src": src(P24, [A_BLOCK_X[blk], A_ROW0 + A_ROW_H * r, A_BLOCK_X[blk + 1] - A_BLOCK_X[blk], A_ROW_H])}
    if n in icons16GA:
        row["icon16GA"] = icons16GA[n][1]
    else:
        row["icon16GA"] = None
    if n == 30: row["note"] = "The 16GA cell is printed as the Dolby double-D symbol followed by the word DIGITAL; the symbol is written here as 'DD'."
    if n == 31: row["note"] = "The 16GA cell is printed as the Dolby double-D symbol followed by PRO LOGIC; the symbol is written here as 'DD'."
    if n in (16, 17, 18, 19, 20, 21, 22, 23, 24, 25):
        row["note"] = "Printed as a small outline triangle followed by the input name in brackets; the triangle is the pointer that lights beside that input name."
    rowsA.append(row)
rowsB = []
for n in range(1, 36):
    name, col, drow = seg(n, 'B')
    blk, r = divmod(n - 1, 10)
    rowsB.append({"anode": "P%dB" % n, "cells": {"1GB~16GB": name},
                  "dot": {"column": col, "row": drow},
                  "tubePin": pin_of["P%dB" % n][0],
                  "src": src(P24, [B_BLOCK_X[blk], B_ROW0 + B_ROW_H * r, B_BLOCK_X[blk + 1] - B_BLOCK_X[blk], B_ROW_H])})

anodeConnection = [
    {"table": "P1A–P35A (upper row): columns 1GA~15GA and 16GA",
     "columns": ["1GA~15GA", "16GA"],
     "layout": "Printed as four side-by-side blocks of ten rows (P1A–P10A, P11A–P20A, P21A–P30A, P31A–P35A + five empty rows). Each block has its own header row with a diagonal-slashed corner cell, then '1GA~15GA' and '16GA'.",
     "howToRead": "Row = one anode line of the tube. Column '1GA~15GA' = which dot of the 5×7 matrix that line lights in every one of the 15 upper character positions (dot name = column-row + A, see segmentDesignation). Column '16GA' = which fixed symbol the same line lights when grid 16GA is selected; '-' means the line has no symbol in 16GA.",
     "src": src(P24, [271, 1841, 2022, 547]),
     "rows": rowsA},
    {"table": "P1B–P35B (lower row): column 1GB~16GB",
     "columns": ["1GB~16GB"],
     "layout": "Printed as four side-by-side blocks of ten rows (P1B–P10B, P11B–P20B, P21B–P30B, P31B–P35B + five empty rows), each with a header '1GB~16GB'.",
     "howToRead": "Row = one anode line. '1GB~16GB' = the dot it lights in every one of the 16 lower character positions (dot name = column-row + B).",
     "src": src(P24, [270, 2432, 1219, 550]),
     "rows": rowsB},
]

# ---------------------------------------------------------------- GRID ASSIGNMENT artwork (p23)
CELL_X0, CELL_PITCH, CELL_W = 805, 57.6, 55
TOP_Y, TOP_H, BOT_Y, BOT_H = 2292, 99, 2395, 102
grids = []
for i in range(1, 16):
    grids.append({"grid": "%dGA" % i, "row": "upper",
                  "covers": "upper row, character position %d from the left: one 5×7 dot-matrix character (dots 1-1A … 5-7A)" % i,
                  "tubePin": pin_of["%dGA" % i][0],
                  "bbox": [int(round(CELL_X0 + CELL_PITCH * (i - 1))), TOP_Y, CELL_W, TOP_H]})
grids.append({"grid": "16GA", "row": "upper / icons",
              "covers": "all the fixed symbols, in two separate areas that carry the same grid label: (1) the block at the far left of the display: two 'dts' logos, DD DIGITAL, DD PRO LOGIC, DSP, DIGITAL SOURCE, AC-3, DTS, PCM; (2) the block at the far right: the ten input names (TV/DBS, VCR 1, VCR 2, DVD/VCR 3, V-AUX, LD, MD/TAPE 1, TUNER, CD, PHONO) with a ◁ or ▷ pointer beside each, plus SLEEP and TAPE 2 MON. 16GA has no dot-matrix character.",
              "tubePin": pin_of["16GA"][0],
              "bbox": [577, 2286, 1486, 211],
              "areas": [{"name": "left icon block", "bbox": [577, 2292, 225, 205]},
                        {"name": "right icon block (L-shaped: full height from x≈1725, upper half only from x≈1669)", "bbox": [1669, 2286, 394, 205]}]})
for i in range(1, 17):
    grids.append({"grid": "%dGB" % i, "row": "lower",
                  "covers": "lower row, character position %d from the left: one 5×7 dot-matrix character (dots 1-1B … 5-7B)" % i
                            + ("; this 16th lower position sits under the left edge of the right-hand icon block; the upper row has no character above it" if i == 16 else ""),
                  "tubePin": pin_of["%dGB" % i][0],
                  "bbox": [int(round(CELL_X0 + CELL_PITCH * (i - 1))), BOT_Y, CELL_W + (3 if i == 16 else 0), BOT_H]})

iconsArt = [  # every legend printed in the display artwork, with approximate position
    {"text": "dts", "which": "left logo",  "anode": "P14A", "bbox": [590, 2305, 78, 28]},
    {"text": "dts", "which": "right logo", "anode": "P15A", "bbox": [672, 2305, 78, 28]},
    {"text": "DD DIGITAL",   "anode": "P30A", "bbox": [585, 2340, 168, 28], "note": "Dolby double-D symbol + DIGITAL, inside a rounded frame"},
    {"text": "DD PRO LOGIC", "anode": "P31A", "bbox": [585, 2377, 168, 28], "note": "Dolby double-D symbol + PRO LOGIC, inside a rounded frame"},
    {"text": "DSP",            "anode": "P32A", "bbox": [585, 2414, 168, 29], "note": "inside a rounded frame"},
    {"text": "DIGITAL SOURCE", "anode": "P33A", "bbox": [585, 2450, 168, 20]},
    {"text": "AC-3", "anode": "P34A", "bbox": [587, 2473, 48, 20]},
    {"text": "DTS",  "anode": "P29A", "bbox": [652, 2473, 38, 20]},
    {"text": "PCM",  "anode": "P35A", "bbox": [705, 2473, 48, 20]},
    {"text": "TV/DBS",    "anode": "P26A (S1)", "bbox": [1755, 2297, 95, 21]},
    {"text": "◁", "beside": "TV/DBS",    "anode": "P21A", "bbox": [1855, 2297, 33, 21]},
    {"text": "▷", "beside": "LD",        "anode": "P20A", "bbox": [1902, 2297, 31, 21]},
    {"text": "LD",        "anode": "P26A (S1)", "bbox": [1940, 2297, 33, 21]},
    {"text": "VCR 1",     "anode": "P26A (S1)", "bbox": [1775, 2330, 70, 20]},
    {"text": "◁", "beside": "VCR 1",     "anode": "P22A", "bbox": [1855, 2330, 33, 20]},
    {"text": "▷", "beside": "MD/TAPE 1", "anode": "P19A", "bbox": [1902, 2330, 31, 20]},
    {"text": "MD/TAPE 1", "anode": "P26A (S1)", "bbox": [1940, 2330, 115, 20]},
    {"text": "VCR 2",     "anode": "P26A (S1)", "bbox": [1775, 2362, 70, 21]},
    {"text": "◁", "beside": "VCR 2",     "anode": "P23A", "bbox": [1855, 2362, 33, 21]},
    {"text": "▷", "beside": "TUNER",     "anode": "P18A", "bbox": [1902, 2362, 31, 21]},
    {"text": "TUNER",     "anode": "P26A (S1)", "bbox": [1940, 2362, 85, 21]},
    {"text": "DVD/VCR 3", "anode": "P26A (S1)", "bbox": [1732, 2395, 118, 21]},
    {"text": "◁", "beside": "DVD/VCR 3", "anode": "P24A", "bbox": [1855, 2395, 33, 21]},
    {"text": "▷", "beside": "CD",        "anode": "P17A", "bbox": [1902, 2395, 31, 21]},
    {"text": "CD",        "anode": "P26A (S1)", "bbox": [1940, 2395, 35, 21]},
    {"text": "V-AUX",     "anode": "P26A (S1)", "bbox": [1770, 2430, 78, 20]},
    {"text": "◁", "beside": "V-AUX",     "anode": "P25A", "bbox": [1855, 2430, 33, 20]},
    {"text": "▷", "beside": "PHONO",     "anode": "P16A", "bbox": [1902, 2430, 31, 20]},
    {"text": "PHONO",     "anode": "P26A (S1)", "bbox": [1940, 2430, 90, 20]},
    {"text": "SLEEP",      "anode": "P28A", "bbox": [1775, 2465, 73, 20]},
    {"text": "TAPE 2 MON", "anode": "P27A", "bbox": [1892, 2465, 156, 20]},
]
icons = ["dts (left logo)", "dts (right logo)", "DD DIGITAL (Dolby double-D symbol + DIGITAL)", "DD PRO LOGIC (Dolby double-D symbol + PRO LOGIC)",
         "DSP", "DIGITAL SOURCE", "AC-3", "DTS", "PCM",
         "TV/DBS", "VCR 1", "VCR 2", "DVD/VCR 3", "V-AUX", "LD", "MD/TAPE 1", "TUNER", "CD", "PHONO",
         "◁ (×5, one beside each of TV/DBS, VCR 1, VCR 2, DVD/VCR 3, V-AUX)",
         "▷ (×5, one beside each of LD, MD/TAPE 1, TUNER, CD, PHONO)",
         "SLEEP", "TAPE 2 MON"]

# ---------------------------------------------------------------- SEGMENT DESIGNATION (p23)
A_COL_X = [575, 622, 667, 712, 758]; B_COL_X = [863, 910, 955, 1000, 1046]
DOT_ROW_Y = [2759, 2817, 2875, 2933, 2990, 3049, 3106]; DOT_W, DOT_H = 27, 36
def dots(colx, row, prefix):
    out = []
    for r in range(7):
        for c in range(5):
            n = r * 5 + c + 1
            out.append({"name": "%d-%d%s" % (c + 1, r + 1, row), "column": c + 1, "row": r + 1,
                        "anode": "P%d%s" % (n, row), "bbox": [colx[c], DOT_ROW_Y[r], DOT_W, DOT_H]})
    return out

data = collections.OrderedDict()
data["_doc"] = (
    "Display data for the fluorescent display tube V901 of the Yamaha DSP-A1, transcribed from the 'DISPLAY DATA (VZ524400)' section "
    "(pdfPage 23 lower part = manual page 21, and pdfPage 24 = manual page 22). Shape: `tube` (reference, type, headings), `patternArea` (the outline "
    "drawing with the four corner pin numbers), `gridAssignment` (which grid lights which character position / symbol; `grids` has one entry per grid, "
    "`icons` lists every legend, `iconsArtwork` adds each legend's approximate bbox and the anode that lights it, `s1Detail` is the separate drawing of segment S1), "
    "`segmentDesignation` (the 5×7 dot naming scheme; `matrices[].dots` gives all 35 dot names per row with bboxes), `pinConnection` (all 138 pin positions exactly "
    "as tabulated), `pinNotes` (the note under the table, split into its six definitions, verbatim) with `pinNotesLines` (the two printed lines as laid out) and `pinNotesExplained`, `anodeConnection` (both anode tables, every cell), and the "
    "`beginner` / `technician` explanations. The manual prints almost no prose on these two pages (headings, table labels and one two-line note), so `text`/verbatim fields are short; every `plain` string is my plain-language "
    "explanation of the adjacent item (kind: derived, confidence high, basis: that item) unless a neighbouring field gives a different label. Fields added beyond the task schema: per-pin `type`, `edge`, `row` and `src`; `pinSummary` (pins grouped by "
    "function, derived by counting the table); per-anode `dot` {column,row}, `tubePin` (looked up in the PIN CONNECTION table) and `icon16GA` (plain "
    "description of the 16GA cell); `tube.partsList` and `drivers` (cross-references to the parts list on pdfPage 74 and the DSP (3) schematic on pdfPage 58; "
    "marked kind:derived); `faultGuide` (symptom → likely cause, kind general/derived); `explainProvenance` (the kind/basis/confidence labels for the two prose "
    "strings `beginner` and `technician`, which are kept as plain strings per the schema); `doubts`. All bbox/at values are pixels in work/pages/full/p-NN.png (300 dpi). "
    "Printed symbols that have no keyboard character: the Dolby double-D logo is written 'DD'; the small outline triangles are written ◁ and ▷; the long dash in empty "
    "16GA cells is written '-'. The manual writes ranges with a tilde (1GA~15GA) and that is kept in the column names. The manual's own spelling 'GRID ASSIGMENT' is kept."
)
data["_task"] = "T04"
data["_pages"] = [23, 24]
data["tube"] = {
    "ref": "V901",
    "type": "32-BT-04G",
    "partNumber": "VZ524400",
    "heading": "DISPLAY DATA (VZ524400)",
    "subheading": "V901 : 32-BT-04G",
    "src": src(P23, [228, 1612, 870, 142]),
    "headingSrc": src(P23, [228, 1612, 870, 64]),
    "subheadingSrc": src(P23, [228, 1703, 412, 50]),
    "plain": "V901 is the reference number of the front-panel display tube. 32-BT-04G is the tube maker's type number and VZ524400 is the Yamaha part number you order it by.",
    "partsList": {"kind": "derived", "confidence": "high",
                  "basis": "Electrical parts list row for V901 on pdfPage 74 (manual page 86), read from the image: '* V901 VZ524400 FL.DSPLY 32-BT-04G' (the asterisk is the list's 'New Parts' mark). It confirms that the number in the heading brackets is the Yamaha part number of the tube.",
                  "ref": "V901", "partNo": "VZ524400", "description": "FL.DSPLY", "remarks": "32-BT-04G", "newPartMark": True,
                  "src": src(P74, [1300, 2955, 950, 60])},
    "typeNumberMeaning": {"kind": "general", "confidence": "medium",
                          "text": "The form '32-BT-04G' matches the type-numbering style used by the Japanese VFD maker Futaba, in which the first number is the count of grids ('digits'). That fits this tube: 16 grids in the upper row (1GA–16GA) + 16 in the lower row (1GB–16GB) = 32. The manual itself does not name the maker."}
}
data["patternArea"] = {
    "bbox": [770, 1740, 950, 350],
    "text": "PATTERN AREA",
    "description": "Outline drawing of the display tube seen from the front (viewing side): a long rectangle labelled PATTERN AREA (the part of the glass where characters and symbols appear), with a small rounded stub on the left end (the sealed glass exhaust tip). Four short pin stubs are drawn at the corners and numbered in circles: 138 at top left, 70 at top right, 1 at bottom left, 69 at bottom right. A chain line joins the two top pins and another joins the two bottom pins, standing for the rows of pins in between.",
    "pinMarkers": [
        {"pin": 138, "corner": "top left",     "at": [885, 1765]},
        {"pin": 70,  "corner": "top right",    "at": [1655, 1765]},
        {"pin": 1,   "corner": "bottom left",  "at": [885, 2065]},
        {"pin": 69,  "corner": "bottom right", "at": [1655, 2065]}],
    "pinNumbering": {"kind": "derived", "confidence": "high",
                     "basis": "The four numbered corner pins in the drawing, and the DSP (3) schematic (pdfPage 58) which draws V901 with pins 1…69 left-to-right along one edge and 138…70 left-to-right along the other.",
                     "text": "Looking at the front of the tube with the exhaust tip on the left: pin positions 1 to 69 run left to right along the bottom edge, and 70 to 138 run right to left along the top edge (so 138 is directly above 1, and 70 directly above 69). Positions marked NP in the pin table have no pin fitted, but they still count in the numbering."},
    "plain": "This sketch only tells you how the pins are numbered. Hold the tube with the display facing you and the little glass nipple on the left: pin 1 is bottom left, pin 69 bottom right, pin 70 top right, pin 138 top left.",
    "src": src(P23, [770, 1740, 950, 350])
}
data["gridAssignment"] = {
    "heading": "GRID ASSIGMENT",
    "headingNote": "Spelled 'ASSIGMENT' in the manual (for ASSIGNMENT).",
    "bbox": [230, 2200, 1850, 690],
    "description": "Drawing of the whole display face with every grid labelled. Upper row, left to right: icon block (16GA), then 15 dot-matrix character cells 1GA…15GA, then the right-hand icon block (also 16GA). Lower row: 16 dot-matrix character cells 1GB…16GB directly under the upper cells; 16GB has nothing above it except the icon block. Below the display drawing, a dashed box captioned '(16GA)' shows segment S1 on its own.",
    "plain": "A 'grid' is the invisible mesh that switches one position of the display on or off. This drawing shows which grid sits over which position: 15 character boxes in the top line, 16 in the bottom line, and one more grid (16GA) that covers all the fixed words and symbols at both ends.",
    "grids": grids,
    "icons": icons,
    "iconsArtwork": iconsArt,
    "iconsArtworkNote": "bbox values for individual legends are approximate (read off 2× crops of the artwork, ±5 px). `anode` is taken from the 16GA column of the ANODE CONNECTION table on pdfPage 24.",
    "s1Detail": {
        "bbox": [1365, 2572, 387, 310],
        "caption": "(16GA)",
        "label": "S1",
        "legends": ["TV/DBS", "VCR 1", "VCR 2", "DVD/VCR 3", "V-AUX", "LD", "MD/TAPE 1", "TUNER", "CD", "PHONO"],
        "description": "A dashed box containing the ten input names in two columns (left: TV/DBS, VCR 1, VCR 2, DVD/VCR 3, V-AUX; right: LD, MD/TAPE 1, TUNER, CD, PHONO) with the label 'S1' underneath and the caption '(16GA)' below the box. No pointers, SLEEP or TAPE 2 MON are shown in it.",
        "meaning": {"kind": "derived", "confidence": "high",
                    "basis": "The S1 drawing contains exactly the ten input names, and the ANODE CONNECTION table gives S1 one anode line (P26A in 16GA) while each ◁/▷ pointer has an anode line of its own (P16A–P25A).",
                    "text": "S1 is a single segment: all ten input names light together from one anode line (P26A, tube pin 102) whenever grid 16GA is scanned. The amplifier shows which input is selected by lighting the small pointer beside that name, not by lighting the name itself. If all ten names are missing but the pointers work, suspect the P26A line; if one pointer is missing, suspect that pointer's own line."},
        "src": src(P23, [1365, 2572, 387, 310])
    },
    "src": src(P23, [230, 2200, 1850, 690])
}
data["segmentDesignation"] = {
    "heading": "SEGMENT DESIGNATION",
    "bbox": [230, 2670, 860, 520],
    "description": "Two 5-wide × 7-high arrays of small boxes, one per dot of a character cell. Each box is labelled with two numbers and a letter: 'column-row' on the top line and the row letter (A or B) under it, e.g. '1-1' over 'A' (written 1-1A) is the top-left dot, '5-1A' the top-right dot, '1-7A' the bottom-left dot and '5-7A' the bottom-right dot. The left array is captioned (1GA~15GA) and uses the letter A; the right array is captioned (1GB~16GB) and uses the letter B.",
    "namingRule": "dot name = <column 1–5, counted from the left>-<row 1–7, counted from the top><A for the upper display row | B for the lower display row>",
    "groups": ["1GA~15GA", "1GB~16GB"],
    "captions": [{"text": "(1GA~15GA)", "bbox": [613, 3158, 132, 24]}, {"text": "(1GB~16GB)", "bbox": [902, 3158, 131, 24]}],
    "matrices": [
        {"group": "1GA~15GA", "letter": "A", "columns": 5, "rows": 7, "bbox": [575, 2759, 210, 383], "dots": dots(A_COL_X, 'A', 'A')},
        {"group": "1GB~16GB", "letter": "B", "columns": 5, "rows": 7, "bbox": [863, 2759, 210, 383], "dots": dots(B_COL_X, 'B', 'B')}],
    "anodeRule": {"kind": "derived", "confidence": "high",
                  "basis": "Comparing every row of the two ANODE CONNECTION tables (pdfPage 24) with this drawing.",
                  "text": "Anode line number n = (row − 1) × 5 + column. So P1 is dot 1-1 (top left), P5 is 5-1 (top right), P6 is 1-2, and P35 is 5-7 (bottom right). The dots[].anode values are computed with this rule and agree with all 70 table rows."},
    "plain": "Every character on the display is drawn from a block of dots, 5 across and 7 down. This drawing gives each dot a name so the wiring tables can refer to it: first the column (1 to 5 from the left), then the row (1 to 7 from the top), then A for the top line of the display or B for the bottom line.",
    "src": src(P23, [230, 2670, 860, 520])
}
data["pinConnectionTable"] = {
    "heading": "PIN CONNECTION",
    "columns": ["Pin No.", "Connection"],
    "layout": "Seven side-by-side 'Pin No. | Connection' column pairs of 20 rows: pins 1–20, 21–40, 41–60, 61–80, 81–100, 101–120, 121–138 (the last two rows of the seventh pair are empty).",
    "src": src(P24, [333, 425, 1974, 1094]),
    "plain": "This table says what each of the 138 pin positions along the two long edges of the tube is connected to inside the glass: a filament end (F1/F2), a grid (…GA / …GB), an anode line (P…A / P…B), or nothing."
}
data["pinConnection"] = pinConnection
data["pinNotes"] = [
    "F1, F2 : Filament",
    "NP : No Pin",
    "NC : No Connection",
    "IC : Internal Connection",
    "P1A~P35A, P1B~P35B : Datum Line",
    "1GA~16GA, 1GB~16GB : Grid"
]
data["pinNotesLines"] = ["Note : F1, F2 : Filament   NP : No Pin   NC : No Connection   IC : Internal Connection",
                         "P1A~P35A, P1B~P35B : Datum Line   1GA~16GA, 1GB~16GB : Grid"]
data["pinNotesSrc"] = src(P24, [325, 1545, 1420, 100])
data["pinNotesExplained"] = [
    {"code": "F1, F2", "text": "Filament", "plain": "The two ends of the heater wires that run the length of the tube. F1 is the left end (pins 1, 2, 3 and 136, 137, 138); F2 is the right end (pins 67–72). Several pins are joined to each end to share the current.", "kind": "derived", "confidence": "high", "basis": "Pin positions from the table plus the pin numbering in the PATTERN AREA drawing."},
    {"code": "NP", "text": "No Pin", "plain": "A numbered position where no pin is fitted. Nothing to solder or measure there.", "kind": "manual"},
    {"code": "NC", "text": "No Connection", "plain": "A pin that exists but is not connected to anything inside the tube. The note defines this code, but no pin in this table is actually marked NC.", "kind": "derived", "confidence": "high", "basis": "Counting the table: no entry reads NC."},
    {"code": "IC", "text": "Internal Connection", "plain": "A pin that is connected to something inside the tube for the maker's own purposes. It is not a signal you drive; leave it wired exactly as the original board has it. Pins 10, 15, 124 and 129.", "kind": "derived", "confidence": "medium", "basis": "Standard meaning of 'internal connection' on vacuum-tube pin lists; pin numbers from the table."},
    {"code": "P1A~P35A, P1B~P35B", "text": "Datum Line", "plain": "The anode lines: the 35 wires per row that select which dot (or symbol) lights. 'Datum Line' is the manual's wording; read it as 'data line'. The ANODE CONNECTION tables say what each one lights.", "kind": "derived", "confidence": "high", "basis": "The following ANODE CONNECTION tables list exactly P1A–P35A and P1B–P35B as the anodes."},
    {"code": "1GA~16GA, 1GB~16GB", "text": "Grid", "plain": "The grid lines: one per character position (and one, 16GA, for the symbols). The GRID ASSIGMENT drawing shows where each one is.", "kind": "manual"},
    {"code": "Fd", "text": None, "plain": "Used in the table for pins 12, 13, 126 and 127 but NOT explained in the note. Treat these four pins as part of the tube's supply wiring, not as a segment or grid.", "kind": "derived", "confidence": "low",
     "basis": "The table itself; on the DSP (3) schematic (pdfPage 58) the Fd pins are not taken to a driver output, pins 126/127 are joined together and go to a resistor/capacitor pair (R920 47K, C903 0.1), pins 12/13 are joined together, and −25.0 V is printed beside them, about the same DC level as the filament pins (−25.1 V). What the letter 'd' stands for is not stated anywhere in the manual."}
]
groups = collections.OrderedDict()
for key, label in (("filament", "filament"), ("grid", "grid"), ("anode", "anode"), ("noPin", "noPin"), ("internalConnection", "internalConnection"), ("undefinedFd", "Fd")):
    groups[label] = [e["pin"] for e in pinConnection if e["type"] == key]
data["pinSummary"] = {
    "kind": "derived", "confidence": "high", "basis": "Counted from the PIN CONNECTION table above.",
    "positions": 138,
    "F1": pin_of["F1"], "F2": pin_of["F2"], "Fd": pin_of["Fd"], "IC": pin_of["IC"], "NP": pin_of["NP"], "NC": [],
    "gridsA": {("%dGA" % i): pin_of["%dGA" % i][0] for i in range(1, 17)},
    "gridsB": {("%dGB" % i): pin_of["%dGB" % i][0] for i in range(1, 17)},
    "anodesA": {("P%dA" % i): pin_of["P%dA" % i][0] for i in range(1, 36)},
    "anodesB": {("P%dB" % i): pin_of["P%dB" % i][0] for i in range(1, 36)},
    "counts": {k: len(v) for k, v in groups.items()},
    "fittedPins": 138 - len(pin_of["NP"]),
    "layoutRemark": "Everything for the lower row (grids 1GB–16GB, anodes P1B–P35B) is on the bottom edge (pins 6–64); everything for the upper row (grids 1GA–16GA, anodes P1A–P35A) is on the top edge (pins 75–133). The filament ends are at the four corners."
}
data["anodeConnectionHeading"] = {"heading": "ANODE CONNECTION", "src": src(P24, [269, 1780, 410, 45])}
data["anodeConnection"] = anodeConnection
data["drivers"] = {
    "kind": "derived", "confidence": "medium",
    "basis": "DSP (3) schematic, pdfPage 58 (printed E-70/J-68): the net names at V901's pins and at the two 'FL DRIVER' ICs were read from image crops and matched by name; individual traces were not followed. Block diagram pdfPage 40 ('FL DISPLAY V901' ← 'FL DRIVER IC901,902' ← 'MAIN CPU IC1'). Parts list pdfPage 74: IC901, IC902 = XR188A00, 'LC75710NE FLD'.",
    "ics": [
        {"ref": "IC902", "type": "LC75710NE", "schematicLabel": "FL DRIVER … A", "drives": "upper row: anodes P1A–P35A and grids 1GA–16GA",
         "anodePins": "IC pin n = PnA for n = 1…35", "gridPins": "IC pins 39…54 = 16GA…1GA (pin 39 = 16GA, pin 54 = 1GA; grid k is on pin 55 − k)",
         "otherPins": [{"pin": 55, "name": "VP", "printedVoltage": "-31.4"}, {"pin": 56, "name": "DG", "printedVoltage": "0"}, {"pin": 57, "name": "DG", "printedVoltage": "0"},
                       {"pin": 59, "name": "OSCI", "printedVoltage": "2.6"}, {"pin": 60, "name": "+5D", "printedVoltage": "5.1"}, {"pin": 61, "name": "/FLR", "printedVoltage": "4.8"},
                       {"pin": 62, "name": "CELA", "printedVoltage": "0"}, {"pin": 63, "name": "SCK", "printedVoltage": "0.1"}, {"pin": 64, "name": "SDT", "printedVoltage": "0.1"}],
         "src": src(P58, [2930, 730, 840, 700])},
        {"ref": "IC901", "type": "LC75710NE", "schematicLabel": "FL DRIVER … B", "drives": "lower row: anodes P1B–P35B and grids 1GB–16GB",
         "anodePins": "IC pin n = PnB for n = 1…35", "gridPins": "IC pins 39…54 = 16GB…1GB (pin 39 = 16GB, pin 54 = 1GB; grid k is on pin 55 − k)",
         "otherPins": [{"pin": 55, "name": "VP", "printedVoltage": "-31.4"}, {"pin": 56, "name": "DG", "printedVoltage": "0"}, {"pin": 57, "name": "DG", "printedVoltage": "0"},
                       {"pin": 58, "name": "OSCO", "printedVoltage": "2.6"}, {"pin": 59, "name": "OSCI", "printedVoltage": "2.6"}, {"pin": 60, "name": "+5D", "printedVoltage": "5.1"},
                       {"pin": 61, "name": "/FLR", "printedVoltage": "4.8"}, {"pin": 62, "name": "CELB", "printedVoltage": "0"}, {"pin": 63, "name": "SCK", "printedVoltage": "0.1"}, {"pin": 64, "name": "SDT", "printedVoltage": "0.1"}],
         "src": src(P58, [2200, 3020, 800, 700])}],
    "printedVoltagesAtTube": {"note": "DC values printed beside V901's pins on the schematic (volts, as printed; the conditions are those of the schematic's own voltage note, which belongs to the schematic task). A '~' is printed instead of a number on many anode pins.",
                              "F1": "-25.1", "F2": "-25.1", "Fd": "-25.0", "gridsA": "-30.0 (16GA -30.2)", "gridsB": "-29.9"},
    "src": src(P58, [1900, 700, 2700, 3000])
}
data["beginner"] = (
    "The window on the front of the amplifier that shows the input name, the volume and the sound-programme text is a vacuum fluorescent display (VFD). Yamaha calls it the 'FL display' or 'FL tube', reference V901. "
    "It is a flat, sealed glass tube with the air pumped out, and it works like a very small, cool-running radio valve. Three things inside it make a dot glow. "
    "(1) The filament: a few hair-thin wires stretched along the front of the glass and heated just enough to give off electrons. They should be almost invisible; at most a very dull red in a dark room. "
    "(2) The grids: a fine metal mesh over each character position. When the electronics switch a grid 'on', electrons can pass through at that position; when it is held 'off' (negative), they are blocked. "
    "(3) The anodes: the dots and symbols themselves, coated with a phosphor that glows blue-green when electrons hit it. An anode only attracts electrons while it is switched 'on'. "
    "So a dot lights only when its grid AND its anode are on at the same instant. "
    "To save wires, the same 35 anode lines are shared by every character in a row, and the amplifier lights the characters one position at a time, scanning along the row many times a second, far too fast to see, so the picture looks steady. This trick is called multiplexing. "
    "This tube has two rows. The top row has 15 character positions (grids 1GA to 15GA), each a block of 5 × 7 dots, plus one more grid, 16GA, which covers all the fixed words and symbols at both ends of the display (the dts and Dolby logos, DSP, DIGITAL SOURCE, AC-3 / DTS / PCM, the ten input names with their pointers, SLEEP and TAPE 2 MON). The bottom row has 16 character positions (1GB to 16GB). "
    "Two identical driver chips do the switching, one for each row. "
    "How faults show up: if the whole display is dark while the amplifier otherwise works, the tube is not getting its filament supply or its negative supply, or (rarely) the tube itself has failed. "
    "If the whole display is dim or patchy, the tube is usually just worn, the phosphor fades after many thousands of hours, or the filament voltage is low. "
    "If one character position is dead from top to bottom, one grid line is open: a cracked solder joint on that one tube pin, or one driver output. "
    "If the same dot is missing in every character along a row (it looks like a thin dark line through the text), one anode line is open, again one pin or one driver output. "
    "If a whole row is wrong while the other row is fine, look at that row's driver chip. "
    "The tables in this section tell you exactly which tube pin belongs to each grid and each dot. "
    "Safety: the display schematic prints about −31.4 V on the tube's VP supply (relative to circuit common), with the filament separately biased; that number on its own is no reason to treat the board as safe to touch. The same chassis carries mains voltage and the power-amplifier supplies, about +47.7 V / −47.6 V at the main, centre and rear output stages and about +27.2 V / −27.3 V at the front-effect stages (idle readings printed on schematics pdfPage 61 and 60), with large capacitors that stay charged after switch-off. Do not probe the display board with the amplifier powered unless you know how to work safely on live mains equipment. The glass nipple on the end of the tube is where it was sealed; do not knock or bend it, or the tube is ruined."
)
data["technician"] = (
    "V901 = 32-BT-04G (Yamaha part VZ524400), a two-row dot-matrix VFD with 138 pin positions on two edges: 1–69 along the lower edge left→right, 70–138 along the upper edge right→left (front view, exhaust tip at left); 16 positions are NP (no pin fitted), leaving 122 real pins. "
    "Electrodes: 32 grids (1GA–16GA upper, 1GB–16GB lower) and 2 × 35 anode lines (P1A–P35A, P1B–P35B). All B-row electrodes are on the lower edge (pins 6–64), all A-row electrodes on the upper edge (pins 75–133). "
    "Within a row every anode line is common to all character grids: Pn = dot (column, row) with n = (row − 1) × 5 + column, i.e. P1 = top-left dot 1-1, P35 = bottom-right dot 5-7 of the 5 × 7 matrix. "
    "Grid 16GA re-uses P14A–P35A for 22 fixed symbols (P14A/P15A dts logos, P16A–P20A ▷ pointers PHONO/CD/TUNER/MD-TAPE1/LD, P21A–P25A ◁ pointers TV-DBS/VCR1/VCR2/DVD-VCR3/V-AUX, P26A = S1 = all ten input names, P27A TAPE 2 MON, P28A SLEEP, P29A DTS, P30A Dolby Digital logo, P31A Dolby Pro Logic logo, P32A DSP, P33A DIGITAL SOURCE, P34A AC-3, P35A PCM); P1A–P13A have nothing in 16GA. "
    "Segment count: A row 15 × 35 + 22 = 547, B row 16 × 35 = 560. "
    "Filament: F1 = pins 1, 2, 3, 136, 137, 138 (left end), F2 = pins 67–72 (right end). Pins 12, 13, 126, 127 are 'Fd' (not defined in the manual); pins 10, 15, 124, 129 are IC (internal connection). "
    "Drive (from the DSP (3) schematic, pdfPage 58; derived): two LC75710NE dot-matrix FL controller/drivers (64-pin QFP, part XR188A00), IC902 marked 'A' for the upper row and IC901 marked 'B' for the lower row. On each, pin n (1–35) = anode Pn and pins 39–54 = grids 16→1, so each IC scans 16 grids × 35 anodes (1/16-duty multiplex per row, the two rows independent). "
    "Schematic DC readings: VP (pin 55) −31.4 V, grid outputs about −30 V, +5D 5.1 V, OSCI/OSCO 2.6 V, /FLR 4.8 V; filament pins F1/F2 −25.1 V and Fd −25.0 V, i.e. the filament sits about 5–6 V above the −30 V off level to give cut-off bias. "
    "The two drivers share SCK/SDT and /FLR and have separate chip enables CELA (IC902) and CELB (IC901); IC901 shows both OSCO and OSCI, IC902 only OSCI. "
    "Fault isolation: one dead character column → that grid's tube pin / driver pin 55 − k; the same dot missing across a whole row → that Pn line (tube pin from pinSummary, driver pin n); one whole row dead with VP and +5D present → that row's LC75710NE or its CE line; both rows dark → filament supply, −30 V supply, /FLR, or the tube."
)
data["explainProvenance"] = {
    "beginner": {"kind": "general", "confidence": "high",
                 "basis": "General operating principle of vacuum fluorescent displays, applied to the grid/anode layout printed on pdfPages 23–24. The fault patterns follow directly from the multiplex wiring in the PIN and ANODE CONNECTION tables; the statement that there are two driver chips, one per row, is derived from the DSP (3) schematic (pdfPage 58). Supply-voltage figures are the DC values printed on that schematic."},
    "technician": {"kind": "derived", "confidence": "medium",
                   "basis": "Everything about the tube's electrodes and pins is taken directly from pdfPages 23–24 (high confidence). The driver ICs, their pin mapping and the voltages come from net names and printed DC values read on the DSP (3) schematic, pdfPage 58, and the parts list, pdfPage 74; traces were matched by net name, not followed line by line. The segment counts and the '1/16 duty' statement are arithmetic/inference from the 16 grid outputs per driver, not printed in the manual."}
}
data["faultGuide"] = [
    {"symptom": "Display completely dark; amplifier otherwise works (relays click, sound present)",
     "likely": ["filament supply missing (F1/F2)", "negative display supply (about −30 V, VP) missing", "drivers held in reset (/FLR) or no data from the main CPU", "tube failed (lost vacuum or open filament), least likely"],
     "check": "With the precautions for live work: DC on VP of IC901/IC902 (schematic prints −31.4 V), DC on the filament pins (−25.1 V printed), +5D on the drivers.",
     "kind": "general", "confidence": "medium"},
    {"symptom": "Whole display evenly dim, or dimmer towards one end",
     "likely": ["aged tube (phosphor wear), common on a set of this age", "low filament voltage or poor joint on F1/F2 pins (several pins are paralleled at each end: 1, 2, 3, 136, 137, 138 and 67–72)"],
     "kind": "general", "confidence": "medium"},
    {"symptom": "One character position dark from top to bottom (upper or lower row)",
     "likely": ["open grid line: solder joint at that grid's tube pin (see gridAssignment.grids[].tubePin)", "that grid output of the row's driver IC"],
     "kind": "derived", "confidence": "high", "basis": "Each character position has its own grid pin (PIN CONNECTION table)."},
    {"symptom": "The same dot missing in every character of one row (a thin dark stripe along the row)",
     "likely": ["open anode line Pn for that dot: solder joint at its tube pin (anodeConnection rows[].tubePin)", "that anode output of the row's driver IC"],
     "kind": "derived", "confidence": "high", "basis": "Each anode line is shared by all character positions of its row (ANODE CONNECTION tables)."},
    {"symptom": "A fixed symbol never lights AND one dot is missing all along the upper row",
     "likely": ["the shared anode line: symbols in 16GA use the same lines P14A–P35A as the upper-row dots (e.g. SLEEP and dot 3-6A are both P28A)"],
     "kind": "derived", "confidence": "high", "basis": "16GA column of the ANODE CONNECTION table."},
    {"symptom": "All symbols at both ends missing but upper-row text is fine",
     "likely": ["grid 16GA open (tube pin 112) or its driver output"],
     "kind": "derived", "confidence": "high", "basis": "16GA is the only grid over the symbol areas; pin 112 from the PIN CONNECTION table."},
    {"symptom": "All ten input names missing but the pointers still move",
     "likely": ["anode line P26A (segment S1, tube pin 102) open"],
     "kind": "derived", "confidence": "high", "basis": "S1 drawing and ANODE CONNECTION table."},
    {"symptom": "One whole row dead or garbled, the other row normal",
     "likely": ["that row's driver: IC902 (upper, 'A') or IC901 (lower, 'B'), or its chip-enable line CELA / CELB"],
     "kind": "derived", "confidence": "medium", "basis": "DSP (3) schematic, pdfPage 58."},
    {"symptom": "Faint 'ghost' glow on dots that should be off",
     "likely": ["wrong cut-off bias between the filament and the off level of the grids/anodes (filament DC level or −30 V supply drifted)", "leaky driver output"],
     "kind": "general", "confidence": "low"}
]
data["doubts"] = [
    {"item": "Fd", "note": "The PIN CONNECTION table uses 'Fd' for pins 12, 13, 126, 127 but the note under the table does not define it. Transcribed exactly; meaning not asserted."},
    {"item": "NC", "note": "The note defines 'NC : No Connection' but no pin in the table is marked NC."},
    {"item": "Datum Line", "note": "Manual wording for the anode lines P1A–P35A / P1B–P35B; kept verbatim in pinNotes, explained as 'data (anode) line' in pinNotesExplained."},
    {"item": "icon bboxes", "note": "Positions of individual legends inside the GRID ASSIGMENT artwork are approximate (±5 px); the artwork is small, coarse print."},
    {"item": "driver mapping", "note": "IC901/IC902 pin mapping is read from net labels on the schematic (pdfPage 58), which is outside this task's pages; the schematic task's data should be treated as the authority if it differs."}
]

# ---------------------------------------------------------------- sanity checks
assert len(pinConnection) == 138
for g in [("%dGA" % i) for i in range(1, 17)] + [("%dGB" % i) for i in range(1, 17)]: assert len(pin_of[g]) == 1, g
for a in [("P%d%s" % (i, r)) for i in range(1, 36) for r in 'AB']: assert len(pin_of[a]) == 1, a
assert len(pin_of['F1']) == 6 and len(pin_of['F2']) == 6 and len(pin_of['Fd']) == 4 and len(pin_of['IC']) == 4
assert 138 == 12 + 4 + 4 + 32 + 70 + len(pin_of['NP']), len(pin_of['NP'])
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(data, open(OUT, 'w'), ensure_ascii=False, indent=2)
print('wrote', OUT, 'pins', len(pinConnection), 'NP', len(pin_of['NP']), 'A rows', len(rowsA), 'B rows', len(rowsB), 'grids', len(grids), 'iconsArt', len(iconsArt))
print('NP pins', pin_of['NP'])
