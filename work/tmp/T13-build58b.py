# -*- coding: utf-8 -*-
import json
P=58; MP="70"
ROOT='/Users/karan-vijayakumar/Downloads/dsp-a1/'
def src(b=None):
    s={"pdfPage":P,"manualPage":MP}
    if b: s["bbox"]=b
    return s
D=json.load(open(ROOT+'work/tmp/T13-p58-part0.json'))
def fm(symptom,suspects,why,check,conf="medium"):
    return {"symptom":symptom,"suspects":suspects,"why":why,"check":check,"kind":"derived","confidence":conf}
R=[]
# ---------------------------------------------------------------- regions
R.append({
 "id":"dsp3-fl-tube","name":"Fluorescent display tube V901","printedLabel":"V901 32-BT-04G","bbox":[1880,2040,2260,300],"board":"DSP (3)","category":"display",
 "beginner":("This long box is the display itself: a sealed glass tube. Inside, a hair-thin wire (the filament, pins marked F1 and F2) is kept faintly warm so that it gives off electrons. "
   "Each character position has a fine metal mesh in front of it (a 'grid', pins 1GA-16GA and 1GB-16GB) and behind the mesh a pattern of dots coated with phosphor (the 'anodes', pins P1A-P35A and P1B-P35B). "
   "A dot lights only when its grid AND its anode are both switched positive at the same instant. The tube is wired as two separate halves: half A is the upper line of text plus all the small indicator words and arrows, half B is the lower line of text. "
   "A healthy tube is evenly bright; an old one is dim or patchy, and one that has lost its vacuum (cracked glass, silvery patch turned milky white) shows nothing."),
 "technician":("32-BT-04G, 138-pin positions (109 used; pin map in 'display.pins', identical to the PIN CONNECTION table on pdfPage 24). Top row of the symbol = pins 138..70, bottom row = pins 1..69. "
   "Half A: grids 1GA-16GA (pins 133-130, 123-112), anodes P1A-P35A (pins 101-75 and 102-111). Half B: grids 1GB-16GB (pins 32-47), anodes P1B-P35B (pins 64-48, 31-16, 9-6). "
   "Per pdfPage 23-24: 1GA-15GA are the 15 upper 5x7 characters, 1GB-16GB the 16 lower characters, anode name c-rA/B = column c, row r of every character in that half; grid 16GA lights only indicators through P14A-P35A. "
   "Filament F1 = pins 1,2,3,136,137,138 (all tied, fed from FL1); F2 = pins 67-72 (all tied, fed from FL2); both ends read -25.1 V DC. "
   "Pins 12,13,126,127 are labelled 'Fd' (-25.0 V): 126/127 are returned to VP through R920 47 k in parallel with C903 0.1 uF, 12/13 are only linked to each other. Pins 10,15,124,129 are 'IC' (internal connection, nothing wired). "
   "Typical DC readings with a 10 M-ohm meter: grids about -30.0 V (A) / -29.9 V (B), anodes between about -25.6 and -31.4 V depending on how many dots are lit; these are averages of a pulse train swinging between VP (-31.4 V, off) and about +5 V (on)."),
 "keyComponents":[
   {"ref":"V901","type":"32-BT-04G","role":"dot-matrix vacuum fluorescent display, 2 x (16 grids x 35 anodes)","at":[2994,2188]},
   {"ref":"R920","type":"47K (chip)","role":"returns the Fd pins 126/127 to VP","at":[2278,2065]},
   {"ref":"C903","type":"0.1 (ceramic tubular)","role":"in parallel with R920, Fd to VP","at":[2312,2065]}],
 "signalsIn":[{"name":"1GA-15GA, P1A-P13A, P16A-P25A, P29A, P34A, P35A","from":"dsp3-fl-driver-a"},{"name":"16GA, P14A, P15A, P26A-P28A, P30A-P33A (buffered)","from":"dsp3-anode-buffers"},
   {"name":"1GB-16GB, P1B-P35B","from":"dsp3-fl-driver-b"},{"name":"FL1 / FL2 (filament)","from":"dsp3-filament-supply"}],
 "signalsOut":[],
 "supplies":["FL1/FL2 filament AC riding on about -25 V DC","VP (-31.4 V) as the 'off' level of every grid and anode"],
 "voltages":[
   {"where":"F1 (pins 138,137,136)","value":"-25.1","unit":"V","at":[1950,2070]},{"where":"F1 (pins 1,2,3)","value":"-25.1","unit":"V","at":[1950,2285]},
   {"where":"F2 (pins 72,71,70)","value":"-25.1","unit":"V","at":[4008,2070]},{"where":"F2 (pins 67,68,69)","value":"-25.1","unit":"V","at":[4008,2290]},
   {"where":"Fd (pins 127,126)","value":"-25.0","unit":"V","at":[2262,2085]},{"where":"Fd (pins 12,13)","value":"-25.0","unit":"V","at":[2280,2270]},
   {"where":"1GA-15GA (pins 133-130,123-113), each","value":"-30.0","unit":"V","at":[2400,2075]},{"where":"16GA (pin 112)","value":"-30.2","unit":"V","at":[2730,2068]},
   {"where":"1GB-16GB (pins 32-47), each","value":"-29.9","unit":"V","at":[3120,2318]},
   {"where":"P28A (pin 104)","value":"-29.1","unit":"V","at":[2977,2062]},{"where":"P27A (pin 103)","value":"-31.3","unit":"V","at":[3008,2062]},
   {"where":"P5A (pin 97)","value":"-30.8","unit":"V","at":[3198,2068]},{"where":"P7A (pin 95)","value":"-30.8","unit":"V","at":[3262,2068]},{"where":"P9A (pin 93)","value":"-30.8","unit":"V","at":[3324,2068]},
   {"where":"P12A (pin 90)","value":"-30.8","unit":"V","at":[3418,2068]},{"where":"P13A (pin 89)","value":"-28.3","unit":"V","at":[3450,2068]},{"where":"P14A (pin 88)","value":"-31.4","unit":"V","at":[3480,2068]},
   {"where":"P22A (pin 78)","value":"-30.9","unit":"V","at":[3795,2052]},{"where":"P24A (pin 76)","value":"-30.9","unit":"V","at":[3858,2052]},
   {"where":"P28B (pin 8)","value":"-30.5","unit":"V","at":[2137,2318]},{"where":"P15B (pin 48)","value":"-28.1","unit":"V","at":[3380,2320]},{"where":"P10B (pin 53)","value":"-28.1","unit":"V","at":[3537,2320]},
   {"where":"P9B (pin 54)","value":"-30.7","unit":"V","at":[3570,2320]},{"where":"P8B (pin 55)","value":"-30.7","unit":"V","at":[3601,2320]},{"where":"P7B (pin 57)","value":"-30.7","unit":"V","at":[3665,2320]},
   {"where":"P5B (pin 60)","value":"-25.6","unit":"V","at":[3757,2320]},{"where":"P4B (pin 61)","value":"-28.1","unit":"V","at":[3788,2320]},{"where":"P3B (pin 62)","value":"-28.1","unit":"V","at":[3820,2320]},{"where":"P2B (pin 63)","value":"-28.1","unit":"V","at":[3852,2320]}],
 "failureModes":[
   fm("Display dim all over, or dimmer at one end, after many years of use",["V901"],"Phosphor and filament emission wear out with hours of use; the tube cannot be repaired.",
      "First prove the supplies: VP about -31.4 V, +5D 5.1 V, filament about -25 V DC on both F1 and F2 with the AC filament voltage between them (the MAIN sheet prints AC 6.9 V at the transformer). If all are right and the DIMMER setting is at full, the tube itself is tired. Replace V901 (VZ524400).","medium"),
   fm("Nothing on the display at all, sound and keys work",["V901","W901","R112 on MAIN (3)","Q103/D104 on MAIN (3)"],"No filament heating, no VP, or the tube has lost its vacuum.",
      "Look at the tube in a dark room: the filament wires should glow a very faint dull orange. Measure FL1 and FL2 at W901 (about -25 V DC to DG, a few volts AC between them) and VP at W901 pin 3 (-31.4 V). A getter spot that has turned white means air has entered the tube.","medium"),
   fm("One dot row, one dot column or one character position missing in every character of one text line",["V901 pin solder joints","IC901/IC902 pin solder joints"],
      "One anode line (same dot in all characters of that half) or one grid line (one whole character) is open between driver and tube. The tube has 109 soldered pins along two long edges that flex with heat.",
      "Use the pin map: e.g. anode P3A = column 3, row 1 of the upper line = V901 pin 99 = IC902 pin 3. Check continuity from the driver pin to the tube pin and re-solder.","high")],
 "src":src([1880,2040,2260,300])})

R.append({
 "id":"dsp3-fl-driver-a","name":"FL driver A (IC902) - upper text line and indicators","printedLabel":"FL DRIVER / IC902 LC75710NE A","bbox":[2920,690,790,760],"board":"DSP (3)","category":"display",
 "beginner":("One of the two 'display driver' chips. The main computer sends it the characters to show as a stream of bits on three wires; the chip looks up the dot pattern for each character in its built-in table and then switches the tube's grids and dots on and off in a fast repeating scan. "
   "This chip looks after the upper line of text and all the indicator symbols (DOLBY DIGITAL, DTS, the input arrows, SLEEP and so on). If the upper line or the indicators are missing or scrambled while the lower line is fine, suspect this chip or its connections."),
 "technician":("IC902 LC75710NE (QFP-64), marked 'A'. Pins 1-35 = AM1-AM35 -> P1A-P35A; pins 54-49 = G1-G6 -> 1GA-6GA; pins 48-44 = G7-G11 -> 7GA-11GA; pins 43-39 (AA8/G12..AA4/G16) used as grids -> 12GA-16GA; pins 36-38 (AA1-AA3) not connected. "
   "Pin 55 VFL = VP (-31.4 V); pins 56 (TEST) and 57 (VSS) = DG; pin 58 OSCO not connected; pin 59 OSCI (2.6 V) takes the clock from IC901's oscillator; pin 60 VDD = +5D (5.1 V), decoupled by C902; pin 61 /RES = /FLR (4.8 V), with C904 0.1 uF to DG; "
   "pin 62 CE = CELA (from CEL1 via R925 470); pin 63 CL = SCK (R923 470); pin 64 DI = SDT (R924 470). Outputs are P-channel high-side switches to VDD with pull-downs to VFL, so every output idles at VP. "
   "Grid DC averages -30.0 V (16GA -29.9 V at the pin). Nine anode outputs and 16GA go to the tube through the emitter followers in 'dsp3-anode-buffers'."),
 "keyComponents":[
   {"ref":"IC902","type":"LC75710NE","role":"dot-matrix FL controller/driver for half A","at":[3324,1077]},
   {"ref":"C902","type":"0.1/25","role":"+5D decoupling (pin 60 line to DG)","at":[1406,1140]},
   {"ref":"C904","type":"0.1/25","role":"/FLR (reset) line to DG","at":[1345,1218]}],
 "signalsIn":[{"name":"SCK, SDT, CELA (=CEL1), /FLR","from":"dsp3-cpu-interface"},{"name":"clock (OSCI)","from":"dsp3-fl-oscillator"}],
 "signalsOut":[{"name":"1GA-15GA, P1A-P13A, P16A-P25A, P29A, P34A, P35A","to":"dsp3-fl-tube"},{"name":"16GA, P14A, P15A, P26A-P28A, P30A-P33A","to":"dsp3-anode-buffers"}],
 "supplies":["+5D","VP","DG"],
 "voltages":[
   {"where":"IC902 pin 49 (6GA)","value":"-30.0","unit":"V","at":[2958,822]},{"where":"IC902 pin 50 (5GA)","value":"-30.0","unit":"V","at":[2958,855]},{"where":"IC902 pin 51 (4GA)","value":"-30.0","unit":"V","at":[2958,886]},
   {"where":"IC902 pin 52 (3GA)","value":"-30.0","unit":"V","at":[2958,918]},{"where":"IC902 pin 53 (2GA)","value":"-30.0","unit":"V","at":[2958,950]},{"where":"IC902 pin 54 (1GA)","value":"-30.0","unit":"V","at":[2958,980]},
   {"where":"IC902 pin 55 (VP)","value":"-31.4","unit":"V","at":[2958,1012]},{"where":"IC902 pin 56 (DG)","value":"0","unit":"V","at":[2982,1043]},{"where":"IC902 pin 57 (DG)","value":"0","unit":"V","at":[2982,1072]},
   {"where":"IC902 pin 59 (OSCI)","value":"2.6","unit":"V","at":[2962,1137]},{"where":"IC902 pin 60 (+5D)","value":"5.1","unit":"V","at":[2970,1167]},{"where":"IC902 pin 61 (/FLR)","value":"4.8","unit":"V","at":[2973,1198]},
   {"where":"IC902 pin 62 (CELA)","value":"0","unit":"V","at":[2982,1228]},{"where":"IC902 pin 63 (SCK)","value":"0.1","unit":"V","at":[2970,1260]},{"where":"IC902 pin 64 (SDT)","value":"0.1","unit":"V","at":[2970,1292]},
   {"where":"IC902 pins 48-40 (7GA-15GA), each","value":"-30.0","unit":"V","at":[3198,710]},{"where":"IC902 pin 39 (16GA)","value":"-29.9","unit":"V","at":[3353,705]},
   {"where":"IC902 pin 28 (P28A)","value":"-28.1","unit":"V","at":[3675,950]},{"where":"IC902 pin 27 (P27A)","value":"-30.5","unit":"V","at":[3678,980]},
   {"where":"IC902 pin 24 (P24A)","value":"-30.9","unit":"V","at":[3678,1077]},{"where":"IC902 pin 22 (P22A)","value":"-30.9","unit":"V","at":[3678,1137]},
   {"where":"IC902 pin 5 (P5A)","value":"-30.8","unit":"V","at":[3198,1425]},{"where":"IC902 pin 7 (P7A)","value":"-30.8","unit":"V","at":[3260,1425]},{"where":"IC902 pin 9 (P9A)","value":"-30.8","unit":"V","at":[3322,1425]},
   {"where":"IC902 pin 12 (P12A)","value":"-30.8","unit":"V","at":[3415,1425]},{"where":"IC902 pin 13 (P13A)","value":"-28.3","unit":"V","at":[3445,1430]},{"where":"IC902 pin 14 (P14A)","value":"-30.6","unit":"V","at":[3478,1430]}],
 "failureModes":[
   fm("Upper text line and all indicators blank or frozen; lower line normal",["IC902","R925","CB901 pin CEL1","IC902 solder joints"],"Driver A is not being addressed (its chip-enable CELA is missing) or the chip is dead.",
      "With the set on, IC902 pin 60 = 5.1 V, pin 55 = -31.4 V, pin 61 (/FLR) = 4.8 V, pin 59 (OSCI) about 2.6 V DC (an oscillation on a scope). Pin 62 (CELA) rests at 0 V and should show short positive bursts whenever the display text changes. If supplies, clock and bus are present but the grids 1GA-16GA sit at exactly -31.4 V with no pulses, replace IC902.","medium"),
   fm("Random or wrong characters on the upper line only",["IC902","C902","C904"],"Corrupted serial data into one chip or a glitching reset line.",
      "Check /FLR is a clean 4.8 V (not sagging - C904/C907 leaky, R910), and that SCK/SDT pulses at pins 63/64 look the same as on IC901.","low")],
 "src":src([2920,690,790,760])})

R.append({
 "id":"dsp3-fl-driver-b","name":"FL driver B (IC901) - lower text line","printedLabel":"FL DRIVER / IC901 LC75710NE B","bbox":[2180,2960,890,790],"board":"DSP (3)","category":"display",
 "beginner":("The second display driver chip, the twin of IC902. It drives the lower line of text (16 characters). It also contains the small clock that paces the scanning of BOTH chips. "
   "If only the lower line is missing, suspect this chip or its 'chip enable' wire; if its clock stops, the whole display goes dark or freezes."),
 "technician":("IC901 LC75710NE (QFP-64), marked 'B'. Pins 1-35 -> P1B-P35B, pins 54-39 -> 1GB-16GB, pins 36-38 not connected; all 51 outputs go straight to V901 (no buffers on half B). "
   "Pin 55 VFL = VP (-31.4 V); 56/57 = DG; pin 58 OSCO (2.6 V) and pin 59 OSCI (2.6 V) with R906 10 k between them and C905 33 pF (CH) from OSCI to DG; the OSCO node also runs to IC902 pin 59. "
   "Pin 60 VDD = +5D 5.1 V; pin 61 /RES = /FLR 4.8 V; pin 62 CE = CELB 0 V (from CEL2 via R926 470); pin 63 CL = SCK 0.1 V; pin 64 DI = SDT 0.1 V. Grid DC average -29.9 V."),
 "keyComponents":[{"ref":"IC901","type":"LC75710NE","role":"dot-matrix FL controller/driver for half B; clock master","at":[2604,3335]}],
 "signalsIn":[{"name":"SCK, SDT, CELB (=CEL2), /FLR","from":"dsp3-cpu-interface"}],
 "signalsOut":[{"name":"1GB-16GB, P1B-P35B","to":"dsp3-fl-tube"},{"name":"clock from OSCO","to":"dsp3-fl-driver-a"}],
 "supplies":["+5D","VP","DG"],
 "voltages":[
   {"where":"IC901 pins 39-48 (16GB-7GB), each","value":"-29.9","unit":"V","at":[2240,3410]},{"where":"IC901 pins 49-54 (6GB-1GB), each","value":"-29.9","unit":"V","at":[2435,3695]},
   {"where":"IC901 pin 55 (VP)","value":"-31.4","unit":"V","at":[2540,3695]},{"where":"IC901 pin 56 (DG)","value":"0","unit":"V","at":[2572,3650]},{"where":"IC901 pin 57 (DG)","value":"0","unit":"V","at":[2602,3650]},
   {"where":"IC901 pin 58 (OSCO)","value":"2.6","unit":"V","at":[2633,3680]},{"where":"IC901 pin 59 (OSCI)","value":"2.6","unit":"V","at":[2665,3680]},{"where":"IC901 pin 60 (+5D)","value":"5.1","unit":"V","at":[2697,3680]},
   {"where":"IC901 pin 61 (/FLR)","value":"4.8","unit":"V","at":[2728,3680]},{"where":"IC901 pin 62 (CELB)","value":"0","unit":"V","at":[2758,3680]},{"where":"IC901 pin 63 (SCK)","value":"0.1","unit":"V","at":[2790,3680]},{"where":"IC901 pin 64 (SDT)","value":"0.1","unit":"V","at":[2820,3680]},
   {"where":"IC901 pin 28 (P28B)","value":"-30.5","unit":"V","at":[2477,2985]},{"where":"IC901 pin 15 (P15B)","value":"-28.1","unit":"V","at":[2958,3118]},{"where":"IC901 pin 10 (P10B)","value":"-28.1","unit":"V","at":[2952,3272]},
   {"where":"IC901 pin 9 (P9B)","value":"-30.7","unit":"V","at":[2950,3305]},{"where":"IC901 pin 8 (P8B)","value":"-30.7","unit":"V","at":[2946,3336]},{"where":"IC901 pin 7 (P7B)","value":"-30.7","unit":"V","at":[2946,3367]},
   {"where":"IC901 pin 5 (P5B)","value":"-25.6","unit":"V","at":[2948,3430]},{"where":"IC901 pin 4 (P4B)","value":"-28.1","unit":"V","at":[2948,3462]},{"where":"IC901 pin 3 (P3B)","value":"-28.1","unit":"V","at":[2948,3492]},{"where":"IC901 pin 2 (P2B)","value":"-28.1","unit":"V","at":[2948,3524]}],
 "failureModes":[
   fm("Lower text line blank or frozen; upper line and indicators normal",["IC901","R926","CB901 pin CEL2"],"Driver B is not being addressed or has failed. (Its oscillator must still be running, because the upper half is scanning.)",
      "IC901 pin 62 (CELB) should pulse when the lower line changes; pin 60 = 5.1 V, pin 55 = -31.4 V. Grids 1GB-16GB should average about -29.9 V; exactly -31.4 V means the outputs are not scanning.","medium")],
 "src":src([2180,2960,890,790])})

R.append({
 "id":"dsp3-fl-oscillator","name":"Display scan clock (RC oscillator on IC901)","bbox":[2570,3850,240,150],"board":"DSP (3)","category":"clock",
 "beginner":("A resistor and a tiny capacitor make driver chip IC901 tick. That ticking sets how fast the display is redrawn, and it is shared with the other driver chip so the two halves stay in step. "
   "If it stops, the display freezes on one character position or goes dark even though every supply voltage is present."),
 "technician":("R906 10 k (chip) between IC901 pin 58 (OSCO) and pin 59 (OSCI); C905 33 pF CH from OSCI to DG. Both pins read 2.6 V DC. The OSCO node continues along the sheet to IC902 pin 59 (OSCI); IC902's own OSCO (pin 58) is left open, so IC902 is clocked by IC901. "
   "The LC75710 divides this clock for grid timing and for the dimmer (duty-cycle) generator."),
 "keyComponents":[{"ref":"R906","type":"10K (chip)","role":"oscillator feedback resistor OSCO-OSCI","at":[2655,3912]},{"ref":"C905","type":"33PCH","role":"oscillator capacitor, OSCI to DG","at":[2612,3972]}],
 "signalsOut":[{"name":"clock","to":"dsp3-fl-driver-a"},{"name":"clock","to":"dsp3-fl-driver-b"}],
 "supplies":["+5D","DG"],
 "voltages":[{"where":"IC901 pin 58 OSCO / pin 59 OSCI","value":"2.6","unit":"V","at":[2650,3680]}],
 "failureModes":[fm("Whole display dark or a single bright character/segment group, supplies all correct",["C905","R906","IC901"],
   "No scan clock: both drivers stop multiplexing. A cracked chip capacitor or resistor on the oscillator is enough.",
   "Scope IC901 pin 58: a continuous oscillation around 2.6 V DC should be present, and the same signal on IC902 pin 59. A flat line at 0 or 5 V means the oscillator is not running.","medium")],
 "nets":[{"net":"OSCO","nodes":["IC901 pin 58","R906","IC902 pin 59 (OSCI)"]},{"net":"OSCI","nodes":["IC901 pin 59","R906","C905"]}],
 "src":src([2570,3850,240,150])})

R.append({
 "id":"dsp3-anode-buffers","name":"Indicator anode and grid-16 buffer transistors","bbox":[2140,1300,2780,760],"board":"DSP (3)","category":"display",
 "beginner":("Ten small transistors that act as helpers for the driver chip. The indicator words and symbols at the two ends of the display (dts, DOLBY DIGITAL, PRO LOGIC, DSP, DIGITAL SOURCE, S1, TAPE 2 MON, SLEEP) are large lit areas and take more current than one chip pin likes to supply, "
   "so each of those lines, and the grid that covers the whole indicator area, gets its own transistor that passes the chip's signal on with more muscle. If one indicator never lights, or glows faintly all the time, the transistor on its line is the first suspect."),
 "technician":("Ten 2SC2412K (rank Q/R/S) NPN emitter followers: collector to +5D (5.1 V printed at every collector), base from an IC902 output, emitter to the V901 pin with an 82 k chip resistor to the VP rail. "
   "Q908/R921: IC902 pin 39 (16GA) -> V901 pin 112; Q909/R927: P14A (dts left); Q910/R928: P15A (dts right); Q901/R913: P26A (S1); Q916/R934: P27A (TAPE 2 MON); Q915/R933: P28A (SLEEP); "
   "Q914/R932: P30A (DOLBY DIGITAL); Q913/R931: P31A (DOLBY PRO LOGIC); Q912/R930: P32A (DSP); Q911/R929: P33A (DIGITAL SOURCE). Indicator names from the ANODE CONNECTION table on pdfPage 24. "
   "The tube pin follows the IC pin about 0.3-1.0 V lower (printed pairs: 16GA -29.9/-30.2, P14A -30.6/-31.4, P27A -30.5/-31.3, P28A -28.1/-29.1). C913 0.1/25 decouples +5D to DG beside Q908."),
 "keyComponents":[
   {"ref":"Q908","type":"C2412K (Q/R/S)","role":"emitter follower for grid 16GA","at":[2327,1540]},{"ref":"R921","type":"82K (chip)","role":"Q908 emitter pull-down to VP","at":[2310,1895]},
   {"ref":"Q909","type":"C2412K (Q/R/S)","role":"emitter follower for anode P14A (dts, left)","at":[3977,1545]},{"ref":"R927","type":"82K (chip)","role":"Q909 emitter pull-down to VP","at":[3962,1632]},
   {"ref":"Q910","type":"C2412K (Q/R/S)","role":"emitter follower for anode P15A (dts, right)","at":[4072,1545]},{"ref":"R928","type":"82K (chip)","role":"Q910 emitter pull-down to VP","at":[4056,1632]},
   {"ref":"Q901","type":"C2412K (Q/R/S)","role":"emitter follower for anode P26A (S1)","at":[4165,1545]},{"ref":"R913","type":"82K (chip)","role":"Q901 emitter pull-down to VP","at":[4150,1632]},
   {"ref":"Q916","type":"C2412K (Q/R/S)","role":"emitter follower for anode P27A (TAPE 2 MON)","at":[4260,1545]},{"ref":"R934","type":"82K (chip)","role":"Q916 emitter pull-down to VP","at":[4244,1632]},
   {"ref":"Q915","type":"C2412K (Q/R/S)","role":"emitter follower for anode P28A (SLEEP)","at":[4354,1545]},{"ref":"R933","type":"82K (chip)","role":"Q915 emitter pull-down to VP","at":[4338,1632]},
   {"ref":"Q914","type":"C2412K (Q/R/S)","role":"emitter follower for anode P30A (DOLBY DIGITAL)","at":[4509,1545]},{"ref":"R932","type":"82K (chip)","role":"Q914 emitter pull-down to VP","at":[4493,1632]},
   {"ref":"Q913","type":"C2412K (Q/R/S)","role":"emitter follower for anode P31A (DOLBY PRO LOGIC)","at":[4602,1545]},{"ref":"R931","type":"82K (chip)","role":"Q913 emitter pull-down to VP","at":[4586,1632]},
   {"ref":"Q912","type":"C2412K (Q/R/S)","role":"emitter follower for anode P32A (DSP)","at":[4696,1545]},{"ref":"R930","type":"82K (chip)","role":"Q912 emitter pull-down to VP","at":[4680,1632]},
   {"ref":"Q911","type":"C2412K (Q/R/S)","role":"emitter follower for anode P33A (DIGITAL SOURCE)","at":[4788,1545]},{"ref":"R929","type":"82K (chip)","role":"Q911 emitter pull-down to VP","at":[4773,1632]},
   {"ref":"C913","type":"0.1/25","role":"+5D decoupling to DG","at":[2280,1385]}],
 "signalsIn":[{"name":"16GA, P14A, P15A, P26A, P27A, P28A, P30A, P31A, P32A, P33A (IC902 pins 39, 14, 15, 26, 27, 28, 30, 31, 32, 33)","from":"dsp3-fl-driver-a"}],
 "signalsOut":[{"name":"same ten lines, buffered (V901 pins 112, 88, 87, 102, 103, 104, 106, 107, 108, 109)","to":"dsp3-fl-tube"}],
 "supplies":["+5D","VP"],
 "voltages":[
   {"where":"collector of each of Q901, Q908-Q916 (+5D rail)","value":"5.1","unit":"V","at":[3975,1478]},
   {"where":"Q908 base (16GA from IC902 pin 39)","value":"-29.9","unit":"V","at":[2378,1518]},{"where":"Q908 emitter (16GA to V901 pin 112)","value":"-30.2","unit":"V","at":[2345,1570]},
   {"where":"Q909 base (P14A from IC902)","value":"-30.6","unit":"V","at":[4027,1548]},{"where":"Q909 emitter (P14A to V901)","value":"-31.4","unit":"V","at":[3927,1560]},
   {"where":"Q916 base (P27A from IC902)","value":"-30.5","unit":"V","at":[4307,1548]},{"where":"Q916 emitter (P27A to V901)","value":"-31.3","unit":"V","at":[4222,1563]},
   {"where":"Q915 base (P28A from IC902)","value":"-28.1","unit":"V","at":[4402,1548]},{"where":"Q915 emitter (P28A to V901)","value":"-29.1","unit":"V","at":[4320,1565]}],
 "failureModes":[
   fm("One indicator (e.g. DOLBY DIGITAL, DSP, SLEEP, TAPE 2 MON) never lights although the function is active",["the buffer transistor on that anode line (Q901, Q909-Q916)","its solder joints"],
      "Open base-emitter junction or open joint: the anode stays pulled to VP through the 82 k resistor.",
      "Compare base and emitter of the transistor for that indicator (list in bufferedLines): the emitter must follow the base about 0.6 V lower. If the base pulses and the emitter stays at -31.4 V, replace the 2SC2412K.","high"),
   fm("One indicator glows faintly or fully all the time",["the buffer transistor on that line (collector-emitter leak or short)","82K pull-down open (R913, R927-R934)"],
      "A leaky or shorted transistor ties the anode towards +5 V, so it lights every time grid 16 is scanned. With the 82 k pull-down open the anode floats instead of returning to VP and the segment ghosts.",
      "Emitter voltage well above the base, or near +5 V, with the indicator supposed to be off. Check the 82 k resistor reads 82 k to the VP rail.","medium"),
   fm("All indicators at both ends of the display dark, both text lines normal",["Q908","R921","IC902 pin 39"],"Grid 16GA is not being driven, so nothing under that grid can light.",
      "Q908 base about -29.9 V and emitter about -30.2 V average (pulsing). Emitter stuck at -31.4 V with a pulsing base = Q908 open.","high")],
 "src":src([2140,1300,2780,760])})

R.append({
 "id":"dsp3-filament-supply","name":"Filament feed, cut-off bias and connector to MAIN (3)","printedLabel":"#91 MAIN(3) P-E73/J71 C-9 / W901","bbox":[500,2010,880,590],"board":"DSP (3)","category":"power-supply",
 "beginner":("The cable from the power-supply board brings in what the display needs to glow: a low AC voltage that heats the filament (wires FL1 and FL2), and a negative supply of about -31 V called VP. "
   "Two small resistors and a voltage-reference diode (zener) hold the filament about 6 volts 'above' VP. That 6 V gap is what makes a switched-off dot really dark: an off dot sits at VP, which is more negative than the filament, so the electrons are pushed away from it. "
   "If this little network fails the display either goes dim/dark or shows faint ghost dots where there should be none. The same cable also carries two wires that only pass through this board (FAN and PRV1)."),
 "technician":("W901 (6-pin, to CB109 on MAIN (3), pdfPage 61): 1 FL2, 2 FL1, 3 VP, 4 PRV1, 5 DG, 6 FAN. FL1 -> F1 pins of V901, FL2 -> F2 pins. On MAIN (3) the filament winding (TRANS, 'AC6.9V' printed) feeds FL1/FL2 through R112 2.2 ohm and has no DC reference there; "
   "the DC level is set here: R935 (FL1) and R936 (FL2), 100 ohm each, join at a node (-25.3 V) tied to VP (-31.4 V) through zener D902 MTZJ6.8B (cathode at the node), i.e. filament centre = VP + about 6.1 V. The tube's cathode current returns through R935/R936 and D902 to VP. "
   "C914 0.1 uF from the centre node to DG, C911 and C915 0.1 uF from FL1 to DG, C912 0.1 uF from VP to DG (all ceramic tubular). As drawn, no capacitor goes to FL2. "
   "VP continues up the board to pin 55 of both drivers and to the 82 k pull-downs. PRV1 and FAN are routed straight across to CB901 (pins 6 and 1). DG is tied to chassis EARTH through C901 0.1 uF + R901 2.2 ohm in series (see dsp3-earth-decoupling)."),
 "keyComponents":[
   {"ref":"W901","type":"6-pin wire/connector","role":"supplies from MAIN (3): FL2, FL1, VP, PRV1, DG, FAN","at":[838,2368]},
   {"ref":"R936","type":"100","role":"FL2 to filament centre node","at":[914,2185]},{"ref":"R935","type":"100","role":"FL1 to filament centre node","at":[966,2185]},
   {"ref":"D902","type":"MTZJ6.8B","role":"6.8 V zener, holds the filament centre above VP (cut-off bias)","at":[1018,2192]},
   {"ref":"C914","type":"0.1 (ceramic tubular)","role":"filament centre node to DG","at":[1084,2052]},{"ref":"C915","type":"0.1 (ceramic tubular)","role":"FL1 to DG","at":[1175,2195]},
   {"ref":"C911","type":"0.1 (ceramic tubular)","role":"FL1 to DG","at":[1111,2495]},{"ref":"C912","type":"0.1 (ceramic tubular)","role":"VP to DG","at":[1226,2495]}],
 "signalsIn":[{"name":"FL1, FL2 (filament AC), VP (-31.4 V), DG, PRV1, FAN","from":"W901"}],
 "signalsOut":[{"name":"FL1 -> F1, FL2 -> F2","to":"dsp3-fl-tube"},{"name":"VP","to":"dsp3-fl-driver-a"},{"name":"VP","to":"dsp3-fl-driver-b"},{"name":"VP","to":"dsp3-anode-buffers"},{"name":"PRV1, FAN (pass-through)","to":"CB901"}],
 "supplies":["VP","FL1","FL2","DG"],
 "voltages":[{"where":"junction of R935/R936/D902 cathode/C914 (filament centre)","value":"-25.3","unit":"V","at":[1005,2133]},{"where":"VP line at D902 anode","value":"-31.4","unit":"V","at":[1005,2262]}],
 "failureModes":[
   fm("Display completely dark; amplifier otherwise works",["W901 / CB109 cable","R112 2.2 ohm on MAIN (3)","Q103, D104 (-VP regulator on MAIN (3))","R935","R936"],
      "Either the filament is not heated (open FL1/FL2 path - R112 on the MAIN board is a 2.2 ohm safety resistor in series with the filament winding) or VP is missing, so no grid or anode can be driven.",
      "At W901: pin 3 VP = about -31.4 V to DG; pins 1 and 2 each about -25 V DC to DG and a few volts AC between them (the MAIN sheet prints AC 6.9 V at the transformer connector). No AC between FL1 and FL2 = filament supply open upstream. VP near 0 V = -VP regulator on MAIN (3).","medium"),
   fm("Faint 'ghost' dots or a general glow where the display should be dark",["D902","C914"],
      "If zener D902 is short-circuit (or C914 leaky) the filament sits at VP instead of about 6 V above it. Off dots are then no longer more negative than the filament and are not fully cut off.",
      "Measure across D902: about 6 V (printed -25.3 V against -31.4 V). Near 0 V = shorted zener.","medium"),
   fm("Display very dim or dark, and the filament centre node reads much higher (less negative) than -25 V",["D902 open","R935/R936 open"],
      "With the zener open the filament has no path back to VP; it floats positive until the tube current stops.",
      "Node at R935/R936 should be -25.3 V. If it has drifted toward 0 V while VP is correct, D902 is open (or its solder joint).","medium"),
   fm("Display brightness wavers or shimmers slowly from end to end",["V901 (normal AC-filament gradient made visible by a weak tube)","R935/R936 unequal"],
      "The filament is AC-heated; the centre-tap resistors keep both ends symmetrical about the bias. If one 100 ohm resistor goes high, one end of the tube sees more cut-off than the other.",
      "R935 and R936 should both read 100 ohm; F1 and F2 should read the same DC voltage (-25.1 V printed for both).","low")],
 "nets":[
   {"net":"FL1","nodes":["W901 pin 2","R935","C911","C915","V901 F1 (pins 1,2,3,136,137,138)"]},
   {"net":"FL2","nodes":["W901 pin 1","R936","V901 F2 (pins 67,68,69,70,71,72)"]},
   {"net":"filament centre (-25.3 V)","nodes":["R935","R936","D902 cathode","C914"]},
   {"net":"VP (-31.4 V)","nodes":["W901 pin 3","D902 anode","C912","R920","C903","R921","R913","R927-R934","IC901 pin 55","IC902 pin 55"]},
   {"net":"DG","nodes":["W901 pin 5","C911","C912","C914","C915","IC901/IC902 pins 56,57","CB901 G","CB902 G","U901 G","R901 (to EARTH via C901)"]}],
 "src":src([500,2010,880,590])})

R.append({
 "id":"dsp3-earth-decoupling","name":"Chassis earth link and supply decoupling","printedLabel":"EARTH","bbox":[720,740,760,520],"board":"DSP (3)","category":"other",
 "beginner":("A small capacitor and resistor connect this board's signal ground to the metal chassis at one point (the symbol marked EARTH). It carries no signal; it drains away radio-frequency noise and static from the display wiring. Two more small capacitors here smooth the 5 V supply and the reset line of driver chip IC902."),
 "technician":("DG rail to chassis EARTH through C901 0.1 uF (polyester film mark) in series with R901 2.2 ohm (chip). C902 0.1/25 between the +5D line and DG, C904 0.1/25 between /FLR and DG, both on the run to IC902."),
 "keyComponents":[{"ref":"C901","type":"0.1 (polyester film)","role":"DG to chassis EARTH, in series with R901","at":[1303,858]},{"ref":"R901","type":"2.2 (chip)","role":"in series with C901","at":[1303,928]},
   {"ref":"C902","type":"0.1/25","role":"+5D to DG decoupling for IC902","at":[1406,1140]},{"ref":"C904","type":"0.1/25","role":"/FLR to DG","at":[1345,1218]}],
 "supplies":["DG","+5D"],
 "failureModes":[fm("Display shows random sparkle or resets when a key is pressed or static discharges to the front panel",["C901","R901","EARTH screw/contact"],
   "Without the RF path to chassis the long high-impedance grid/anode wiring picks up interference.","EARTH point should read a fraction of an ohm to chassis; R901 2.2 ohm; C901 not open.","low")],
 "src":src([720,740,760,520])})

R.append({
 "id":"dsp3-logic-supply","name":"+5D logic supply clamp and reset-line filter","bbox":[2570,4040,420,260],"board":"DSP (3)","category":"power-supply",
 "beginner":("The 5 volt supply for the two display chips arrives from the main computer board. Here it is smoothed by capacitors and protected by a 5.1 V zener diode that stops it rising too high if something else fails. "
   "A resistor and capacitor on the reset wire (/FLR) keep the chips held in reset until the computer deliberately releases them."),
 "technician":("+5D rail (5.1 V; arrives as '+5V' on CB901 pin 2 - the FUNCTION sheet labels the same pin '+FL'): C909 330/6.3 electrolytic, C906 0.1/25 and D901 MTZJ5.1B (cathode on +5D, 5.1 V / 0 V printed) to DG. "
   "/FLR line (4.8 V in operation; LC75710 /RES, active low, from the main CPU): R910 220 k pull-down and C907 0.1/25 to DG, so the drivers stay reset if the cable is unplugged or the CPU pin is high-impedance."),
 "keyComponents":[{"ref":"C909","type":"330/6.3","role":"+5D reservoir","at":[2628,4243]},{"ref":"C906","type":"0.1/25","role":"+5D decoupling","at":[2712,4243]},
   {"ref":"D901","type":"MTZJ5.1B","role":"5.1 V zener clamp across +5D","at":[2920,4235]},{"ref":"R910","type":"220K (chip)","role":"/FLR pull-down to DG","at":[2775,4243]},{"ref":"C907","type":"0.1/25","role":"/FLR noise filter to DG","at":[2837,4243]}],
 "signalsIn":[{"name":"+5V, /FLR","from":"CB901"}],
 "signalsOut":[{"name":"+5D","to":"dsp3-fl-driver-a"},{"name":"+5D","to":"dsp3-fl-driver-b"},{"name":"+5D (collectors)","to":"dsp3-anode-buffers"}],
 "supplies":["+5D","DG"],
 "voltages":[{"where":"D901 cathode (+5D)","value":"5.1","unit":"V","at":[2937,4203]},{"where":"D901 anode (DG)","value":"0","unit":"V","at":[2937,4257]}],
 "failureModes":[
   fm("Display dark; +5D low or the FUNCTION board's 5 V supply for the display overloaded",["D901 (shorted)","C909","C906"],"A shorted zener or capacitor pulls the rail down.",
      "+5D should be 5.1 V at IC901/IC902 pin 60. If low, lift D901 and re-measure.","medium"),
   fm("Display stays blank after power-on although supplies are right; /FLR below about 3.5 V",["C907","C904","R910","CB901 /FLR contact"],"The drivers are held in reset. A leaky capacitor on the reset line or a bad cable contact keeps /FLR low.",
      "/FLR = 4.8 V at pin 61 of both chips once the set is on.","medium")],
 "src":src([2570,4040,420,260])})

R.append({
 "id":"dsp3-cpu-interface","name":"Connector to the main computer (FUNCTION board) and serial bus resistors","printedLabel":"CB901 52044 / #4 FUNCTION(1) P-E69/J67 A-6","bbox":[4170,2670,1380,480],"board":"DSP (3)","category":"connector-field",
 "beginner":("A 13-way flat cable joins the display board to the board that carries the amplifier's main computer. Over it travel: the display data (four wires), the reset for the display chips, the POWER key, the remote-control signal, the front-panel key signal, two 5 V supplies and ground. "
   "Two more wires (PRV1 and FAN) merely pass through on their way between the power-supply board and the computer. A loose or oxidised cable here gives a blank display, dead keys, no remote - or all three."),
 "technician":("CB901 (13-pin, type 52044; mate CB4 type 52045 on FUNCTION (1), pdfPage 57). Pin 1 is the FAN end (double-circle mark); the mating symbol shows the numbering reversed on the FUNCTION side. "
   "13 CEL1 -> R925 470 -> CELA (IC902 pin 62); 12 SCK -> R923 470 -> pin 63 of both drivers; 11 CEL2 -> R926 470 -> CELB (IC901 pin 62); 10 SDT -> R924 470 -> pin 64 of both; 9 /FLR -> pin 61 of both; "
   "8 PSW -> SW909; 7 REM <- U901 VO; 6 PRV1 <- W901 pin 4 (pass-through); 5 KEY <- key ladder (SW908 and, via CB902, DSP (4)); 4 +5M -> U901 VC and SW909; 3 G = DG; 2 +5V = +5D rail; 1 FAN <-> W901 pin 6 (pass-through). "
   "The bus is the LC75710 3-wire serial format (CE/CL/DI); idle levels printed: CE 0 V, SCK 0.1 V, SDT 0.1 V."),
 "keyComponents":[{"ref":"CB901","type":"52044, 13-pin","role":"flat cable to FUNCTION (1) CB4","at":[5094,2908]},
   {"ref":"R925","type":"470 (chip)","role":"series resistor, CEL1 -> CELA","at":[4222,2720]},{"ref":"R923","type":"470 (chip)","role":"series resistor, SCK","at":[4283,2750]},
   {"ref":"R926","type":"470 (chip)","role":"series resistor, CEL2 -> CELB","at":[4222,2780]},{"ref":"R924","type":"470 (chip)","role":"series resistor, SDT","at":[4283,2813]}],
 "signalsIn":[{"name":"CEL1, SCK, CEL2, SDT, /FLR, +5M, +5V, G","from":"CB901 (FUNCTION (1))"}],
 "signalsOut":[{"name":"PSW, REM, KEY, PRV1, FAN","to":"CB901 (FUNCTION (1))"},{"name":"CELA, SCK, SDT, /FLR","to":"dsp3-fl-driver-a"},{"name":"CELB, SCK, SDT, /FLR","to":"dsp3-fl-driver-b"}],
 "supplies":["+5V (=+5D)","+5M","G (=DG)"],
 "failureModes":[
   fm("Display blank or frozen on old text, or garbage on both lines; keys/remote may also misbehave",["CB901 / CB4 flat cable and sockets","R923","R924"],
      "SCK and SDT are common to both drivers; an open series resistor or a poor cable contact stops or corrupts data to both.",
      "Bursts on SCK and SDT at IC pins 63/64 each time the display changes (turn the volume or change input). Compare both sides of R923/R924 (470 ohm).","medium"),
   fm("Amplifier will not come out of standby from the front POWER key and/or remote dead and/or front keys dead, display blank",["CB901 seating"],
      "PSW, REM, KEY, +5M and G all share this one cable.","Reseat the cable at both ends; check +5M (about 5 V, present even in standby) and G continuity.","medium")],
 "src":src([4170,2670,1380,480])})

R.append({
 "id":"dsp3-remote-sensor","name":"Remote control sensor","printedLabel":"U901 SPS-424-1","bbox":[1150,4100,480,200],"board":"DSP (3)","category":"other",
 "beginner":("The little dark window on the front panel hides this part. It receives the invisible infrared flashes from the remote control and turns them into an electrical pulse train for the main computer. "
   "It is powered from the standby 5 V supply so that the remote can switch the amplifier on. If the remote does nothing but the front keys work (and the remote's batteries are good), this part or its wiring is the suspect."),
 "technician":("U901 SPS-424-1 three-pin IR receiver module: VO -> REM (CB901 pin 7), VC -> +5M (CB901 pin 4), G -> DG. C910 10/16 electrolytic across VC-G. Output normally rests high and pulses low with the demodulated code (general behaviour of this type of module)."),
 "keyComponents":[{"ref":"U901","type":"SPS-424-1","role":"infrared remote receiver module (VO, VC, G)","at":[1202,4190]},{"ref":"C910","type":"10/16","role":"supply decoupling VC-G","at":[1558,4230]}],
 "signalsOut":[{"name":"REM","to":"CB901 pin 7"}],
 "supplies":["+5M","DG"],
 "failureModes":[fm("Remote control has no effect or only works from very close; front panel works",["U901","C910","CB901 pin REM/+5M"],
   "Receiver module failed or its supply is noisy/low (dried-out C910).",
   "U901 VC = about 5 V (also in standby). VO: steady high with no remote, a burst of pulses when any remote key is pressed. No pulses with a known-good remote = replace U901.","medium")],
 "src":src([1150,4100,480,200])})

R.append({
 "id":"dsp3-power-switch","name":"POWER (STANDBY/ON) key","printedLabel":"POWER SW SW909","bbox":[1020,3820,270,120],"board":"DSP (3)","category":"standby",
 "beginner":("The front POWER key is not a mains switch. It is a small push-button that tells the main computer 'someone pressed power'; the computer then switches the amplifier on or to standby with a relay elsewhere. That is why parts of the amplifier stay live in standby."),
 "technician":("SW909 momentary tact switch between the PSW line (CB901 pin 8) and +5M (U901 VC line, CB901 pin 4): PSW is pulled to +5M while pressed."),
 "keyComponents":[{"ref":"SW909","type":"tact switch","role":"POWER (STANDBY/ON) key: PSW to +5M","at":[1084,3899]}],
 "signalsOut":[{"name":"PSW","to":"CB901 pin 8"}],
 "supplies":["+5M"],
 "failureModes":[fm("POWER key on the front does nothing but the remote can switch the amplifier on (or: the set toggles on/off by itself)",["SW909","CB901 pin PSW"],
   "Worn or oxidised tact switch (open), or a leaky switch that intermittently connects PSW to +5M.",
   "PSW at CB901: 0 V at rest, about 5 V while the key is held. Measure the switch with the set unplugged: open at rest, under a few ohms pressed.","medium")],
 "src":src([1020,3820,270,120])})

R.append({
 "id":"dsp3-tape2-key","name":"TAPE 2 MON key and link to the key board","printedLabel":"TAPE2 MON. SW908 / CB902 PHL","bbox":[4370,3400,760,410],"board":"DSP (3)","category":"other",
 "beginner":("The TAPE 2 MON key sits on the display board. All the front keys share ONE signal wire called KEY: each key pulls that wire down to a different voltage, and the computer works out which key it was from the voltage. TAPE 2 MON pulls the wire all the way to zero. A 2-wire lead (CB902) carries the same KEY wire and ground on to the small key board DSP (4)."),
 "technician":("SW908 connects KEY directly to G (0 ohm -> DIAG value 0). CB902 (2-pin, 'PHL'): pin 1 G, pin 2 KEY, to W902 on DSP (4)."),
 "keyComponents":[{"ref":"SW908","type":"tact switch","role":"TAPE 2 MON key: KEY to G","at":[4444,3503]},{"ref":"CB902","type":"2-pin (PHL)","role":"KEY and G to DSP (4) W902","at":[5093,3738]}],
 "signalsIn":[{"name":"KEY, G","from":"dsp4-key-ladder"}],
 "signalsOut":[{"name":"KEY","to":"CB901 pin 5"}],
 "failureModes":[fm("Amplifier behaves as if TAPE 2 MON is pressed all the time (TAPE 2 MON indicator toggling, other keys ignored)",["SW908","KEY line shorted to ground","CB902/W902 lead pinched"],
   "Any short from KEY to ground reads as the 0 % key, which is TAPE 2 MON, and masks every other key.",
   "DIAG menu 9 'REC KEY THM' (pdfPage 21): KEY must read 100 with no key pressed. A reading of 0 with nothing pressed = KEY shorted; unplug CB902 to see whether the fault is on DSP (4) or here.","high")],
 "src":src([4370,3400,760,410])})

R.append({
 "id":"dsp4-key-ladder","name":"Front key board DSP (4): seven keys on a resistor ladder","printedLabel":"DSP(4)","bbox":[5404,3434,917,507],"board":"DSP (4)","category":"other",
 "beginner":("Seven small push keys behind the front door. To save wires they are not connected one by one to the computer. Instead they hang on a chain of resistors: pressing a key connects the single KEY wire to ground through a different total resistance, which gives a different voltage. "
   "The computer measures the voltage and decides which key was pressed. So a dirty key (which adds resistance) or a drifted resistor makes the amplifier think a DIFFERENT key was pressed, or none. The amplifier's self-test (DIAG menu 9) shows the measured value as a number from 0 to 100 so this can be checked without instruments."),
 "technician":("W902 (2-pin): KEY, G (pin 1 = G). KEY node = junction of R908 and R909. Resistance from KEY to G when pressed: SW903 via R909 = 4.3 k; SW902 via R908 = 6.8 k; SW901 via R908+R907 = 10.1 k; SW907 via +R905 = 14.8 k; SW906 via +R904 = 23.0 k; SW905 via +R903 = 41.0 k; SW904 via +R902 = 88.0 k. "
   "With the 10 k pull-up to AVCC on FUNCTION (R11, MAIN CPU pin 32 'KEY', 4.9 V idle - pdfPage 57) these give 30, 40, 50, 60, 70, 80 and 90 % of full scale, exactly the 10 % steps of the 'Standard value of KEY' table on pdfPage 21 (tolerance +/-4 %). "
   "Key legends printed on this sheet: SW901 '-' and SW902 '+' = INPUT TRIM, SW903 = SET MENU, SW904 '-' and SW905 '+' = PROGRAM, SW906 = EFFECT, SW907 = INPUT MODE. The DIAG table instead calls the 30/40/50 % keys NEXT / SET MENU + / SET MENU - (see keyLadder for the reconciliation)."),
 "keyComponents":[
   {"ref":"W902","type":"2-pin wire","role":"KEY and G from DSP (3) CB902","at":[5404,3738]},
   {"ref":"SW901","type":"tact switch","role":"printed 'INPUT TRIM -' (10.1 k -> 50 %)","at":[5582,3662]},{"ref":"SW902","type":"tact switch","role":"printed 'INPUT TRIM +' (6.8 k -> 40 %)","at":[5676,3662]},
   {"ref":"SW903","type":"tact switch","role":"printed 'SET MENU' (4.3 k -> 30 %)","at":[5770,3662]},{"ref":"SW904","type":"tact switch","role":"printed 'PROGRAM -' (88 k -> 90 %)","at":[5863,3662]},
   {"ref":"SW905","type":"tact switch","role":"printed 'PROGRAM +' (41 k -> 80 %)","at":[5956,3662]},{"ref":"SW906","type":"tact switch","role":"printed 'EFFECT' (23 k -> 70 %)","at":[6050,3662]},
   {"ref":"SW907","type":"tact switch","role":"printed 'INPUT MODE' (14.8 k -> 60 %)","at":[6144,3662]},
   {"ref":"R907","type":"3.3K (chip)","role":"ladder","at":[5632,3515]},{"ref":"R908","type":"6.8K (chip)","role":"ladder","at":[5727,3515]},{"ref":"R909","type":"4.3K (chip)","role":"ladder (SW903 only)","at":[5770,3600]},
   {"ref":"R902","type":"47K (chip)","role":"ladder","at":[5910,3581]},{"ref":"R903","type":"18K (chip)","role":"ladder","at":[6002,3581]},{"ref":"R904","type":"8.2K (chip)","role":"ladder","at":[6097,3581]},{"ref":"R905","type":"4.7K (chip)","role":"ladder","at":[6189,3581]}],
 "signalsOut":[{"name":"KEY (analogue level)","to":"dsp3-tape2-key"}],
 "supplies":["G"],
 "failureModes":[
   fm("A front key does the job of a different key, or works only when pressed hard",["the tact switch concerned (SW901-SW907)"],
      "Contact resistance of a worn tact switch adds to the ladder value and shifts the voltage into the neighbouring key's window (windows are only 10 % apart, tolerance +/-4 %).",
      "DIAG menu 9: press each key and read the KEY number against keyLadder. A key that reads 5 or more too high has a resistive switch; replace it (SKHVAA type tact switch per the parts list).","high"),
   fm("Several adjacent keys all wrong or dead, the rest fine",["R902","R903","R904","R905","R907","R908","cracked solder on the ladder"],
      "The ladder is a series chain: an open resistor kills every key further along the chain; a wrong value shifts every key after it. Order from the KEY node: R908 -> SW902; +R907 -> SW901; +R905 -> SW907; +R904 -> SW906; +R903 -> SW905; +R902 -> SW904.",
      "With the set unplugged and CB902 disconnected, measure W902 KEY to G while pressing each key: 4.3 k, 6.8 k, 10.1 k, 14.8 k, 23.0 k, 41.0 k, 88.0 k.","high"),
   fm("Keys respond by themselves or a function repeats continuously",["leaky/sticking tact switch","liquid or flux residue across the ladder"],"Leakage to ground lowers the idle KEY voltage into a key window.",
      "DIAG menu 9 with nothing pressed must show KEY 100.","medium")],
 "nets":[
   {"net":"KEY","nodes":["W902 KEY","R908","R909"]},{"net":"node A","nodes":["R908","R907","SW902"]},{"net":"node B","nodes":["R907","R905","SW901"]},
   {"net":"node C","nodes":["R905","R904","SW907"]},{"net":"node D","nodes":["R904","R903","SW906"]},{"net":"node E","nodes":["R903","R902","SW905"]},{"net":"node F","nodes":["R902","SW904"]},
   {"net":"G","nodes":["W902 G","SW901-SW907 lower contacts"]}],
 "src":src([5404,3434,917,507])})

R.append({
 "id":"dsp6-transformer-tap-switch","name":"DSP (6): MAIN speaker-impedance selector, 4 Ω / 8 Ω (Canadian model only)","printedLabel":"DSP(6)","bbox":[5531,2700,560,360],"board":"DSP (6)","category":"power-supply",
 "beginner":("A tiny board with one slide switch, fitted only to the Canadian (C) model - on every other version it is simply absent. It is the rear-panel IMPEDANCE SELECTOR (MAIN 4 Ω / MAIN 8 Ω, printed on the board drawing on pdfPage 42). "
   "It chooses which of two pairs of wires from the mains transformer feeds the main power amplifiers: the red pair for 8 Ω speakers or the blue pair (a lower voltage) for 4 Ω speakers. "
   "It carries power, not signal, and is a safety part: replace it only with the listed part. Never move it with the amplifier switched on."),
 "technician":("SW701 (SW.SLIDE SL14-22AM5F, VZ075500, safety-marked, C only; p74) is a two-pole changeover slide switch. The two poles are electrically isolated; the dashed line between them is only the mechanical link. "
   "Upper pole: common = W701 (top through-wire); lower pole: common = W702 (bottom through-wire); W701 and W702 are two separate white (WH) leads to MAIN (3) (P-E73/J71 A-6). "
   "Position drawn: W701 -> CB701 pin 1 (double circle) and W702 -> CB701 pin 2. Other position: W701 -> CB702 pin 2 and W702 -> CB702 pin 1 (double circle). Each white lead therefore goes to a different end of the selected secondary tap pair; W701 and W702 must never be joined (that would short the selected winding). "
   "pdfPage 42 shows CB701 with the two red (RE) transformer leads and CB702 with the two blue (BE) leads, and labels the switch IMPEDANCE SELECTOR, MAIN 4 Ω <-> MAIN 8 Ω. The VIDEO-sheet wiring inset (pdfPage 60) draws the same switch: RE pair = '8ohm' (the position drawn), BE pair = '4ohm' with 'Ex only'. "
   "'CIRCUIT CHANGES BY MARKET' (tables[0]): SW701, W701/W702 and CB701/CB702 are fitted on the C model only (marks s701, s702, s703 on the drawing)."),
 "keyComponents":[{"ref":"SW701","type":"2-pole changeover slide switch (VZ075500, safety part, C model)","role":"MAIN 4 Ω / 8 Ω impedance selector: CB701 (RE, 8 Ω) or CB702 (BE, 4 Ω) onto W701 and W702","at":[5785,2879],"safety":True},
   {"ref":"CB701","type":"2-pin (LA00239, C model)","role":"red (RE) transformer tap pair, 8 Ω position","at":[5671,2730]},{"ref":"CB702","type":"2-pin (LA00239, C model)","role":"blue (BE) transformer tap pair, 4 Ω position","at":[5931,2730]},
   {"ref":"W701","type":"wire (V206760, C model)","role":"upper-pole common, white lead to MAIN (3)","at":[5800,2729]},{"ref":"W702","type":"wire (V206760, C model)","role":"lower-pole common, separate white lead to MAIN (3)","at":[5800,3052]}],
 "signalsIn":[{"name":"transformer secondary taps: RE pair (8 Ω) / BE pair (4 Ω)","from":"CB701 / CB702 (TRANS)"}],
 "signalsOut":[{"name":"selected tap pair, one end on each white lead","to":"W701 and W702 (MAIN (3))"}],
 "failureModes":[fm("(C model) No power-amplifier supply or intermittent supply after the switch has been moved",["SW701 contacts","CB701/CB702 seating"],
   "The switch carries transformer current; burnt contacts or a half-way position open the supply.",
   "Mains unplugged and reservoir capacitors discharged: in the 8 Ω position W701 reads continuity to CB701 pin 1 only and W702 to CB701 pin 2 only; in the 4 Ω position W701 to CB702 pin 2 and W702 to CB702 pin 1. W701 to W702 must read open through the switch (only the transformer winding joins them when the connectors are fitted). Replace SW701 only with VZ075500 (safety part).","low")],
 "notes":"Identification (astra-B-001): pdfPage 42 prints IMPEDANCE SELECTOR, MAIN 4 Ω <-> MAIN 8 Ω beside SW701, and the VIDEO wiring inset on pdfPage 60 labels the RE pair 8ohm and the BE pair 4ohm. An earlier version of this file wrongly said both commons were joined into one conductor.",
 "src":src([5531,2700,560,360])})
D["regions"]=R
json.dump(D,open(ROOT+'work/tmp/T13-p58-part1.json','w'),ensure_ascii=False,indent=2)
print(len(R),'regions')
