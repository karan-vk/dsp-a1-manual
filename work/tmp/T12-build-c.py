#!/usr/bin/env python3
# T12 builder part C: regions (control side).
import json, os
P = 57; MP = "69"
def S(b=None, **kw):
    s = {"pdfPage": P, "manualPage": MP}
    if b: s["bbox"] = b
    s.update(kw); return s
def FM(symptom, suspects, why, check, conf="medium"):
    return {"symptom": symptom, "suspects": suspects, "why": why, "check": check, "kind": "derived", "confidence": conf}
def KC(ref, typ, role, at): return {"ref": ref, "type": typ, "role": role, "at": at}
def V(where, value, at, **kw):
    d = {"where": where, "value": value, "unit": "V", "at": at}; d.update(kw); return d
def R(id, name, bbox, cat, beg, tech, **kw):
    d = {"id": id, "name": name, "bbox": bbox, "board": "FUNCTION", "category": cat, "beginner": beg, "technician": tech}
    d.update(kw); d["src"] = S(bbox); return d
G = []

G.append(R("main-cpu", "Main microcomputer (MAIN CPU) with its 8 MHz clock", [1090, 3320, 620, 720], "mcu",
  "The square chip in the middle of this area is the amplifier's main computer. Everything you do at the front panel or "
  "with the remote ends up here, and every relay, mute and electronic switch in the set is commanded from here. It runs "
  "from its own small always-on 5 V supply so it can listen for the remote control while the amplifier is in standby. "
  "The small three-legged part beside it (XL1) is its clock; without the clock ticking the chip does nothing. If this "
  "chip, its clock or its 5 V supply fails, the amplifier appears completely dead: no standby light, no reaction to "
  "the POWER button.",
  "IC1 HD64F3337YF16 (Hitachi H8/3337 with on-chip flash, 80-pin), drawn with the outlined caption MAIN CPU. VCC pins 8 "
  "and 47 on +5BU (4.8 V printed), AVCC pin 29 on +5M (4.9 V), grounds 12, 38, 56, 73; decoupling C18, C19, C12, C27 "
  "(0.1 µF/25 V). Clock: 3-terminal 8 MHz ceramic resonator XL1 (EFO-FC8004A4) on XTAL/EXTAL with R36 330 Ω in series "
  "with pin 2; printed DC 2.0 V / 2.2 V, waveform Point ⑥ at pin 2. Mode pins MD0 4.8 V, MD1 4.6 V, /NMI 4.8 V, FVPP "
  "4.6 V (single-chip mode; MD1 and FVPP are brought out to CB10 for on-board flash writing). Series resistors 470 Ω on "
  "REM (R19) and on the sub-CPU link lines (R26-R30), and R39–R44 (470 Ω each) on the six serial-control outputs above the chip. All unused "
  "port pins are tied to the ground bus that runs under the bottom row of pins. Every named pin, its printed voltage "
  "and its source/destination is listed in cpuLines[].",
  printedLabel="MAIN CPU",
  keyComponents=[KC("IC1", "HD64F3337YF16", "Main CPU", [1395, 3770]), KC("XL1", "EFO-FC8004A4 (8 MHz)", "Ceramic resonator", [1635, 3385]),
                 KC("R36", "330", "Series resistor in the XTAL pin", [1695, 3425]), KC("C19", "0.1/25", "VCC decoupling (pin 47 to pin 56)", [1420, 4105]),
                 KC("C18", "0.1/25", "VCC decoupling above the chip", [1410, 3290]), KC("C12", "0.1/25", "AVCC to AVSS decoupling", [1045, 3940]),
                 KC("C27", "0.1/25", "Decoupling at pin 73", [1855, 3700]),
                 KC("R19", "470", "Series resistor, REM input", [1195, 3440]), KC("R27", "470", "Series resistor, sub-CPU link", [1290, 3440]),
                 KC("R28", "470", "Series resistor, sub-CPU link", [1340, 3440]), KC("R29", "470", "Series resistor, sub-CPU link", [1385, 3440]),
                 KC("R26", "470", "Series resistor, sub-CPU link", [1405, 3385]), KC("R30", "470", "Series resistor, sub-CPU link", [1430, 3440])],
  signalsIn=[{"name": "+5BU", "from": "standby-5v-regulator-and-backup"}, {"name": "+5M (AVCC)", "from": "standby-5v-regulator-and-backup"},
             {"name": "/RES", "from": "reset"}, {"name": "PDT", "from": "power-down-detect"},
             {"name": "PRV, PRD, KEY, REC, THM, IPA, IPB, /HPI", "from": "cpu-analog-inputs"}, {"name": "PRI, RP/N, INP/N", "from": "cpu-protection-digital-inputs"},
             {"name": "PSW, REM", "from": "CB4"}, {"name": "STM, /SRQ", "from": "CB6"}, {"name": "VSY", "from": "CB2"}],
  signalsOut=[{"name": "PRY", "to": "CB9"}, {"name": "SRY, /FMT", "to": "CB1"}, {"name": "/MLV", "to": "main-level-driver"}, {"name": "/HMT", "to": "hp-mute-control"},
              {"name": "FAN", "to": "CB4"}, {"name": "VUP, VDN", "to": "CB3"}, {"name": "VIND", "to": "volume-led-driver"},
              {"name": "SCK, SDT, CEL1, CEL2, CET, CES", "to": "switch-ic-control-pins, level-control ICs, CB2, CB4, CB5"},
              {"name": "CLK, MTS, /MRQ, /SBR", "to": "CB6"}, {"name": "/FLR", "to": "CB4"}, {"name": "E/I", "to": "CB2"}],
  supplies=["+5BU", "+5M"],
  voltages=[V("IC1 pin 8 / 47 VCC", "4.8", [1455, 3480]), V("IC1 pin 29 AVCC", "4.9", [1085, 3733]), V("IC1 pin 2 XTAL", "2.0", [1595, 3470]),
            V("IC1 pin 3 EXTAL", "2.2", [1572, 3465]), V("IC1 pin 30 PRV", "0.5", [1080, 3757]), V("IC1 pin 31 PRD", "0.4", [1080, 3780]),
            V("IC1 pin 32 KEY", "4.9", [1080, 3803]), V("IC1 pin 33 REC", "2.5", [1080, 3827]), V("IC1 pin 34 THM", "1.3", [1080, 3850]),
            V("IC1 pin 18 PDT", "4.7", [1222, 3470]), V("IC1 pin 65 PRI", "0", [1700, 3893]), V("IC1 pin 68 SRY", "4.8", [1700, 3823]),
            V("IC1 pin 69 PRY", "0", [1700, 3800]), V("IC1 pin 66 /FMT", "4.8", [1700, 3870]), V("IC1 pin 67 /MLV", "4.8", [1700, 3847])],
  voltagesNote="All 80 pin voltages are in cpuLines[]; the ones repeated here are the ones worth measuring first.",
  failureModes=[
    FM("Set completely dead: no standby indicator, no response to POWER or the remote", ["IC2", "D9", "C21", "XL1", "R36", "Q3", "C10", "IC1"],
       "The CPU needs three things to run: +5BU on pins 8/47, a reset pulse followed by a high level on /RES, and an 8 MHz clock. Any one missing leaves every output in its reset state and the power relay off.",
       "With the mains plug in: 4.8 V on IC1 pin 8 and pin 47; about 4.8 V on the collector of Q3 (/RES line); with a x10 probe an 8 MHz wave of about 0.5 Vp-p at pin 2 (Point ⑥). If all three are right and PSW/REM reach pins 17/19, suspect the CPU itself.", "high"),
    FM("Set starts, relay clicks, then drops back to standby after a moment (protection)", ["PRV source", "PRD source", "PRI source", "THM sensor", "D3", "D11", "R10", "C6"],
       "After switch-on the CPU samples PRV (pin 30), PRD (pin 31), THM (pin 34) and PRI (pin 65). If any is outside its normal range it releases PRY/SRY. A fault can originate in a detector, connector, or input-conditioning part.",
       "Before the relay drops, compare with the printed values: PRV 0.5 V, PRD 0.4 V, THM 1.3 V (cold), PRI 0 V. The line that is off tells you where to go: PRV -> CB4 pin PRV1 (DSP board) or CB3 pin PRV2 (TONE CON board); PRD and PRI -> CB1 (MAIN board power amplifiers); THM -> CB13 (heat-sink thermistor). The self-diagnosis function (manual pages 9-20) reports which one tripped.", "high"),
    FM("No response to front-panel keys but remote works (or the reverse)", ["CB4", "R11", "C4", "R19"],
       "Keys arrive as one analog ladder voltage on KEY (pin 32); the remote arrives separately on REM (pin 19).",
       "KEY pin 32 rests at 4.9 V and steps down to a distinct voltage per key; REM pin 19 rests at 4.9 V and pulses low when a remote button is pressed.", "medium"),
    FM("Surround/DSP functions dead or display frozen while the amplifier otherwise powers up", ["CB6", "R26", "R27", "R28", "R29", "R30"],
       "The sub CPU on the DSP board is reset and fed by the clocked link on CB6. A broken ribbon or open 470 Ω resistor stops all DSP control.",
       "Scope CB6: CLK and MTS bursts from the main CPU, STM and /SRQ activity from the sub CPU, /SBR high (4.8 V).", "medium")]))

G.append(R("cpu-analog-inputs", "Alarm, temperature, key and encoder inputs to the CPU (pull-ups, filters, clamps)", [560, 3570, 525, 500], "protection",
  "This cluster of small resistors, capacitors and two diodes tidies up the sensing wires before they reach the "
  "computer. Each wire gets a 'pull-up' resistor so it sits at a known voltage when nothing is driving it, a small "
  "capacitor to stop interference causing false alarms, and on two lines a diode that stops a fault voltage from "
  "damaging the computer chip. The wires handled here are: PRV ('a power supply voltage is wrong'), PRD ('there is DC "
  "on a speaker output'), THM (heat-sink temperature), KEY (front-panel buttons), REC (position of the REC OUT "
  "selector), IPA/IPB (the input-selector knob) and /HPI (headphones plugged in).",
  "Pull-up rail = +5M (the AVCC line, x=1011). PRV: CB4 PRV1 and CB3 PRV2 are joined on the x=592 riser and run to pin 30 "
  "with C6 0.1 µF and zener D3 UDZ4.7B to ground (0.5 V printed) - no pull-up on this board, the level is set by the "
  "detector circuits on the DSP and TONE CON boards. PRD: from CB1 (bus line PRD) up the x=850 riser to pin 31 with R10 "
  "100 kΩ to +5M (0.4 V printed). KEY: CB4 -> pin 32, R11 10 kΩ pull-up, C4 0.1 µF (4.9 V idle). REC: CB8 (bus REC) -> "
  "pin 33, R8 10 kΩ pull-up, C7 0.1 µF (2.5 V printed). THM: CB13 TH4 through R1 470 Ω to pin 34 (1.3 V reading). C11 0.1 µF shunts TH4 to ground, "
  "and the CPU side has C3 0.1 µF and a clamp of R14 100 Ω in series with D4 1SS355 to ground (0.7 V printed at the D4 anode, R2 100 kΩ "
  "across the diode); the sensor's other end TH1 is on the +5V line from CB3. IPA/IPB: CB3 -> pins 21/22, R12/R9 47 kΩ "
  "pull-ups, C5/C8 1000 pF. /HPI: CB8 (bus /HPI) -> pin 40, R21 100 kΩ pull-up, C9 0.1 µF. FAN output: pin 37 -> R13 "
  "4.7 kΩ -> C1 0.1 µF and C2 (printed 1000/6.3) to ground -> CB4 FAN.",
  keyComponents=[KC("R10", "100K", "Pull-up on PRD", [845, 3660]), KC("R8", "10K", "Pull-up on REC", [925, 3620]), KC("R11", "10K", "Pull-up on KEY", [890, 3665]),
                 KC("R9", "47K", "Pull-up on IPB", [915, 3625]), KC("R12", "47K", "Pull-up on IPA", [940, 3665]), KC("R21", "100K", "Pull-up on /HPI", [1005, 3640]),
                 KC("D3", "UDZ4.7B", "4.7 V zener clamp on PRV", [835, 3965]), KC("C6", "0.1/25", "Noise filter on PRV", [803, 4010]),
                 KC("R1", "470", "Series resistor, THM", [700, 3848]), KC("R14", "100", "Clamp resistor, THM", [740, 3950]), KC("D4", "1SS355", "Clamp diode, THM", [735, 4025]),
                 KC("R2", "100K", "Across D4 to ground", [690, 4030]), KC("C11", "0.1/25", "Filter on TH4", [594, 3960]), KC("C3", "0.1/25", "Filter on THM", [780, 3960]),
                 KC("R13", "4.7K", "Series resistor, FAN DAC output", [700, 3920]), KC("C1", "0.1/25", "FAN output filter", [663, 3960]), KC("C2", "1000/6.3", "FAN output filter", [641, 4020]),
                 KC("C7", "0.1/25", "Filter on REC", [880, 4010]), KC("C4", "0.1/25", "Filter on KEY", [905, 3960]), KC("C5", "1000P", "Filter on IPA", [940, 3960]),
                 KC("C8", "1000P", "Filter on IPB", [925, 4015]), KC("C9", "0.1/25", "Filter on /HPI", [965, 4015])],
  componentNote="Resistor/capacitor-to-line pairing is read from which riser each part touches; positions are approximate to about 30 px. A later pass locates every passive exactly.",
  signalsIn=[{"name": "PRV1", "from": "CB4"}, {"name": "PRV2", "from": "CB3"}, {"name": "PRD", "from": "CB1"}, {"name": "TH4", "from": "CB13"}, {"name": "KEY", "from": "CB4"},
             {"name": "REC, /HPI", "from": "CB8"}, {"name": "IPA, IPB", "from": "CB3"}],
  signalsOut=[{"name": "PRV, PRD, KEY, REC, THM, IPA, IPB, /HPI", "to": "main-cpu"}, {"name": "FAN", "to": "CB4"}],
  supplies=["+5M"],
  voltages=[V("PRV line at D3", "0.5", [870, 3945]), V("D4 anode (THM clamp)", "0.7", [760, 4000]), V("IC1 pin 34 THM", "1.3", [1080, 3850]),
            V("IC1 pin 31 PRD", "0.4", [1080, 3780]), V("IC1 pin 33 REC", "2.5", [1080, 3827]), V("IC1 pin 32 KEY", "4.9", [1080, 3803])],
  failureModes=[
    FM("Amplifier goes into protection at switch-on although the power amplifiers and supplies test good", ["D3", "C6", "R10", "CB1", "CB3", "CB4"],
       "A leaky zener or capacitor on a sense line, or an open pull-up, shifts the voltage the CPU reads and looks exactly like a real fault. A ribbon cable not fully seated does the same.",
       "Measure PRV (0.5 V) and PRD (0.4 V) directly on IC1 pins 30 and 31 and again at the connector pins; they must be equal. Reseat CB1, CB3 and CB4 (mains unplugged).", "medium"),
    FM("Fan never runs, or runs flat out; or thermal shutdown although the heat sinks are cool", ["CB13", "R1", "D4", "R14", "thermistor lead #61"],
       "THM is a plain analog voltage from the heat-sink sensor. An open sensor lead or a shorted clamp diode puts THM far from its 1.3 V room-temperature value.",
       "THM pin 34 about 1.3 V with a cold set, falling as the heat sinks warm. DIAG menu 9 gives 6–40% (0.3–2.0 V on its 5 V scale) as normal and under 5% as the shutdown threshold. An out-of-range reading on a cool unit warrants checking the sensor and wiring.", "medium"),
    FM("INPUT SELECTOR knob skips or runs backwards", ["C5", "C8", "R9", "R12", "encoder on the TONE CON board"],
       "The two encoder phases must both swing cleanly between 0 and 4.9 V.",
       "Scope pins 21 and 22 while turning the knob: two square waves a quarter-cycle apart.", "medium")]))

G.append(R("cpu-protection-digital-inputs", "CPU right-hand side: excess-current input, mute/relay outputs, PAL/NTSC inputs and market jumper", [1760, 3740, 420, 500], "protection",
  "On this side of the computer chip the over-current alarm wire (PRI) from the power amplifiers comes in, protected by "
  "a resistor and a clamping diode, and the commands for the speaker relay (SRY) and the full mute (/FMT) leave for the "
  "power-amplifier board. Two tiny wire links here (J3 or J4, only one is fitted) tell the computer whether the set was "
  "built for a PAL or an NTSC television country.",
  "PRI (pin 65) from bus PRI / CB1 with R49 100 kΩ pull-down and D11 UDZ4.7B clamp to ground; rests at 0 V and is driven "
  "high by the excess-current detectors on the MAIN board. /FMT (pin 66, 4.8 V printed) goes straight to CB1 with R45 "
  "100 kΩ pull-down, so the line reads 'muted' while the CPU is in reset. SRY (pin 68, 4.8 V printed with the relays on) "
  "and RP/N (pin 64, R50 100 kΩ pull-up to +5M, bus P/N) also run to CB1. INP/N (pin 63): J3 (※1; J, U, C, R, T) to ground or "
  "J4 (※2; A, B, G) to the +5 V line. EX/AT (pin 62) and pin 61 are grounded. /MLV (pin 67) drops down to the Q7/Q6 "
  "level shifter and PRY (pin 69) to CB9.",
  keyComponents=[KC("D11", "UDZ4.7B", "4.7 V clamp on PRI", [2105, 3930]), KC("R49", "100K", "Pull-down on PRI", [2082, 3990]), KC("R45", "100K", "Pull-down on /FMT", [1873, 3990]),
                 KC("R50", "100K", "Pull-up on RP/N", [2129, 4180]), KC("J3", "RD25000", "Market jumper to ground (※1)", [1988, 4000]), KC("J4", "RD25000", "Market jumper to +5 V (※2)", [1988, 3785])],
  signalsIn=[{"name": "PRI", "from": "CB1"}, {"name": "P/N", "from": "CB1"}],
  signalsOut=[{"name": "SRY, /FMT", "to": "CB1"}, {"name": "PRI, RP/N, INP/N", "to": "main-cpu"}],
  supplies=["+5M"],
  voltages=[V("IC1 pin 65 PRI", "0", [1700, 3893]), V("D11 cathode", "0", [2090, 3905]), V("IC1 pin 66 /FMT", "4.8", [1700, 3870]), V("IC1 pin 68 SRY", "4.8", [1700, 3823])],
  failureModes=[
    FM("Protection trips the instant the power relay closes, on every attempt", ["D11", "R49", "MAIN board current-detect transistors"],
       "PRI is a digital input: anything that lifts it above the logic threshold, including a leaky D11 fed from a noisy line or a genuinely shorted output stage, is read as excess current.",
       "Compare PRI at IC1 pin 65 and CB1 against the 0 V schematic reading. With power removed, check the connector and continuity of the PRI trace and inspect R49 and D11. Trace any assertion back to the MAIN detector.", "medium"),
    FM("On-screen display has the wrong TV standard after a board swap", ["J3", "J4"],
       "The two market versions of this board differ only in which jumper is fitted.",
       "Check that the replacement board (VZ800900 U/C/R/T or VZ801000 A/B/G) matches the set, or move the jumper.", "high")]))

G.append(R("power-down-detect", "Power-down detector", [590, 4400, 285, 480], "standby",
  "This small circuit watches the raw standby voltage (+MB) coming from the power supply. As long as it is healthy the "
  "circuit tells the computer 'power is present'. The moment the mains plug is pulled, the voltage starts to fall and "
  "the circuit warns the computer a fraction of a second before its own 5 V supply collapses, so it can mute the "
  "outputs, drop the relays and save your settings tidily. If this circuit gives a false warning the set refuses to "
  "switch on, or switches off by itself.",
  "+MB (11.3 V printed, CB9) feeds R3 6.8 kΩ to the 6.8 V zener D2 (UDZ6.8B); the reference node drives the base of PNP Q1 "
  "(2SA933S, ※3) through R4 5.6 kΩ (base 10.6 V, emitter on +MB 11.3 V, collector 11.3 V - saturated). Q1 collector -> R15 "
  "1 kΩ -> detect node (7.5 V printed), which is tied to the 6.8 V reference through D1 1SS355. Divider R16 2.7 kΩ / R17 "
  "4.7 kΩ from the detect node gives PDT = 4.7 V to IC1 pin 18 (P92/IRQ0, 'Power detect'). The same node feeds the reset "
  "differentiator C10. When +MB falls towards the zener voltage Q1 loses base drive, the node collapses and PDT goes low, "
  "interrupting the CPU.",
  printedLabel="POWER DOWN DETECT",
  keyComponents=[KC("Q1", "A933S[Q/R] (2SA933S)", "PNP detector switch", [722, 4510]), KC("D2", "UDZ6.8B", "6.8 V zener reference", [641, 4650]),
                 KC("D1", "1SS355", "Diode between detect node and reference", [680, 4582]), KC("R3", "6.8K", "Zener feed from +MB", [641, 4460]),
                 KC("R4", "5.6K", "Q1 base resistor", [675, 4510]), KC("R15", "1K", "Q1 collector resistor", [735, 4555]),
                 KC("R16", "2.7K", "Upper divider resistor for PDT", [775, 4620]), KC("R17", "4.7K", "Lower divider resistor for PDT", [775, 4665])],
  signalsIn=[{"name": "+MB", "from": "CB9"}], signalsOut=[{"name": "PDT", "to": "main-cpu"}, {"name": "detect node (7.5 V)", "to": "reset"}],
  supplies=["+MB"],
  voltages=[V("+MB rail / Q1 emitter", "11.3", [760, 4445]), V("Q1 base", "10.6", [660, 4490]), V("Q1 collector", "11.3", [690, 4545]),
            V("Detect node (R15 / D1 / R16)", "7.5", [720, 4600]), V("D2 cathode (reference)", "6.8", [600, 4600]), V("D2 anode", "0", [610, 4680])],
  failureModes=[
    FM("Will not come out of standby, or switches itself off at random; settings may also be lost", ["D2", "Q1", "R3", "R16", "R17", "+MB supply"],
       "If PDT sits low the CPU believes mains is disappearing and refuses to run the power-on sequence. A low +MB (weak standby supply) has the same effect because the detector is doing its job.",
       "+MB at CB9 about 11.3 V; D2 cathode 6.8 V; detect node 7.5 V; IC1 pin 18 4.7 V. If +MB is well below 11 V the fault is in the standby supply, not here.", "medium")]))

G.append(R("reset", "Power-on reset", [880, 4270, 205, 520], "standby",
  "When the mains plug goes in, the computer chip must be held still for a moment and then released, otherwise it starts "
  "in a confused state. This circuit makes that short 'hold' pulse. One transistor (Q3) pulls the reset wire to zero for "
  "about a tenth of a second while the supply rises, then lets it go up to 5 V. The picture at the bottom left of the "
  "sheet (Point ⑦) shows exactly this.",
  "C10 0.47 µF/50 V differentiates the rising detect node of the power-down detector into the input of Q3 (DTC144ES, NPN "
  "with built-in base resistors); D5 1SS355 to ground discharges C10 on power-down. Q3 collector = /RES line, pulled up "
  "by R22 100 kΩ, decoupled by C13 0.1 µF, 4.8 V printed (input 0 V, emitter 0 V in steady state). The line runs up the "
  "x=1734 riser to IC1 pin 1 and to CB10 /RES. Waveform Point ⑦ CH2 is the Q3 collector: high, with one narrow low pulse "
  "at mains-on.",
  printedLabel="RESET",
  keyComponents=[KC("Q3", "DTC144ES", "Reset transistor", [1000, 4580]), KC("C10", "0.47/50", "Reset timing capacitor", [860, 4575]), KC("D5", "1SS355", "Discharge diode", [896, 4650]),
                 KC("C13", "0.1/25", "Decoupling on the /RES line", [1055, 4520]), KC("R22", "100K", "Pull-up on the /RES line", [1010, 4290])],
  signalsIn=[{"name": "detect node", "from": "power-down-detect"}], signalsOut=[{"name": "/RES", "to": "main-cpu"}, {"name": "/RES", "to": "CB10"}],
  supplies=["+5M"],
  voltages=[V("Q3 collector (/RES)", "4.8", [1035, 4545]), V("Q3 input", "0", [925, 4570]), V("Q3 emitter", "0", [1020, 4650]), V("D5 anode", "0", [880, 4680])],
  failureModes=[
    FM("Dead after a mains interruption; sometimes starts after unplugging for a few minutes and trying again", ["C10", "Q3", "D5", "R22"],
       "C10 is a small electrolytic that dries out with age. With too little capacitance the low pulse is too short (or missing) and the CPU never starts properly.",
       "Repeat the Point ⑦ measurement: plug the mains in with the scope on the Q3 collector - there must be one clean low pulse of roughly 0.1 s, then a steady 4.8 V.", "medium"),
    FM("Dead; /RES line stuck near 0 V", ["Q3", "C13", "R22"], "A shorted Q3 or C13, or an open R22, holds the CPU permanently in reset.",
       "Q3 collector should be 4.8 V within a second of plugging in.", "medium")]))

G.append(R("standby-5v-regulator-and-backup", "+5 V standby regulator and memory back-up capacitor", [1085, 4370, 350, 330], "regulator",
  "This is the computer chip's private power supply. A small regulator (IC2) turns the 11 V standby voltage into a steady "
  "5 V. It feeds two branches through two diodes. One branch (+5BU) goes only to the computer chip and has a large "
  "'memory capacitor' (C21, 0.047 farad) hanging on it: when you unplug the amplifier that capacitor keeps the chip's "
  "memory alive so your settings and presets survive, typically for days. The other branch (+5M) feeds everything else "
  "that needs 5 V around the computer. If the memory capacitor is worn out the set forgets its settings whenever it is "
  "unplugged; if the regulator fails the set is dead.",
  "IC2 AN78N05: IN 11.3 V from +MB (CB9) with C15 10 µF/25 V; COM lifted 0.6 V above ground by D8 1SS355 (biased from OUT "
  "through R23 2.7 kΩ), so OUT = 5.5 V; C14 0.1 µF, C20 47 µF/16 V on OUT. D9 1SS355 -> +5BU (4.8 V printed) with the "
  "memory capacitor C21 (printed 47000/5.5 = 0.047 F 5.5 V) in series with R31 220 Ω to ground; D9 blocks reverse "
  "discharge into the regulator. D10 1SS355 -> +5M (4.9 V printed) with C22 and C23 1000 µF/6.3 V. +5BU feeds IC1 VCC "
  "(pins 8, 47), MD0, /NMI and, through D6/D7, MD1 and FVPP. +5M feeds AVCC, all pull-ups, the Q4-Q7 emitters and leaves "
  "on CB1, CB4 and CB10. Waveform Point ⑦ CH1 is taken at IC2 IN.",
  keyComponents=[KC("IC2", "AN78N05", "5 V regulator", [1152, 4425]), KC("D8", "1SS355", "Lifts COM by one diode drop", [1152, 4620]), KC("R23", "2.7K", "Bias for D8", [1190, 4495]),
                 KC("D9", "1SS355", "Feed/isolation diode to +5BU", [1275, 4428]), KC("D10", "1SS355", "Feed diode to +5M", [1275, 4495]),
                 KC("C21", "47000/5.5 (0.047 F 5.5 V)", "Memory back-up capacitor on +5BU", [1316, 4568]), KC("R31", "220", "Series resistor of C21", [1316, 4638]),
                 KC("C22", "1000/6.3", "+5M reservoir", [1362, 4570]), KC("C23", "1000/6.3", "+5M reservoir", [1410, 4570]), KC("C20", "47/16", "Regulator output capacitor", [1245, 4560]),
                 KC("C15", "10/25", "Regulator input capacitor", [1105, 4620]), KC("C14", "0.1/25", "Regulator output decoupling", [1222, 4630])],
  signalsIn=[{"name": "+MB", "from": "CB9"}], signalsOut=[{"name": "+5BU", "to": "main-cpu"}, {"name": "+5M", "to": "main-cpu, cpu-analog-inputs, CB1, CB4, CB10"}],
  supplies=["+MB"],
  voltages=[V("IC2 IN", "11.3", [1075, 4420]), V("IC2 OUT", "5.5", [1215, 4420]), V("IC2 COM", "0.6", [1165, 4460]), V("D8 anode", "0.6", [1130, 4580]),
            V("D8 cathode", "0", [1140, 4660]), V("D10 anode", "5.5", [1228, 4480]), V("+5BU (D9 cathode)", "4.8", [1325, 4420]), V("+5M (D10 cathode)", "4.9", [1325, 4487])],
  failureModes=[
    FM("Settings and speaker set-up are lost every time the mains plug is pulled", ["C21", "D9", "R31"],
       "The 0.047 F memory capacitor loses capacitance or becomes leaky with age; a leaky D9 lets it discharge backwards through the regulator.",
       "Check that +5BU reaches the printed 4.8 V with mains present. If a charged +5BU collapses when mains is removed and settings are lost, inspect C21, R31 and D9. Check C21, nearby IC5 and the intervening copper for leakage residue or corrosion.", "high"),
    FM("Dead set, no standby indicator", ["IC2", "D8", "D9", "D10", "C22", "C23", "+MB supply"],
       "No +5BU or +5M means no CPU. An open D8 lets COM float and the output rises; a shorted reservoir capacitor drags the rail down.",
       "IC2 IN 11.3 V, OUT 5.5 V, COM 0.6 V, +5BU 4.8 V, +5M 4.9 V. No input voltage -> go to the standby supply through CB9.", "high")]))

G.append(R("hp-mute-control", "Headphone mute driver", [1440, 4470, 310, 420], "muting",
  "Two small transistors that boost the computer's weak 'mute the headphones' signal so it can drive the muting "
  "circuit on the tone-control board. The headphone output is silenced while the amplifier switches on and off so you "
  "do not hear thumps in the headphones.",
  "CPU /HMT (pin 39, 0 V printed) -> R37 10 kΩ -> base of Q5; Q5/Q4 (2SA933S, ※3) form a PNP Darlington with the Q4 emitter "
  "on +5M (4.9 V) and both collectors joined (4.3 V printed) -> R38 100 Ω -> output, with a 2.2 µF/50 V capacitor from the "
  "+5M rail to the output for a soft edge; R32 100 kΩ from the input to ground. Output = bus line HMT -> CB8 pin HMT. "
  "Printed state: Q5 base 3.7 V, Q4 base 4.3 V, output 4.3 V (Darlington conducting).",
  printedLabel="H.P. MUTE CONTROL",
  keyComponents=[KC("Q5", "A933S[Q/R]", "Darlington input transistor", [1600, 4578]), KC("Q4", "A933S[Q/R]", "Darlington output transistor", [1668, 4532]),
                 KC("R37", "10K", "Base resistor", [1545, 4565]), KC("R32", "100K", "Input to ground", [1500, 4640]), KC("R38", "100", "Output series resistor", [1663, 4640]),
                 KC("C?", "2.2/50", "Output slope capacitor (reference not legible)", [1705, 4590])],
  signalsIn=[{"name": "/HMT", "from": "main-cpu"}], signalsOut=[{"name": "HMT", "to": "CB8"}], supplies=["+5M"],
  voltages=[V("Q5 base", "3.7", [1560, 4610]), V("Q4 base / Q5 emitter", "4.3", [1610, 4525]), V("Q4 emitter", "4.9", [1690, 4510]), V("Collectors / output", "4.3", [1670, 4605])],
  failureModes=[FM("No sound from headphones, speakers fine (or loud thump in headphones at switch-on)", ["Q4", "Q5", "R38", "mute transistors on the TONE CON board"],
       "If the driver output is stuck the headphone mute on the tone board is permanently on or permanently off.",
       "HMT at CB8 should follow IC1 pin 39: about 4.3 V in the printed (un-muted, playing) state, changing briefly at power on/off.", "low")]))

G.append(R("main-level-driver", "Main-level (MLV) level shifter - captioned FULL MUTE CONTROL on the sheet", [1760, 4470, 330, 420], "muting",
  "A second pair of small transistors, the twin of the headphone-mute driver. It converts a 0-to-5-volt command from the "
  "computer into a signal that swings between +4 V and about -14 V, which is what the electronic switch on the "
  "power-amplifier board needs. By following the wires, the command it carries is the computer's 'main level 0 dB / "
  "-10 dB' signal, although the caption printed underneath it says FULL MUTE CONTROL.",
  "CPU pin 67 (/MLV, 4.8 V printed; IC DATA: 'Main level : 0dB/-10dB (H/L)') -> R46 10 kΩ -> base of Q7; Q7/Q6 (2SA933S, ※3) "
  "PNP Darlington, Q6 emitter on +5M (4.9 V), collectors -> R48 100 Ω -> bus line MLV -> CB1 pin MLV, with a 2.2 µF/50 V "
  "capacitor from +5M to the output and R47 100 kΩ from the input to ground. Printed state: Q7 base 4.8 V, Q6 base 4.4 V, "
  "collectors -14.2 V, i.e. the Darlington is off and the line is pulled to the negative rail by the load on the MAIN "
  "board. The /FMT line (pin 66) does NOT pass through this stage: it runs directly to CB1.",
  printedLabel="FULL MUTE CONTROL",
  uncertain=True,
  note="Conflict between the printed caption and the wiring. Verified at 2x zoom: the line from pin 67 (/MLV) turns down at "
       "x=1780 into R46, and the stage output runs to the bus line labelled MLV; pin 66 (/FMT) continues straight to the bus "
       "line labelled /FMT. Either the caption is loosely placed or the two pin names are swapped on the drawing; check "
       "against the MAIN sheet (CB1 mate) before relying on it.",
  keyComponents=[KC("Q7", "A933S[Q/R]", "Darlington input transistor", [1920, 4585]), KC("Q6", "A933S[Q/R]", "Darlington output transistor", [1975, 4530]),
                 KC("R46", "10K", "Base resistor", [1870, 4565]), KC("R47", "100K", "Input to ground", [1825, 4640]), KC("R48", "100", "Output series resistor", [2010, 4640]),
                 KC("C?", "2.2/50", "Output slope capacitor (reference not legible)", [2037, 4590])],
  signalsIn=[{"name": "/MLV", "from": "main-cpu"}], signalsOut=[{"name": "MLV", "to": "CB1"}], supplies=["+5M", "-15 (through the load on the MAIN board)"],
  voltages=[V("Q7 base", "4.8", [1880, 4610]), V("Q6 base / Q7 emitter", "4.4", [1930, 4525]), V("Q6 emitter", "4.9", [2010, 4510]), V("Collectors / output", "-14.2", [2015, 4575])],
  failureModes=[FM("Main channels about 10 dB too quiet (or too loud) compared with the other channels at all volume settings", ["Q6", "Q7", "R48", "CB1"],
       "If this line is stuck, the 0 dB / -10 dB switch on the MAIN board stays in one position.",
       "MLV at CB1: -14.2 V in the printed state, about +4.3 V in the other state. It should change when the CPU pin 67 changes.", "low")]))

G.append(R("volume-led-driver", "Volume-knob indicator LED driver", [1100, 2780, 290, 120], "display",
  "One transistor that lights the little indicator lamp in the volume knob when the computer says so.",
  "Q2 (2SC1740S, ※4) emitter follower: collector on the +5V line from CB3 (4.9 V), base from IC1 pin 26 VIND (4.8 V), "
  "emitter 4.1 V -> R24 150 Ω -> LED inside VR101 (2.0 V printed at the LED), about 14 mA.",
  keyComponents=[KC("Q2", "C1740S[R/S]", "Emitter follower", [1235, 2825]), KC("R24", "150", "LED current-limiting resistor", [1300, 2870])],
  signalsIn=[{"name": "VIND", "from": "main-cpu"}], signalsOut=[{"name": "LED drive", "to": "master-volume"}], supplies=["+5V (CB3)"],
  voltages=[V("Q2 collector", "4.9", [1260, 2800]), V("Q2 base", "4.8", [1185, 2840]), V("Q2 emitter", "4.1", [1255, 2860])],
  failureModes=[FM("Volume knob indicator dark", ["Q2", "R24", "LED in VR101"], "Open transistor, resistor or LED.",
       "Q2 emitter 4.1 V and about 2.0 V across the LED when lit.", "medium")],
  kind="derived", confidence="medium"))

G.append(R("flash-programming-port", "Flash-programming interface (CB10) and mode-pin isolation", [1330, 2920, 400, 250], "mcu",
  "Parts that were only used in the factory to load the program into the computer chip through the empty connector CB10. "
  "In normal use they simply hold two special pins of the chip at the right voltage. You never need to touch them.",
  "+5BU -> D7 1SS355 -> (4.6 V) -> R25 12 kΩ with C17 1 µF/50 V and C16 0.1 µF -> FVPP (pin 7) and CB10 FVPP; +5BU -> D6 1SS355 "
  "-> (4.6 V) -> R35 12 kΩ with C25 1 µF/50 V and C24 0.1 µF -> MD1 (pin 4) and CB10 MD1. The diodes let a programmer raise "
  "these pins without back-feeding +5BU. R33/R34 12 kΩ pull up RXD (pin 79) and TXD (pin 78), which also go to CB10.",
  keyComponents=[KC("D7", "1SS355", "Isolation diode for FVPP", [1360, 2985]), KC("D6", "1SS355", "Isolation diode for MD1", [1500, 2985]),
                 KC("R25", "12K", "Series resistor to FVPP", [1360, 3050]), KC("R35", "12K", "Series resistor to MD1", [1545, 3050]),
                 KC("R33", "12K", "Pull-up on RXD", [1660, 2960]), KC("R34", "12K", "Pull-up on TXD", [1640, 3010])],
  signalsIn=[{"name": "+5BU", "from": "standby-5v-regulator-and-backup"}], signalsOut=[{"name": "FVPP, MD1", "to": "main-cpu"}], supplies=["+5BU"],
  voltages=[V("D7 anode", "4.8", [1325, 2955]), V("D7 cathode", "4.6", [1325, 3000]), V("D6 anode", "4.8", [1480, 2955]), V("D6 cathode", "4.6", [1480, 3000])],
  failureModes=[FM("Dead CPU with correct supply, reset and clock", ["D6", "D7", "R25", "R35"],
       "If MD1 or FVPP is pulled low the microcomputer starts in the wrong mode and does not run its program.",
       "IC1 pin 4 (MD1) and pin 7 (FVPP) both 4.6 V.", "low")]))

G.append(R("control-connectors-left", "Control connectors on the left board edge (CB2, CB10, CB3, CB4, CB13, CB9)", [150, 1880, 560, 2440], "connector-field",
  "Six plugs down the left edge of the board. They are the computer's links to the rest of the set: the video board "
  "(CB2), the tone-control/front-panel board (CB3), the display and DSP board (CB4), the heat-sink temperature sensor "
  "(CB13) and the standby power supply (CB9). CB10 is empty. Many 'dead' or 'protection' faults on old sets are nothing "
  "more than one of these ribbon cables not making contact.",
  "CB2 6P (#10, VIDEO(1)): VSY, E/I, CES, SCK, SDT, CEL1. CB10 8P (NON-CONECTED): G, TXD, RXD, /RES, +5M, FVPP, MD1, G. "
  "CB3 10P (#3, TONECON(4)): +5V, VDO, VUO, VDN, VUP, G, PRV2, IPA, IPB, +10. CB4 13P (#4, DSP(3)): CEL1, SCK, CEL2, SDT, "
  "/FLR, PSW, REM, PRV1, KEY, +5M, G, +FL, FAN. CB13 2P (#61): TH1, TH4. CB9 3P (#11): PRY, +MB, MG. R5 180 Ω links CB3 +10 to "
  "CB4 +FL; R6 100 kΩ pulls PSW down. VDO/VUO (motor drive from the TONE CON board) cross the board to the VR101 motor.",
  keyComponents=[KC("CB2", "6P PHL", "To VIDEO(1)", [450, 2128]), KC("CB10", "8P PHL", "Not connected (flash port)", [450, 2476]), KC("CB3", "10P 52044", "To TONECON(4)", [452, 2821]),
                 KC("CB4", "13P 52045", "To DSP(3)", [452, 3319]), KC("CB13", "2P PHL", "Thermistor lead #61", [455, 3840]), KC("CB9", "3P PHL", "Standby supply lead #11", [455, 4221]),
                 KC("R5", "180", "+10 -> +FL", [705, 3350]), KC("R6", "100K", "PSW pull-down", [755, 3350])],
  signalsIn=[{"name": "PRV1, KEY, PSW, REM", "from": "CB4"}, {"name": "PRV2, IPA, IPB, VDO, VUO", "from": "CB3"}, {"name": "TH4", "from": "CB13"}, {"name": "+MB", "from": "CB9"}, {"name": "VSY", "from": "CB2"}],
  signalsOut=[{"name": "PRY", "to": "CB9"}, {"name": "FAN, /FLR, CEL1, CEL2, SCK, SDT, +5M", "to": "CB4"}, {"name": "VUP, VDN", "to": "CB3"}, {"name": "CES, E/I, CEL1, SCK, SDT", "to": "CB2"}],
  supplies=["+MB", "+5M", "+10", "+5V"],
  failureModes=[FM("Intermittent protection, dead display or keys after the set has been moved or serviced", ["CB3", "CB4", "CB9", "CB13"],
       "Flat-cable sockets oxidise and the cables crease; one open wire on PRV1/PRV2, KEY or +MB is enough.",
       "With mains unplugged reseat each cable; inspect the cable ends for cracked conductors.", "medium")]))

G.append(R("logic-5v-zener", "5.1 V logic supply for the electronic volume ICs", [1930, 1150, 130, 200], "regulator",
  "A simple voltage reducer: one resistor and one zener diode make the 5 volts that the logic side of the electronic "
  "volume chips needs, out of the +15 V analog supply.",
  "R125 1.5 kΩ from the positive analog rail to D101 UDZ5.1B, decoupled by C107 47 µF/16 V; the 5.1 V printed on the VCC "
  "pin of the LC7535s matches this node.",
  keyComponents=[KC("R125", "1.5K", "Dropper resistor", [1965, 1195]), KC("D101", "UDZ5.1B", "5.1 V zener", [1968, 1290]), KC("C107", "47/16", "Decoupling", [2010, 1290])],
  supplies=["+15"], signalsOut=[{"name": "5.1 V (VCC)", "to": "level-control ICs IC6-IC9"}],
  failureModes=[FM("No channel level control, some or all of centre / effect / rear / subwoofer channels silent or stuck at one level", ["D101", "R125", "C107"],
       "Without VCC the LC7535 chips ignore the serial data from the CPU.",
       "5.1 V on pin 15 (VCC) of IC6-IC9.", "medium")],
  kind="derived", confidence="medium", basis="D101 type and the 5.1 V printed on the LC7535 VCC pins; the wire from D101 to those pins was not followed end to end"))

G.append(R("ground-link", "Anti-parallel diode link between two ground runs", [2860, 3050, 180, 110], "other",
  "Two diodes back to back joining two ground wires. In normal use no current flows through them; they only stop the two "
  "grounds drifting more than about half a volt apart.",
  "D12 and D13 (1SS355) in anti-parallel between the ground riser at x=2872 and the ground run of the front-channel "
  "volume/amplifier section; both ends printed 0 V.",
  keyComponents=[KC("D12", "1SS355", "Ground-link diode", [2940, 3080]), KC("D13", "1SS355", "Ground-link diode", [2940, 3127])],
  voltages=[V("D12 / D13 both ends", "0", [2985, 3060])],
  failureModes=[FM("Hum or buzz in the front effect channels", ["D12", "D13"], "A shorted diode ties the two grounds hard together and can create a ground loop.",
       "Each diode should read open in one direction and about 0.6 V in the other, out of circuit.", "low")],
  kind="derived", confidence="low"))

json.dump(G, open(os.path.join(os.path.dirname(__file__), 'T12-part-c.json'), 'w'), ensure_ascii=False, indent=1)
print('part C ok', len(G), 'regions')
