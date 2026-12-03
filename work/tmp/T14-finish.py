"""Assemble the resumed T14 extraction from the two earlier builders and sheet checks."""
import json
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRATCH = Path(__file__).resolve().parent
first = runpy.run_path(str(SCRATCH / "T14-b1.py"))
second = runpy.run_path(str(SCRATCH / "T14-b2.py"))
data = first["part1"]()
src = first["src"]
V = second["V"]
fm = second["fm"]
regions = data["regions"] = second["regions_a"]()
by_region = {region["id"]: region for region in regions}


def region(id, name, board, category, box, beginner, technician, *,
           parts=(), inputs=(), outputs=(), supplies=(), volts=(), failures=(), label=None):
    row = dict(id=id, name=name, bbox=box, board=board, category=category,
               beginner=beginner, technician=technician,
               keyComponents=[dict(ref=ref) for ref in parts],
               signalsIn=[dict(name=n, **{"from": r}) for n, r in inputs],
               signalsOut=[dict(name=n, to=r) for n, r in outputs],
               supplies=list(supplies), voltages=list(volts), failureModes=list(failures),
               kind="derived", basis="Component connections and annotations on the sheet.",
               confidence="high", src=src(box))
    if label:
        row["printedLabel"] = label
    regions.append(row)
    by_region[id] = row


region("s-video-harness", "S-video power, front input and control connectors", "VIDEO(1)", "connector-field",
       [1440, 3150, 2300, 320],
       "These plugs bring in video from the front panel and commands from the amplifier. They also carry video to and from the composite board.",
       "CB1 takes AXC, VE and AXY. CB3 takes ±5 V from W202. CB2 is cable #2 to CB402 and carries the two rails, VG, SEL, MON and selector lines. W1 carries the FUNCTION serial and video-control lines.",
       parts=("CB1", "CB2", "CB3", "W1"), inputs=[("±5V", "W202"), ("AXC / AXY", "CB1"), ("SEL", "CB2"), ("Control", "W1")],
       outputs=[("MON / routing commands", "CB2")], supplies=("+5V", "-5V"),
       failures=[fm("Both video formats stop working", ["CB3", "W202", "CB2"], "An interruption here removes supply or control from the switches.", "Compare both supply polarities at CB3 and CB402.")])
region("s-video-jacks", "S-video sockets and terminations", "VIDEO(1)", "video",
       [605, 3880, 780, 1925],
       "Each round S-video socket keeps the picture brightness and colour on separate wires. One bad contact can leave a picture with no colour.",
       "JK1–JK5 terminate C and Y at the inputs. Outputs are AC-coupled and series-terminated in 75 Ω. The JK5 sections include plug-sense contacts.",
       parts=("JK1", "JK2", "JK3", "JK4", "JK5"), outputs=[("C / Y", "s-video-selectors")],
       failures=[fm("One S-video source has no colour", ["JK1–JK5", "75 Ω input terminations"], "The chroma leg can open with luminance intact.", "Compare C and Y waveforms before and after the suspect jack.")])
region("s-video-selectors", "S-video input and recording selection", "VIDEO(1)", "video",
       [1650, 3560, 1230, 1580],
       "Four switches separately choose the brightness and colour signals for viewing and for recording.",
       "IC4/IC5 switch INPUT C/Y into IC1 via C19/C20. IC6/IC7 switch REC C/Y into IC3 via C21/C22. IC3 drives VCR1 C/Y record out. IC1 luma pin 7 is biased to 2.3 V.",
       label="S-VIDEO SELECTOR", parts=("IC1", "IC3", "IC4", "IC5", "IC6", "IC7"),
       inputs=[("C / Y", "s-video-jacks"), ("VIA/VIB/VIC and VRA/VRB/VRC", "video-serial-select")],
       outputs=[("INPUT C/Y", "s-video-routing"), ("VCR1 REC C/Y", "JK3")], supplies=("+5V", "-5V"),
       volts=[V("IC1 pin 5", "1.1", [2041, 4250]), V("IC1 pin 7", "2.3", [2153, 4274])],
       failures=[fm("Monitor works but VCR1 recording fails", ["IC6", "IC7", "IC3", "JK3"], "Recording has its own switches and buffer.", "Compare the selected REC C/Y at common pin 3 of IC6/IC7 with both IC3 outputs.")])
region("video-serial-select", "Serial video-select control", "VIDEO(1)", "video",
       [2670, 3480, 745, 715],
       "The amplifier sends a short digital message when you change inputs. This chip turns it into the individual switch commands.",
       "IC8 LC7824 uses its analog switch sections as a serial-controlled output bank. COM1/2/3 sit at the positive rail and R48–R53 pull the corresponding select lines down. W1 carries serial clock and data.",
       parts=("IC8", "W1"), inputs=[("Serial control", "W1")],
       outputs=[("VIA/VIB/VIC and VRA/VRB/VRC", "s-video-selectors"), ("Select and route", "CB2")], supplies=("+5V",),
       failures=[fm("Video stays on one source", ["IC8", "W1", "R48–R53"], "The select bits stop changing.", "Check serial activity on W1 and the three select levels as the source changes.")])
region("s-video-routing", "Video format routing, output buffers and muting", "VIDEO(1)", "video",
       [1255, 4150, 2045, 1695],
       "The circuit sends the chosen picture to the right sockets. It also quiets the monitor output when the picture path is muted.",
       "IC2B buffers composite SEL; IC2A buffers MON. IC9–IC11 route monitor and recording paths with source-detect and recorder control lines. Q3–Q10 buffer or switch output paths. Q1/Q2 shunt monitor signals under mute control. Q7 feeds IC12 CVIN, and Q10 and Q3 buffer the CVIDEO output.",
       label="S-VIDEO AMP", parts=("IC2", "IC9", "IC10", "IC11", *[f"Q{i}" for i in range(1, 12)]),
       inputs=[("SEL", "CB2"), ("INPUT C/Y", "s-video-selectors"), ("CVIDEO", "osd-superimpose")],
       outputs=[("CVIN", "osd-superimpose"), ("MON", "CB2"), ("S-video outputs", "s-video-jacks")],
       supplies=("+5V", "-5V"),
       failures=[fm("The picture is missing at MONITOR OUT but recording still works", ["Q1", "Q2", "IC9", "Q10", "CB2"], "The shared monitor branch can be muted or lose its buffer.", "Compare IC12 CVIDEO and the MON feed at CB2, and check the mute control.")])
region("s-video-detect", "S-video signal detector", "VIDEO(1)", "video",
       [3465, 3865, 810, 610],
       "This circuit looks for a brightness signal on the selected S-video path so the amplifier can choose the appropriate picture route.",
       "IC13 inverters biased in their linear region amplify the AC signal. D4/D5 with C42 turn it into a DC level. The following IC13 gates square the decision with R81 hysteresis. D8, D7 and D9 feed the route logic. The printed S:Lo node is 4.4 V.",
       label="SIGNAL DETECTOR", parts=("IC13", "D4", "D5", "C42", "D8", "D9"),
       outputs=[("S:Lo", "s-video-routing"), ("S or Int :Hi", "osd-superimpose")], supplies=("+5V",),
       volts=[V("IC13 pin 13", "2.5", [3520, 4168]), V("IC13 pin 12", "2.5", [3625, 4191]),
              V("IC13 pin 8", "2.4", [4025, 4190]), V("S:Lo", "4.4", [4200, 4360])],
       failures=[fm("Automatic video routing misses a valid S-video input", ["IC13", "D4", "D5", "C42"], "A weak detector signal leaves the routing state unchanged.", "Compare the detector output with and without a known S-video signal.")])
region("osd-sync", "Video sync detection and internal timing selection", "VIDEO(1)", "osd",
       [3470, 4480, 850, 738],
       "The menu chip needs to know when each picture line starts. This circuit checks for usable timing from the video source.",
       "C36 couples the signal into Q15/Q12 and the Q13/Q14 pulse-shaping stage. IC14 conditions the detection state. Int :Hi is 4.8 V in the printed condition. D9/D11 combine detection states at S or Int :Hi.",
       parts=("Q12", "Q13", "Q14", "Q15", "IC14", "D9", "D11"),
       outputs=[("Int :Hi / S or Int :Hi", "osd-superimpose")], supplies=("+5V", "-5V"),
       volts=[V("Q15 base", "-0.6", [3524, 4770]), V("Q15 emitter", "-1.3", [3577, 4822]),
              V("Q12 collector", "1.6", [3680, 4655]), V("IC14 output to D11", "4.8", [4205, 5094])],
       failures=[fm("Menu rolls or tears over a valid video input", ["C36", "Q12–Q15", "IC14"], "Bad timing pulses prevent the menu from locking to the source.", "Follow the sync waveform through the separator with a known stable video input.")])
region("osd-superimpose", "On-screen display and crystal clock", "VIDEO(1)", "osd",
       [2890, 5110, 1120, 570],
       "This chip adds menu letters to the TV picture. Its crystal keeps time and the video input gives it a picture to write over.",
       "IC12 M35013-076SP takes CVIN at pin 10 and emits CVIDEO at pin 8. XL1 and C37/C38 set the crystal clock at pins 16/17. L1 and C31/C32 form the display oscillator on pins 1/2. R61, D1 and C39 form the AC-pin reset network. Point ⑧ is OSCOUT, pin 16.",
       label="SUPERIMPOSE", parts=("IC12", "XL1", "C37", "C38", "L1", "R61", "D1", "C39"),
       inputs=[("CVIN", "s-video-routing"), ("Serial data and control", "W1"), ("Sync detection", "osd-sync")],
       outputs=[("CVIDEO", "s-video-routing")], supplies=("+5V",),
       failures=[fm("Picture present, no on-screen menu", ["IC12", "XL1", "C37", "C38", "W1"], "Missing clock, reset or serial data leaves the display generator idle.", "Check pin 16 against Point ⑧, then check pin 6 and serial activity on pins 3–5.")])
region("audio-video-jacks", "Audio inputs and recorder outputs", "VIDEO(4)", "connector-field",
       [4660, 2940, 890, 2890],
       "The red and white sockets carry sound for the video sources and return sound to recorders.",
       "PJ501–PJ503 split LD, TV/DBS and recorder audio across two 10-way cables. Each input has a 470 Ω series resistor and 47 kΩ termination; 470 pF shunts RF. Rec outputs use 470 Ω series resistors and 470 pF shunts.",
       parts=("PJ501", "PJ502", "PJ503"), outputs=[("Playback and record audio", "audio-video-harness")],
       failures=[fm("One input channel drops out or hums", ["PJ501–PJ503", "CB503", "CB506"], "An open signal or earth contact affects only its branch.", "Check the jack, signal continuity to the connector and the E return.")])
region("audio-video-harness", "Tone-control audio links and earth returns", "VIDEO(4)", "connector-field",
       [5570, 4630, 1430, 1190],
       "These cables take audio to the board that selects and adjusts it. The earth wires provide the signal return.",
       "CB503 and CB506 go to TONECON(5). CB507 takes AG/G/VG from W201 via #21. AG feeds the audio earth bus; the video and general returns join on this board.",
       parts=("CB503", "CB506", "CB507"), inputs=[("AG / G / VG", "W201")], outputs=[("Audio", "TONECON(5)")],
       failures=[fm("Hum affects several audio inputs", ["CB507", "W201", "E bus"], "A poor return connection lets unwanted voltage appear on the audio reference.", "Check the ground harness and continuity with the unit isolated.")])
region("standby-supply", "Always-powered sub transformer and relay driver", "VIDEO(6)", "standby",
       [5890, 2940, 915, 685],
       "A small transformer stays on while the amplifier is plugged in. It keeps the control circuit awake. When the control circuit asks for power, a relay switches on the big transformer.",
       "T101 secondary is marked AC11.3V. D101 and C101 supply the standby branch. Non-R/T units link +SUB to +MB using J101. R/T feed +SUB to VIDEO(8) and return +MB. PRY from FUNCTION drives Q101/Q102 and RY101; D102 clamps the coil.",
       label="SUB POWER SUPPLY", parts=("T101", "D101", "C101", "J101", "W101", "W103A", "Q101", "Q102", "RY101", "D102", "G101"),
       inputs=[("AC1 / AC2", "mains-entry"), ("PRY", "W101")],
       outputs=[("+MB", "W101"), ("+SUB / +MB", "W103A"), ("Switched AC", "mains-entry")],
       volts=[V("T101 secondary", "AC11.3", [6080, 3456]), V("D101 positive / +SUB", "11.3", [6253, 3220]),
              V("D101 negative", "0", [6217, 3384]), V("RY101 top / +MB", "11.3", [6647, 3184]),
              V("RY101 low side", "0.1", [6635, 3287]), V("Q101 input from PRY", "4.8", [6425, 3346]),
              V("Q101 collector", "0.8", [6532, 3270]), V("Q101 emitter", "0.8", [6534, 3418]),
              V("Q102 base", "0.8", [6604, 3405]), V("Q102 collector", "0.1", [6695, 3382]),
              V("Q102 emitter", "0", [6679, 3450])],
       failures=[fm("Unit appears dead or relay never pulls in", ["T101", "D101", "C101", "W101", "Q101", "Q102", "RY101"], "The standby supply may be absent, or PRY may arrive without coil drive.", "For qualified service, compare +MB and PRY at W101, then the two coil terminals against the printed readings.")])
region("mains-entry", "Mains input, primary fuse and outlet branches", "VIDEO(6)", "power-supply",
       [5785, 3540, 1200, 535],
       "The power cord feeds standby immediately. A relay and fuse feed the big transformer when the unit turns on. Which other outlets get power depends on the market model.",
       "CB101 or CB102 feeds AC1/AC2. RY101 closes AC2 to AC4, with C104 across the contact. F102 then feeds CB103 AC3; AC1 returns on the other pin. CB109 is configured by J103–J106 and F101. W110A–W112A carry AC1/AC2/AC4 to VIDEO(7) where fitted.",
       parts=("CB101", "CB102", "CB103", "CB109", "F101", "F102", "RY101", "J103", "J104", "J105", "J106"),
       outputs=[("AC1/AC2", "standby-supply"), ("AC3/AC1", "mains-transformer-wiring-std"), ("AC1/AC2/AC4", "ac-outlet-pcb")],
       failures=[fm("Standby works but the main transformer remains off", ["F102", "RY101", "CB103"], "An open fuse, relay contact or connector interrupts the primary feed.", "With the unit unplugged and discharged, check fuse and wiring continuity against the market table.")])
region("mains-transformer-wiring-std", "Power transformer and secondary harnesses", "Off-board", "power-supply",
       [6110, 1090, 880, 590],
       "The big transformer supplies separate branches for the speakers, lower-voltage electronics and display heater.",
       "RE/BE taps are selected by the printed 8ohm/4ohm switch on applicable models. RE/BL/RE or BE/BL/BE feeds MAIN(3), VI/VI feeds its second bridge, OR/OR feeds the display filament, and GY/YE/BR/YE/GY feeds VIDEO(3).",
       outputs=[("GY/GY and YE/BR/YE", "ps-rectifiers"), ("RE/BE, VI, BL and OR leads", "MAIN(3)")])
region("mains-transformer-wiring-r", "General-model voltage selector", "Off-board", "power-supply",
       [6225, 1690, 680, 405],
       "The General-model selector changes which transformer wires connect to the mains for the local line voltage.",
       "Drawing titled (R MODEL). Harness A supplies AC3 RE and AC1 VI. Harness B routes through the market-option F101 branch. Selector terminals 1–8 are BE, GY, WH, BR, YE, RE, OR, BE. The parts table groups R and T.",
       label="(R MODEL)", inputs=[("A and B", "mains-entry")])
region("ac-outlet-drawings", "Separate AC outlets for A, B and G models", "Off-board", "power-supply",
       [6335, 2140, 495, 425], "The rear outlet is switched by the amplifier's main relay on these models.",
       "Three market-specific outlet shapes share the same two connections, AC6 BR and AC5 WH, from harness B at CB109.",
       inputs=[("AC6 / AC5", "CB109")])
region("ac-outlet-pcb", "Three-outlet board", "VIDEO(7)", "power-supply",
       [6065, 4285, 675, 330],
       "One rear outlet is always powered while the unit is plugged in. The other two follow the amplifier's power relay.",
       "TE101 uses unswitched AC2 for one outlet and switched AC4 for two outlets. AC1 is common. The schematic labels this board J,U,C,R,T MODEL.",
       parts=("TE101", "W110B", "W111B", "W112B"), inputs=[("AC1/AC2/AC4", "mains-entry")])
region("standby-regulator", "Standby regulator for the R/T market configuration", "VIDEO(8)", "regulator",
       [7115, 3685, 630, 425],
       "On these models a small regulator steadies the control circuit's standby supply.",
       "Q103 (2SK246[Y]) biases D103 MTZ11B as a current source. The zener drives Q104 (2SD2396[J/K]) through R103; Q104 passes current from +SUB to +MB. The board drawing says R MODEL; the market rows for its parts read R,T. No separate regulated +MB DC test value is printed in this inset.",
       label="R MODEL", parts=("W103B", "Q103", "Q104", "R103", "D103", "C102", "C108"),
       inputs=[("+SUB", "W103A")], outputs=[("+MB", "W103A")],
       failures=[fm("Unit stays dark on an R/T model although +SUB is present", ["W103B", "R103", "D103", "Q103", "Q104"], "An open reference or pass path loses +MB.", "Compare +SUB and +MB across the harness, then check the reference and series resistor.")])
region("heatsink-sensor", "Heatsink temperature sensor", "VIDEO(9)", "protection",
       [7210, 4310, 640, 290],
       "A temperature-sensitive part lets the control board tell how hot the amplifier is.",
       "TH601 PTH9M04BE471 is a PTC thermistor. W601/#61 carries it to FUNCTION CB13, TH1/THA, for the CPU temperature input.",
       parts=("TH601", "W601"), outputs=[("Temperature", "FUNCTION CB13")],
       failures=[fm("Temperature or fan behavior is abnormal", ["TH601", "W601", "CB13"], "A sensor or harness fault changes the temperature reading.", "Check continuity and that resistance rises smoothly as the sensor warms.")])

def component(ref, at, region_id, **fields):
    return dict(ref=ref, at=at, region=region_id, **fields, src=src())


def connector(ref, box, signals, region_id, to_board=None, to_ref=None, label=None, **more):
    x, y, w, h = box
    c = component(ref, [x + w // 2, y + h // 2], region_id, bbox=box,
                  pinCount=len(signals), pins=[dict(pin=i, signal=s) for i, s in enumerate(signals.split(), 1)] if isinstance(signals, str) else signals)
    c["pinCount"] = len(c["pins"])
    c["src"] = src(box)
    if to_board:
        c["toBoard"] = to_board
    if to_ref:
        c["toRef"] = to_ref
    if label:
        c["label"] = label
    c.update(more)
    return c


cable2 = " +5V VG SEL -5V VIA VIB VIC VRA VRB VRC V3S VR2 VR3 MON".split()
def make_conn(ref, box, signals, region_id, mate=None, label=None, **more):
    if isinstance(signals, list):
        signals = " ".join(signals)
    target = mate or (None, None)
    return connector(ref, box, signals, region_id, *target, label=label, **more)


data["connectors"] = [
    make_conn("CB1", [1527, 3420, 96, 33], "AXC VE AXY", "s-video-harness", ("TONECON(6)", "W801"), "#81 PHL"),
    make_conn("CB2", [2749, 3408, 438, 33], cable2, "s-video-harness", ("VIDEO(2)", "CB402"), "#2 52044"),
    make_conn("CB3", [2442, 3414, 64, 32], "+5V -5V", "s-video-harness", ("VIDEO(3)", "W202"), "#22 PHL"),
    make_conn("W1", [3529, 3401, 188, 32], "VSY E/I CES SCK SDT CEL1", "s-video-harness", ("FUNCTION", "CB2"), "#10 FUNCTION"),
    make_conn("CB401", [954, 1151, 65, 34], "VE AXV", "v2-connectors", ("TONECON(6)", "W802"), "#82 PHL"),
    make_conn("CB402", [1481, 1148, 440, 32], cable2[::-1], "v2-connectors", ("VIDEO(1)", "CB2"), "#2 52044"),
    make_conn("CB301", [2477, 1484, 35, 281], "FL FR +B2 -B2 PRI G2 FLI E FRI", "front-effect-amp-l", ("MAIN(1)", "W311"), "#311 XHI",
              note="VIDEO end uses E on pin 8; MAIN end labels the same wire G."),
    make_conn("CB201", [4435, 1361, 32, 67], "GY GY", "ps-rectifiers", ("Power transformer", None), "TRANS 7.5L · AC31.5V"),
    make_conn("CB202", [4440, 1923, 31, 91], "YE BR YE", "ps-rectifiers", ("Power transformer", None), "TRANS 7.5L · AC15.7V"),
    make_conn("W201", [5877, 1578, 31, 94], "AG G VG", "ps-15v-regulators", ("VIDEO(4)", "CB507"), "#21 XH450PA2"),
    make_conn("W202", [5879, 1921, 31, 64], "+5V -5V", "ps-5v-regulators", ("VIDEO(1)", "CB3"), "#22"),
    make_conn("W204", [5880, 2187, 31, 65], "+5D1 +5D1", "ps-5d-regulators", ("DSP(1)", None), "#24 XH650PA2"),
    make_conn("CB203", [5884, 2336, 31, 157], "+15 -15 -5V +5D2 +5D1", "ps-voltage-detect", ("TONECON(1)", "W805"), "#85 PHL"),
    make_conn("W203", [5885, 2526, 32, 122], "PRV2 +10 G +5V", "ps-voltage-detect", ("TONECON(4)", "CB302"), "#23"),
    make_conn("W103A", [6275, 2940, 94, 37], "+SUB +MB G", "standby-supply", ("VIDEO(8)", "W103B"), "s104"),
    make_conn("W101", [6431, 2938, 94, 35], "MG +MB PRY", "standby-supply", ("FUNCTION", "CB9"), "#11 FUNCTION"),
    make_conn("CB101", [5884, 3607, 33, 67], "AC1 AC2", "mains-entry", label="s101"),
    make_conn("CB102", [5884, 3734, 34, 66], "AC1 AC2", "mains-entry", label="s102"),
    make_conn("CB103", [6773, 3601, 34, 65], "AC1 AC3", "mains-entry", ("Power transformer", None), "Ⓐ"),
    make_conn("CB109", [6775, 3787, 34, 64], "AC5 AC6", "mains-entry", ("Market-dependent wiring", None), "Ⓑ s105"),
    make_conn("CB506", [5682, 4872, 314, 36], "E LDL V1L V2L V3L V2RR V2RL V3RR V3RL E", "audio-video-harness", ("TONECON(5)", "CB505"), "53290 TONECON(5) G-3"),
    make_conn("CB503", [6178, 4883, 314, 38], "E TVR TVL LDR V1R V2R V3R V1RR V1RL E", "audio-video-harness", ("TONECON(5)", "CB502"), "53290 TONECON(5) H-3"),
    make_conn("CB507", [6659, 4882, 96, 36], "AG G VG", "audio-video-harness", ("VIDEO(3)", "W201"), "#21 XHL"),
    make_conn("W103B", [7128, 3731, 36, 100], "+SUB +MB G", "standby-regulator", ("VIDEO(6)", "W103A"), "s104"),
    make_conn("W601", [7431, 4393, 38, 71], "TH1 TH4", "heatsink-sensor", ("FUNCTION", "CB13"), "#61 s127",
              note="TH1/TH4 pin names from the FUNCTION end, pdfPage 57."),
]
for name, x1, x2, signal, color in (
    ("W110", 6160, 6165, "AC1", "GY"), ("W111", 6305, 6310, "AC2", "BE"), ("W112", 6470, 6435, "AC4", "WH")):
    for end, x, y, mate, other, rid in (
        ("A", x1, 4000, "VIDEO(7)", "B", "mains-entry"),
        ("B", x2, 4303, "VIDEO(6)", "A", "ac-outlet-pcb"),
    ):
        data["connectors"].append(make_conn(name + end, [x - 16, y - 16, 32, 32], signal, rid,
                                            (mate, name + other), "s112", wireColor=color))
for ref, x, y, f in (("CB104", 6593, 3630, "F102"), ("CB105", 6617, 3630, "F102"), ("CB106", 6668, 3628, "F102"),
                     ("CB107", 6621, 3818, "F101"), ("CB108", 6673, 3817, "F101")):
    data["connectors"].append(make_conn(ref, [x-11, y-12, 22, 24], f, "mains-entry",
                                        purpose="Fuse clip or holder in the market table", connectorType="fuse hardware"))


def ic(ref, type_, function, box, region_id, pins=(), **more):
    return dict(ref=ref, type=type_, function=function, bbox=box, region=region_id,
                pins=list(pins), src=src(box), **more)


def named_pins(names, values):
    return [dict(pin=i, label=name, printedVoltage=val) for i, (name, val) in enumerate(zip(names.split(), values.split()), 1)]


def mux_pins(type_, abc, vdd="4.9"):
    diagram = next(d for d in data["icDiagrams"] if type_ in d["title"])
    values = {16: vdd, 6: "0", 7: "-4.9", 8: "0", 11: abc[0], 10: abc[1], 9: abc[2]}
    return [dict(p, **({"printedVoltage": values[p["pin"]]} if p["pin"] in values else {})) for p in diagram["pins"]]


osd_pins = named_pins(
    "OSC1 OSC2 CS SCK SIN AC VDD2 CVIDEO LECHA CVIN VSS P0 P1 P2 P3 OSCOUT OSCIN HOR VERT VDD1",
    "2.3 2.3 4.8 0.1 0.1 4.9 4.9 2.0 4.9 1.6 0 4.9 4.9 4.9 4.9 2.1 2.2 0 0 4.9")
for p in osd_pins:
    p["labelSource"] = {"pdfPage": 39}
    number = p["pin"]
    x = round(3191 + 31.3 * (number - 1 if number <= 10 else 20 - number))
    y = 5410 if number <= 10 else 5307
    by_region["osd-superimpose"]["voltages"].append(V(f"IC12 pin {number} ({p['label']})", p["printedVoltage"], [x, y]))

amp_pins = {
    "IC1": "0 0 0 -4.9 1.1 0 2.3 4.9",
    "IC2": "1.3 1.3 1.3 -4.9 1.1 0 2.3 4.9",
    "IC3": "0 0 0 -4.9 0 0 0 4.9",
    "IC401": "0 0 0 -4.9 1.1 0 2.3 4.9",
}
data["ics"] = [
    ic(ref, "MC14576CP", function, box, rid,
       named_pins("OUT1 -IN1 +IN1 -Vcc +IN2 -IN2 OUT2 +Vcc", amp_pins[ref]),
       package="DIP8", sectionBboxes=[box, section])
    for ref, function, box, section, rid in (
        ("IC1", "Input chroma/luma buffers", [2032, 4010, 150, 106], [2032, 4224, 150, 104], "s-video-selectors"),
        ("IC2", "Monitor and selected composite buffers", [2392, 3968, 158, 137], [2407, 4135, 142, 111], "s-video-routing"),
        ("IC3", "VCR1 record chroma/luma buffers", [1937, 4665, 152, 134], [1945, 4867, 142, 126], "s-video-selectors"),
        ("IC401", "Composite video buffers", [1100, 2098, 153, 110], [1360, 2114, 123, 126], "v2-video-amp-out-switch"),
    )
]
for ref, typ, purpose, box, rid, abc in (
    ("IC4","4051","Input chroma",[2747,3933,86,221],"s-video-selectors",("0","0","4.9")),
    ("IC5","4051","Input luminance",[2751,4217,88,222],"s-video-selectors",("0","0","4.9")),
    ("IC6","4051","Record chroma",[2756,4615,88,222],"s-video-selectors",("0","0","4.9")),
    ("IC7","4051","Record luminance",[2760,4894,88,224],"s-video-selectors",("0","0","4.9")),
    ("IC402","4051","Composite view selection",[1640,1587,85,222],"v2-input-rec-selectors",("0","0","4.9")),
    ("IC403","4051","Composite recording selection",[1643,1864,85,222],"v2-input-rec-selectors",("0","0","4.9")),
    ("IC9","4053","Monitor video routing",[3155,4205,89,227],"s-video-routing",("4.4","4.4","4.9")),
    ("IC10","4053","Chroma output routing",[3160,4610,90,225],"s-video-routing",("4.9","4.9","4.9")),
    ("IC11","4053","Luminance output routing",[3165,4888,91,225],"s-video-routing",("4.9","4.9","4.9")),
    ("IC404","4053","Composite record output routing",[1644,2329,88,222],"v2-video-amp-out-switch",("4.9","4.9","4.9")),
):
    data["ics"].append(ic(ref, f"µPD{typ}BC", purpose, box, rid, mux_pins(typ, abc), package="DIP16"))
data["ics"] += [
    ic("IC8", "LC7824", "Serial-controlled select port", [3133, 3940, 247, 63], "video-serial-select",
       named_pins("IN1 IN2 IN3 COM1 VEE CE DI CL VSS S VDD IN4 IN5 COM2 IN6 COM3",
                  "4.9 0 0 4.9 0 0 0.1 0.1 0 4.9 4.9 0 0 4.9 4.9 4.9"), package="DIP16"),
    ic("IC12", "M35013-076SP", "Video superimpose", [3180, 5317, 311, 76], "osd-superimpose", osd_pins, package="DIP20"),
    ic("IC13", "TC74HCU04AP", "S-video signal detector", [3542, 4149, 584, 250], "s-video-detect",
       data["icDiagrams"][-1]["pins"], package="DIP14"),
    ic("IC14", "TC74HCU04AP", "Sync detector and internal timing flag", [4022, 4539, 234, 670], "osd-sync",
       data["icDiagrams"][-1]["pins"], package="DIP14", uncertain=True,
       note="The lower parallel inverter is labelled 15 and 14 in the drawing. The same sheet's DIP14 pin diagram has pin 14 as VDD. The printed in-circuit numerals are preserved here as a discrepancy."),
]
for ref, typ, purpose, box, rid, pins in (
    ("IC201","NJM78M15FA","+15",[5218,1223,81,49],"ps-15v-regulators",
     [dict(label="IN",printedVoltage="18.1"),dict(label="COM",printedVoltage="0"),dict(label="OUT",printedVoltage="14.7")]),
    ("IC202","NJM79M15FA","-15",[5221,1494,82,52],"ps-15v-regulators",
     [dict(label="IN",printedVoltage="-18.7"),dict(label="COM",printedVoltage="0"),dict(label="OUT",printedVoltage="-14.5")]),
    ("IC203","PQ05RF1","+5V",[5248,1755,122,70],"ps-5v-regulators",
     named_pins("IN OUT GND CTRL","9.0 4.9 0 4.9")),
    ("IC204","NJM79M05FA","-5V",[5291,2101,66,52],"ps-5v-regulators",
     [dict(label="IN",printedVoltage="-9.8"),dict(label="COM",printedVoltage="0"),dict(label="OUT",printedVoltage="-4.8")]),
    ("IC205","PQ05RF1","+5D2",[4883,2205,122,71],"ps-5d-regulators",
     named_pins("IN OUT GND CTRL","8.9 5.0 0 -")),
    ("IC206","PQ05RF1","+5D1",[5268,2199,123,72],"ps-5d-regulators",
     named_pins("IN OUT GND CTRL","8.9 5.2 0.2 -")),
):
    for pin in pins:
        if pin.get("printedVoltage") == "-" or (ref == "IC203" and pin.get("pin") == 4):
            pin.pop("printedVoltage", None)
        if typ == "PQ05RF1":
            pin["note"] = "Pin number printed on the sheet. Function derived from circuit wiring."
    data["ics"].append(ic(ref, typ, f"{purpose} regulator", box, rid, pins,
                           safety=True, **({"package": "4-pin"} if typ == "PQ05RF1" else {})))

data["transistors"] = []
for rid in ("front-effect-amp-l", "front-effect-amp-r"):
    for k in by_region[rid]["keyComponents"]:
        if k["ref"].startswith("Q"):
            data["transistors"].append(component(k["ref"], k["at"], rid, type=k["type"], fullType=k["fullType"],
                polarity="PNP" if k["fullType"].startswith("2SA") else "NPN", role=k["role"]))
for ref, t, full, pol, xy, rid, role in (
    ("Q101","DTC143XS","DTC143XS","NPN",[6550,3328],"standby-supply","Digital relay pre-driver"),
    ("Q102","C1740S[R/S]","2SC1740S","NPN",[6660,3421],"standby-supply","Relay coil low-side switch"),
    ("Q103","K246[Y]","2SK246","N-channel JFET",[7401,3837],"standby-regulator","Zener current source"),
    ("Q104","D2396[J/K]","2SD2396","NPN",[7561,3775],"standby-regulator","Series pass transistor"),
    ("Q11","DTC114ES","DTC114ES","NPN",[2955,5144],"s-video-routing","Digital video route switching transistor"),
    ("Q12","A1015[Y]","2SA1015","PNP",[3660,4620],"osd-sync","Sync separator bias and clipping"),
    ("Q13","C2240[GR/BL]","2SC2240","NPN",[3820,4720],"osd-sync","Sync pulse shaping"),
    ("Q14","C2240[GR/BL]","2SC2240","NPN",[3916,4720],"osd-sync","Sync pulse shaping"),
    ("Q15","C535[A/B/C]","2SC535","NPN",[3595,4774],"osd-sync","Video sync separator"),
    ("Q2","C2878[A/B]","2SC2878","NPN",[1310,5720],"s-video-routing","Monitor mute"),
    ("Q4","DTA143ES","DTA143ES","PNP",[1600,5425],"s-video-routing","Digital output-path bias switch"),
):
    data["transistors"].append(component(ref, xy, rid, type=t, fullType=full, polarity=pol, role=role))
for n, xy, role, rid in (
    (1,[1362,5660],"Monitor mute","s-video-routing"), (3,[1715,5425],"Monitor output follower","s-video-routing"),
    (5,[2055,5420],"Luminance output follower","s-video-routing"), (6,[1870,5515],"Chroma output follower","s-video-routing"),
    (7,[2370,5425],"Video follower feeding IC12","s-video-routing"), (8,[2180,5515],"Chroma output follower","s-video-routing"),
    (9,[2495,5515],"Chroma output follower","s-video-routing"), (10,[2805,5510],"CVIDEO output follower","s-video-routing"),
    (401,[1240,2330],"VCR2 composite recording follower","v2-video-amp-out-switch"),
    (402,[1185,2460],"DVD/VCR3 composite recording follower","v2-video-amp-out-switch"),
):
    data["transistors"].append(component(f"Q{n}", xy, rid, type="C2603[E/F]", fullType="2SC2603", polarity="NPN", role=role))

# astra-B-006: safety designation of VIDEO transistors, from the VIDEO rows of the electrical parts list
# (pdfPage 77, manual page 89). The triangle appears on the FRONT POWER AMP / standby-regulator drawings and
# in the parts list. Identically numbered MAIN-board parts have their own rows and are NOT covered by this.
_VIDEO_SAFETY_TR = {
    "Q104": ("VR510800", "2SD2396 J,K", ["J", "K"], "(RT) - R and T models only", [145, 2772, 920, 39]),
    "Q301": ("iA097000", "2SA970 GR,BL", ["GR", "BL"], None, [145, 2822, 869, 39]),
    "Q302": ("iA097000", "2SA970 GR,BL", ["GR", "BL"], None, [145, 2872, 869, 39]),
    "Q303": ("iA097000", "2SA970 GR,BL", ["GR", "BL"], None, [145, 2922, 869, 39]),
    "Q304": ("iA097000", "2SA970 GR,BL", ["GR", "BL"], None, [145, 2972, 869, 39]),
    "Q305": ("iC224000", "2SC2240 GR,BL", ["GR", "BL"], None, [145, 3022, 889, 39]),
    "Q306": ("VE198800", "2SC2705 O,Y", ["O", "Y"], None, [145, 3072, 850, 39]),
    "Q307": ("iC224000", "2SC2240 GR,BL", ["GR", "BL"], None, [145, 3122, 889, 39]),
    "Q308": ("VE198800", "2SC2705 O,Y", ["O", "Y"], None, [1254, 520, 843, 39]),
    "Q309": ("VP872700", "2SC4488 S,T", ["S", "T"], None, [1254, 570, 843, 39]),
    "Q310A": ("iX615750", "2SA1694 O,P,Y", ["O", "P", "Y"], None, [1254, 620, 884, 39]),
    "Q310C": ("iX615760", "2SC4467 O,P,Y", ["O", "P", "Y"], None, [1254, 670, 884, 39]),
    "Q312": ("VP872600", "2SA1708 S,T", ["S", "T"], None, [1254, 720, 843, 39]),
    "Q313": ("VP872700", "2SC4488 S,T", ["S", "T"], None, [1254, 770, 843, 39]),
    "Q314A": ("iX615750", "2SA1694 O,P,Y", ["O", "P", "Y"], None, [1254, 820, 884, 39]),
    "Q314C": ("iX615760", "2SC4467 O,P,Y", ["O", "P", "Y"], None, [1254, 870, 884, 39]),
    "Q316": ("VP872600", "2SA1708 S,T", ["S", "T"], None, [1254, 920, 843, 39]),
}
for _t in data["transistors"]:
    _row = _VIDEO_SAFETY_TR.get(_t["ref"])
    if not _row:
        continue
    _pn, _desc, _ranks, _mk, _bb = _row
    _t["safety"] = True
    _t["partNo"] = _pn
    _t["partsListDesc"] = _desc
    _t["allowedRanks"] = _ranks
    if _mk:
        _t["markets"] = _mk
    _t["safetySrc"] = {"pdfPage": 77, "manualPage": 89, "bbox": _bb,
                       "note": "Safety-marked (triangle) VIDEO row of the electrical parts list. Replace only with this part "
                               "number and one of the listed ranks; MAIN-board parts with the same reference are separate rows."}
assert sum(1 for _t in data["transistors"] if _t.get("safety")) == 17

data["jacks"] = []
for ref, label, xy, rid in (
    ("PJ401","LD and TV/DBS composite IN",[703,1287],"v2-composite-jacks"),
    ("PJ402","VCR1 composite IN/OUT",[705,1700],"v2-composite-jacks"),
    ("PJ403","VCR2 composite IN/OUT",[708,2112],"v2-composite-jacks"),
    ("PJ404","DVD/VCR3 composite IN/OUT",[712,2527],"v2-composite-jacks"),
    ("PJ405","MON composite OUT",[713,2930],"v2-composite-jacks"),
    ("PJ501","LD and TV/DBS stereo audio",[4873,3065],"audio-video-jacks"),
    ("PJ502","VCR1 PB/REC and VCR2 PB stereo audio",[4878,3745],"audio-video-jacks"),
    ("PJ503","VCR2 REC and DVD/VCR3 PB/REC stereo audio",[4890,4770],"audio-video-jacks"),
    ("JK1","LD S-video IN",[915,4012],"s-video-jacks"),
    ("JK2","TV/DBS and VCR1 S-video IN",[917,4200],"s-video-jacks"),
    ("JK3","VCR1 S-video OUT and VCR2 IN",[920,4570],"s-video-jacks"),
    ("JK4","VCR2 S-video OUT and DVD/VCR3 IN",[925,4943],"s-video-jacks"),
    ("JK5","DVD/VCR3 S-video OUT and MONITOR OUT",[930,5375],"s-video-jacks"),
    ("TE101","AC outlet block, J/U/C/R/T",[6375,4465],"ac-outlet-pcb"),
):
    data["jacks"].append(component(ref, xy, rid, label=label))
for ref, positions in {
    "PJ401": [(703,1287),(703,1495)], "PJ402": [(705,1700),(705,1907)], "PJ403": [(708,2112),(710,2320)],
    "PJ404": [(712,2527),(713,2730)], "PJ501": [(4873,3065),(4873,3270),(4875,3405),(4875,3610)],
    "PJ502": [(4878,3745),(4880,3950),(4882,4085),(4885,4290),(4885,4425),(4888,4630)],
    "PJ503": [(4890,4770),(4893,4973),(4895,5107),(4897,5312),(4897,5447),(4900,5652)],
    "JK2": [(917,4200),(920,4385)], "JK3": [(920,4570),(923,4757)], "JK4": [(925,4943),(927,5128)],
    "JK5": [(930,5375),(932,5622)],
}.items():
    jack = next(obj for obj in data["jacks"] if obj["ref"] == ref)
    jack["sections"] = [dict(at=list(pos)) for pos in positions]

data["relays"] = [component("RY101", [6672, 3260], "standby-supply", purpose="Switch the main transformer and switched outlet feed", contactAt=[6420,3632], safety=True, variants={"J/U/C/A/B/G":"VV95000","R/T":"VK53920"})]
data["fuses"] = [
    component("F102", [6627,3629], "mains-entry", purpose="Main transformer primary", safety=True,
              marketRow=110, variants={"J":"VU23840 12A125V","U/C/R/T":"VU23830 12A250V","A/B/G":"KB00078 T5AL250V"}),
    component("F101", [6644,3815], "mains-entry", purpose="Market-dependent selector or outlet branch", safety=True,
              marketRow=111, variants={"R/T":"KB00078 T5AL250V","G":"VT94290 T2.5AH250V","J/U/C/A/B":"X"}),
]
data["trimmers"] = [
    component("VR301", [3387,1592], "front-effect-amp-l", value="B470", purpose="IDLING CURRENT ADJ. (FRONT L ch)",
              testResistor="R339", labelBbox=[3345,1997,552,51], procedurePdfPage=10),
    component("VR302", [3392,2361], "front-effect-amp-r", value="B470", purpose="IDLING CURRENT ADJ. (FRONT R ch)",
              testResistor="R350", labelBbox=[3345,2798,567,56], procedurePdfPage=10),
]
data["switches"] = [
    component("IMPEDANCE SELECTOR", [6681,1158], "mains-transformer-wiring-std",
              purpose="Selects the two red or blue secondary taps", positions=["8ohm","4ohm"], printedNote="Ex only"),
    component("VOLTAGE SELECTOR", [6514,1867], "mains-transformer-wiring-r", purpose="Selects transformer primary connections",
              safety=True, terminalColors=["BE","GY","WH","BR","YE","RE","OR","BE"]),
]
data["crystals"] = [component("XL1", [3505,5237], "osd-superimpose", purpose="IC12 clock",
                              marketRow=1, variants={"J/U/C/R/T":"14.3MHz VD98090","A/B/G":"17.7MHz VV94990"})]
data["jumpers"] = [
    component(ref, xy, rid, purpose=purpose, fitted=fitted, marketRow=mark)
    for ref, xy, rid, purpose, fitted, mark in (
        ("J101",[6216,3074],"standby-supply","Connect +SUB to +MB","J/U/C/A/B/G",114),
        ("J103",[6513,3819],"mains-entry","Route AC4 to F101/J105","A/B/G",115),
        ("J104",[6630,3887],"mains-entry","Return the F101 path to AC5 for the selector","R/T",116),
        ("J105",[6630,3745],"mains-entry","Bypass the absent F101 outlet fuse","A/B",117),
        ("J106",[6535,3929],"mains-entry","Connect outlet return AC5 to AC1","A/B/G",115),
    )
]
data["thermistors"] = [component("TH601", [7295,4445], "heatsink-sensor", type="PTH9M04BE471", purpose="Heatsink PTC to FUNCTION CB13")]
data["groundLugs"] = [
    component("G101", [6672,3510], "standby-supply", type="TP00385", purpose="Standby return chassis bond"),
    component("G201", [4554,2320], "ps-rectifiers", type="TP00385", purpose="Ground-to-chassis path via R201/C201"),
    component("G202", [5351,2685], "ps-voltage-detect", type="TP00385", purpose="Ground-to-chassis path via R218/C224"),
]

def other(page, box=None):
    return {"pdfPage": page, **({"bbox": box} if box else {})}


def get(array, ref):
    return next(row for row in data[array] if row["ref"] == ref)


get("connectors", "W204")["toRef"] = "CB9"
get("connectors", "W204")["mateSrc"] = other(56, [7090, 640, 45, 70])
get("connectors", "W601")["signalLabelSrc"] = other(57, [442, 3815, 26, 50])
get("connectors", "W101")["note"] = "VIDEO pin 1 is MG, at the heavy triangle. Match the signal names at FUNCTION CB9."
by_region["heatsink-sensor"]["technician"] = by_region["heatsink-sensor"]["technician"].replace("TH1/THA","TH1/TH4")

part_rows = {}
for letter in "abcd":
    parts = json.loads((ROOT / f"data/manual/parts-{letter}.json").read_text())
    for array in parts.values():
        if isinstance(array, list):
            for row in array:
                if isinstance(row, dict) and row.get("board") == "VIDEO" and "ref" in row:
                    part_rows.setdefault(row["ref"], row)


data["fusibleResistors"] = []
for ref, at, rid, note in (
    ("R103",[7562,3852],"standby-regulator","Base feed to Q104."),
    ("R319",[3390,1768],"front-effect-amp-l","FRONT L bias: lower leg of the Q305 Vbe-multiplier base divider, in series with trimmer VR301 (astra-B-014)."),
    ("R330",[3399,2554],"front-effect-amp-r","FRONT R bias: lower leg of the Q307 Vbe-multiplier base divider, in series with trimmer VR302 (astra-B-014)."),
    ("R338",[3575,1580],"front-effect-amp-l","Across the driver emitters."),
    ("R349",[3580,2345],"front-effect-amp-r","Across the driver emitters."),
):
    row = part_rows[ref]
    page, *bbox = row["src"]
    data["fusibleResistors"].append(component(ref, at, rid, type=row["type"], value=row["value"], rating=row["rating"],
                                               partNo=row["partNo"], safety=row["safety"], role=note, partsListSrc=other(page,bbox)))

data["protectiveResistors"] = []
for ref, at, rid, label, role in (
    ("R206",[5041,1248],"ps-15v-regulators","1P4.7","Series at IC201 input"),
    ("R207",[5043,1521],"ps-15v-regulators","1P4.7","Series at IC202 input"),
    ("R208",[5383,1247],"ps-15v-regulators","1P1","Series at IC201 output"),
    ("R209",[5383,1518],"ps-15v-regulators","1P1","Series at IC202 output"),
    ("R223",[4850,2300],"ps-5d-regulators","1P56","Input-to-output bypass across IC205"),
    ("R224",[5364,2295],"ps-5d-regulators","2P27","Input-to-output bypass across IC206"),
    ("R322",[3309,1933],"front-effect-amp-l","47","Q306 emitter resistor"),
    ("R324",[3427,1982],"front-effect-amp-l","47","Local negative-rail series resistor"),
    ("R335",[3624,1494],"front-effect-amp-l","4.7","Q310C base stopper"),
    ("R339",[3720,1610],"front-effect-amp-l","5P0.22X2","Dual emitter resistor and bias measurement point"),
    ("R341",[3627,1746],"front-effect-amp-l","4.7","Q310A base stopper"),
    ("R354",[3964,1837],"front-effect-amp-l","1P10","Output stability network"),
    ("R333",[3316,2700],"front-effect-amp-r","47","Q308 emitter resistor"),
    ("R346",[3630,2253],"front-effect-amp-r","4.7","Q314C base stopper"),
    ("R350",[3720,2374],"front-effect-amp-r","5P0.22X2","Dual emitter resistor and bias measurement point"),
    ("R352",[3638,2509],"front-effect-amp-r","4.7","Q314A base stopper"),
    ("R355",[3964,2135],"front-effect-amp-r","1P10","Output stability network"),
):
    row = part_rows.get(ref, {})
    data["protectiveResistors"].append(component(ref, at, rid, printedValue=label, role=role, safety=True,
                                                  **({"partsListType":row["type"],"value":row.get("value"),
                                                      "rating":row.get("rating"),"partsListSrc":other(row["src"][0], row["src"][1:])} if "src" in row else {})))

data["transformers"] = [
    component("T101",[6221,3524],"standby-supply", purpose="Standby isolation transformer", safety=True,
              primary=["AC1","AC2"], secondary=[dict(printedVoltage="AC11.3V", destination="D101")],
              variants={"J":"XC332","U/C":"XC116","R/T":"XC115","A":"XC117","B/G":"XK354"}),
    component("POWER TRANSFORMER",[6490,1480],"mains-transformer-wiring-std", purpose="Switched main transformer", safety=True,
              variants=dict(J="XU311",U="XU312",C="XU313",R="XU314",A="XU315",B="XU316",G="XU316",T="XU314"),
              primary=["AC3","AC1"], secondary=[
                  dict(leads=["RE or BE","BL","RE or BE"], destination="MAIN(3) CB101", printedVoltage="AC74.4V", voltageSrc=other(61,[595,3180,220,64])),
                  dict(leads=["VI","VI"], destination="MAIN(3) CB104", printedVoltage="AC42.7V", voltageSrc=other(61,[604,3775,228,55])),
                  dict(leads=["GY","GY"], destination="VIDEO(3) CB201", printedVoltage="AC31.5V", voltageSrc=src([4410,1511,145,41])),
                  dict(leads=["YE","BR","YE"], destination="VIDEO(3) CB202", printedVoltage="AC15.7V", voltageSrc=src([4350,2128,155,38])),
                  dict(leads=["OR","OR"], destination="MAIN(3) CB107", printedVoltage="AC6.9V", voltageSrc=other(61,[607,5014,130,46])),
              ]),
]
wiring_regions = [
    ("mains-transformer-wiring-std","(J, U, C, A, B, G MODEL)","Ⓐ CB103 · AC3 J:YE, U:BR, C:BR, A:RE, B:BE, G:BE · AC1 GY"),
    ("mains-transformer-wiring-r","(R MODEL)","Ⓐ CB103 · AC3 RE / AC1 VI · Ⓑ CB109 · switch positions 1 BE, 2 GY, 3 WH, 4 BR, 5 YE, 6 RE, 7 OR, 8 BE"),
    ("ac-outlet-drawings","(A), (B), (G)","Ⓑ CB109 · AC6 BR / AC5 WH"),
]
data["wiringDrawings"] = [dict(region=rid, title=title, connections=connections, bbox=by_region[rid]["bbox"],
                              src=by_region[rid]["src"]) for rid,title,connections in wiring_regions]
data["wiringDrawings"][1]["selectorWiring"] = [
    {"terminal": 1, "color": "BE", "to": "Transformer BE"},
    {"terminal": 2, "color": "GY", "to": "Transformer GY"},
    {"terminal": 3, "color": "WH", "to": "Transformer WH"},
    {"terminal": 4, "color": "BR", "to": "Harness B AC6 (F101 path)"},
    {"terminal": 5, "color": "YE", "to": "Transformer YE"},
    {"terminal": 6, "color": "RE", "to": "Transformer RE and harness A AC3"},
    {"terminal": 7, "color": "OR", "to": "Transformer OR"},
    {"terminal": 8, "color": "BE", "to": "Harness B AC5 (via J104)"},
]
data["mainsPath"] = {
    "kind":"derived", "basis":"VIDEO(6), VIDEO(7), transformer insets and the market table.", "confidence":"high",
    "src":src([5785,2940,1200,1135]),
    "standby":["CB101 except J, where CB102 is fitted", "AC1/AC2", "T101 primary", "T101 AC11.3V secondary", "D101", "+SUB",
               "J101 or VIDEO(8) via W103A/W103B", "+MB", "W101 -> FUNCTION CB9"],
    "main":["FUNCTION CB9 PRY -> W101", "Q101/Q102 excite RY101", "AC2 -> RY101 contact -> AC4", "F102 -> AC3",
            "CB103 AC3/AC1 -> transformer primary"],
    "marketOutlets":[
        {"models":"J/U/C/R/T","path":"AC1, AC2 and AC4 via W110–W112 to TE101. AC2 feeds one unswitched outlet and AC4 two switched outlets."},
        {"models":"A/B","path":"AC4 -> J103 -> J105 -> AC6; AC1 -> J106 -> AC5. CB109 feeds the switched AC outlet."},
        {"models":"G","path":"AC4 -> J103 -> F101 -> AC6; AC1 -> J106 -> AC5. CB109 feeds the switched AC outlet."},
        {"models":"R/T","path":"CB109 is also used for the voltage-selector fuse loop. J104 connects AC5 to the input of F101, whose output returns as AC6. The inset labels R MODEL."},
    ],
}

def destination(board, ref, pins, page, cable=None):
    return dict(board=board, ref=ref, pins=pins, pdfPage=page, **({"harness":cable} if cable else {}))


rails = data["rails"] = []


def rail(name, voltage, winding, raw, regulator, path, destinations, source, *, sense=None, **fields):
    d = dict(name=name, printedVoltage=voltage, winding=winding, rectifier=raw, regulator=regulator, path=path,
             destinations=destinations, src=source, kind="derived",
             basis="Lead colours, wiring, connector labels and printed voltage annotations.",
             confidence="high", **fields)
    if sense:
        d["sense"] = sense
    rails.append(d)


tone = lambda pin: destination("TONECON(1)", "W805", [pin], 59, "#85")
video = lambda pin: destination("VIDEO(1)", "CB3", [pin], 60, "#22")
composite = lambda pin: destination("VIDEO(2)", "CB402", [pin], 60, "#2")
sense = lambda ref: f"{ref} -> PRV2 -> W203 pin 1"
gy = "Main transformer GY/GY → VIDEO(3) CB201, AC31.5V"
ye = "Main transformer YE/BR/YE → VIDEO(3) CB202, AC15.7V between YE leads, BR centre tap"
vi = "Main transformer VI/VI → MAIN(3) CB104, AC42.7V"
rb = "Main transformer RE (or BE taps) / BL / RE (or BE taps) → MAIN(3) CB101, AC74.4V as printed"
orange = "Main transformer OR/OR → MAIN(3) CB107, AC6.9V"
for name, v, winding, bridge, reg, path, dest, sr, s in (
    ("+15","14.7 V",gy,"D201 +19.1 V","IC201","D201 → R206 → IC201 IN 18.1 V / OUT 14.7 V → R208 → C215 → CB203 pin 1",[tone(1)],[5149,1175,315,148],"R210"),
    ("-15","-14.5 V",gy,"D201 -19.6 V","IC202","D201 → R207 → IC202 IN -18.7 V / OUT -14.5 V → R209 → C216 → CB203 pin 2",[tone(2)],[5149,1468,315,143],"R211"),
    ("+5V","4.8 V",ye,"D202 +9.0 V","IC203","D202 → IC203 IN 9.0 V / pin 2 4.9 V → C218/D208 (4.8 V printed on this net) → W202 pin 1 and W203 pin 4",
     [video(1), composite(14), destination("TONECON(4)","CB302",[4],59,"#23")],[5205,1730,330,165],"R212"),
    ("-5V","-4.8 V",ye,"D202 -9.8 V","IC204","D202 → IC204 IN -9.8 V / OUT -4.8 V → C220/D206 → W202 pin 2 and CB203 pin 3",
     [video(2),composite(11),tone(3)],[5185,2060,370,132],"R213"),
    ("+5D1","5.2 V",ye,"D202 +9.0 V","IC206","D202 → IC206 IN 8.9 V / OUT 5.2 V (GND 0.2 V via D209 and R222), with R224 bypass → W204 pins 1 and 2 and CB203 pin 5",
     [destination("DSP(1)","CB9",[1,2],56,"#24"),tone(5)],[5255,2158,218,235],"R214"),
    ("+5D2","5.0 V",ye,"D202 +9.0 V","IC205","D202 → IC205 IN 8.9 V / OUT 5.0 V, with R223 bypass → C222 → CB203 pin 4",
     [tone(4)],[4785,2160,263,259],"R215"),
):
    rail(name,v,winding,bridge,reg,path,dest,src(sr),sense=sense(s),
         voltageLocation="Regulator output annotation" if abs(float(v.split()[0])) > 10 else "Output net annotation")
rail("+10","8.9 V",ye,"D202 +9.0 V",None,"Raw D202 positive bus (8.9 V printed at the digital regulator taps) → W203 pin 2",
     [destination("TONECON(4)","CB302",[2],59,"#23"), destination("FUNCTION","CB3",[1],57,"#3")],
     src([5120,2250,812,339]), voltageLocation="8.9 V at IC205/IC206 input. No separate voltage is printed at W203 pin 2.")
rail("+SUB","11.3 V","T101 secondary, AC11.3V","D101",None,"T101 → D101 positive → J101 or W103A pin 1",
     [destination("VIDEO(8)","W103B",[1],60)],src([6150,3185,220,275]), note="W103 fitted for R/T. On the other market models +SUB joins +MB through J101.")
rail("+MB","11.3 V","T101 secondary, AC11.3V","D101","Q103/D103/Q104 on R/T",
     "J101 connects +SUB to +MB on J/U/C/A/B/G. R/T: +SUB via W103A/B → Q104 series pass, controlled by Q103, D103 and R103 → +MB via W103B/A pin 2. +MB feeds RY101 and W101 pin 2.",
     [destination("FUNCTION","CB9",[2],57,"#11")],src([6225,2955,485,444]),
     note="11.3 V is the sheet's main standby drawing value. The R-model regulator inset has no output-voltage annotation.")
rail("+5M","4.9 V","T101 secondary, AC11.3V","VIDEO(6) D101","FUNCTION IC2",
     "+MB via W101/CB9 → FUNCTION IC2 AN78N05 (5.5 V at OUT) → D10 → +5M, including CPU analog supply AVCC and CB4 toward DSP(3).",
     [destination("FUNCTION","IC1",[29],57), dict(destination("FUNCTION","CB4",[10],57,"#4"), signal="+5M", farEnd={"board":"DSP(3)","ref":"CB901","pin":4,"signal":"+5M","pdfPage":58,"src":{"pdfPage":58,"manualPage":"70","bbox":[4590,2550,840,670]}}, note="Pin numbers from the numbered cable-end drawings of #4: the FUNCTION end numbers CEL1 as 1, so +5M is CB4-10; the DSP(3) end numbers FAN as 1, so the same wire is CB901-4. The double-circle mark on the FUNCTION connector symbol sits at FAN and does not follow the cable numbering; match by the +5M label at both ends.")],
     other(57,[990,3660,207,92]), voltageLocation="4.9 V at FUNCTION IC1 pin 29 (AVCC).", shownOnSheet=False,
     note="The other IC2 output branch goes through D9 to +5BU (4.8 V) and the memory backup capacitor C21 on FUNCTION.")
for name,v,pin,stage in (("+B2","27.2 V",3,"C113"),("-B2","-27.3 V",4,"C114")):
    rail(name,v,vi,"MAIN(3) D102 D3SBA20",None,
         f"CB104 → MAIN secondary fuses F101/F102 → D102 → {stage} → W313A/B → MAIN(1) W311 → VIDEO(5) CB301 pin {pin}",
         [destination("VIDEO(5)","CB301",[pin],60,"#311")],other(61,[473,3645,966,296]),
         sense="VI winding is monitored upstream by PRV1.", voltageLocation="MAIN(3) rectifier and FRONT output-stage collectors.")
for name,v,cap,wires in (("+B1","47.7 V","C111","W321A/W323A/W301A"),("-B1","-47.6 V","C112","W320A/W322A/W302A")):
    rail(name,v,rb,"MAIN(3) D101 D15XB20",None,f"CB101 → MAIN(3) D101 → {cap} → {wires} to MAIN(1)",
         [destination("MAIN(1)",wires,[],61)],other(61,[498,3070,953,458]), shownOnSheet=False,
         note="Transformer tap wiring appears on pdfPage 60. Rail name and DC value appear on pdfPage 61.")
rail("VP","-31.7 V",rb,"MAIN(3) D101 via -B1","MAIN(3) Q103 / D104",
     "-B1 → R111 (100 Ω) → -34.9 V at Q103 input → Q103 (B1375) / D104 (MTZJ30D) → VP → CB109 VP → DSP(3) W901 pin 3 → display circuitry",
     [destination("DSP(3)","W901",[3],58,"#91")],other(61,[660,4640,750,328]),
     sense="R115 (47 kΩ) to PRV1, which carries the VI winding sense as well.", shownOnSheet=False,
     voltageLocation="MAIN(3) VP output node. pdfPage 60 shows the supplying transformer and harness.")
for name,pin,path in (("FL1",2,"CB107 → R112 2.2 Ω → CB109 FL1"),("FL2",1,"CB107 → CB109 FL2")):
    rail(name,"AC6.9V",orange,None,None,path,[destination("DSP(3)","W901",[pin],58,"#91")],
         other(61,[437,4949,965,133]),voltageLocation="AC across OR/OR at MAIN(3) CB107.",shownOnSheet=False)

data["powerDetect"] = [
    dict(signal="PRV2", inputs=[
        dict(signal="YE/YE winding", through=["R204 22 kΩ","R205 22 kΩ"], connector="VIDEO(3) CB202"),
        *[dict(signal=name,through=[f"{r} {ohms} kΩ"]) for name,r,ohms in (
            ("+15","R210",27),("-15","R211",27),("+5V","R212",10),("-5V","R213",10),("+5D1","R214",10),("+5D2","R215",10))]
    ], path=["VIDEO(3) W203 pin 1", "TONECON(4) CB302 pin 1", "TONECON(4) CB301 via #3", "FUNCTION CB3",
             "PRV summing junction", "FUNCTION IC1 pin 30"],
         src=src([4590,1272,1320,1320]), pathSources=[other(59,[4790,2710,322,561]),other(57,[432,2823,715,945])],
         kind="derived",basis="Wiring traced through #23 and #3.",confidence="high"),
    dict(signal="PRV1", inputs=[
        dict(signal="VI/VI winding",through=["MAIN(3) R102 56 kΩ","MAIN(3) R103 56 kΩ"],connector="MAIN(3) CB104"),
        dict(signal="VP",through=["MAIN(3) R115 47 kΩ"])],
         path=["MAIN(3) CB109", "DSP(3) W901 via #91", "FUNCTION CB4 via #4", "PRV summing junction", "FUNCTION IC1 pin 30"],
         src=other(61,[438,3618,970,1350]), pathSources=[other(58),other(57,[432,3295,715,473])],
         kind="derived",basis="MAIN(3) winding and VP sense network and FUNCTION summing node.",confidence="high"),
    dict(signal="PRV", printedVoltage="0.5 V", cpuPin=30, protection="PS PRT", diagRange="3–20",
         note="3–20 is the DIAG numeric readout range. The schematic labels pin 30 as 0.5 V.",
         src=other(57,[1040,3719,131,43]), diagSrc=[other(11),other(21)], kind="manual"),
    dict(signal="PRI", inputs=[{"signal":"FRONT L output current","through":["Q317","R353"]},
                              {"signal":"FRONT R output current","through":["Q318","R356"]}],
         path=["VIDEO(5) CB301 pin 5", "MAIN(1) W311"], protection="I PRT", src=src([2477,1580,1450,830]),
         kind="derived",basis="FRONT protection stages share PRI; DIAG names separate current and supply checks.",confidence="high")
]

data["signalPaths"] = []
def signal_path(id, name, beginner, steps):
    data["signalPaths"].append(dict(id=id,name=name,beginner=beginner,
        steps=[dict(region=r,what=what,refs=refs,src=by_region[r]["src"]) for r,what,refs in steps],
        kind="derived",basis="Signal routes traced on the schematic.",confidence="high",src=src()))
signal_path("video-power-tree","Mains to standby and switched rails","The small transformer keeps the controls awake. The relay starts the big transformer and powers the remaining circuits.",[
    ("mains-entry","AC1/AC2 energize the standby transformer.",["CB101","CB102","T101"]),
    ("standby-supply","D101 makes +SUB. J101 or VIDEO(8) supplies +MB. PRY drives the relay.",["D101","J101","W101","Q101","Q102","RY101"]),
    ("mains-entry","Relay contact and F102 send AC3/AC1 out to the main transformer.",["RY101","F102","CB103"]),
    ("mains-transformer-wiring-std","Secondary leads split to MAIN(3) and VIDEO(3).",["CB201","CB202"]),
    ("ps-rectifiers","Voltage is rectified and smoothed.",["D201","D202"]),
    ("ps-15v-regulators","±15 V to TONECON(1).",["IC201","IC202","CB203"]),
    ("ps-5v-regulators","Analog ±5 V to video and tone control.",["IC203","IC204","W202","W203","CB203"]),
    ("ps-5d-regulators","Digital +5D1 and +5D2 to DSP and tone control.",["IC205","IC206","W204","CB203"]),
    ("ps-voltage-detect","PRV2 goes to the same CPU input as PRV1.",["W203","R204","R205","R210","R211","R212","R213","R214","R215"]),
])
signal_path("composite-monitor","Composite selection to the TV","The chosen composite picture passes to the menu chip and returns to the monitor socket.",[
    ("v2-composite-jacks","The source enters at a rear jack or front AUX feed.",["PJ401","PJ402","PJ403","PJ404","CB401"]),
    ("v2-input-rec-selectors","IC402 selects the viewed composite feed.",["IC402","CB402"]),
    ("s-video-routing","SEL is buffered and routed as CVIN.",["CB2","IC2","IC9","IC11","Q7"]),
    ("osd-superimpose","IC12 adds the menu.",["IC12","XL1"]),
    ("v2-video-amp-out-switch","MON returns via cable #2 to PJ405.",["CB402","PJ405"]),
])
signal_path("s-video-record","S-video recording","Colour and brightness travel through separate switches and buffers.",[
    ("s-video-jacks","Source supplies C/Y.",["JK1","JK2","JK3","JK4"]),
    ("s-video-selectors","IC6/IC7 select REC C and REC Y; IC3 drives VCR1.",["IC6","IC7","IC3","JK3"]),
    ("s-video-routing","Other outputs are routed by IC9–IC11 and their followers.",["IC9","IC10","IC11","JK4","JK5"]),
])
for side, ref, code in (("L","R339","FL"),("R","R350","FR")):
    signal_path(f"front-effect-{side.lower()}", f"FRONT {side} effect audio", "The small audio signal is amplified to drive the front effect speaker.",[
        (f"front-effect-amp-{side.lower()}",f"{code}I arrives on CB301. The differential input, voltage stage and driver/output pair amplify it. {code} returns to MAIN via the same cable.",["CB301",ref])
    ])

mate_pages = {"FUNCTION":57,"TONECON(1)":59,"TONECON(4)":59,"TONECON(5)":59,"TONECON(6)":59,"DSP(1)":56,"MAIN(1)":61}
data["crossSheet"] = [
    dict(signal="/".join(p["signal"] for p in c["pins"]),leavesVia=c["ref"],
         goesTo=f'{c["toBoard"]} {c.get("toRef") or ""} (pdfPage {mate_pages[c["toBoard"]]})'.replace("  ", " "),
         src=c["src"])
    for c in data["connectors"] if c.get("toBoard") in mate_pages
]
data["crossSheet"] += [
    dict(signal="Transformer RE/BE/BL, VI/VI and OR/OR", leavesVia="Main transformer secondary harness",
         goesTo="MAIN(3) CB101, CB104 and CB107 (pdfPage 61)",src=by_region["mains-transformer-wiring-std"]["src"]),
    dict(signal="VP / PRV1 / FL1 / FL2",leavesVia="MAIN(3) CB109",goesTo="DSP(3) W901 via #91 (pdfPage 58)",src=other(61,[1247,4856,186,221])),
]

data["boardsDetail"] = [
    dict(board=f"VIDEO({n})", bbox=b, designatorSeries=s, src=src(b))
    for n,b,s in (
        (1,[723,3407,3791,2420],"1-series"),
        (2,[698,1154,1469,1931],"400-series"),
        (3,[4441,1119,1480,1609],"200-series"),
        (4,[4860,2940,2140,2885],"500-series"),
        (5,[2490,1134,1710,1759],"300-series"),
        (6,[5883,2939,920,1064],"100-series"),
        (7,[6077,4290,650,316],"100-series outlet hardware"),
        (8,[7142,3695,586,403],"100-series R-model standby regulator"),
        (9,[7222,4320,231,269],"600-series"),
    )
]
data["boardsDetail"][3]["note"] = "Bounding rectangle of the L-shaped VIDEO(4) outline."
data["_doc"] += (" 'protectiveResistors[]' lists the remaining resistor safety callouts with parts-list types. "
                 "'printedVoltage' records test annotations. A linked off-sheet voltage has its own pdfPage source. "
                 "'sectionBboxes' and 'sections' locate split IC symbols and sockets within one assembly. "
                 "Transistors carry 'safety' (true for the 17 safety-marked VIDEO transistors in the parts list, pdfPage 77), with 'partNo', 'partsListDesc', 'allowedRanks', 'markets' and 'safetySrc' (the parts-list row). "
                 "A connector pin may carry 'farEnd' (the pin and board at the other end of the cable, with its own src) when the cable-end numbering differs from the local drawing.")
data["sheet"]["designatorSeries"] = data["sheet"]["designatorSeries"].replace("J101-106", "J101, J103-J106")
data["summary"]["beginner"] = data["summary"]["beginner"].replace("that Yamaha manufactures as one panel and then snaps apart, so it holds far more than video", "identified as VIDEO(1) through VIDEO(9)")
data["summary"]["technician"] = data["summary"]["technician"].replace("Nine boards cut from one VIDEO panel.", "Nine VIDEO board outlines.").replace("jumpers J101-J106.", "jumpers J101 and J103–J106.")
data["summary"]["technician"] += " VP is on MAIN(3) and goes to DSP(3) via #91. FUNCTION joins its PRV1 sense with this sheet's PRV2."

def replace_text(rid, field, old, new):
    by_region[rid][field] = by_region[rid][field].replace(old,new)

replace_text("ps-rectifiers","technician","R201 2.2 Ω in parallel with C201 0.1 µF","R201 2.2 Ω in series with C201 0.1 µF")
replace_text("ps-5d-regulators","technician"," (compensating harness drop to the DSP board)","")
replace_text("ps-voltage-detect","technician","The ± pairs cancel, the two +5D feeds do not, so the open-circuit node voltage is about +1.9 V when all rails are right (calculated; the load on TONECON(4) will lower it). It leaves on W203 pin PRV2 to TONECON(4) (harness #23), where it is scaled for a CPU A/D input.", "It leaves on W203 as PRV2 via TONECON(4) CB302/CB301 to FUNCTION CB3, where it joins PRV1 at IC1 pin 30 (PRV, printed 0.5 V on FUNCTION).")
by_region["ps-voltage-detect"]["beginner"] = "Changes in the supply rails or the yellow-wire transformer taps change PRV2. It joins another monitor line, PRV1, at the CPU. The CPU can shut the amplifier down and log PS PRT when the combined reading is out of range. Compare each rail and both winding feeds to find which branch changed."
by_region["ps-voltage-detect"]["basis"] = "VIDEO(3) resistor network, TONECON(4) and FUNCTION harnesses, and DIAG on pdfPages 11 and 21."
by_region["ps-voltage-detect"]["voltages"] = []  # 0.1 here is the capacitance of C224.
by_region["ps-voltage-detect"]["failureModes"][0]["check"] = (
    "For qualified service, compare the six rails at their regulator outputs, then at W202, W204 and CB203. "
    "Check PRV at FUNCTION IC1 pin 30 (0.5 V printed), and compare the DIAG number with the 3–20 range.")
by_region["ps-rectifiers"]["failureModes"][0]["check"] = "Compare both bridge outputs with the printed DC values and check for ripple across each reservoir."
by_region["ps-15v-regulators"]["failureModes"][1]["check"] = "Compare ripple and unexpected oscillation on the two regulated rails."
replace_text("front-effect-amp-l","printedLabel","FRONT POWER AMP / FRONT (L ch)","FRONT POWER AMP")
for side, name, pot, resistor in (("l","L","VR301","R339"),("r","R","VR302","R350")):
    r = by_region[f"front-effect-amp-{side}"]
    r["adjustments"][0].update(at=get("trimmers",pot)["at"], testResistor=resistor, labelBbox=get("trimmers",pot)["labelBbox"])
    for voltage in r["voltages"]:
        if voltage["where"].startswith(("Q305 base","Q307 base")):
            voltage.update(value="0.5", note="Printed beside a rotated 2.7K resistor value.")
    if side == "l":
        r["bbox"][3] = 915
        r["src"] = src(r["bbox"])

# Re-anchor dense power-supply callouts to symbols rather than adjacent wiring.
sites = {
    "D201":[4802,1389], "D202":[4804,1885], "C206":[4956,1320], "C208":[4957,1444],
    "C210":[4930,1929], "C214":[4932,2050], "R204":[4639,1880], "R205":[4640,2032],
    "C215":[5460,1322], "C216":[5460,1467], "R210":[5570,1272], "R211":[5570,1481],
    "C218":[5428,1870], "C220":[5428,2070], "D208":[5478,1862], "D206":[5647,2034],
    "R212":[5578,1828], "R213":[5578,2098], "D209":[5315,2484], "R222":[5313,2400],
    "D204":[4924,2437], "D205":[5239,2407], "C222":[5018,2439], "C221":[5407,2436],
    "R214":[5569,2212], "R215":[5569,2264], "R218":[5542,2628], "C224":[5473,2631],
    "C302":[2800,1687], "C308":[2815,2460], "R318":[3220,1676], "C313":[3170,1720],
}
power_voltage_points = {
    "CB201 across GY-GY":[4484,1535], "CB202 across YE-YE":[4400,2146], "D201 + output / C206":[4815,1295],
    "D201 - output / C208":[4831,1458], "D202 + output / C210-C213":[4830,1814], "D202 - output / C214":[4840,1943],
    "IC201 IN":[5175,1227], "IC201 COM":[5280,1285], "IC201 OUT":[5361,1255],
    "IC202 IN":[5160,1530], "IC202 OUT":[5328,1488],
    "IC203 pin 1 (IN)":[5240,1828], "IC203 pin 2 (OUT)":[5280,1838], "IC203 pin 3 (GND)":[5311,1832],
    "IC204 IN":[5231,2108], "IC204 COM":[5311,2070],
    "IC205 pin 1 (IN)":[4888,2315], "IC205 pin 2 (OUT) = +5D2":[4903,2384], "IC205 pin 3 (GND)":[4943,2309],
    "IC206 pin 1 (IN)":[5267,2309], "IC206 pin 2 (OUT) = +5D1":[5216,2354], "IC206 pin 3 (GND, lifted by D209)":[5316,2458],
}
by_region["ps-5d-regulators"]["bbox"] = [4775,2155,1135,382]
by_region["ps-5d-regulators"]["src"] = src(by_region["ps-5d-regulators"]["bbox"])
indexed = {c["ref"]:c for array in ("ics","transistors","connectors","jacks","relays","trimmers","crystals","fusibleResistors",
                                   "protectiveResistors","fuses","jumpers","thermistors","transformers","groundLugs") for c in data[array]}
for r in regions:
    for item in r["keyComponents"]:
        ref = item["ref"]
        canonical = indexed.get(ref, {})
        if "at" in canonical:
            item["at"] = canonical["at"]
        elif "bbox" in canonical:
            x, y, w, h = canonical["bbox"]
            item["at"] = [x+w//2, y+h//2]
        elif ref in sites:
            item["at"] = sites[ref]
        if "role" not in item and canonical:
            item["role"] = canonical.get("role") or canonical.get("function") or canonical.get("purpose") or canonical.get("label")
        item["src"] = canonical.get("src") or src()
    for voltage in r["voltages"]:
        if r["board"] == "VIDEO(3)" and voltage["where"] in power_voltage_points:
            voltage["at"] = power_voltage_points[voltage["where"]]
    for item in r["failureModes"]:
        item.setdefault("basis","Circuit topology and printed values in this region.")
        item["src"] = r["src"]

marks = data["variantMarks"]["marks"]
marks.append({"mark":"s110", "part":"F102", "at":[6630,3598]})
mark_points = {
    "s101":[5929,3702],"s102":[5932,3840],"s103":[6337,3510],"s104":[6391,2948],
    "s105":[6843,3865],"s106":[6551,3597],"s107":[6691,3598],"s108":[6635,3670],
    "s109":[6597,3781],"s111":[6696,3781],"s112":[6184,4030],"s113":[6755,3295],
    "s114":[6225,3097],"s115":[6515,3848],"s116":[6626,3909],"s117":[6629,3767],
}
for mark in marks:
    mark["at"] = mark_points.get(mark["mark"], mark["at"])
data["variantMarks"]["note"] = "Marker points identify the printed tags. Grouped tags can recur on several symbols."

def put_provenance(value, source):
    if isinstance(value, dict):
        source = value.get("src",source)
        if any(k in value for k in ("at", "bbox", "pin", "ref", "name", "signal")):
            value.setdefault("src", source)
        for k,v in tuple(value.items()):
            if k != "src":
                put_provenance(v, source)
    elif isinstance(value, list):
        for item in value:
            put_provenance(item, source)

# Tighten margin and split-symbol overlays against the full-scale crop.
data["sheet"]["titleBbox"] = [422, 215, 997, 69]
data["sheet"]["src"] = src(data["sheet"]["titleBbox"])
rectangles = [
    [1940,360,415,380], [2454,353,1065,650], [3590,352,500,785],
    [4164,338,1550,673], [3893,2925,382,460],
]
for diagram, box in zip(data["icDiagrams"], rectangles):
    diagram.update(bbox=box, src=src(box))
market = data["tables"][0]
market.update(bbox=[7104,952,1242,2347], src=src([7104,952,1242,2347]))
for row in market["rows"]:
    if row[0] == "127":
        row[2:5] = ["V207580"] * 3
market["notes"][0] = "Row 127 (W601) reads V207580 in the scan for J/U/C. The second character may be a stylized Z."
market["note"] = "W601 J/U/C has an ambiguous 2/Z glyph. Both readings are retained in the notes."
data["tables"][1].update(bbox=[7804,3605,620,1050],src=src([7804,3605,620,1050]))
data["notes"][0]["plain"] = "Yamaha used a DC voltmeter with a 10 MΩ input to take the printed readings."
data["notes"][1]["plain"] = "Replace a part marked with the warning triangle with one that matches the original specifications."
for n in data["notes"]:
    if n["text"] == "J, U, C, R, T MODEL":
        n.update(bbox=[6110,4550,237,38],src=src([6110,4550,237,38]))
data["waveforms"][0].update(figureBbox=[7330,4919,714,341],src=src([7330,4770,714,490]))
by_region["ps-15v-regulators"]["bbox"] = [5010,1038,1000,722]
by_region["ps-15v-regulators"]["src"] = src(by_region["ps-15v-regulators"]["bbox"])
by_region["ps-5v-regulators"]["bbox"] = [5070,1738,931,421]
by_region["ps-5v-regulators"]["src"] = src(by_region["ps-5v-regulators"]["bbox"])
by_region["front-effect-amp-l"]["bbox"] = [2490,1070,1710,985]
by_region["front-effect-amp-l"]["src"] = src(by_region["front-effect-amp-l"]["bbox"])
for c in data["ics"]:
    if c["ref"] == "IC401":
        c["note"] = "Two amplifier sections are drawn apart; the two section boxes locate both."
for item in data["trimmers"]:
    item.update(targetMillivolts=[2.5,6], measureAcross="Centre terminal to one end of the dual emitter resistor",
                targetSrc=other(10,[277,1018 if item["ref"]=="VR301" else 1068,1825,49]))
get("connectors","CB1")["mateSrc"] = other(59,[5606,672,36,99])
get("connectors","CB401")["mateSrc"] = other(59,[5606,805,36,81])
get("connectors","CB506")["mateSrc"] = other(59,[3875,1610,317,49])
get("connectors","CB503")["mateSrc"] = other(59,[4365,1612,314,51])
get("connectors","CB203")["mateSrc"] = other(59,[485,1383,45,166])
for r in rails:
    extra = {
        "+15":([6], "TONECON(1) W805 via FUNCTION CB8/CB6 to DSP(1) CB8; FUNCTION CB5 also supplies DSP(5)."),
        "-15":([5], "TONECON(1) W805 via FUNCTION CB8/CB6 to DSP(1) CB8; FUNCTION CB5 also supplies DSP(5)."),
        "-5V":([1], "TONECON(1) W805 via FUNCTION CB8/CB6 to DSP(1) CB8."),
        "+5D1":([3,4], "CB203 also feeds TONECON(1) W805 via FUNCTION CB8/CB6 to DSP(1) CB8."),
        "+5D2":([2], "TONECON(1) W805 via FUNCTION CB8/CB6 to DSP(1) CB8."),
    }.get(r["name"])
    if extra:
        pins, branch = extra
        r["destinations"].append(destination("DSP(1)","CB8",pins,56,"#6"))
        r["downstream"] = branch
        r["downstreamSrc"] = other(56,[7090,1033,122,203])

put_provenance(data, src())

if __name__ == "__main__":
    path = ROOT / "data/manual/schematic-p60.json"
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    print({k:len(v) for k,v in data.items() if isinstance(v,list)})
