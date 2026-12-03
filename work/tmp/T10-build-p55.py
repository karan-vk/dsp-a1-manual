#!/usr/bin/env python3
# T10 builder for data/manual/schematic-p55.json  (DSP-2 = DTS decoder board)
import json, os
ROOT = '/Users/karan-vijayakumar/Downloads/dsp-a1'
P = 55
MP = "67"
def src(b=None):
    s = {"pdfPage": P, "manualPage": MP}
    if b: s["bbox"] = b
    return s
def D(basis, conf="high"):
    return {"kind": "derived", "basis": basis, "confidence": conf}

# ---------------------------------------------------------------- IC301 pins
# (pin, label as printed on the schematic, printed DC voltage or None, net)
ic301 = [
 (1,"GNDA","0","GND"),(2,"/MCS0",None,"not connected"),(3,"MA15/MCS3","0","A15 (address bus, to IC302 pin 3)"),
 (4,"MA14","2.1","A14"),(5,"MA13","3.6","A13"),(6,"VCCA","5.1","VCC (C303 0.1/25 to GND)"),(7,"MA12","0","A12"),
 (8,"GNDA","0","GND"),(9,"VCCQ","5.1","VCC (C304 0.1/25 to GND)"),(10,"GNDQ","0","GND"),(11,"MA11","~","A11"),
 (12,"MA10","1.6","A10"),(13,"MA9","2.7","A9"),(14,"MA8","2.7","A8"),(15,"GNDA","0","GND"),(16,"MA7","2.7","A7"),
 (17,"VCCA","5.1","VCC (C305 0.1/25 to GND)"),(18,"MA6","2.6","A6"),(19,"MA5","2.6","A5"),(20,"MA4","2.6","A4"),
 (21,"GNDA","0","GND"),(22,"MA3","2.6","A3"),(23,"MA2","2.6","A2"),(24,"MA1","1.7","A1"),(25,"MA0","5.0","A0"),
 (26,"SCK/SCL","1.9","IC304 pin 8 (inverted SCLK from CB301 pin 4)"),(27,"EXTAL","2.5","XL301 pin 3 via R304 22Ω  (waveform Point ①)"),
 (28,"VCCQ","5.1","VCC (C310 0.1/25 to GND)"),(29,"GNDQ","0","GND"),(30,"PINIT","0","PINIT (CB301 pin 11)"),
 (31,"GNDP","0","GND"),(32,"PCAP","0.6","C312 470P to VCC (PLL loop-filter capacitor)"),
 (33,"VCCP","5.1","VCC (C308 0.1/25 and C309 0.47/50 to GND)"),(34,"GNDS","0","GND"),
 (35,"MISO/SDA","3.2","MISO (CB301 pin 3)"),(36,"/RESET","5.1","/DRST (CB301 pin 7)"),
 (37,"MODA/IRQA","5.1","MODA (CB301 pin 8)"),(38,"MODB/IRQB","0","MODB (CB301 pin 9)"),
 (39,"MODC/NMI","0","MODC (CB301 pin 10)"),(40,"VCCS","5.1","VCC (C307 0.1/25 to GND)"),
 (41,"MOSI/HA0","3.5","MOSI (CB301 pin 2)"),(42,"SS/HA2","0.8","/SS (CB301 pin 5)"),(43,"/HREQ","5.1","/HREQ (CB301 pin 6)"),
 (44,"GNDS","0","GND"),(45,"SDO2","1.9","DTSO3 (R332 22Ω → CB301 pin 20; LS/RS data)"),
 (46,"SDO1","2.6","DTSO2 (R331 22Ω → CB301 pin 19; C/LFE data)"),(47,"SDO0","2.6","DTSO1 (R330 22Ω → CB301 pin 18; L/R data)"),
 (48,"VCCS","5.1","VCC (C306 0.1/25 to GND)"),(49,"SCKT","2.5","BCK (R329 22Ω ← CB301 pin 17)"),
 (50,"WST","2.5","WCK (R328 22Ω ← CB301 pin 16)"),(51,"SCKR","2.5","BCK (same net as pin 49)"),(52,"GNDQ","0","GND"),
 (53,"VCCQ","5.1","VCC (C302 0.1/25 to GND)"),(54,"GNDS","0","GND"),(55,"WSR","2.5","WCK (same net as pin 50)"),
 (56,"SDI1","0","GND (unused second data input, tied low)"),(57,"SDI0","1.2","DTSI (R327 22Ω ← CB301 pin 15; the DTS bitstream)"),
 (58,"DSO",None,"not connected"),(59,"DSI/OS0","0","R301 22K to GND"),(60,"DSCK/OS1","0","R302 22K to GND"),
 (61,"/DR","5.1","R303 22K to VCC"),(62,"MD7","4.6","D7"),(63,"MD6","4.6","D6"),(64,"MD5","4.6","D5"),(65,"MD4","4.6","D4"),
 (66,"GNDD","0","GND"),(67,"MD3","4.6","D3"),(68,"MD2","4.6","D2"),(69,"MD1","4.6","D1"),(70,"VCCD","5.1","VCC (C301 0.1/25 to GND)"),
 (71,"MD0","4.6","D0"),(72,"GNDD","0","GND"),(73,"GPIO3","5.1","ROM_CS (IC302 pin 22 /CE; R324 22K pull-up)"),
 (74,"GPIO2","5.1","DTS (CB301 pin 1; R305 22K to GND)"),(75,"GPIO1",None,"not connected"),
 (76,"GPIO0","0.1","RAM_CS (IC303 pin 20 /CE; R325 22K pull-up)"),(77,"/MRD","5.1","/RD (IC302 pin 24 /OE, IC303 pin 22 /OE)"),
 (78,"/MWR","5.1","/WR (IC303 pin 27 /WE)"),(79,"MA17/MCS1/MRAS",None,"not connected"),(80,"MA16/MCS2/MCAS","0","A16 (IC302 pin 2)"),
]
# positions of the printed voltage figures (read off a gridded crop; crop origin 780,950, scale 1.2)
_RX = {40:1455,39:1520,38:1548,37:1550,36:1495,35:1535,34:1457,33:1452,32:1455,31:1447,30:1465,29:1452,28:1455,27:1467,26:1522,25:1445,24:1435,23:1440,22:1440,21:1447}
_LX = {61:100,62:95,63:80,64:85,65:78,66:75,67:70,68:70,69:70,70:72,71:78,72:75,73:48,74:55,76:45,77:62,78:65}
_TY = {60:18,59:30,57:75,56:88,55:85,54:88,53:75,52:88,51:65,50:100,49:80,48:75,47:60,46:75,45:70,44:90,43:45,42:20,41:8}
def ic301_at(n):
    if 1 <= n <= 20:  return [round(985 + (n-1)*45.26) - 14, 2170]
    if 21 <= n <= 40: return [round(780 + _RX[n]/1.2), round(1165 + (40-n)*45.1) - 16]
    if 41 <= n <= 60: return [round(987 + (60-n)*45.26) - 14, round(950 + _TY[n]/1.2)]
    if n == 80: return [672, round(1165 + (n-61)*45.0) - 14]
    return [round(780 + _LX[n]/1.2), round(1165 + (n-61)*45.0) - 16]
ic301_pins, ic301_volts = [], []
for n, lab, v, net in ic301:
    d = {"pin": n, "label": lab, "net": net}
    if v is not None:
        d["voltage"] = v
        vv = {"where": "IC301 pin %d (%s)" % (n, lab), "value": v, "unit": "V", "at": ic301_at(n)}
        if v == "~":
            vv["note"] = "printed as a wave symbol instead of a number: the level on this address line is not steady"
        ic301_volts.append(vv)
    ic301_pins.append(d)

rom = [(1,"VPP","0","GND (also the GND side of C315)"),(2,"A16","0","A16"),(3,"A15","0","A15"),(4,"A12","0","A12"),(5,"A7","2.7","A7"),
 (6,"A6","2.6","A6"),(7,"A5","2.6","A5"),(8,"A4","2.6","A4"),(9,"A3","2.6","A3"),(10,"A2","2.6","A2"),(11,"A1","1.7","A1"),
 (12,"A0","5.0","A0"),(13,"D0","4.6","D0"),(14,"D1","4.6","D1"),(15,"D2","4.6","D2"),(16,"GND","0","GND"),
 (17,"D3","4.6","D3"),(18,"D4","4.6","D4"),(19,"D5","4.6","D5"),(20,"D6","4.6","D6"),(21,"D7","4.6","D7"),
 (22,"/CE","5.1","ROM_CS (IC301 pin 73 GPIO3; R324 22K to VCC)"),(23,"A10","1.6","A10"),(24,"/OE","5.1","/RD (IC301 pin 77)"),
 (25,"A11","~","A11"),(26,"A9","2.7","A9"),(27,"A8","2.7","A8"),(28,"A13","3.6","A13"),(29,"A14","2.1","A14"),
 (30,"NC",None,"not connected"),(31,"/PGM","5.1","VCC"),(32,"VCC","5.1","VCC (C315 0.1/25 to GND)")]
ram = [(1,"A14","2.1","A14"),(2,"A12","0","A12"),(3,"A7","2.7","A7"),(4,"A6","2.6","A6"),(5,"A5","2.6","A5"),(6,"A4","2.6","A4"),
 (7,"A3","2.6","A3"),(8,"A2","2.6","A2"),(9,"A1","1.7","A1"),(10,"A0","5.0","A0"),(11,"D0","4.6","D0"),(12,"D1","4.6","D1"),
 (13,"D2","4.6","D2"),(14,"GND","0","GND"),(15,"D3","4.6","D3"),(16,"D4","4.6","D4"),(17,"D5","4.6","D5"),(18,"D6","4.6","D6"),
 (19,"D7","4.6","D7"),(20,"/CE","0.1","RAM_CS (IC301 pin 76 GPIO0; R325 22K to VCC)"),(21,"A10","1.6","A10"),
 (22,"/OE","5.1","/RD (IC301 pin 77)"),(23,"A11","~","A11"),(24,"A9","2.7","A9"),(25,"A8","2.7","A8"),(26,"A13","3.6","A13"),
 (27,"/WE","5.1","/WR (IC301 pin 78)"),(28,"VCC","5.1","VCC (C316 0.1/25 to GND)")]
def dil_at(n, total, y0, step, xl=3045, xr=3320):
    half = total // 2
    if n <= half: return [xl, round(y0 + (n-1)*step)]
    return [xr, round(y0 + (total-n)*step)]
def mk(pins, ref, total, y0, step):
    P_, V_ = [], []
    for n, lab, v, net in pins:
        d = {"pin": n, "label": lab, "net": net}
        if v is not None:
            d["voltage"] = v
            vv = {"where": "%s pin %d (%s)" % (ref, n, lab), "value": v, "unit": "V", "at": dil_at(n, total, y0, step)}
            if v == "~": vv["note"] = "printed as a wave symbol instead of a number: the level is not steady"
            V_.append(vv)
        P_.append(d)
    return P_, V_
rom_pins, rom_volts = mk(rom, "IC302", 32, 622, 45.07)
ram_pins, ram_volts = mk(ram, "IC303", 28, 1764, 44.9)

cb301 = [(1,"DTS","out","flag from IC301 pin 74 (GPIO2); R305 22K to GND on this board"),
 (2,"MOSI","in","serial data from the host microprocessor to IC301 pin 41 (DSP (1) side name: TXD0)"),
 (3,"MISO","out","serial data from IC301 pin 35 back to the host (DSP (1) side name: RXD0)"),
 (4,"SCLK","in","serial clock from the host (DSP (1) side: SCK0); inverted by IC304 (pin 9 → pin 8) before IC301 pin 26"),
 (5,"/SS","in","slave select for IC301 pin 42 (DSP (1) side name: /RSEL)"),
 (6,"/HREQ","out","host request from IC301 pin 43"),
 (7,"/DRST","in","reset for IC301 pin 36 (/RESET)"),
 (8,"MODA","in","IC301 pin 37 (MODA/IRQA)"),(9,"MODB","in","IC301 pin 38 (MODB/IRQB)"),(10,"MODC","in","IC301 pin 39 (MODC/NMI)"),
 (11,"PINIT","in","IC301 pin 30 (PLL initialise)"),
 (12,"DTSBD","out","board-detect line: R326 4.7K to GND on this board (DSP (1) side name: /DTSB)"),
 (13,"(VCC)","power","no label on this sheet; drawn joined to the VCC rail (+5 V in). DSP (1) sheet labels it VCC, fed from +5D through jumper J1"),
 (14,"(GND)","power","no label on this sheet; drawn joined to GND. DSP (1) sheet labels it GND"),
 (15,"DTSI","in","the undecoded digital audio stream, through R327 22Ω to IC301 pin 57 (SDI0). DSP (1) side name: DSIG"),
 (16,"WCK","in","word clock, through R328 22Ω to IC301 pins 55 and 50 (WSR, WST)"),
 (17,"BCK","in","bit clock, through R329 22Ω to IC301 pins 51 and 49 (SCKR, SCKT)"),
 (18,"DTSO1","out","decoded L/R data from IC301 pin 47 (SDO0) through R330 22Ω; C332 47P to GND"),
 (19,"DTSO2","out","decoded C/LFE data from IC301 pin 46 (SDO1) through R331 22Ω; C331 47P to GND"),
 (20,"DTSO3","out","decoded LS/RS data from IC301 pin 45 (SDO2) through R332 22Ω; C330 47P to GND")]
cb301_pins = [{"pin": n, "signal": s, "direction": d, "note": note, "at": [4345, 477 + (n-1)*45]} for n, s, d, note in cb301]

doc = {
 "_doc": ("Schematic sheet 'SCHEMATIC DIAGRAM (DSP-2)' = the DTS decoder P.C.B. of the Yamaha DSP-A1 (pdfPage 55, printed page E-67/J-65). "
          "Shape follows work/tasks/SCHEMATIC_SCHEMA.md: sheet, summary, regions[], ics[], transistors[] (empty: the board has none), connectors[], crystals[], "
          "waveforms[], tables[] (empty), notes[], symbols[], signalPaths[], crossSheet[]. All coordinates are pixels in work/pages/full/p-55.png (7009x5042). "
          "Fields added beyond the schema: sheet.printedPage / sheet.modelLabel / sheet.gridRefs.note; regions[].gridRef (printed margin grid squares the block falls in); "
          "ics[].pins[].voltage (the DC value printed beside that pin, also repeated with a position in the owning region's voltages[]); ics[].partsListName / partNo (from the parts list, pdfPage 74); "
          "ics[].referenceFigure (id of the pin-out / block-diagram figure printed on this sheet); connectors[].pins[].direction (in/out seen from THIS board), .note and .at; connectors[].mate; "
          "figures[] (reference drawings printed on the sheet that are not circuitry: IC pin-out and internal block diagrams, with their printed captions and labels); "
          "passives[] (the small parts on this board that matter for fault-finding, with value, role and position - not a complete component list); "
          "waveforms[].measured (my own measurements of the printed trace, kind=derived) and waveforms[].onThisSheet (false when the named IC is drawn on another sheet); "
          "diagnostics[] (cross-references to the self-diagnosis pages); netNames[] (signal glossary); partsListDifferences[] (rating conflicts with the electrical parts list). Text fields 'beginner' are plain-language rewrites; 'technician' is terse and exact. "
          "Everything not literally printed on the sheet carries kind=derived/general with basis and confidence."),
 "_task": "T10",
 "_pages": [55],
 "sheet": {
   "pdfPage": 55, "manualPage": MP, "printedPage": "E-67/J-65",
   "title": "SCHEMATIC DIAGRAM (DSP-2)", "titleBbox": [150, 220, 1350, 85], "modelLabel": "DSP-A1",
   "size": [7009, 5042],
   "boards": ["DSP (2)"],
   "boardNote": {"text": "The sheet itself only carries the title 'SCHEMATIC DIAGRAM (DSP-2)'. The DSP (1) sheet (pdfPage 56) calls this board 'DSP (2)' at its connector CB7, and the block captioned 'DTS DECODER' is the whole circuit.",
                 "kind": "derived", "basis": "title on this sheet + connector caption on pdfPage 56", "confidence": "high"},
   "designatorSeries": "301-332 (IC301-IC304, R301-R305, R315-R322, R324-R332, C301-C313, C315-C318, C330-C332, XL301, CB301)",
   "gridRefs": {"cols": "A-L", "rows": "1-8",
                "colEdges": [93, 610, 1198, 1785, 2372, 2956, 3543, 4132, 4717, 5306, 5899, 6487, 7009],
                "rowEdges": [94, 581, 1172, 1760, 2350, 2941, 3531, 4120, 4714],
                "note": "Edges are the long tick marks of the printed margin scale (top and left). The last column (L) runs to the paper edge. Other sheets point here as 'P-E67/J65 H-2' (connector CB301)."},
   "src": src([0, 0, 7009, 5042])
 },
 "summary": {
   "beginner": ("This sheet shows one small plug-in circuit board: the DTS decoder. DTS is one of the two surround-sound formats the DSP-A1 can unpack from a digital input "
                "(the other, Dolby Digital / AC-3, is handled on the main DSP board). The board is a tiny single-purpose computer. It has a signal-processing chip (IC301) that does the "
                "decoding, a program chip (IC302) that holds its software, a memory chip (IC303) it uses as a scratch pad, a 1 MHz clock module (XL301) that gives it its heartbeat, and one "
                "20-wire flat cable (CB301). That cable brings in +5 V power, the still-coded digital sound and the control wires from the main DSP board, and carries back three pairs of decoded "
                "channels: front left/right, centre/subwoofer and surround left/right. This board runs on 5 V inside a mains-powered amplifier, so "
                "unplug the mains before touching the cable. If this board fails, DTS discs give silence, noise or the DTS indicator never lights, while Dolby Digital, ordinary CD (PCM) and analog "
                "sources carry on working. The right-hand half of the sheet is reference material: pin drawings of the chips, a block diagram of the processor, and five oscilloscope pictures of "
                "clock signals a technician should see."),
   "technician": ("DSP (2) P.C.B. Motorola DSP56009 (printed 'DSPI56009FJ81', 80-pin QFP, IC301) as DTS decoder. EMI bus MA0-MA16 / MD0-MD7 to IC302 MSM27C131ZB-NGS 128k x 8 OTP PROM "
                  "(/CE = GPIO3 'ROM_CS', /OE = /MRD) and IC303 UM61256FS-15Q 32k x 8 SRAM (/CE = GPIO0 'RAM_CS', /OE = /MRD, /WE = /MWR); MD0-MD7 pulled up by R315-R322 22 kΩ. "
                  "SAI: SDI0 <- DTSI (R327 22 Ω), WSR = WST <- WCK (R328), SCKR = SCKT <- BCK (R329), SDO0/1/2 -> DTSO1/2/3 (R330-R332 22 Ω, 47 pF shunts C332/C331/C330) = L/R, C/LFE, LS/RS. "
                  "SHI as SPI slave to the host micro on DSP (1): MOSI, MISO, SCK (SCLK inverted by IC304 TC74HCU04AF pin 9 -> 8), /SS, /HREQ; MODA/MODB/MODC, /RESET (/DRST) and PINIT are also host-driven. "
                  "Clock: XL301 1 MHz oscillator module -> R304 22 Ω -> EXTAL (pin 27), on-chip PLL with C312 470 pF from PCAP to VCC. Single +5 V rail (VCC, 5.1 V printed) and GND arrive on CB301 pins 13/14 "
                  "(C317 100 µF/6.3 V + C318 0.1 µF at the connector, 0.1 µF at every VCC pin). DTSBD (pin 12) is tied to GND through R326 4.7 kΩ as a board-present signal. No transistors, no adjustments."),
   "kind": "derived", "basis": "reading of the whole sheet; part names from the captions and the parts list (pdfPages 74-75)", "confidence": "high"
 },
 "regions": [], "ics": [], "transistors": [], "connectors": [], "jacks": [], "relays": [], "fuses": [], "trimmers": [], "switches": [],
 "crystals": [], "passives": [], "waveforms": [], "figures": [], "tables": [], "notes": [], "symbols": [], "signalPaths": [], "crossSheet": [], "diagnostics": []
}

R = doc["regions"]
R.append({
 "id": "dsp2-dts-decoder-ic301", "name": "DTS decoder processor (IC301)", "printedLabel": "DTS DECODER",
 "bbox": [380, 440, 1910, 2060], "board": "DSP (2)", "category": "decoder", "gridRef": "A-2 to D-5",
 "beginner": ("The brain of the board. IC301 is a digital signal processor - a chip built to do arithmetic on sound samples very fast. Coded DTS sound comes in on one wire as a stream of ones and zeros, "
              "the chip unpacks it using the program stored in IC302 and the working memory IC303, and it sends out the six separate channels on three wires (two channels share each wire). "
              "The many pins round the square are mostly three groups: 17 address lines and 8 data lines to the two memory chips (bottom, right and left sides), the sound-in/sound-out wires (top side), and the "
              "control wires from the DSP (1) board's sub microprocessor IC1 (top right and right side). The little numbers printed at every pin are the DC voltages a healthy board shows, so a technician can go round "
              "the chip with a meter. If this chip, its 5 V supply or its clock is missing, DTS sources stay silent."),
 "technician": ("IC301 DSPI56009FJ81 (Motorola DSP56009, 80-pin QFP). Supplies: VCCA 6/17, VCCQ 9/28/53, VCCP 33, VCCS 40/48, VCCD 70 all 5.1 V; each has 0.1 µF/25 V to GND (C301-C308, C310), VCCP adds C309 0.47 µF/50 V. "
                "PLL: PCAP (32) 0.6 V, C312 470 pF to VCC; PINIT (30) 0 V from host. EXTAL (27) 2.5 V average = 1 MHz square wave from XL301 via R304. "
                "Mode pins at rest: MODA 5.1 V, MODB 0 V, MODC 0 V; /RESET 5.1 V. SHI: MOSI/HA0 (41) 3.5 V, SS/HA2 (42) 0.8 V, /HREQ (43) 5.1 V, MISO/SDA (35) 3.2 V, SCK/SCL (26) 1.9 V. "
                "SAI: SDI0 (57) 1.2 V <- DTSI, SDI1 (56) grounded, WSR (55) = WST (50) 2.5 V <- WCK, SCKR (51) = SCKT (49) 2.5 V <- BCK, SDO0/1/2 (47/46/45) 2.6/2.6/1.9 V -> DTSO1/2/3. "
                "OnCE port: DSCK/OS1 (60) and DSI/OS0 (59) pulled to GND by R302/R301 22 kΩ, /DR (61) pulled to VCC by R303 22 kΩ, DSO (58) open. "
                "EMI: MD7-MD0 (62-65, 67-69, 71) 4.6 V (pulled up, bus mostly idle-high), /MRD (77) and /MWR (78) 5.1 V, GPIO3 (73) = ROM_CS 5.1 V (ROM deselected in normal running), GPIO0 (76) = RAM_CS 0.1 V "
                "(RAM selected at the printed reading), GPIO2 (74) = 'DTS' flag 5.1 V to CB301 pin 1 with R305 22 kΩ pull-down, GPIO1 (75) and MA17 (79), /MCS0 (2) unused. Address pins show mid-rail averages (1.6-3.6 V) because they toggle; "
                "MA11 is printed '~'; MA12, MA15, MA16 read 0 V and MA0 5.0 V."),
 "keyComponents": [
   {"ref": "IC301", "type": "DSPI56009FJ81", "role": "DTS decoder DSP (Motorola DSP56009)", "at": [1415, 1590]},
   {"ref": "R301", "type": "22K chip", "role": "pull-down, DSI/OS0 (pin 59)", "at": [1070, 940]},
   {"ref": "R302", "type": "22K chip", "role": "pull-down, DSCK/OS1 (pin 60)", "at": [1070, 848]},
   {"ref": "R303", "type": "22K chip", "role": "pull-up, /DR (pin 61)", "at": [810, 1165]},
   {"ref": "C312", "type": "470P", "role": "PLL filter capacitor, PCAP (pin 32) to VCC", "at": [2350, 1527]},
   {"ref": "C309", "type": "0.47/50", "role": "extra reservoir on the PLL supply pin VCCP (33)", "at": [2168, 1482]},
   {"ref": "C308", "type": "0.1/25", "role": "decoupling, VCCP (33)", "at": [2170, 1435]},
   {"ref": "C301", "type": "0.1/25", "role": "decoupling, VCCD (70)", "at": [630, 1570]},
   {"ref": "C302", "type": "0.1/25", "role": "decoupling, VCCQ (53)", "at": [1348, 870]},
   {"ref": "C306", "type": "0.1/25", "role": "decoupling, VCCS (48)", "at": [1710, 870]},
   {"ref": "C307", "type": "0.1/25", "role": "decoupling, VCCS (40)", "at": [2170, 1165]},
   {"ref": "C310", "type": "0.1/25", "role": "decoupling, VCCQ (28)", "at": [2170, 1705]},
   {"ref": "C303", "type": "0.1/25", "role": "decoupling, VCCA (6)", "at": [1212, 2385]},
   {"ref": "C304", "type": "0.1/25", "role": "decoupling, VCCQ (9)", "at": [1348, 2385]},
   {"ref": "C305", "type": "0.1/25", "role": "decoupling, VCCA (17)", "at": [1710, 2385]}],
 "signalsIn": [{"name": "DTSI (coded digital audio)", "from": "CB301 pin 15 via R327"}, {"name": "WCK, BCK (word and bit clocks)", "from": "CB301 pins 16, 17 via R328, R329"},
               {"name": "MOSI, SCLK (inverted), /SS, /DRST, MODA, MODB, MODC, PINIT", "from": "CB301 pins 2, 4, 5, 7-11 (host microprocessor on DSP (1))"},
               {"name": "1 MHz clock on EXTAL", "from": "dsp2-clock-oscillator"}, {"name": "D0-D7 (program and data bytes)", "from": "dsp2-program-rom, dsp2-work-ram"}],
 "signalsOut": [{"name": "DTSO1 (L/R), DTSO2 (C/LFE), DTSO3 (LS/RS)", "to": "CB301 pins 18, 19, 20 via R330-R332"}, {"name": "MISO, /HREQ, DTS flag", "to": "CB301 pins 3, 6, 1"},
                {"name": "A0-A16, /RD, /WR, ROM_CS, RAM_CS", "to": "dsp2-program-rom, dsp2-work-ram"}],
 "supplies": ["VCC (+5 V; 5.1 V printed)", "GND"],
 "voltages": ic301_volts,
 "adjustments": [],
 "failureModes": [
   {"symptom": "No sound at all from DTS discs/broadcasts, or the DTS indicator never lights, while Dolby Digital, PCM and analog inputs play normally.",
    "suspects": ["CB301 / flat cable #9", "XL301", "IC301", "IC302", "IC303", "J1 on DSP (1)"],
    "why": "Everything DTS-specific lives on this board. The processor needs +5 V, a running 1 MHz clock, a released reset line and a readable program ROM before it will answer the DSP (1) sub microprocessor IC1; lose any one and the decoder never reports a valid DTS stream.",
    "check": "With the set powered and a DTS source playing: 5.1 V on every VCC pin (e.g. pin 70, pin 33); /RESET pin 36 high (5.1 V); 1 MHz square wave on pin 27 (Point ①); /HREQ pin 43 idling high; activity on DTSI (pin 57), WCK (pins 50/55) and BCK (pins 49/51). Then use the self-diagnosis Menu No.3 and No.10 (pdfPage 13: 'Failure of DTS decoder (DSPI56009)').",
    "kind": "derived", "confidence": "medium"},
   {"symptom": "DTS plays but one pair of channels is missing (only fronts, or no centre/subwoofer, or no surrounds) - Dolby Digital has all channels.",
    "suspects": ["R330", "R331", "R332", "C330", "C331", "C332", "CB301 pins 18-20", "IC301"],
    "why": "Each channel pair leaves on its own serial data wire (DTSO1 = L/R, DTSO2 = C/LFE, DTSO3 = LS/RS) through a 22 Ω chip resistor with a 47 pF capacitor to ground. An open resistor, a shorted capacitor or a broken cable conductor silences exactly one pair.",
    "check": "Scope both ends of R330/R331/R332 for data bursts while DTS plays; the DC average at SDO0/SDO1/SDO2 is printed as 2.6/2.6/1.9 V. A line stuck at 0 V or 5 V points to a shorted 47 pF capacitor or a dead output pin.",
    "kind": "derived", "confidence": "medium"},
   {"symptom": "DTS sound with bursts of noise, clicks or drop-outs that come and go with temperature or when the board is flexed.",
    "suspects": ["IC301 solder joints (0.65 mm-class QFP leads)", "IC303", "CB301", "C317", "C312"],
    "why": "Hairline solder cracks on fine-pitch leads or a worn ribbon connector corrupt single bits on the address/data bus or the serial lines; a dried-out 100 µF supply capacitor lets noise onto the 5 V rail; a faulty PLL filter capacitor makes the internal clock jitter or lose lock.",
    "check": "Reseat cable #9, inspect and reflow IC301/IC303 leads, check ripple on VCC at C317 (should be a clean 5.1 V), PCAP pin 32 steady near 0.6 V.",
    "kind": "derived", "confidence": "low"}],
 "src": src([380, 440, 1910, 2060])
})
R.append({
 "id": "dsp2-clock-oscillator", "name": "1 MHz clock oscillator (XL301)", "bbox": [2290, 1660, 540, 300], "board": "DSP (2)", "category": "clock", "gridRef": "D-3 to E-4",
 "beginner": ("Every digital chip needs a steady tick to step through its work. XL301 is a sealed three-leg module that produces that tick by itself as soon as it has 5 V: one leg is +5 V, one is ground, one is the output. "
              "The output goes through a small 22 Ω resistor (R304) straight into the processor's clock pin (pin 27). Inside the processor a multiplier circuit (a PLL) turns this slow tick into the much faster one it really runs on. "
              "No tick means a completely dead decoder, so this is the first thing to check with an oscilloscope - the manual prints the expected picture as 'Point ①'."),
 "technician": ("XL301: 3-pin clock oscillator module (pin 1 '+' = VCC, pin 2 'G' = GND, pin 3 = output), C313 0.1 µF/25 V across its supply. Output via R304 22 Ω (chip) to IC301 EXTAL pin 27, 2.5 V average. "
                "Waveform Point ①: square wave, about 2 divisions per cycle at 0.5 µs/div = 1 MHz. The frequency is not printed on the sheet; the parts list (pdfPage 75) gives XL301 as 'RESONATOR 1MHz DOC-49S1', part VZ820400."),
 "keyComponents": [{"ref": "XL301", "type": "1 MHz oscillator module (DOC-49S1 per parts list)", "role": "master clock source for IC301", "at": [2643, 1750]},
                   {"ref": "R304", "type": "22 chip", "role": "series damping resistor, XL301 output to EXTAL", "at": [2330, 1745]},
                   {"ref": "C313", "type": "0.1/25", "role": "supply decoupling of XL301", "at": [2760, 1820]}],
 "signalsIn": [], "signalsOut": [{"name": "1 MHz clock (EXTAL)", "to": "dsp2-dts-decoder-ic301 pin 27"}],
 "supplies": ["VCC", "GND"],
 "voltages": [{"where": "IC301 pin 27 (EXTAL), after R304", "value": "2.5", "unit": "V", "at": ic301_at(27)}],
 "adjustments": [],
 "failureModes": [
   {"symptom": "DTS decoder completely dead (no DTS sound, decoder never responds); everything else works.",
    "suspects": ["XL301", "R304", "C313"], "why": "Without the 1 MHz reference the PLL has nothing to lock to and the processor never runs. Oscillator modules fail open, and a cracked chip resistor in series looks the same from the processor side.",
    "check": "Scope XL301 pin 3 and IC301 pin 27: a clean square wave with a 1 µs period (Point ①), DC average 2.5 V. If pin 3 is flat but pin 1 has 5.1 V, replace XL301. If pin 3 is good and pin 27 is flat, R304 is open.",
    "kind": "derived", "confidence": "medium"}],
 "src": src([2290, 1660, 540, 300])
})
R.append({
 "id": "dsp2-ic304-inverters", "name": "Hex inverter IC304 (serial-clock inverter and five spare gates)", "bbox": [2190, 1760, 260, 840], "board": "DSP (2)", "category": "digital-io", "gridRef": "D-4 to D-5",
 "beginner": ("IC304 is a pack of six simple 'inverters' - each one outputs the opposite of what goes in. Only one of the six is used: it flips the serial clock coming from the DSP (1) sub microprocessor (IC1) so that its edges "
              "arrive the right way round for the DTS chip. The other five are spare; their inputs are tied to ground so they sit quietly. If the used gate failed, the DSP (1) sub microprocessor could no longer talk to the decoder."),
 "technician": ("IC304 TC74HCU04AF (unbuffered hex inverter), VDD pin 14 = 5.1 V with C311 0.1 µF/25 V, VSS pin 7 = 0 V. Gate 4: input pin 9 <- SCLK from CB301 pin 4 (3.2 V average), output pin 8 -> IC301 SCK/SCL pin 26 (1.9 V average). "
                "The remaining five gates are drawn with their inputs commoned to GND (0 V marked on each) and outputs open. The used gate sits beside IC301 pin 26 at about (2243, 1795); the spare gates are drawn lower down at x 2220-2290, y 2180-2460."),
 "keyComponents": [{"ref": "IC304", "type": "TC74HCU04AF", "role": "inverts SCLK for the DSP serial host interface; 5 gates unused", "at": [2243, 1795]},
                   {"ref": "C311", "type": "0.1/25", "role": "decoupling of IC304", "at": [2333, 2107]}],
 "signalsIn": [{"name": "SCLK", "from": "CB301 pin 4"}], "signalsOut": [{"name": "inverted SCLK", "to": "dsp2-dts-decoder-ic301 pin 26 (SCK/SCL)"}],
 "supplies": ["VCC", "GND"],
 "voltages": [{"where": "IC304 pin 14 (VDD)", "value": "5.1", "unit": "V", "at": [2235, 2137]}, {"where": "IC304 pin 7 (VSS)", "value": "0", "unit": "V", "at": [2244, 2471]},
              {"where": "IC304 pin 9 (input, SCLK)", "value": "3.2", "unit": "V", "at": [2302, 1778]}, {"where": "IC304 pin 8 / IC301 pin 26 (SCK/SCL)", "value": "1.9", "unit": "V", "at": ic301_at(26)}] +
             [{"where": f"IC304 spare gate input ({position} from top, unnumbered)", "value": "0", "unit": "V", "at": [2294, y]}
              for position, y in enumerate([2180, 2240, 2301, 2363, 2423], 1)],
 "adjustments": [],
 "failureModes": [
   {"symptom": "No DTS decoding although clock, reset and supply on IC301 are good; the DSP (1) sub microprocessor IC1 cannot set up or read the decoder.",
    "suspects": ["IC304", "CB301 pin 4"], "why": "The host's serial clock reaches IC301 only through this one inverter. A dead gate freezes pin 26 and every command or status transfer fails.",
    "check": "Scope IC304 pin 9 and pin 8 during power-up or when a DTS source is selected: pin 8 must be the mirror image of pin 9 with full 0-5 V swing.",
    "kind": "derived", "confidence": "low"}],
 "src": src([2190, 1760, 260, 840])
})
R.append({
 "id": "dsp2-data-bus-pullups", "name": "Data-bus pull-up resistors (R315-R322)", "bbox": [2500, 1190, 300, 450], "board": "DSP (2)", "category": "other", "gridRef": "E-3",
 "beginner": ("Eight identical resistors, one on each of the eight data wires shared by the processor and the two memory chips. Each gently pulls its wire up to +5 V so the wire never 'floats' at an undefined level "
              "in the instants when no chip is driving it. That is why the meter reads about 4.6 V on all eight data wires."),
 "technician": "R315-R322, 22 kΩ chip, from VCC to D7...D0 respectively (R315 = D7, R316 = D6, R317 = D5, R318 = D4, R319 = D3, R320 = D2, R321 = D1, R322 = D0). Printed bus level 4.6 V on all MD/D pins.",
 "keyComponents": [{"ref": "R315", "type": "22K chip", "role": "pull-up D7", "at": [2680, 1285]}, {"ref": "R316", "type": "22K chip", "role": "pull-up D6", "at": [2680, 1330]},
                   {"ref": "R317", "type": "22K chip", "role": "pull-up D5", "at": [2680, 1375]}, {"ref": "R318", "type": "22K chip", "role": "pull-up D4", "at": [2680, 1420]},
                   {"ref": "R319", "type": "22K chip", "role": "pull-up D3", "at": [2680, 1465]}, {"ref": "R320", "type": "22K chip", "role": "pull-up D2", "at": [2680, 1510]},
                   {"ref": "R321", "type": "22K chip", "role": "pull-up D1", "at": [2680, 1555]}, {"ref": "R322", "type": "22K chip", "role": "pull-up D0", "at": [2680, 1600]}],
 "signalsIn": [], "signalsOut": [], "supplies": ["VCC"], "voltages": [], "adjustments": [],
 "failureModes": [
   {"symptom": "Rare; would show as random decoder crashes.", "suspects": ["R315-R322"], "why": "An open pull-up leaves one data line floating between bus cycles; a data line shorted to a neighbour or to ground is far more likely to come from a solder bridge after rework.",
    "check": "Power off: each data line should read about 22 kΩ to the VCC rail. Power on: about 4.6 V DC on each (printed value).", "kind": "derived", "confidence": "low"}],
 "src": src([2500, 1190, 300, 450])
})
R.append({
 "id": "dsp2-program-rom", "name": "Program memory (IC302, one-time PROM)", "printedLabel": "ROM", "bbox": [2900, 420, 700, 930], "board": "DSP (2)", "category": "memory", "gridRef": "E-1 to F-3",
 "beginner": ("IC302 holds the decoder's software - the DTS decoding program and its tables - burned in once at the factory (a 'one-time PROM'). The processor most likely fetches its program from this chip after each reset (inference; the manual gives no boot sequence). "
              "The chip never changes afterwards and is specific to this amplifier: a blank or generic replacement will not work, it must be the Yamaha-programmed part. Program chips of this age can very occasionally lose bits, "
              "which shows up as a decoder that never starts or decodes garbage."),
 "technician": ("IC302 MSM27C131ZB-NGS, 131,072 x 8 OTP PROM, 32-pin. A0-A16 from IC301 MA0-MA16, D0-D7 to MD0-MD7. /CE (22) = ROM_CS from IC301 GPIO3 with R324 22 kΩ pull-up, 5.1 V printed (deselected at the printed reading). "
                "/OE (24) = /RD. /PGM (31) tied to VCC, VPP (1) drawn at 0 V on the GND side of C315 0.1 µF/25 V, pin 30 NC. Parts list name: 'EPROM CPU', part XU494B00 (pre-programmed)."),
 "keyComponents": [{"ref": "IC302", "type": "MSM27C131ZB-NGS", "role": "program ROM for IC301 (factory programmed)", "at": [3185, 975]},
                   {"ref": "R324", "type": "22K chip", "role": "pull-up on ROM_CS (/CE)", "at": [3525, 915]},
                   {"ref": "C315", "type": "0.1/25", "role": "decoupling of IC302", "at": [3180, 550]}],
 "signalsIn": [{"name": "A0-A16, /RD, ROM_CS", "from": "dsp2-dts-decoder-ic301"}], "signalsOut": [{"name": "D0-D7", "to": "dsp2-dts-decoder-ic301"}],
 "supplies": ["VCC", "GND"], "voltages": rom_volts, "adjustments": [],
 "failureModes": [
   {"symptom": "DTS decoder never starts: no DTS sound and the decoder is reported as failed, although 5 V, clock and reset are all present.",
    "suspects": ["IC302", "R324", "address/data bus solder joints"], "why": "The processor loads its program from this chip after every reset. A PROM with corrupted contents, a chip-select that never goes low or a broken address/data line gives it a bad program, and it hangs.",
    "check": "Watch ROM_CS (IC302 pin 22) on a scope at power-on or when /DRST is released: it is expected to go low while the program is read (inference; the manual prints only the static 5.1 V). No low pulse = processor not booting (check MODA/B/C, reset, clock). "
             "If ROM_CS and /RD are active, check the bus connections and the PROM contents. Replace only with the Yamaha part XU494B00.",
    "kind": "derived", "confidence": "medium"}],
 "src": src([2900, 420, 700, 930])
})
R.append({
 "id": "dsp2-work-ram", "name": "Working memory (IC303, static RAM)", "printedLabel": "RAM", "bbox": [2900, 1600, 880, 880], "board": "DSP (2)", "category": "memory", "gridRef": "E-3 to G-5",
 "beginner": ("IC303 is the processor's scratch pad: 32,768 bytes of memory it can write to and read back millions of times a second while it is unpacking the sound. Its contents vanish when the power goes off, which is fine. "
              "A faulty memory chip makes the decoder produce noise, clicks or nothing."),
 "technician": ("IC303 UM61256FS-15Q, 32k x 8 SRAM (15 ns), 28-pin. A0-A14 from IC301, D0-D7 common with the ROM. /CE (20) = RAM_CS from IC301 GPIO0, 0.1 V printed (held selected) with R325 22 kΩ pull-up to VCC; "
                "/OE (22) = /RD; /WE (27) = /WR. VCC (28) 5.1 V with C316 0.1 µF/25 V."),
 "keyComponents": [{"ref": "IC303", "type": "UM61256FS-15Q", "role": "32k x 8 static RAM, working memory of IC301", "at": [3185, 2070]},
                   {"ref": "R325", "type": "22K chip", "role": "pull-up on RAM_CS (/CE)", "at": [3675, 2125]},
                   {"ref": "C316", "type": "0.1/25", "role": "decoupling of IC303", "at": [3180, 1690]}],
 "signalsIn": [{"name": "A0-A14, /RD, /WR, RAM_CS", "from": "dsp2-dts-decoder-ic301"}], "signalsOut": [{"name": "D0-D7 (bidirectional)", "to": "dsp2-dts-decoder-ic301"}],
 "supplies": ["VCC", "GND"], "voltages": ram_volts, "adjustments": [],
 "failureModes": [
   {"symptom": "DTS decodes but with loud noise, crackle or periodic muting; or decoding fails after warm-up.",
    "suspects": ["IC303", "IC301/IC303 solder joints"], "why": "A bad cell or a marginal address/data connection corrupts the samples the processor stores between decoding steps.",
    "check": "RAM_CS (pin 20) must sit low (0.1 V), /WE (pin 27) and /OE (pin 22) must show pulses on a scope while decoding (5.1 V average is printed, so the pulses are short). Freeze-spray/heat test IC303; reflow joints.",
    "kind": "derived", "confidence": "low"}],
 "src": src([2900, 1600, 880, 880])
})
R.append({
 "id": "dsp2-connector-cb301", "name": "Board connector CB301 and line resistors (link to the main DSP board)", "bbox": [3650, 370, 1130, 1340], "board": "DSP (2)", "category": "connector-field", "gridRef": "G-1 to H-3",
 "beginner": ("The only way in or out of the board: a 20-way connector and flat cable (numbered #9 in the manual) to the main DSP board. It carries the +5 V supply and ground, the coded digital sound in (DTSI) with its two timing clocks "
              "(WCK and BCK), the three decoded sound wires out (DTSO1, DTSO2, DTSO3 - the grey arrows on the sheet mark them L/R, C/LFE and LS/RS), and about a dozen control wires from the DSP (1) board's sub microprocessor (IC1). "
              "Each fast signal passes through a tiny 22 Ω resistor that tames ringing on the cable. One wire (DTSBD) does nothing but tell the main board 'the DTS board is plugged in'. "
              "After 25 years a flat-cable connector with tired contacts is the most likely cause of an intermittent DTS fault - reseating it is the first, free, repair to try (mains unplugged)."),
 "technician": ("CB301, 20-pin (type code 52044 printed beside it), pin 1 at the top of the drawing (double circle). Flat cable '#9' to DSP (1) CB7 (pdfPage 56, 'DSP(1) P-E68/J66 A-6'); the cable is drawn with pin 1 of this end meeting pin 20 of the far end. "
                "Series 22 Ω chip resistors: R327 DTSI, R328 WCK, R329 BCK, R330 DTSO1, R331 DTSO2, R332 DTSO3; 47 pF to GND on the connector side of the outputs (C332 = DTSO1, C331 = DTSO2, C330 = DTSO3). "
                "R326 4.7 kΩ from DTSBD (pin 12) to GND. Pin 13 = VCC in, pin 14 = GND, with C317 100 µF/6.3 V and C318 0.1 µF/25 V across them. R305 22 kΩ pulls the DTS flag line (pin 1) to GND."),
 "keyComponents": [{"ref": "CB301", "type": "20-pin connector (52044)", "role": "all power and signals to/from DSP (1) CB7 via flat cable #9", "at": [4345, 905]},
                   {"ref": "R326", "type": "4.7K chip", "role": "DTSBD board-detect pull-down", "at": [3810, 972]},
                   {"ref": "R327", "type": "22 chip", "role": "series resistor, DTSI", "at": [3840, 1105]}, {"ref": "R328", "type": "22 chip", "role": "series resistor, WCK", "at": [3840, 1150]},
                   {"ref": "R329", "type": "22 chip", "role": "series resistor, BCK", "at": [3840, 1195]}, {"ref": "R330", "type": "22 chip", "role": "series resistor, DTSO1 (L/R)", "at": [3840, 1240]},
                   {"ref": "R331", "type": "22 chip", "role": "series resistor, DTSO2 (C/LFE)", "at": [3840, 1285]}, {"ref": "R332", "type": "22 chip", "role": "series resistor, DTSO3 (LS/RS)", "at": [3840, 1330]},
                   {"ref": "C330", "type": "47P", "role": "edge-rounding capacitor, DTSO3 to GND", "at": [3952, 1475]}, {"ref": "C331", "type": "47P", "role": "edge-rounding capacitor, DTSO2 to GND", "at": [3997, 1475]},
                   {"ref": "C332", "type": "47P", "role": "edge-rounding capacitor, DTSO1 to GND", "at": [4042, 1475]},
                   {"ref": "C317", "type": "100/6.3", "role": "bulk reservoir on the incoming +5 V", "at": [4240, 1475]}, {"ref": "C318", "type": "0.1/25", "role": "high-frequency decoupling on the incoming +5 V", "at": [4300, 1475]},
                   {"ref": "R305", "type": "22K chip", "role": "pull-down on the DTS flag line (GPIO2 / CB301 pin 1)", "at": [2635, 550]}],
 "signalsIn": [{"name": "VCC (+5 V), GND", "from": "DSP (1) CB7 (+5D through J1)"}, {"name": "DTSI, WCK, BCK", "from": "DSP (1) CB7"}, {"name": "MOSI, SCLK, /SS, /DRST, MODA, MODB, MODC, PINIT", "from": "DSP (1) CB7"}],
 "signalsOut": [{"name": "DTSO1, DTSO2, DTSO3", "to": "DSP (1) CB7"}, {"name": "MISO, /HREQ, DTS, DTSBD", "to": "DSP (1) CB7"}],
 "supplies": ["VCC", "GND"], "voltages": [], "adjustments": [],
 "failureModes": [
   {"symptom": "DTS works only sometimes, or stops when the amplifier is knocked or warms up.",
    "suspects": ["CB301", "flat cable #9", "CB7 on DSP (1)"], "why": "Twenty low-level digital lines and the board's only supply all pass through one flat-cable connector pair; oxidised or relaxed contacts are the classic age-related fault.",
    "check": "Mains unplugged: reseat the cable at both ends, inspect for cracked solder at CB301. Powered: 5.1 V between pins 13 and 14 measured on the DSP (2) side.", "kind": "derived", "confidence": "medium"},
   {"symptom": "The amplifier behaves as if no DTS decoder were fitted (DTS never selected), although the board is healthy.",
    "suspects": ["R326", "CB301 pin 12"], "why": "DTSBD is simply 4.7 kΩ to ground on this board; the main board reads the line as '/DTSB' to learn that the decoder is present. An open resistor or contact leaves the line at its 'absent' level.",
    "check": "Power off: 4.7 kΩ from CB301 pin 12 to GND. The reading on the DSP (1) side should be the same through the cable.", "kind": "derived", "confidence": "low"},
   {"symptom": "Whole DTS board dead, VCC low or noisy.", "suspects": ["C317", "J1 on DSP (1)", "CB301 pins 13/14"],
    "why": "The single 5 V feed comes through one connector pin and a jumper on the main board; the 100 µF/6.3 V electrolytic across it is the only electrolytic on this board apart from C309 and dries out with age.",
    "check": "5.1 V across C317 with less than a few tens of mV of ripple; if low, follow the feed back to J1 / +5D on DSP (1).", "kind": "derived", "confidence": "low"}],
 "src": src([3650, 370, 1130, 1340])
})

doc["ics"] = [
 {"ref": "IC301", "type": "DSPI56009FJ81", "typeNote": "as printed on the sheet and in the parts list; this is Motorola's DSP56009 (the leading 'DSPI' is Yamaha's spelling)",
  "function": "DTS Decoder (24-bit digital signal processor)", "package": "80-pin quad flat pack (pins 1-20 bottom, 21-40 right, 41-60 top, 61-80 left as drawn)",
  "partsListName": "DSPI56009FJ81", "partNo": "XT957A00", "bbox": [940, 1120, 950, 940], "region": "dsp2-dts-decoder-ic301", "referenceFigure": ["fig-ic301-pinout", "fig-ic301-block"],
  "pins": ic301_pins, "src": src([380, 440, 1910, 2060])},
 {"ref": "IC302", "type": "MSM27C131ZB-NGS", "typeNote": "schematic symbol prints 'MSM27C131ZB-NGS'; the pin-out figure caption prints 'MSM27C131ZB'",
  "function": "131,072-word x 8bit One Time PROM (program memory of IC301)", "package": "32-pin", "partsListName": "EPROM CPU", "partNo": "XU494B00",
  "bbox": [3140, 625, 90, 705], "region": "dsp2-program-rom", "referenceFigure": ["fig-ic302"], "pins": rom_pins, "src": src([2900, 420, 700, 930])},
 {"ref": "IC303", "type": "UM61256FS-15Q", "function": "32K X 8 High Speed Static RAM (working memory of IC301)", "package": "28-pin", "partsListName": "UM61256FS-15Q SRAM", "partNo": "XS282A00",
  "bbox": [3140, 1765, 90, 615], "region": "dsp2-work-ram", "referenceFigure": ["fig-ic7-303"], "pins": ram_pins, "src": src([2900, 1600, 880, 880])},
 {"ref": "IC304", "type": "TC74HCU04AF", "typeNote": "the figure caption prints 'TC74HCUO4AF' (the character looks like O); parts list: TC74HCU04AF-TP1",
  "function": "Hex Inverters (one gate inverts SCLK; five gates unused, inputs grounded)", "package": "14-pin", "partsListName": "TC74HCU04AF-TP1", "partNo": "XD660A00",
  "bbox": [2180, 2130, 250, 430], "bboxes": [[2180, 2130, 250, 430], [2195, 1760, 120, 90]], "region": "dsp2-ic304-inverters", "referenceFigure": ["fig-ic304"],
  "pins": sorted([
      {"pin": 7, "label": "VSS", "net": "GND", "voltage": "0", "at": [2283, 2478]},
      {"pin": 8, "label": "4Y", "net": "IC301 pin 26 SCK/SCL", "voltage": "1.9", "at": [2228, 1798]},
      {"pin": 9, "label": "4A", "net": "SCLK from CB301 pin 4", "voltage": "3.2", "at": [2282, 1798]},
      {"pin": 14, "label": "VDD", "net": "VCC, C311 0.1/25 to GND", "voltage": "5.1", "at": [2267, 2148]},
  ] + [
      {"pin": n, "label": label, "net": "GND" if label.endswith("A") else "open",
       **({"voltage": "0"} if label.endswith("A") else {}),
       "pinNumberSource": "package figure", "src": src([6290, 650, 380, 490])}
      for n, label in [(1, "1A"), (2, "1Y"), (3, "2A"), (4, "2Y"), (5, "3A"),
                       (6, "3Y"), (10, "5Y"), (11, "5A"), (12, "6Y"), (13, "6A")]
  ], key=lambda p: p["pin"]),
  "pinsNote": "The pin names come from the package figure. The schematic numbers pins 7, 8, 9 and 14. It shows five spare gates with grounded inputs and open outputs, without mapping individual spare pins to the symbols.",
  "src": src([2190, 1760, 260, 840])}
]

doc["connectors"] = [{
 "ref": "CB301", "at": [4345, 905], "bbox": [4320, 452, 52, 906], "pinCount": 20, "typeCode": "52044", "partNo": "VQ045000",
 "label": "#9  DSP (1)  P-E68/J66  A-6", "labelNote": "printed beside the flat-cable symbol: cable number #9, destination board DSP (1), destination sheet page E-68/J-66, grid square A-6",
 "toBoard": "DSP (1)", "toRef": "CB7",
 "mate": {"ref": "CB7", "sheet": "SCHEMATIC DIAGRAM (DSP-1), pdfPage 56", "typeCode": "52045", "kind": "derived", "basis": "pdfPage 56 around (700, 3000-3620): connector CB7 '52045' with the same 20 signal names, cable '#9', caption 'DSP (2) P-E67/J65 H-2'", "confidence": "high"},
 "pinOrderNote": "Pin 1 is the top contact (double circle) = DTS; pin 20 is the bottom = DTSO3. On the DSP (1) sheet CB7's double-circle pin is at the DTSO3 end, and the cable symbol is numbered 1-20 on one side against 20-1 on the other, so pin n here meets pin 21-n there.",
 "pins": cb301_pins, "src": src([3650, 370, 1130, 1340])
}]

doc["crystals"] = [{"ref": "XL301", "type": "3-pin clock oscillator module", "value": "1 MHz", "valueSource": {"kind": "derived", "basis": "not printed on the schematic; parts list pdfPage 75 'XL301 VZ820400 RESONATOR 1MHz DOC-49S1', and waveform Point ① shows a 1 µs period", "confidence": "high"},
   "purpose": "master clock for IC301 (EXTAL, multiplied by the on-chip PLL)", "pins": [{"pin": 1, "label": "+", "net": "VCC"}, {"pin": 2, "label": "G", "net": "GND"}, {"pin": 3, "label": "O", "net": "output, via R304 22Ω to IC301 pin 27"}],
   "at": [2643, 1750], "region": "dsp2-clock-oscillator", "src": src([2560, 1680, 270, 250])}]

# passives worth knowing (not exhaustive by design; the component pass will list all)
pas = []
for r in doc["regions"]:
    for k in r["keyComponents"]:
        if k["ref"][0] in "RC" and k["ref"][1].isdigit():
            pas.append({"ref": k["ref"], "value": k["type"], "role": k["role"], "at": k["at"], "region": r["id"]})
doc["passives"] = sorted(pas, key=lambda d: (d["ref"][0], int(d["ref"][1:])))

W = doc["waveforms"]
def wf(n, where, at, H, cap, box, desc, meas, on=True, extra=None):
    d = {"id": "Point " + "①②③④⑤"[n-1], "where": where, "at": at,
         "settings": {"V": "0.2V/div", "H": H, "probe": "1 : 1 probe", "coupling": "DC range"},
         "captionBbox": cap, "figureBbox": box, "screenReadout": "0.2V  SAMPLE  " + ("0.5µs" if n == 1 else "50ns"),
         "description": desc, "measured": meas, "onThisSheet": on, "src": src([cap[0], cap[1], max(cap[2], box[2] + 60), box[1] + box[3] - cap[1]])}
    if extra: d.update(extra)
    W.append(d)
wf(1, "Pin27 of IC301", [1880, 1746], "0.5 µsec/div", [2845, 2965, 480, 140], [2856, 3125, 654, 330],
   "Square wave sitting on the 0V line: flat low level on the 0 V graticule line, flat high level about 2.7 divisions above it, equal high and low times, one full cycle every 2 horizontal divisions. This is the 1 MHz clock from XL301 arriving at the EXTAL pin; the circled ① on the schematic is drawn at pin 27 of IC301.",
   {"periodDivisions": 2.0, "period": "1.0 µs", "frequency": "1 MHz", "amplitudeDivisions": 2.7, "kind": "derived", "basis": "autocorrelation of the printed trace: 130 px period, 65.4 px per horizontal division", "confidence": "high"},
   True, {"markerAt": [1656, 1652], "markerNote": "the circled 1 drawn inside the IC301 outline, with a leader line to pin 27"})
wf(2, "Pin9 of IC1", None, "50 nsec/div", [3648, 2968, 480, 140], [3658, 3130, 645, 330],
   "Rounded, nearly sine-shaped clock riding above the 0V mark, about 2.2 divisions peak-to-peak, one cycle per horizontal division.",
   {"periodDivisions": 0.99, "period": "≈50 ns", "frequency": "≈20 MHz", "kind": "derived", "basis": "autocorrelation of the printed trace: 64 px period, 64.5 px per division. The parts list has a 20 MHz resonator XL5 (pdfPage 75), which fits.", "confidence": "medium"}, False)
wf(3, "Pin9 of IC5", None, "50 nsec/div", [2842, 3615, 480, 140], [2853, 3777, 652, 330],
   "Square-ish clock with rounded corners: low level on the 0V line, high level about 2.6 divisions up, one cycle every 2 horizontal divisions.",
   {"periodDivisions": 1.99, "period": "≈100 ns", "frequency": "≈10 MHz", "kind": "derived", "basis": "autocorrelation of the printed trace: 130 px period, 65.2 px per division", "confidence": "medium"}, False)
wf(4, "Pin56 of IC6", None, "50 nsec/div", [3645, 3618, 480, 140], [3655, 3783, 645, 327],
   "Rounded, sine-like clock, bottom of the wave on the 0V line, about 2.3 divisions peak-to-peak, roughly nine cycles across the ten-division screen.",
   {"periodDivisions": 1.12, "period": "≈56 ns", "frequency": "≈18 MHz", "kind": "derived", "basis": "autocorrelation of the printed trace: 72 px period, 64.5 px per division", "confidence": "low"}, False)
wf(5, "Pin13 of IC8", None, "50 nsec/div", [2840, 4302, 480, 140], [2850, 4465, 650, 327],
   "Square-ish clock with rounded tops: low level on the 0V line, high level about 2.6-3 divisions up, about six cycles across the screen (one cycle per 1.6 divisions).",
   {"periodDivisions": 1.58, "period": "≈80 ns", "frequency": "≈12.5 MHz", "kind": "derived", "basis": "autocorrelation of the printed trace: 103 px period, 65 px per division", "confidence": "low"}, False)
doc["waveformNotes"] = [
 {"text": "Points ② to ⑤ are measured on IC1, IC5, IC6 and IC8, which are not on this board: they belong to the DSP (1) board (pdfPage 56). Only Point ① (IC301 pin 27) is on the DTS decoder board.",
  "kind": "derived", "basis": "this sheet contains only IC301-IC304; a circled ① is the only measuring-point marker drawn on it", "confidence": "high"},
 {"text": "All five captions say '0.2V/div ... 1 : 1 probe', yet the traces are only about 2.5 divisions tall (about 0.5 V as printed) while the DC average printed at IC301 pin 27 is 2.5 V, which is what a 0-5 V square wave gives. The printed setup and the annotated DC voltage do not establish a reliable amplitude target. Use the trace for its shape and period. The probe setup that produced the scan is unresolved.",
  "kind": "derived", "basis": "comparison of the printed trace height with the printed DC voltage 2.5 V at EXTAL and the 5.1 V supply", "confidence": "medium"}]

doc["figures"] = [
 {"id": "fig-ic301-pinout", "title": "IC301 : DSPI56009FJ81  DTS Decoder", "bbox": [900, 2850, 920, 970], "kind": "pin-out drawing (top view, 80-pin QFP, pin 1 at bottom-left, index dot in the bottom-left corner)",
  "labels": {"bottom (pins 1-20, left to right)": ["GNDA", "/MCS0", "MA15/MCS3", "MA14", "MA13", "VCCA", "MA12", "GNDA", "VCCQ", "GNDQ", "MA11", "MA10", "MA9", "MA8", "GNDA", "MA7", "VCCA", "MA6", "MA5", "MA4"],
             "right (pins 21-40, bottom to top)": ["GNDA", "MA3", "MA2", "MA1", "MA0", "SCK/SCL", "EXTAL", "VCCQ", "GNDQ", "PINIT", "GNDP", "PCAP", "VCCP", "GNDS", "MISO/SDA", "/RESET", "MODA/IRQA", "MODB/IRQB", "MODC/NMI", "VCCS"],
             "top (pins 41-60, right to left)": ["MOSI/HA0", "SS/HA2", "/HREQ", "GNDS", "SDO2", "SDO1", "SDO0", "VCCS", "SCKT", "WST", "SCKR", "GNDQ", "VCCQ", "GNDS", "WSR", "SDI1", "SDI0", "DSO", "DSI/OS0", "DSCK/OS1"],
             "left (pins 61-80, top to bottom)": ["/DR", "MD7", "MD6", "MD5", "MD4", "GNDD", "MD3", "MD2", "MD1", "VCCD", "MD0", "GNDD", "GPIO3", "GPIO2", "GPIO1", "GPIO0", "/MRD", "/MWR", "MA17/MCS1/MRAS", "MA16/MCS2/MCAS"]},
  "note": "Overlined names in the drawing are written here with a leading '/'. The drawing agrees pin for pin with the labels on the schematic symbol.", "src": src([900, 2850, 920, 970])},
 {"id": "fig-ic301-block", "title": "(internal block diagram of IC301, no caption)", "bbox": [770, 3930, 1170, 920], "kind": "block diagram",
  "labels": ["GENERAL PURPOSE INPUT/OUTPUT (4 pins)", "SERIAL AUDIO INTERFACE (SAI) (9 pins)", "SERIAL HOST INTERFACE (SHI) (5 pins)", "EXTERNAL MEMORY INTERFACE (EMI) (29 pins)", "PROGRAM MEMORY", "X DATA MEMORY", "Y DATA MEMORY",
             "24-BIT DSP56000 CORE", "ADDRESS GENERATION UNIT", "PAB", "XAB", "YAB", "INTERNAL DATA BUS SWITCH", "GDB", "PDB", "XDB", "YDB", "ONCE™ PORT (4 pins)", "PLL", "CLOCK GEN. (3 pins)",
             "INTERRUPT CONTROL", "PROGRAM DECODE CONTROLLER", "PROGRAM ADDRESS GENERATOR", "PROGRAM CONTROL UNIT", "DATA ALU  24 x 24 + 56 → 56-BIT MAC  TWO 56-BIT ACCUMULATORS",
             "/IRQA, /IRQB, /NMI, /RESET (4 pins)", "16-BIT BUS (solid line)", "24-BIT BUS (dotted line)"],
  "explain": {"beginner": "A map of what is inside the processor chip: a calculating core in the middle, three small on-chip memories, and four 'doors' to the outside world - general-purpose pins (used here to select the ROM and RAM and to signal 'DTS'), the serial audio door (sound in and out), the serial host door (commands from the DSP (1) sub microprocessor IC1) and the external memory door (the address and data lines to IC302 and IC303).",
              "kind": "derived", "basis": "the figure labels matched against how each pin group is wired on the schematic", "confidence": "high"},
  "src": src([770, 3930, 1170, 920])},
 {"id": "fig-ic302", "title": "IC302 : MSM27C131ZB  131,072-word x 8bit One Time PROM", "bbox": [5110, 640, 1050, 730], "kind": "pin-out + block diagram",
  "labels": {"pins 1-16": ["VPP", "A16", "A15", "A12", "A7", "A6", "A5", "A4", "A3", "A2", "A1", "A0", "D0", "D1", "D2", "VSS"],
             "pins 17-32": ["D3", "D4", "D5", "D6", "D7", "/CE", "A10", "/OE", "A11", "A9", "A8", "A13", "A14", "NC", "/PGM", "VCC"],
             "blocks": ["CE OE PGM (control)", "ADDRESS BUFFER (A0-A16)", "POWEWR DECODER", "MEMORY MATRIX 131,072 x 8-Bit", "MULTIPLEXER", "COLUMN DECODER", "OUTPUT BUFFER (D0-D7)"]},
  "note": "'POWEWR DECODER' is printed like that (sic); it is the row decoder. The schematic symbol calls pin 16 'GND' where this figure prints 'VSS'.", "src": src([5110, 640, 1050, 730])},
 {"id": "fig-ic304", "title": "IC304 : TC74HCUO4AF  Hex Inverters", "bbox": [6290, 650, 380, 490], "kind": "pin-out",
  "labels": {"pins 1-7": ["1A", "1Y", "2A", "2Y", "3A", "3Y", "VSS"], "pins 8-14": ["4Y", "4A", "5Y", "5A", "6Y", "6A", "VDD"]},
  "note": "The caption prints the type with a letter O ('HCUO4'); the schematic symbol and parts list print TC74HCU04AF.", "src": src([6290, 650, 380, 490])},
 {"id": "fig-ic7-303", "title": "IC7, 303 : UM61256FS-15Q  32K X 8 High Speed Static RAM", "bbox": [5100, 1470, 1380, 1000], "kind": "pin-out + block diagram",
  "labels": {"pins 1-14": ["A14", "A12", "A7", "A6", "A5", "A4", "A3", "A2", "A1", "A0", "I/O1", "I/O2", "I/O3", "GND"],
             "pins 15-28": ["I/O4", "I/O5", "I/O6", "I/O7", "I/O8", "/CE", "A10", "/OE", "A11", "A9", "A8", "A13", "/WE", "VCC"],
             "blocks": ["ROM DECODER", "256 x 1024 MEMORY ARRAY", "INPUT DATA CIRCUIT", "COLUMN I/O", "COLUMN DECODER", "CONTROL CIRCUIT (/CE, /OE, /WE)", "VCC", "GND"]},
  "note": "'ROM DECODER' is printed like that (sic); it is the row decoder. IC7 is the same RAM type on another board (not on this sheet). The schematic symbol names the data pins D0-D7 where this figure prints I/O1-I/O8.", "src": src([5100, 1470, 1380, 1000])},
 {"id": "fig-ic3-4-37", "title": "IC3, 4, 37 : M5M51008BFP-55  131,072-word x 8bit Static RAM", "bbox": [5100, 2570, 1460, 930], "kind": "pin-out + block diagram",
  "labels": {"pins 1-16": ["NC", "A16", "A14", "A12", "A7", "A6", "A5", "A4", "A3", "A2", "A1", "A0", "DQ1", "DQ2", "DQ3", "GND"],
             "pins 17-32": ["DQ4", "DQ5", "DQ6", "DQ7", "DQ8", "/S1", "A10", "/OE", "A11", "A9", "A8", "A13", "/W", "S2", "A15", "VCC"],
             "blocks": ["ROW INPUT BUFFER", "ROW ADDRESS DECODER", "131072 WORD X 8BIT RAM", "SENSE AMP", "OUTPUT BUFFER", "COLUMN INPUT BUFFER", "COLUMN ADDRESS DECODER", "BLOCK INPUT BUFFER", "BLOCK ADDRESS DECODER", "CLOCK GENERATOR", "INPUT DATA CONTROL"]},
  "note": "IC3, IC4 and IC37 are not on this board (they are the 128k x 8 RAMs of the DSP (1) board); the figure is printed here for reference only.", "src": src([5100, 2570, 1460, 930])}
]

doc["notes"] = [
 {"text": "* All voltages are measured with a 10MΩ/DC electric volt meter.", "plain": "Every voltage printed on the diagram was measured with a DC voltmeter that has a 10 MΩ input (an ordinary digital multimeter). A meter with a much lower input resistance will read lower on high-resistance points.", "bbox": [5590, 4262, 1000, 45], "src": src([5590, 4262, 1000, 45])},
 {"text": "* Components having special characteristics are marked ⚠ and must be replaced with parts having specifications equal to those originally installed.",
  "plain": "Parts marked with the warning triangle are safety-critical. Replace them only with the exact part specified by Yamaha - never with a 'near enough' substitute. (No part on this particular sheet carries the mark.)", "bbox": [5590, 4300, 1080, 130], "src": src([5590, 4300, 1080, 130])},
 {"text": "* Schematic diagram is subject to change without notice.", "plain": "Yamaha may have changed the circuit during production, so a real board can differ slightly from this drawing.", "bbox": [5590, 4425, 880, 45], "src": src([5590, 4425, 880, 45])}
]
doc["notesJapaneseBbox"] = [5590, 4590, 1100, 220]

doc["symbols"] = [
 {"symbol": "■ (small filled square beside a resistor)", "meaning": "CHIP RESISTOR", "kind": "derived", "basis": "legend table 'RESISTOR / REMARKS' printed on the DSP-5 sheet (pdfPage 54); the same mark is used here on R301-R305, R315-R322, R324-R332", "confidence": "high"},
 {"symbol": "VCC with an upward arrow", "meaning": "connection to the board's +5 V supply rail (5.1 V printed at the IC supply pins)", "kind": "derived", "basis": "printed pin voltages", "confidence": "high"},
 {"symbol": "GND with a three-stroke rake", "meaning": "connection to the board's ground (0 V)", "kind": "general", "confidence": "high"},
 {"symbol": "small number beside a pin (0, 2.5, 4.6, 5.1 ...)", "meaning": "DC voltage in volts measured at that pin with a 10 MΩ meter", "kind": "derived", "basis": "note 'All voltages are measured with a 10MΩ/DC electric volt meter'", "confidence": "high"},
 {"symbol": "~ (wave symbol in place of a voltage, at A11)", "meaning": "no steady DC value: the pin carries a changing signal", "kind": "derived", "basis": "printed where every other address pin has a number", "confidence": "medium"},
 {"symbol": "① (circled number with a leader line)", "meaning": "oscilloscope measuring point; the matching picture 'Point ①' is at the bottom of the sheet", "kind": "derived", "basis": "caption 'Point ① (Pin27 of IC301)' and the marker drawn at pin 27", "confidence": "high"},
 {"symbol": "grey shaded band with arrowheads along a line, and grey outline words DIGITAL, L/R, C/LFE, LS/RS", "meaning": "signal-flow highlight: DIGITAL = the coded digital audio coming in on DTSI; L/R, C/LFE and LS/RS = the decoded channel pairs leaving on DTSO1, DTSO2 and DTSO3",
  "kind": "derived", "basis": "the grey leader lines end on the DTSI, DTSO1, DTSO2 and DTSO3 lines at IC301 and again at CB301", "confidence": "high"},
 {"symbol": "/ before a name (e.g. /RD, /DRST, /SS)", "meaning": "active-low signal: it does its job when the line is at 0 V (drawn with an overline in the pin-out figures)", "kind": "general", "confidence": "high"},
 {"symbol": "double circle on a connector contact", "meaning": "pin 1 of the connector", "kind": "derived", "basis": "cable symbol numbering 1...20 beside CB301", "confidence": "high"},
 {"symbol": "#9", "meaning": "number of the flat cable / connector pair, as used in the wiring and self-diagnosis sections", "kind": "derived", "basis": "same '#9' printed at CB7 on the DSP (1) sheet", "confidence": "high"}
]

doc["signalPaths"] = [
 {"id": "dts-audio", "name": "DTS sound: coded stream in, six decoded channels out",
  "beginner": "The coded DTS stream arrives from the main DSP board on one wire, is unpacked by IC301 with the help of its ROM and RAM, and goes back to the main DSP board as three wires each carrying two channels. From there the main board treats the six channels exactly like decoded Dolby Digital.",
  "steps": [{"region": "dsp2-connector-cb301", "what": "DTSI (the coded stream, called DSIG on the DSP (1) board) enters on CB301 pin 15 with its word clock WCK (pin 16) and bit clock BCK (pin 17); each passes a 22 Ω series resistor.", "refs": ["CB301", "R327", "R328", "R329"]},
            {"region": "dsp2-dts-decoder-ic301", "what": "IC301 takes the stream on SDI0 (pin 57), clocks it with WCK (pins 55/50) and BCK (pins 51/49), and decodes it.", "refs": ["IC301"]},
            {"region": "dsp2-work-ram", "what": "During decoding IC301 stores and fetches intermediate data in the 32k-byte RAM over the shared address/data bus.", "refs": ["IC303"]},
            {"region": "dsp2-connector-cb301", "what": "Decoded audio leaves on SDO0, SDO1, SDO2 (pins 47, 46, 45) as DTSO1 = L/R, DTSO2 = C/LFE, DTSO3 = LS/RS through 22 Ω resistors with 47 pF to ground, to CB301 pins 18, 19, 20.", "refs": ["R330", "R331", "R332", "C332", "C331", "C330", "CB301"]}],
  "kind": "derived", "basis": "net names and grey signal-flow marks on the sheet", "confidence": "high"},
 {"id": "dts-boot", "name": "Start-up: reset, clock, program load",
  "beginner": "When the amplifier wakes the DTS board, the sub microprocessor on DSP (1) (IC1) sets the mode wires and releases the reset wire (/DRST). The DTS chip then fetches its program from the ROM chip and uses the RAM chip as scratch memory. The manual does not describe the start-up sequence: this is an inference from the separate ROM and RAM select wires and the printed resting voltages (ROM select high = not selected, RAM select low = selected, at the moment the manual measured). It does not show whether the ROM is read only once at start-up or again later.",
  "steps": [{"region": "dsp2-connector-cb301", "what": "+5 V arrives on pin 13; the host sets MODA/MODB/MODC (printed resting levels 5.1 V / 0 V / 0 V) and PINIT, with /DRST shown high at the printed reading.", "refs": ["CB301"]},
            {"region": "dsp2-clock-oscillator", "what": "XL301 supplies 1 MHz to EXTAL; the on-chip PLL (filter C312) multiplies it up.", "refs": ["XL301", "R304", "C312"]},
            {"region": "dsp2-program-rom", "what": "ROM_CS (GPIO3) selects IC302; the program is read with /RD. ROM_CS is printed at 5.1 V (deselected) at the manual's measurement; when and how often it goes low is not shown (inference).", "refs": ["IC302", "R324"]},
            {"region": "dsp2-work-ram", "what": "RAM_CS (GPIO0) is printed at 0.1 V (RAM selected) at the manual’s measurement.", "refs": ["IC303", "R325"]}],
  "kind": "derived", "basis": "chip-select wiring and the printed resting voltages (ROM_CS 5.1 V, RAM_CS 0.1 V). The control lines (/DRST, MODA-C, PINIT, serial link) come from DSP (1) IC1 HD6473257P pins 22-27 and 43-45 via CB7 (pdfPage 56), not from the FUNCTION main CPU, which talks to IC1 separately. That the program is loaded from the PROM after reset is an inference (general knowledge of this processor family); the manual gives no boot sequence, and the static readings do not prove the ROM is never read again (astra-B-023)", "confidence": "low"},
 {"id": "dts-host-control", "name": "Control link to the DSP (1) sub microprocessor (IC1)",
  "beginner": "The sub microprocessor on the DSP (1) board (IC1, HD6473257P) talks to the DTS chip over a four-wire serial link (data in, data out, clock, select) plus a 'please service me' wire back (/HREQ). It uses the link to start and stop decoding and to read the decoder's status, which the self-diagnosis menus then display.",
  "steps": [{"region": "dsp2-connector-cb301", "what": "MOSI (pin 2), MISO (pin 3), SCLK (pin 4), /SS (pin 5), /HREQ (pin 6). On the DSP (1) sheet the same wires are named TXD0, RXD0, SCK0, /RSEL, /HREQ.", "refs": ["CB301"]},
            {"region": "dsp2-ic304-inverters", "what": "SCLK is inverted once by IC304 (pin 9 in, pin 8 out).", "refs": ["IC304"]},
            {"region": "dsp2-dts-decoder-ic301", "what": "Serial host interface of IC301: MOSI/HA0 pin 41, MISO/SDA pin 35, SCK/SCL pin 26, SS/HA2 pin 42, /HREQ pin 43. GPIO2 (pin 74) additionally drives the 'DTS' line to CB301 pin 1.", "refs": ["IC301", "R305"]}],
  "kind": "derived", "basis": "net names on this sheet and at CB7 on pdfPage 56", "confidence": "high"}
]

doc["crossSheet"] = [{"signal": s, "leavesVia": "CB301 pin %d" % n, "goesTo": "DSP (1) sheet (pdfPage 56), connector CB7, flat cable #9", "direction": d} for n, s, d, _ in cb301]
names56 = {2: "TXD0", 3: "RXD0", 4: "SCK0", 5: "/RSEL", 12: "/DTSB", 13: "VCC (+5D via J1)", 14: "GND", 15: "DSIG"}
for c in doc["crossSheet"]:
    n = int(c["leavesVia"].split()[-1])
    if n in names56: c["nameOnOtherSheet"] = names56[n]
doc["crossSheetNote"] = {"text": "Names on the DSP (1) side were read from pdfPage 56 around CB7 only to identify the mate of CB301; the DSP (1) sheet itself belongs to another task.", "kind": "derived", "basis": "pdfPage 56, region (350-1250, 2900-3700)", "confidence": "high"}

doc["diagnostics"] = [
 {"text": "Failure of DTS decoder (DSPI56009): Check the decode information by using Menu No.3 and No.10.", "plain": "If you suspect this board, use the built-in self-diagnosis: Menu No.3 and Menu No.10 show what the decoder reports.", "src": {"pdfPage": 13, "manualPage": 11, "bbox": [590, 700, 1620, 50]}},
 {"text": "DSP (1) sheet labels the cable to this board '#9' and the detect line '/DTSB'.", "kind": "derived", "basis": "pdfPage 56 at CB7", "confidence": "high", "src": {"pdfPage": 56, "bbox": [350, 2900, 900, 800]}}
]

doc["netNames"] = [
    {"name": "DTSI", "meaning": "Incoming coded DTS audio stream. The DSP (1) circuit calls it DSIG."},
    {"name": "WCK / BCK", "meaning": "Word and bit clocks. Each goes to both the receive and transmit timing pins of IC301."},
    {"name": "DTSO1 / DTSO2 / DTSO3", "meaning": "Decoded serial audio, carrying L/R, C/LFE and LS/RS respectively."},
    {"name": "MOSI / MISO / SCLK / /SS / /HREQ", "meaning": "Host command data, reply data, serial clock, select and service request. IC304 inverts SCLK before IC301."},
    {"name": "/DRST / MODA / MODB / MODC / PINIT", "meaning": "Host reset, processor mode and clock circuit initialization lines."},
    {"name": "DTS / DTSBD", "meaning": "DTS status from IC301 GPIO2 and board presence from the R326 pull-down, respectively. The DSP (1) sheet names board presence /DTSB."},
    {"name": "A0–A16 / D0–D7", "meaning": "Address and data wires between the decoder and the two memories. IC303 uses address wires A0–A14."},
    {"name": "ROM_CS / RAM_CS / /RD / /WR", "meaning": "Memory select, read and write lines. Both memories receive /RD. IC303 receives /WR."},
    {"name": "VCC / GND", "meaning": "Power and its return from DSP (1) through CB301. The schematic shows 5.1 V at the IC supply pins."},
]
for net in doc["netNames"]:
    net.update(D("printed net labels, connector contacts and IC pin wiring"))
    net["src"] = src()

doc["partsListDifferences"] = [
    {"ref": "C317", "board": "DSP (2)", "schematic": "100/6.3", "partsList": "VF760000, 100 µF 10 V",
     "discrepancy": "The schematic prints 6.3 V. The board parts list gives a 10 V rating.",
     "kind": "derived", "basis": "schematic label at the incoming VCC rail, compared with the electrical parts list",
     "confidence": "high", "src": {"pdfPage": 72, "bbox": [1383, 830, 808, 35]}}
]
for region in R:
    for component in region["keyComponents"]:
        component.setdefault("src", src())
    for voltage in region["voltages"]:
        voltage.setdefault("src", src())
for passive in doc["passives"]:
    passive["src"] = src()

out = os.path.join(ROOT, 'data/manual/schematic-p55.json')
json.dump(doc, open(out, 'w'), ensure_ascii=False, indent=2)
print('wrote', out, 'regions', len(doc['regions']), 'ics', len(doc['ics']), 'connectors', len(doc['connectors']), 'waveforms', len(doc['waveforms']))
