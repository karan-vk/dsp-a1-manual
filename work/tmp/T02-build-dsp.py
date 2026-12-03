#!/usr/bin/env python3
"""T02: build data/manual/dsp-programs.json (pdfPage 6, manual page 4). Every value below was read from
2x image crops of the page (rotated upright) and cross-checked against the OCR coordinates."""
import json, os
ROOT = '/Users/karan-vijayakumar/Downloads/dsp-a1'
PG = {"pdfPage": 6, "manualPage": 4}
def src(b): 
    d = dict(PG); d["bbox"] = [int(v) for v in b]; return d

# ---- table geometry in PAGE pixels (page is printed sideways) ----
TX0, TX1 = 266, 1619          # page-x extent of the table  (= top..bottom when read upright)
TY0, TY1 = 416, 3128          # page-y extent of the table  (= right..left when read upright)

# columns: key, parameter, inputSignal, unit, min, max, step, pageY-low, pageY-high
C = [
 ("EFCT TRIM", "EFCT TRIM", None, "dB", "-3dB", "+3dB", "1dB", 2547, 2665),
 ("P. INIT. DLY", "P. INIT. DLY", None, "ms", "1ms", "99ms", "1ms", 2427, 2547),
 ("P. ROOM SIZE", "P. ROOM SIZE", None, None, "0.1", "2.0", "0.1", 2309, 2427),
 ("P. LIVENESS", "P. LIVENESS", None, None, "0", "10", "1", 2191, 2309),
 ("S. DLY / PRO.LOGIC", "S. DLY", "PRO.LOGIC", "ms", "15ms", "30ms", "1ms", 2061, 2191),
 ("S. DLY / Except PRO LOGIC", "S. DLY", "Except PRO LOGIC", "ms", "15ms", "49ms", "1ms", 1889, 2061),
 ("S. DLY / AC-3", "S. DLY", "AC-3", "ms", "0ms", "15ms", "1ms", 1806, 1889),
 ("S. DLY / DTS", "S. DLY", "DTS", "ms", "0ms", "15ms", "1ms", 1719, 1806),
 ("S. INT. DLY / AC-3", "S. INT. DLY", "AC-3", "ms", "1ms", "49ms", "1ms", 1614, 1719),
 ("S. INT. DLY / DTS", "S. INT. DLY", "DTS", "ms", "1ms", "49ms", "1ms", 1506, 1614),
 ("S. ROOM SIZE / 2CH", "S. ROOM SIZE", "2CH", None, "0.1", "2.0", "0.1", 1384, 1506),
 ("S. ROOM SIZE / AC-3", "S. ROOM SIZE", "AC-3", None, "0.1", "2.0", "0.1", 1264, 1384),
 ("S. ROOM SIZE / DTS", "S. ROOM SIZE", "DTS", None, "0.1", "2.0", "0.1", 1144, 1264),
 ("S. LIVENESS / 2CH", "S. LIVENESS", "2CH", None, "0", "10", "1", 1031, 1144),
 ("S. LIVENESS / AC-3", "S. LIVENESS", "AC-3", None, "0", "10", "1", 918, 1031),
 ("S. LIVENESS / DTS", "S. LIVENESS", "DTS", None, "0", "10", "1", 786, 918),
 ("REV. TIME", "REV. TIME", None, "s", "1.0s", "5.0s", "0.1s", 661, 786),
 ("REV. LVL", "REV. LVL", None, "%", "0%", "100%", "1%", 543, 661),
 ("REV. DLY", "REV. DLY", None, "ms", "0ms", "250ms", "1ms", 416, 543),
]
KEYS = [c[0] for c in C]

PARAM = {
 "EFCT TRIM": {
  "expansion": "Effect trim",
  "meaning": "Fine adjustment of how loud the added sound-field (\"effect\") sound is compared with the direct sound from the source. 0dB is the factory level; the user can move it 3 dB down or up in 1 dB steps.",
  "confidence": "high"},
 "P. INIT. DLY": {
  "expansion": "Presence (front sound field) initial delay",
  "meaning": "The time gap, in milliseconds, between the direct sound and the first artificial reflections that the amplifier adds at the front of the room (Yamaha calls this front sound field \"presence\"). A longer gap makes the sound source seem further from the walls, so the virtual room feels bigger.",
  "confidence": "medium"},
 "P. ROOM SIZE": {
  "expansion": "Presence (front sound field) room size",
  "meaning": "A scaling factor for the virtual room at the front: it stretches or shrinks the spacing between the added reflections. 1.0 is the room as it was measured or designed; 2.0 doubles the apparent size, 0.1 makes it very small. It has no unit.",
  "confidence": "medium"},
 "P. LIVENESS": {
  "expansion": "Presence (front sound field) liveness",
  "meaning": "How reflective the walls of the virtual front room are, on a 0 to 10 scale. A high number means the added reflections die away slowly (a hard, \"live\" room); a low number means they die away quickly (a soft, \"dead\" room). The condensed heading on the scan can look like \"P. UVENESS\"; it is P. LIVENESS.",
  "confidence": "medium"},
 "S. DLY": {
  "expansion": "Surround delay",
  "meaning": "How many milliseconds later the surround (rear) speakers play than the front speakers. The delay keeps dialogue and main sound anchored at the front. The allowed range depends on the kind of input signal, which is why this parameter has four sub-columns.",
  "confidence": "high"},
 "S. INT. DLY": {
  "expansion": "Surround sound field initial delay (the manual prints INT., the front-field column prints INIT.)",
  "meaning": "The time gap between the direct sound and the first added reflections on the surround (rear) side of the virtual room. The table only gives it for AC-3 and DTS input.",
  "confidence": "medium"},
 "S. ROOM SIZE": {
  "expansion": "Surround sound field room size",
  "meaning": "The same size scaling as P. ROOM SIZE, but for the surround (rear) part of the virtual room. 1.0 is the standard size. Given separately for 2-channel, AC-3 and DTS input.",
  "confidence": "medium"},
 "S. LIVENESS": {
  "expansion": "Surround sound field liveness",
  "meaning": "The same 0 to 10 reflectivity scale as P. LIVENESS, but for the surround (rear) part of the virtual room. Given separately for 2-channel, AC-3 and DTS input.",
  "confidence": "medium"},
 "REV. TIME": {
  "expansion": "Reverberation time",
  "meaning": "How long, in seconds, the dense reverberation \"tail\" takes to fade away after a sound stops. Big stone spaces such as churches have long times (the CHURCH presets are 2.5 to 4.0 seconds).",
  "confidence": "high"},
 "REV. LVL": {
  "expansion": "Reverberation level",
  "meaning": "How loud the reverberation tail is, as a percentage. 0% turns the tail off, 100% is the loudest.",
  "confidence": "high"},
 "REV. DLY": {
  "expansion": "Reverberation delay",
  "meaning": "The time gap, in milliseconds, between the direct sound and the moment the reverberation tail starts. A longer gap suggests a larger space.",
  "confidence": "medium"},
}
SIGNAL = {
 "PRO.LOGIC": "The value used when the program decodes a 2-channel source with Dolby Pro Logic (the matrix surround system used on stereo film soundtracks). Only the MOVIE THEATER and DOLBY/DTS SUR. rows have a preset in this column.",
 "Except PRO LOGIC": "The value used with a 2-channel source when the program does not use Dolby Pro Logic decoding. Only the CONCERT VIDEO rows and TV THEATER Variety/Sports have a preset in this column. (Printed without the full stop that the neighbouring PRO.LOGIC heading has.)",
 "AC-3": "The value used when the input is a Dolby Digital (AC-3) bitstream.",
 "DTS": "The value used when the input is a DTS bitstream.",
 "2CH": "The value used with an ordinary 2-channel (stereo) source.",
}

def V(efct=None, pinit=None, proom=None, plive=None, pl=None, xpl=None, sd=None, sint=None, sroom=None, slive=None, rev=None):
    v = {}
    if efct: v["EFCT TRIM"] = efct
    if pinit: v["P. INIT. DLY"] = pinit
    if proom: v["P. ROOM SIZE"] = proom
    if plive: v["P. LIVENESS"] = plive
    if pl: v["S. DLY / PRO.LOGIC"] = pl
    if xpl: v["S. DLY / Except PRO LOGIC"] = xpl
    if sd: v["S. DLY / AC-3"] = sd; v["S. DLY / DTS"] = sd
    if sint: v["S. INT. DLY / AC-3"] = sint; v["S. INT. DLY / DTS"] = sint
    if sroom: v["S. ROOM SIZE / 2CH"] = sroom; v["S. ROOM SIZE / AC-3"] = sroom; v["S. ROOM SIZE / DTS"] = sroom
    if slive: v["S. LIVENESS / 2CH"] = slive; v["S. LIVENESS / AC-3"] = slive; v["S. LIVENESS / DTS"] = slive
    if rev: v["REV. TIME"], v["REV. LVL"], v["REV. DLY"] = rev
    return v

# group: (name, pageX-top, pageX-bottom, explain, [(program name, values)])
G = [
 ("CONCERT HALL 1", 503, 616,
  "Music programs that imitate the acoustics of three European concert halls, labelled A, B and C. They add early reflections at the front (the P. columns) and do not use the reverberation columns.",
  [("Hall A in Europe", V("0dB", "30ms", "1.0", "5", sd="10ms")),
   ("Hall B in Europe", V("0dB", "30ms", "1.0", "5", sd="5ms")),
   ("Hall C in Europe", V("0dB", "30ms", "1.0", "5", sd="5ms"))]),
 ("CONCERT HALL 2", 616, 728,
  "Three more concert settings: a hall in the U.S.A. (D), another European hall (E) and a 'Live Concert' setting.",
  [("Hall D in U.S.A.", V("0dB", "35ms", "1.0", "5", sd="5ms")),
   ("Hall E in Europe", V("0dB", "30ms", "1.0", "5", sd="5ms")),
   ("Live Concert", V("0dB", "45ms", "1.0", "5", sd="5ms"))]),
 ("CHURCH", 728, 839,
  "Very reverberant church-like spaces named Tokyo, Freiburg and Royaumont. These rows have no room-size or liveness preset; instead they are shaped by the three reverberation columns (long REV. TIME, high REV. LVL).",
  [("Tokyo", V("0dB", "40ms", sd="15ms", rev=("2.5s", "56%", "122ms"))),
   ("Freiburg", V("0dB", "95ms", sd="15ms", rev=("4.0s", "55%", "130ms"))),
   ("Royaumont", V("0dB", "69ms", sd="15ms", rev=("4.0s", "52%", "120ms")))]),
 ("JAZZ CLUB", 839, 952,
  "Small, close club acoustics named after three jazz venues: Village Gate, Village Vanguard and The Bottom Line.",
  [("Village Gate", V("0dB", "21ms", "1.0", "3", sd="5ms")),
   ("Village Vanguard", V("0dB", "26ms", "1.0", "5", sd="5ms")),
   ("The Bottom Line", V("0dB", "30ms", "1.0", "5", sd="5ms"))]),
 ("ROCK CONCERT", 952, 1063,
  "Lively rock-venue acoustics: The Roxy Theatre, Warehouse Loft and Arena. These use both the front-field columns and a short, quiet reverberation tail.",
  [("The Roxy Theatre", V("0dB", "15ms", "1.0", "5", sd="7ms", rev=("1.6s", "7%", "100ms"))),
   ("Warehouse Loft", V("0dB", "15ms", "1.0", "5", sd="8ms", rev=("2.0s", "6%", "160ms"))),
   ("Arena", V("0dB", "15ms", "1.0", "7", sd="8ms", rev=("2.0s", "8%", "120ms")))]),
 ("ENTERTAINMENT", 1063, 1174,
  "Programs for dance music, parties and video games: Disco, Party and Game/Amusement.",
  [("Disco", V("0dB", "26ms", "1.0", "5", sd="12ms", rev=("2.7s", "5%", "120ms"))),
   ("Party", V("0dB", "15ms", "1.0", "5", sd="12ms", rev=("2.5s", "4%", "140ms"))),
   ("Game/Amusement", V("0dB", "45ms", "1.0", "5", sd="12ms", rev=("2.5s", "10%", "130ms")))]),
 ("CONCERT VIDEO1", 1174, 1248,
  "Programs for music video material (Pop/Rock and DJ). From here down the rows also carry surround-field presets (S. INT. DLY, S. ROOM SIZE), and P. LIVENESS is no longer listed.",
  [("Pop/Rock", V("0dB", "21ms", "1.0", xpl="25ms", sd="5ms", sint="31ms", sroom="1.0", rev=("2.2s", "1%", "120ms"))),
   ("DJ", V("0dB", "23ms", "1.0", xpl="30ms", sd="5ms", sint="31ms", sroom="1.0"))]),
 ("CONCERT VIDEO2", 1248, 1322,
  "Programs for music video material of a classical kind (Classical/Opera and Pavilion).",
  [("Classical/Opera", V("0dB", "28ms", "1.0", xpl="30ms", sd="5ms", sint="31ms", sroom="1.0")),
   ("Pavilion", V("0dB", "23ms", "1.0", xpl="30ms", sd="5ms", sint="20ms", sroom="1.0", rev=("2.5s", "4%", "142ms")))]),
 ("TV THEATER", 1322, 1395,
  "Programs for television material: Mono Movie (old single-channel film sound) and Variety/Sports.",
  [("Mono Movie", V("0dB", "49ms", "1.0", sd="8ms", rev=("2.5s", "2%", "160ms"))),
   ("Variety/Sports", V("0dB", "10ms", "1.0", xpl="30ms", sd="8ms", sint="12ms", sroom="1.0", rev=("1.6s", "4%", "100ms")))]),
 ("MOVIE THEATER1", 1395, 1470,
  "Cinema programs (Spectacle and Sci-Fi). These rows use the PRO.LOGIC surround-delay column, so they decode stereo film soundtracks with Dolby Pro Logic.",
  [("70mm/DGTL/DTS Spectacle", V("0dB", "13ms", "1.0", pl="23ms", sd="15ms", sint="32ms", sroom="1.0")),
   ("70mm/DGTL/DTS Sci-Fi", V("0dB", "16ms", "1.0", pl="20ms", sd="15ms", sint="2ms", sroom="1.0"))]),
 ("MOVIE THEATER2", 1470, 1544,
  "Cinema programs (Adventure and General), built the same way as MOVIE THEATER1.",
  [("70mm/DGTL/DTS Adventure", V("0dB", "15ms", "1.0", pl="20ms", sd="15ms", sint="12ms", sroom="1.0")),
   ("70mm/DGTL/DTS General", V("0dB", "15ms", "1.0", pl="20ms", sd="15ms", sint="23ms", sroom="1.0"))]),
 ("DOLBY/DTS SUR.", 1544, 1618,
  "The plain surround decoders with little or no added sound field. 'Normal' only has surround-delay presets. 'Enhanced' adds a surround sound field, and it is the only row in the table with S. LIVENESS presets. Neither row has an EFCT TRIM preset.",
  [("Normal", V(pl="20ms", sd="5ms")),
   ("Enhanced", V(pl="20ms", sd="5ms", sint="19ms", sroom="1.0", slive="4"))]),
]

columns = []
for key, par, sig, unit, mn, mx, st, y0, y1 in C:
    col = {"key": key, "label": par if sig is None else par + " (" + sig + ")", "parameter": par}
    if sig is not None: col["inputSignal"] = sig
    col["unit"] = unit
    col["min"] = mn; col["max"] = mx; col["step"] = st
    col["meaning"] = PARAM[par]["meaning"] + ((" " + SIGNAL[sig]) if sig else "")
    col["meaningKind"] = "general"; col["confidence"] = PARAM[par]["confidence"]
    col["src"] = src([TX0, y0, TX1 - TX0, y1 - y0])
    columns.append(col)

parameters = []
seen = []
for key, par, sig, unit, mn, mx, st, y0, y1 in C:
    if par in seen: continue
    seen.append(par)
    subs = [c for c in C if c[1] == par]
    ylo = min(c[7] for c in subs); yhi = max(c[8] for c in subs)
    p = {"name": par, "expansion": PARAM[par]["expansion"], "unit": unit,
         "inputSignals": [c[2] for c in subs if c[2]] ,
         "columnKeys": [c[0] for c in subs],
         "meaning": PARAM[par]["meaning"], "kind": "general", "confidence": PARAM[par]["confidence"],
         "src": src([TX0, ylo, 315 - TX0, yhi - ylo])}
    if not p["inputSignals"]: del p["inputSignals"]
    parameters.append(p)

programs = []; groups = []; no = 0
for gi, (gname, gx0, gx1, gexp, progs) in enumerate(G, 1):
    n = len(progs); edges = [round(gx0 + (gx1 - gx0) * i / n) for i in range(n + 1)]
    groups.append({"groupNo": gi, "name": gname, "programTypes": [p[0] for p in progs],
                   "explain": gexp, "kind": "general", "confidence": "medium",
                   "src": src([gx0, TY0, gx1 - gx0, TY1 - TY0])})
    for i, (pname, vals) in enumerate(progs):
        no += 1
        ordered = {k: vals[k] for k in KEYS if k in vals}
        programs.append({"no": no, "groupNo": gi, "group": gname, "name": pname, "values": ordered,
                         "blank": [k for k in KEYS if k not in vals],
                         "src": src([edges[i], TY0, edges[i + 1] - edges[i], TY1 - TY0])})

# ---- SUPERIMPOSING table ----
SY0, SY1 = 2315, 3127
pairs = [  # (pageX-top, pageX-bottom, S row, V row, explain)
 (1824, 1898, ["S", "O", "O", "O (On screen)"], ["V", "O", "-", "X"],
  "The source feeds both an S-video and a composite picture, and a monitor is connected to the S-video monitor output: the on-screen display is laid over the picture on the S-video output only. Nothing is added to the composite output."),
 (1898, 1974, ["S", "O", "X", "X"], ["V", "O", "-", "O (On screen)"],
  "The source feeds both kinds of picture, but no monitor is connected to the S-video monitor output: the on-screen display moves to the composite output, laid over the picture."),
 (1974, 2050, ["S", "O", "O", "O (On screen)"], ["V", "X", "-", "X"],
  "The source feeds S-video only, and a monitor is connected to the S-video monitor output: the on-screen display is laid over the picture on the S-video output."),
 (2050, 2126, ["S", "O", "X", "X"], ["V", "X", "-", "O (Blue back)"],
  "The source feeds S-video only, but no monitor is connected to the S-video monitor output: the on-screen display goes to the composite output. There is no composite picture to lay it over, so it is shown on a plain blue background."),
 (2126, 2202, ["S", "X", "-", "X"], ["V", "O", "-", "X (On screen)"],
  "The source feeds composite video only: nothing is shown on the S-video output. For the composite output the manual prints \"X (On screen)\", which contradicts itself (X means NO, yet a display mode is named). By the logic of the other rows this is most likely a misprint for \"O (On screen)\", meaning the display is laid over the composite picture."),
 (2202, 2285, ["S", "X", "-", "O (Blue back)"], ["V", "X", "-", "O (Blue back)"],
  "The source feeds no picture at all: the on-screen display is shown on a plain blue background on both the S-video and the composite output."),
]
srows = []
for pi, (x0, x1, srow, vrow, exp) in enumerate(pairs, 1):
    mid = (x0 + x1) // 2
    for row, (a, b) in zip((srow, vrow), ((x0, mid), (mid, x1))):
        r = {"case": pi, "cells": row, "src": src([a, SY0, b - a, SY1 - SY0])}
        if pi == 5 and row[0] == "V":
            r["uncertain"] = True
            r["note"] = "Printed clearly as \"X (On screen)\" (checked at 2x). Probably a misprint for \"O (On screen)\": every other row that names a display mode is marked O. Recorded as printed."
        srows.append(r)
superimposing = {
 "title": "SUPERIMPOSING",
 "columns": [
   {"key": "terminal", "label": "Input LD, etc. / Terminal", "meaning": "Which of the two video paths the row describes: S = S-video, V = composite video."},
   {"key": "signal", "label": "Input LD, etc. / Signal", "meaning": "Whether the selected source (the manual's example is an LD player) is actually feeding a picture into that input terminal. O = yes, X = no."},
   {"key": "monitorConnection", "label": "Output / Monitor connection", "meaning": "Whether a monitor (TV) is connected to the S-video monitor output. O = connected, X = not connected, - = it makes no difference. It is only ever O or X on the S rows."},
   {"key": "superimposing", "label": "Superimposing", "meaning": "Whether the amplifier's on-screen display appears on that output. O = yes, X = no. \"(On screen)\" = the text is laid over the picture. \"(Blue back)\" = the text is shown on a plain blue background because there is no picture to lay it over."}],
 "headerRows": [["Input LD, etc.", "Output", "Superimposing"], ["Terminal", "Signal", "Monitor connection", ""]],
 "rows": srows,
 "cases": [{"case": i, "plain": p[4], "kind": "derived", "basis": "Reading the two printed rows of the case together with the legend (S, V, O, X, -).", "confidence": "medium"} for i, p in enumerate(pairs, 1)],
 "explains": "The amplifier can show its menus and status text on the TV by adding (\"superimposing\") them to the video it passes on to the monitor. It has two separate video paths, S-video and composite, so it has to decide which monitor output gets the text. The rows come in pairs (one S row and one V row per case, separated by the heavier rules), and each pair is one situation: which kinds of picture the source is feeding in, and whether a monitor is connected to the S-video monitor output. Summary: S-video output gets the text whenever a monitor is connected there and an S-video picture is present; otherwise the composite output gets it; with no usable picture the text is shown on a blue screen. For a repairer this table tells you where to look for the on-screen display before deciding the display circuit is faulty.",
 "explainsKind": "derived", "basis": "Structure of the printed table and its legend; the table itself gives no prose.", "confidence": "medium",
 "src": src([1750, SY0, 535, SY1 - SY0]),
 "titleSrc": src([1690, 2750, 52, 385]),
}

legend_lines = [
 ("S : S video signal", [2024, 2035, 36, 262], "S means the S-video path (picture carried as separate brightness and colour signals on a 4-pin mini-DIN socket)."),
 ("V : Composite video signal", [2062, 1935, 36, 362], "V means the composite video path (the whole picture on one yellow phono socket)."),
 ("O : YES", [2098, 2150, 34, 145], "A circle means yes."),
 ("X : NO", [2136, 2150, 34, 145], "A cross means no."),
 ("- : NO CARE", [2176, 2090, 34, 205], "A dash means it does not matter (\"don't care\")."),
]
legend = [{"text": t, "plain": p, "appliesTo": "SUPERIMPOSING", "src": src(b)} for t, b, p in legend_lines]
legend.append({"text": "* When MONTR is selected by using VCR3/DVD VIDEO OUT of SET MENU 10, \"Superimposing\" is indicated for the VCR3/DVD VIDEO OUT as well.",
               "plain": "If item 10 of the SET MENU is used to turn the VCR3/DVD VIDEO OUT sockets into a second monitor output (the setting called MONTR), the on-screen display is sent to those sockets too.",
               "appliesTo": "SUPERIMPOSING",
               "note": "The asterisk has no matching mark inside the table. The SET MENU table itself is on pdfPage 7 (manual page 5). The footnote writes VCR3/DVD; other pages write DVD/VCR3.",
               "src": src([2207, 1395, 82, 902])})

doc = {
 "_doc": ("DSP sound-field program presets from the PARAMETER TABLE and the SUPERIMPOSING table on pdfPage 6 (manual page 4). "
          "The page is printed sideways: to read it upright rotate the page image 90 degrees clockwise (view.py --rot 90). All bbox values are still in "
          "unrotated page pixels, so one table row is a tall thin strip (small w, large h) and one table column is a wide flat strip; pageOrientation gives the conversion. "
          "The table's sense matches the task sketch: programs are rows, parameters are columns. "
          "columns[] has one entry per printed value column (19). Four parameters are split by INPUT SIGNAL, so their keys are 'PARAMETER / INPUT SIGNAL' (e.g. 'S. DLY / AC-3'); "
          "each column also carries parameter, inputSignal, unit, and the printed MIN / MAX / STEP cells as min / max / step. meaning is my plain-language explanation (meaningKind + confidence say how sure it is; it is general Yamaha DSP knowledge, not printed). "
          "parameters[] lists the 11 parameter headings once each with an expansion of the abbreviation. inputSignals{} explains the INPUT SIGNAL sub-headings. "
          "groups[] lists the 12 printed DSP PROGRAM names with their PROGRAM TYPE rows and a short explanation. "
          "programs[] has one entry per printed PROGRAM TYPE row (30): values holds only the cells that are printed, as printed (unit included); blank lists the column keys printed empty. "
          "Fields beyond the sketch: programs[].no is simply the printed row order 1-30 and groupNo the printed group order 1-12 (the manual prints no numbers in this table). "
          "otherTables[0] is the SUPERIMPOSING table: rows[].cells are the four printed cells in column order, rows[].case groups the S and V rows that belong together (1-6), cases[] gives a plain reading of each pair. "
          "legend[] holds the printed legend lines and footnote (they belong to SUPERIMPOSING; the PARAMETER TABLE has no legend). observations[] are patterns I derived from the numbers."),
 "_task": "T02",
 "_pages": [6],
 "pageOrientation": {
   "printedSideways": True,
   "toReadUpright": "rotate the page image 90° clockwise",
   "uprightFromPage": "uprightX = 3509 - pageY ; uprightY = pageX",
   "pageSize": [2480, 3509],
   "note": "The printed page number 4 and the DSP-A1 tab are also sideways. The upright top of the table is the left side of the page image."},
 "title": "PARAMETER TABLE",
 "titleSrc": src([205, 2700, 52, 440]),
 "tableSrc": src([TX0, TY0, TX1 - TX0, TY1 - TY0]),
 "headerRows": [
   {"label": "PARAMETER", "plain": "Name of the adjustable setting.", "src": src([266, TY0, 49, 2487])},
   {"label": "INPUT SIGNAL", "plain": "Kind of input signal a sub-column applies to. Empty where the parameter has a single column.", "src": src([315, TY0, 37, 2487])},
   {"label": "MIN", "plain": "Lowest value the user can set.", "src": src([352, TY0, 38, 2487])},
   {"label": "MAX", "plain": "Highest value the user can set.", "src": src([390, TY0, 37, 2487])},
   {"label": "STEP", "plain": "Size of one adjustment step.", "src": src([427, TY0, 39, 2487])},
   {"label": "DSP PROGRAM | PROGRAM TYPE", "plain": "Headings of the two left-hand label columns: the program selected on the amplifier, and the variation (sub-program) within it. The rest of this row is empty.", "src": src([466, TY0, 37, TY1 - TY0])}],
 "columns": columns,
 "parameters": parameters,
 "inputSignals": [{"label": k, "meaning": v, "kind": "general", "confidence": "medium"} for k, v in SIGNAL.items()],
 "groups": groups,
 "programs": programs,
 "otherTables": [superimposing],
 "legend": legend,
 "observations": [
   {"text": "Every row that has AC-3 and DTS cells prints the same value in both: the Dolby Digital and DTS presets are identical throughout.", "kind": "derived", "basis": "All 30 rows compared column by column.", "confidence": "high"},
   {"text": "EFCT TRIM is 0dB in all 28 rows that have it; the two DOLBY/DTS SUR. rows leave it empty.", "kind": "derived", "basis": "EFCT TRIM column.", "confidence": "high"},
   {"text": "The S. DLY sub-columns for 2-channel input are filled for only 11 rows: PRO.LOGIC for the four MOVIE THEATER rows and the two DOLBY/DTS SUR. rows; Except PRO LOGIC for the four CONCERT VIDEO rows and TV THEATER Variety/Sports. The 18 music rows (CONCERT HALL 1 to ENTERTAINMENT) and TV THEATER Mono Movie have no 2-channel surround-delay preset, only AC-3 / DTS ones.", "kind": "derived", "basis": "S. DLY columns.", "confidence": "high"},
   {"text": "P. LIVENESS is preset only for the music programs CONCERT HALL 1, CONCERT HALL 2, JAZZ CLUB, ROCK CONCERT and ENTERTAINMENT (always 5, except Village Gate 3 and Arena 7). CHURCH has neither P. ROOM SIZE nor P. LIVENESS.", "kind": "derived", "basis": "P. ROOM SIZE and P. LIVENESS columns.", "confidence": "high"},
   {"text": "Every room-size cell that is filled, front or surround, is 1.0.", "kind": "derived", "basis": "P. ROOM SIZE and S. ROOM SIZE columns.", "confidence": "high"},
   {"text": "S. LIVENESS is preset in one row only: DOLBY/DTS SUR. Enhanced (4 for 2CH, AC-3 and DTS).", "kind": "derived", "basis": "S. LIVENESS columns.", "confidence": "high"},
   {"text": "The three reverberation columns are filled together or not at all: 13 rows have them (CHURCH x3, ROCK CONCERT x3, ENTERTAINMENT x3, CONCERT VIDEO1 Pop/Rock, CONCERT VIDEO2 Pavilion, TV THEATER x2).", "kind": "derived", "basis": "REV. TIME / REV. LVL / REV. DLY columns.", "confidence": "high"},
   {"text": "The MOVIE THEATER program types are printed with three alternative name prefixes, '70mm/DGTL/DTS'. The same rows have separate surround-delay presets for PRO.LOGIC, AC-3 and DTS, so the prefix most likely follows the decoder in use: 70mm with Dolby Pro Logic (2-channel) sources, DGTL with Dolby Digital (AC-3), DTS with DTS.", "kind": "derived", "basis": "Program names plus the S. DLY sub-columns of the same rows; the table does not say this in words.", "confidence": "medium"},
   {"text": "What the table is for in service work: these are the values the amplifier holds when its memory is at factory state. If a set comes back from a memory reset or a microprocessor / backup-memory repair showing different numbers, or if a customer complains that a program sounds wrong, comparing the on-screen parameters with this table separates a changed user setting from a real fault.", "kind": "general", "confidence": "medium"}],
}
out = os.path.join(ROOT, 'data', 'manual', 'dsp-programs.json')
json.dump(doc, open(out, 'w'), ensure_ascii=False, indent=2)
print(out, len(columns), 'columns', len(programs), 'programs', len(groups), 'groups', len(srows), 'superimposing rows', sum(len(p['values']) for p in programs), 'filled cells')
