# -*- coding: utf-8 -*-
import json
P=58; MP="70"
def src(b=None):
    s={"pdfPage":P,"manualPage":MP}
    if b: s["bbox"]=b
    return s
D={}
D["_doc"]=("Schematic sheet pdfPage 58, printed sheet code E-70/J-68 (export manual page 70 / Japanese manual page 68): "
 "'SCHEMATIC DIAGRAM (DSP-3, 4 & 6)'. Shape follows work/tasks/SCHEMATIC_SCHEMA.md (sheet, summary, regions, ics, transistors, connectors, switches, "
 "tables, notes, symbols, signalPaths, crossSheet). Coordinates are page pixels of work/pages/full/p-58.png (7009x4946), bbox=[x,y,w,h], at=[cx,cy]. "
 "Fields added beyond the schema: sheet.sheetCode (the code printed in the corner; other sheets refer to this one as 'P-E70/J68'); sheet.boardOutlines "
 "(bbox of each P.C.B. frame drawn on the sheet); display (the fluorescent tube V901 with its full pin map as drawn, each pin with label, printed DC voltage "
 "and which driver pin / buffer transistor feeds it); bufferedLines (which tube lines pass through an emitter-follower transistor); keyLadder (resistance "
 "seen by the KEY line for every key, with the DIAG standard value it produces); diodes and passives (complete list for this small sheet: ref, value, "
 "mark = the legend symbol printed beside it, at, what it connects); insets (IC pin-out drawing and block diagram printed on the sheet, transcribed); "
 "regions[].nets (connections traced by reading the sheet). Text fields 'beginner'/'plain' are rewrites for readers without electronics background; "
 "everything with kind='derived' is this task's reasoning from the sheet and from the cross-checked pages named in 'basis'. "
 "'~' in a voltage value is the mark the sheet prints on lines that carry display pulses (no DC value printed).")
D["_task"]="T13"; D["_pages"]=[58]
D["sheet"]={
 "pdfPage":P,"manualPage":MP,"sheetCode":"E-70/J-68","title":"SCHEMATIC DIAGRAM (DSP-3, 4 & 6)","size":[7009,4946],
 "boards":["DSP (3)","DSP (4)","DSP (6)"],
 "boardOutlines":[
   {"board":"DSP (3)","bbox":[822,400,4290,3995],"note":"chain-line frame; printed label 'DSP(3)' at [5082,4300,170,75]"},
   {"board":"DSP (4)","bbox":[5404,3434,917,507],"note":"solid frame; printed label 'DSP(4)' at [6140,3868,160,60]"},
   {"board":"DSP (6)","bbox":[5531,2727,542,322],"note":"chain-line frame; printed label 'DSP(6)' at [5892,2975,160,60]. C model only (see tables[0] and pdfPage 42)."}],
 "designatorSeries":"DSP (3) and DSP (4): 900-series (IC901-902, Q901/Q908-Q916, R901-R936, C901-C915, D901-D902, SW901-SW909, CB901-902, W901-902, V901, U901). DSP (6): 700-series (SW701, CB701-702, W701-702).",
 "gridRefs":{"cols":"A-K","rows":"1-8",
   "colEdges":[388,909,1498,2084,2669,3254,3842,4435,5021,5607,6195,6786],
   "rowEdges":[88,606,1195,1782,2372,2963,3555,4144,4733],
   "note":"Column letters B-K are printed along the top edge (A falls at the cut-off left margin); row numbers 1-8 down the left edge. Edges measured from the tick marks. Cross-check: the FUNCTION sheet (pdfPage 57) points to CB901 as 'P-E70/J68 I-5' and the MAIN sheet (pdfPage 61) points to W901 as 'P-E70/J68 A-4' - both fall in those cells."},
 "src":src([440,190,1650,130])}
D["summary"]={
 "beginner":("This sheet shows the three small circuit boards behind the front panel. The biggest, DSP (3), carries the blue-green glowing display, "
  "the two chips that light it, the POWER key, the TAPE 2 MON key and the little 'eye' that receives the remote control's infrared light. "
  "DSP (4) is a strip of seven push keys (the SET MENU, PROGRAM, EFFECT and INPUT MODE keys behind the front door). DSP (6) is a single slide switch, the 4 Ω / 8 Ω speaker-impedance selector, fitted to the Canadian model only. "
  "The display is a vacuum fluorescent tube: a flat glass tube with a thin heated wire (the filament) that gives off electrons, and hundreds of tiny phosphor dots that glow when electrons hit them. "
  "The two driver chips receive the text to show from the amplifier's main computer over a few signal wires and switch the dots on and off thousands of times a second, one character position at a time, so fast that the eye sees a steady picture. "
  "If the display is dark, dim or shows rubbish, or if the front keys or the remote stop working while the sound is fine, this is the sheet to look at."),
 "technician":("DSP (3): V901 (Futaba-style 32-BT-04G, 138-pin dot-matrix VFD, part VZ524400) is split into two electrically separate halves. Half A = upper character row 1GA-15GA (5x7 dots) plus grid 16GA carrying every indicator; "
  "half B = lower row 1GB-16GB. Each half has 16 grids and 35 anodes and its own Sanyo LC75710NE dot-matrix FL controller/driver with character-generator ROM: IC902 ('A') and IC901 ('B'). "
  "Both share SCK/SDT (LC75710 CL/DI) and the reset /FLR from the main CPU on FUNCTION (1); chip enables are separate (CEL1 -> CELA/IC902, CEL2 -> CELB/IC901), all through 470 ohm series resistors R923-R926. "
  "One RC oscillator (R906 10 k / C905 33 pF) on IC901 clocks both chips (IC901 OSCO -> IC902 OSCI) so the two scans stay in step. VDD = +5D 5.1 V (D901 MTZJ5.1B across it), VFL = VP -31.4 V from the -VP regulator on MAIN (3). "
  "Ten heavily loaded lines (grid 16GA and the indicator anodes P14A, P15A, P26A, P27A, P28A, P30A-P33A) are buffered by 2SC2412K emitter followers (collector +5D, 82 k emitter pull-down to VP). "
  "Filament: AC from the transformer via MAIN (3) on FL1/FL2 to F1 (pins 1-3,136-138) and F2 (pins 67-72); R935/R936 (100 ohm each) form a centre tap that D902 (MTZJ6.8B) holds about 6 V above VP (-25.3 V) as cut-off bias. "
  "U901 SPS-424-1 IR receiver (VC = +5M standby 5 V, VO = REM), SW909 POWER (PSW to +5M), SW908 TAPE 2 MON (KEY to G, 0 ohm). "
  "DSP (4): seven tact switches SW901-SW907 on a resistor ladder R902-R909 to the single KEY A/D line (10 k pull-up R11 on FUNCTION). DSP (6), C model only: SW701 (VZ075500, safety part) is the MAIN 4 Ω / 8 Ω IMPEDANCE SELECTOR, a two-pole changeover slide switch whose two isolated poles connect the separate W701 and W702 leads to MAIN (3) to the two red (RE, 8 Ω) leads at CB701 or the two blue (BE, 4 Ω) leads at CB702.")}
json.dump(D,open('/Users/karan-vijayakumar/Downloads/dsp-a1/work/tmp/T13-p58-part0.json','w'),ensure_ascii=False,indent=2)
print('ok')
