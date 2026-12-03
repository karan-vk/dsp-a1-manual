# -*- coding: utf-8 -*-
import json
P=59; MP="71"
ROOT='/Users/karan-vijayakumar/Downloads/dsp-a1/'
def src(b=None):
    s={"pdfPage":P,"manualPage":MP}
    if b: s["bbox"]=b
    return s
def fm(symptom,suspects,why,check,conf="medium"):
    return {"symptom":symptom,"suspects":suspects,"why":why,"check":check,"kind":"derived","confidence":conf}
D={}
D["_doc"]=("Schematic sheet pdfPage 59, printed sheet code E-71/J-69 (export manual page 71 / Japanese manual page 69): 'SCHEMATIC DIAGRAM (TONE CON)'. "
 "Shape follows work/tasks/SCHEMATIC_SCHEMA.md (sheet, summary, regions, ics, transistors, connectors, jacks, trimmers, switches, tables, notes, symbols, signalPaths, crossSheet). "
 "Coordinates are page pixels of work/pages/full/p-59.png (7009x4946), bbox=[x,y,w,h], at=[cx,cy]. Fields added beyond the schema: sheet.sheetCode; sheet.boardOutlines (frame of each of the seven "
 "TONECON P.C.B.s as drawn); regions[].nets (connections traced on the sheet); resistorLadders (REC OUT selector ladder with the DIAG value of every position); diodes; insets (IC pin-out drawings "
 "printed on the sheet, transcribed); potentiometers are listed under 'trimmers' with kind='front-panel control' because the schema has no separate list (they are user controls, not service adjustments). "
 "A printed 'O' beside an IC or transistor pin is the DC reading 0 V and is recorded as value '0'. Text in 'beginner'/'plain' is a rewrite for readers without electronics background; "
 "everything marked kind='derived' is this task's reasoning from the sheet and from the cross-checked pages named in 'basis'. Passive parts are listed only where they matter to the explanation "
 "(a later pass locates every R/C).")
D["_task"]="T13"; D["_pages"]=[59]
D["sheet"]={
 "pdfPage":P,"manualPage":MP,"sheetCode":"E-71/J-69","title":"SCHEMATIC DIAGRAM (TONE CON)","size":[7009,4946],
 "boards":["TONECON (1)","TONECON (2)","TONECON (3)","TONECON (4)","TONECON (5)","TONECON (6)","TONECON (7)"],
 "boardOutlines":[
  {"board":"TONECON (1)","bbox":[505,565,3305,3243],"note":"L-shaped chain-line frame: full height on the left (x 505-2050), and from y 1860 down across to x 3810. Printed label at [3526,3726,250,58]. Caption words on the sheet: TONE AMP, BUFFER, AUDIO MUTE, H.P. MUTE, H.P. AMP / PHONES AMP."},
  {"board":"TONECON (2)","bbox":[2175,505,1145,1137],"note":"caption TONE CONTROL; label at [3020,1565,268,58]"},
  {"board":"TONECON (3)","bbox":[3332,505,430,1137],"note":"caption RECOUT SEL.; label at [3500,1565,248,58]"},
  {"board":"TONECON (4)","bbox":[4925,2182,1000,1625],"note":"captions VOL., MOTOR DRIVE, INPUT SEL.; label at [4945,3733,270,58]"},
  {"board":"TONECON (5)","bbox":[3810,783,1158,855],"note":"no caption (interconnect board); label at [4680,1518,262,52]"},
  {"board":"TONECON (6)","bbox":[5022,505,606,1540],"note":"caption VIDEO-AUX; label at [5083,1962,258,58]"},
  {"board":"TONECON (7)","bbox":[4070,2567,484,835],"note":"caption PHONES; label at [4094,3328,268,55]"}],
 "designatorSeries":"TONECON (1), (2), (3), (6), (7): 800-series (IC801-804, Q801-804, D801-802, VR801-803, SW801, SW803, R801-R872, C801-C858, CB801-805, W801-805, PJ801, JK801-802, J881-884). TONECON (4): 300-series (IC302, SW301, D302, C302-C305, CB301-302). TONECON (5): 500-series connectors only (CB501, CB502, CB504, CB505).",
 "gridRefs":{"cols":"A-L","rows":"1-8",
   "colEdges":[90,607,1195,1782,2370,2955,3542,4131,4716,5306,5898,6486],
   "rowEdges":[93,581,1170,1758,2348,2940,3529,4118,4712],
   "note":"Letters A-L along the top edge, numbers 1-8 down the left edge; edges measured from the tick marks (the L column runs off the right edge of the scan). Cross-check: the FUNCTION sheet (pdfPage 57) points to CB801 as 'P-E71/J69 A-4' and to CB301 as 'P-E71/J69 I-6'; both land in those cells."},
 "src":src([190,225,1470,80])}
D["summary"]={
 "beginner":("This sheet covers seven small boards that sit behind the lower part of the front panel. Together they do the 'hands-on' audio jobs: the BASS, TREBLE and BALANCE knobs and the BASS EXTENSION switch for the front left/right and centre speakers; "
  "the headphone amplifier and PHONES socket; the REC OUT selector knob; the INPUT SELECTOR knob; the chip that turns the motor of the big volume knob when you use the remote; and the VIDEO AUX sockets on the front. "
  "Sound for the front left, front right and centre channels arrives from the main signal board, is shaped by the tone controls, and goes back again - so a fault here affects those three channels (and the headphones) but not the rear or effect speakers. "
  "Typical age-related troubles are crackling or drop-outs when a knob is turned, one channel quieter than the other, no sound in the headphones, an input knob that skips, or a volume knob that no longer follows the remote."),
 "technician":("TONECON (1): tone amplifiers IC801 (NJM2068LD, L = pins 5/6/7, R = 3/2/1) and half of IC803 (C = 3/2/1), non-inverting, with their feedback dividers closed through the pots on TONECON (2) (nodes L-/R-/C-; 150 k DC feedback, 1 uF to a 4.7 k foot). "
  "Output via 47 uF to TONECON (2): VR801 16 k x3 (bass: series R//0.1 uF in the feedback arm for boost, in the output arm for cut), VR802 20 k x3 centre-tapped (treble: 0.022 uF + 560 ohm from wiper to ground), VR803 30 k MN balance (L/R only), SW801 BASS EXTENSION (C801/C802 0.047 uF + R802 18 k bootstrapped high-pass ahead of the tone amp, L/R only; spec +6 dB at 70 Hz). "
  "Return to unity-gain buffers IC802 (uPC4570HA; L pins 4/3/2, R 6/7/8) -> TOL/TOR to FUNCTION; centre returns to the second half of IC803 (gain 1 + 3.3 k/1.5 k = 3.2) -> TOC. "
  "Headphone branch from the buffer outputs: 10 uF, 1 k series, AUDIO MUTE Q801/Q802 (2SD1915F shunt through 110 ohm = -20 dB, control AMT), H.P. MUTE Q803/Q804 (direct shunt, control HMT), 33 uF, IC804 NJM4556AL non-inverting x8.5 on +/-11.8 V (R852/R859 220 ohm + D801/D802), 100 ohm series to W804A -> TONECON (7) JK802 with plug-detect contact /HPI. "
  "TONECON (3): SW803 REC OUT selector as a 7-step resistor ladder (0 to 14.9 k) on the REC A/D line. TONECON (4): IC302 LB1641 bridge driver for the motorised volume (IN = VUP/VDN, OUT = VUO/VDO, +10 V), SW301 EC16B rotary encoder (IPA/IPB) as INPUT SELECTOR. "
  "TONECON (5): passive interconnect between DSP (5) and VIDEO (4) for the audio of LD/TV/VCR1-3 (play and rec). TONECON (6): front VIDEO AUX jacks (audio L/R, composite, S-video) with 470 ohm/47 k/470 pF and 75 ohm terminations. Supplies +/-15 V, +5D1, +5D2, -5 V arrive from VIDEO (3) on W805 and are passed on to FUNCTION through CB801.")}
json.dump(D,open(ROOT+'work/tmp/T13-p59-part0.json','w'),ensure_ascii=False,indent=2)
print('ok')
