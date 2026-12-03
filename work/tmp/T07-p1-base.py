# T07 builder, part 1: helpers, sheets, terminals, sheet links.  (exec'd by T07-build.py)
MP = {40: "38-39", 41: "40-41", 55: "67", 56: "68", 57: "69", 58: "70", 60: "72", 61: "73"}

def src(p, bbox=None, at=None):
    d = {"pdfPage": p, "manualPage": MP[p]}
    if bbox: d["bbox"] = [int(v) for v in bbox]
    if at: d["at"] = [int(v) for v in at]
    return d

def pt(cx, cy, r=24):
    """bbox of a small round symbol (switch / summing point / jack) from its centre."""
    return [int(cx - r), int(cy - r), int(2 * r), int(2 * r)]

NODES, EDGES, TERMS, IDS = [], [], [], set()

def _reg(i):
    assert i not in IDS, "duplicate id " + i
    IDS.add(i)

DERIVED = {"kind": "derived", "basis": "block-diagram topology read from the page image, plus general electronics practice", "confidence": "medium"}

def N(id, label, kind, domain, page, bbox, region, col, row, beginner, technician, **kw):
    _reg(id)
    n = {"id": id, "label": label}
    for k in ("ic", "refs", "typeNumber", "pins", "crystal", "symbol", "diagName"):
        if k in kw: n[k] = kw.pop(k)
    if "board" in kw:
        n["board"] = kw.pop("board"); n["boardSrc"] = kw.pop("boardSrc")
    n["kind"] = kind; n["domain"] = domain
    if "channels" in kw: n["channels"] = kw.pop("channels")
    n["lane"] = kw.pop("lane")
    n["beginner"] = beginner; n["technician"] = technician
    n["explain"] = kw.pop("explain", DERIVED)
    n["bbox"] = [int(v) for v in bbox]; n["pdfPage"] = page
    n["src"] = src(page, bbox)
    lay = {"region": region, "col": col, "row": row}
    if "rowSpan" in kw: lay["rowSpan"] = kw.pop("rowSpan")
    n["layout"] = lay
    n.update(kw)
    NODES.append(n)
    return n

def T(id, label, direction, group, domain, page, at, connector, **kw):
    _reg(id)
    t = {"id": id, "label": label, "direction": direction, "group": group, "domain": domain,
         "at": [int(at[0]), int(at[1])], "pdfPage": page, "connector": connector}
    t.update(kw)
    t["src"] = src(page, at=at)
    TERMS.append(t)
    return t

_en = [0]
def E(a, b, signal, domain, page, channels=None, label=None, via=None, certain=True, **kw):
    assert a in IDS, "edge from unknown " + a
    assert b in IDS, "edge to unknown " + b
    _en[0] += 1
    e = {"id": "e%03d" % _en[0], "from": a, "to": b, "signal": signal, "domain": domain}
    if channels: e["channels"] = channels
    if label: e["label"] = label
    if via: e["via"] = via
    e["certain"] = certain
    e["arrow"] = kw.pop("arrow", "to")        # "to" = arrowhead (or unambiguous flow) at the `to` end; "none" = plain line; "both" = two-way
    e["style"] = kw.pop("style", "solid")
    e.update(kw)
    e["src"] = src(page)
    EDGES.append(e)
    return e

# --------------------------------------------------------------------------------------------
SHEETS = [
    {"pdfPage": 40, "manualPage": "38-39", "printedPageLabel": "E-39/J-37",
     "title": "■BLOCK DIAGRAM／ブロックダイアグラム", "header": "DSP-A1", "size": [4963, 3509],
     "gridLetters": ["A", "B", "C", "D", "E", "F", "G", "H"], "gridNumbers": [1, 2, 3, 4, 5, 6],
     "covers": "Audio signal processing from every input jack to the ten line-level channel signals: the Dolby Digital RF input and its demodulator, coaxial and optical digital inputs, digital input selector and optical record output, DIR (digital receiver), A/D converter, Dolby Digital/Pro Logic decoder, DTS decoder, the YSS214 sound-field DSP with its RAM, four stereo D/A converters, the analog input selector and record-out selectors, the 6-channel external decoder input, DSP/BYPASS and EXT. DECODER switching, motor-driven master volume, bass extension, tone control, balance, headphone amplifier, speaker-size (high-pass/low-pass) bass management, and the main/sub microcomputers with display, keys, remote sensor and protection inputs. The ten signals L, R, C, SW L, SW M, SW R, FL, FR, RL, RR leave at the right edge and continue on the next sheet.",
     "src": {"pdfPage": 40, "manualPage": "38-39", "bbox": [640, 300, 1080, 80]}},
    {"pdfPage": 41, "manualPage": "40-41", "printedPageLabel": "E-40/J-38",
     "title": "■BLOCK DIAGRAM／ブロックダイアグラム", "header": "DSP-A1", "size": [4963, 3509],
     "gridLetters": ["A", "B", "C", "D", "E", "F", "G", "H"], "gridNumbers": [1, 2, 3, 4, 5, 6],
     "covers": "The output side and everything else: front-mix summing, −20 dB audio muting, electronic level trims (center, subwoofer, front, rear), main level 0/−10 dB, the output muting transistors, pre-out / main-in jacks, the seven power amplifiers, speaker relays, center-speaker A/B switch and speaker terminals; the power supply (mains input, standby transformer and power relay, main transformer, rectifiers, regulators, fan control); and the video section (S-video and composite input selectors, VCR record-out selectors and inhibit switches, signal and sync detectors, on-screen-display superimpose IC and monitor outputs).",
     "src": {"pdfPage": 41, "manualPage": "40-41", "bbox": [410, 290, 1210, 80]}},
]

# --------------------------------------------------------------------------------------------
# I/O terminals, sheet 40
G = "DOLBY DIGITAL RF"
T("in-rf-ld", "LD", "in", G, "digital-audio", 40, (1023, 609), "RCA (coaxial jack symbol)", headerAsPrinted="[Dolby double-D symbol] DIGITAL RF", headerBbox=[701, 499, 222, 92],
  beginner="Socket for the special 'AC-3 RF' output of a laserdisc player. The Dolby Digital sound on a laserdisc is carried as a radio-frequency signal, so it needs its own input and its own decoder stage.")
G = "DIGITAL COAXIAL"
T("in-coax-cd", "CD", "in", G, "digital-audio", 40, (1023, 996), "RCA (coaxial jack symbol)", headerBbox=[699, 922, 223, 93])
T("in-coax-tv-dbs", "TV/DBS", "in", G, "digital-audio", 40, (1023, 1069), "RCA (coaxial jack symbol)")
T("in-coax-dvd-vcr3", "DVD/VCR3", "in", G, "digital-audio", 40, (1023, 1142), "RCA (coaxial jack symbol)")
G = "DIGITAL OPTICAL"
T("in-opt-cd", "CD", "in", G, "digital-audio", 40, (1021, 1332), "optical (square jack symbol)", headerBbox=[699, 1242, 222, 90])
T("in-opt-tape1", "TAPE1", "in", G, "digital-audio", 40, (1021, 1377), "optical (square jack symbol)")
T("out-opt-md-tape1-rec", "MD/TAPE1 REC", "out", G, "digital-audio", 40, (1021, 1423), "optical (square jack symbol)",
  beginner="The only digital output: an optical socket that sends the selected digital source to an MD or tape recorder.")
T("in-opt-ld", "LD", "in", G, "digital-audio", 40, (1021, 1469), "optical (square jack symbol)")
T("in-opt-tv-dbs", "TV/DBS", "in", G, "digital-audio", 40, (1021, 1515), "optical (square jack symbol)")
T("in-opt-dvd-vcr3", "DVD/VCR3", "in", G, "digital-audio", 40, (1021, 1561), "optical (square jack symbol)")
G = "ANALOG"
T("in-an-phono", "PHONO", "in", G, "analog-audio", 40, (1021, 1667), "RCA pair (one jack symbol drawn)", channels=["L", "R"], headerBbox=[697, 1591, 181, 58])
T("in-an-cd", "CD", "in", G, "analog-audio", 40, (1021, 1713), "RCA pair (one jack symbol drawn)", channels=["L", "R"])
T("in-an-tuner", "TUNER", "in", G, "analog-audio", 40, (1021, 1759), "RCA pair (one jack symbol drawn)", channels=["L", "R"])
T("in-an-md-tape1", "MD/TAPE1", "in", G, "analog-audio", 40, (1021, 1805), "RCA pair (one jack symbol drawn)", channels=["L", "R"])
T("in-an-tape2", "TAPE2", "in", G, "analog-audio", 40, (1021, 1850), "RCA pair (one jack symbol drawn)", channels=["L", "R"])
T("in-an-ld", "LD", "in", G, "analog-audio", 40, (1021, 2034), "RCA pair (one jack symbol drawn)", channels=["L", "R"])
T("in-an-vcr1-pb", "VCR1 PB", "in", G, "analog-audio", 40, (1021, 2079), "RCA pair (one jack symbol drawn)", channels=["L", "R"])
T("in-an-vcr2-pb", "VCR2 PB", "in", G, "analog-audio", 40, (1021, 2125), "RCA pair (one jack symbol drawn)", channels=["L", "R"])
T("in-an-dvd-vcr3-pb", "DVD/VCR3 PB", "in", G, "analog-audio", 40, (1021, 2172), "RCA pair (one jack symbol drawn)", channels=["L", "R"])
T("out-an-md-tape1-rec", "MD/TAPE1 REC", "out", G, "analog-audio", 40, (1021, 2217), "RCA pair (one jack symbol drawn)", channels=["L", "R"])
T("out-an-tape2-rec", "TAPE2 REC", "out", G, "analog-audio", 40, (1021, 2263), "RCA pair (one jack symbol drawn)", channels=["L", "R"])
T("out-an-vcr1-rec", "VCR1 REC", "out", G, "analog-audio", 40, (1021, 2308), "RCA pair (one jack symbol drawn)", channels=["L", "R"])
T("out-an-vcr2-rec", "VCR2 REC", "out", G, "analog-audio", 40, (1019, 2356), "RCA pair (one jack symbol drawn)", channels=["L", "R"])
T("out-an-dvd-vcr3-rec", "DVD/VCR3 REC", "out", G, "analog-audio", 40, (1019, 2402), "RCA pair (one jack symbol drawn)", channels=["L", "R"])
T("in-an-video-aux", "VIDEO AUX", "in", G, "analog-audio", 40, (1019, 2448), "RCA pair (one jack symbol drawn)", channels=["L", "R"])
G = "EXT. DECODER IN"
T("in-ext-main-l", "MAIN L", "in", G, "analog-audio", 40, (1017, 2669), "RCA", channels=["L"], headerBbox=[694, 2556, 361, 58])
T("in-ext-center", "CENTER", "in", G, "analog-audio", 40, (1017, 2746), "RCA", channels=["C"])
T("in-ext-main-r", "MAIN R", "in", G, "analog-audio", 40, (1017, 2823), "RCA", channels=["R"])
T("in-ext-surround-l", "SURROUND L", "in", G, "analog-audio", 40, (1017, 2901), "RCA", channels=["RL"])
T("in-ext-surround-r", "SURROUND R", "in", G, "analog-audio", 40, (1017, 2978), "RCA", channels=["RR"])
T("in-ext-sub-woofer", "SUB WOOFER", "in", G, "analog-audio", 40, (1017, 3056), "RCA", channels=["LFE"])
T("out-phones", "PHONES", "out", "PHONES", "analog-audio", 40, (4197, 1104), "headphone jack (tip/ring/sleeve symbol)", channels=["L", "R"])
T("in-remote-ir", "(infra-red remote signal; zig-zag arrow, no text)", "in", "REMOTE CONTROL", "control", 40, (3335, 765), "infra-red light to the REMOCON sensor",
  note="Drawn only as a zig-zag arrow pointing at the REMOCON U901 block; it has no printed label.")

# I/O terminals, sheet 41: audio outputs
G = "MAIN (PRE OUT / MAIN IN)"
T("out-pre-main-l", "OUT (MAIN L)", "out", G, "analog-audio", 41, (2305, 562), "RCA", channels=["L"], labelAsPrinted="OUT / L / MAIN")
T("in-main-in-l", "IN (MAIN L)", "in", G, "analog-audio", 41, (2390, 562), "RCA", channels=["L"], labelAsPrinted="IN / L / MAIN")
T("out-pre-main-r", "OUT (MAIN R)", "out", G, "analog-audio", 41, (2303, 770), "RCA", channels=["R"], labelAsPrinted="OUT / R / MAIN")
T("in-main-in-r", "IN (MAIN R)", "in", G, "analog-audio", 41, (2388, 770), "RCA", channels=["R"], labelAsPrinted="IN / R / MAIN")
G = "CENTER (PRE OUT / MAIN IN)"
T("out-pre-center-1", "CENTER (left jack, in line)", "out", G, "analog-audio", 41, (2303, 985), "RCA", channels=["C"], labelAsPrinted="CENTER",
  note="Three jacks are drawn under the single word CENTER with no OUT/IN lettering. Role derived: the two left-hand jacks are joined to the muting output (two center pre-outs) and the right-hand jack feeds the power amplifier (center main-in). The rear-panel drawing on pdfPage 4 shows CENTER with two OUT jacks and one IN jack, which agrees.",
  kind="derived", basis="jack wiring on the block diagram + rear panel drawing pdfPage 4 + specifications pdfPage 5 ('MAIN IN to SP out (MAIN L/R, CENTER)')", confidence="medium")
T("out-pre-center-2", "CENTER (lower left jack, branch)", "out", G, "analog-audio", 41, (2303, 1032), "RCA", channels=["C"], labelAsPrinted="CENTER",
  kind="derived", basis="same as out-pre-center-1", confidence="medium")
T("in-center-main-in", "CENTER (right jack)", "in", G, "analog-audio", 41, (2388, 985), "RCA", channels=["C"], labelAsPrinted="CENTER",
  kind="derived", basis="same as out-pre-center-1", confidence="medium")
G = "SUB WOOFER"
T("out-sw-split-l", "SPLIT L", "out", G, "analog-audio", 41, (2302, 1210), "RCA", channels=["SW L"])
T("out-sw-mono", "MONO", "out", G, "analog-audio", 41, (2301, 1307), "RCA", channels=["SW M"])
T("out-sw-split-r", "SPLIT R", "out", G, "analog-audio", 41, (2301, 1403), "RCA", channels=["SW R"])
G = "FRONT (PRE OUT)"
T("out-pre-front-l", "L (FRONT)", "out", G, "analog-audio", 41, (2345, 1518), "RCA", channels=["FL"], labelAsPrinted="L / FRONT")
T("out-pre-front-r", "R (FRONT)", "out", G, "analog-audio", 41, (2344, 1726), "RCA", channels=["FR"], labelAsPrinted="R / FRONT")
G = "REAR (PRE OUT)"
T("out-pre-rear-l", "L (REAR)", "out", G, "analog-audio", 41, (2342, 1929), "RCA", channels=["RL"], labelAsPrinted="L / REAR")
T("out-pre-rear-r", "R (REAR)", "out", G, "analog-audio", 41, (2341, 2120), "RCA", channels=["RR"], labelAsPrinted="R / REAR")
G = "SPEAKER TERMINALS"
T("sp-main-l", "MAIN L (+ −)", "out", G, "analog-audio", 41, (3068, 565), "speaker terminals (+/− symbols)", channels=["L"], labelAsPrinted="⊕ ⊖ L / MAIN")
T("sp-main-r", "MAIN R (− +)", "out", G, "analog-audio", 41, (3067, 773), "speaker terminals (+/− symbols)", channels=["R"], labelAsPrinted="⊖ ⊕ R / MAIN")
T("sp-center-a", "CENTER A (+ −)", "out", G, "analog-audio", 41, (3067, 988), "speaker terminals (+/− symbols)", channels=["C"], labelAsPrinted="⊕ ⊖ A / CENTER")
T("sp-center-b", "CENTER B (− +)", "out", G, "analog-audio", 41, (3066, 1070), "speaker terminals (+/− symbols)", channels=["C"], labelAsPrinted="⊖ ⊕ B / CENTER")
T("sp-front-l", "FRONT L (+ −)", "out", G, "analog-audio", 41, (3062, 1629), "speaker terminals (+/− symbols)", channels=["FL"], labelAsPrinted="⊕ ⊖ L / FRONT")
T("sp-front-r", "FRONT R (− +)", "out", G, "analog-audio", 41, (3062, 1832), "speaker terminals (+/− symbols)", channels=["FR"], labelAsPrinted="⊖ ⊕ R / FRONT")
T("sp-rear-l", "REAR L (+ −)", "out", G, "analog-audio", 41, (3061, 2037), "speaker terminals (+/− symbols)", channels=["RL"], labelAsPrinted="⊕ ⊖ L / REAR")
T("sp-rear-r", "REAR R (− +)", "out", G, "analog-audio", 41, (3060, 2241), "speaker terminals (+/− symbols)", channels=["RR"], labelAsPrinted="⊖ ⊕ R / REAR")
# power
G = "POWER"
T("ac-plug", "(AC plug symbol; no text)", "in", G, "power", 41, (4390, 1631), "mains plug symbol",
  beginner="The mains lead. Everything to the left of it on the drawing is at dangerous mains voltage until the plug is pulled out.")
G = "POWER SUPPLY RAILS"
T("rail-vp", "-VP", "out", G, "power", 41, (3300, 1320), "internal supply rail (arrow)")
T("rail-b1", "±B1", "out", G, "power", 41, (3420, 1415), "internal supply rail", destinationAsPrinted="POWER AMP",
  serviceValue="+47.7 V / −47.6 V printed at the MAIN output-stage collectors (pdfPage 61)", feeds="MAIN board amplifiers: main L/R, centre, rear L/R",
  serviceSrc={"pdfPage": 61, "manualPage": "73", "bbox": [4500, 655, 1380, 970]},
  note="Rail assignment from the MAIN schematic (pdfPage 61) and VIDEO schematic (pdfPage 60), not from the block diagram. Printed values are the schematic operating point of the manual's measurement condition; the 4/8 Ω selector SW701 (Canadian model) and mains tolerance change them.")
T("rail-b2", "±B2", "out", G, "power", 41, (3420, 1535), "internal supply rail", destinationAsPrinted="POWER AMP",
  serviceValue="+27.2 V / −27.3 V printed at the FRONT effect output-stage collectors on VIDEO (5) (pdfPage 60)", feeds="FRONT effect L/R amplifiers on VIDEO (5) only, via W311 → CB301 pins 3/4",
  serviceSrc={"pdfPage": 60, "manualPage": "72", "bbox": [2440, 1080, 1770, 1780]},
  note="Rail assignment from the MAIN (pdfPage 61) and VIDEO (pdfPage 60) schematics, not from the block diagram. Do not assume ±B2 reaches the MAIN-board amplifiers.")
T("rail-5", "±5", "out", G, "power", 41, (3428, 1762), "internal supply rail")
T("rail-10", "+10", "out", G, "power", 41, (3428, 1803), "internal supply rail",
  regulated=False, serviceValue="about 9.0 V (printed 9.0 at the D202 positive output; 8.9-9.0 V at the IC205/IC206 inputs)",
  serviceSrc={"pdfPage": 60, "manualPage": "72", "bbox": [4320, 1160, 1570, 1500]},
  note="Label as printed on the block diagram. On the service schematic (pdfPage 60) '+10' is the raw rectified positive feed from D202 (RBA-406B) and C210-C214, not a regulated output; it reads about 9 V, not 10 V.")
T("rail-5d-pos", "+5D", "out", G, "power", 41, (3425, 1843), "internal supply rail",
  serviceNames=["+5D1 (IC206 PQ05RF1, 5.2 V printed)", "+5D2 (IC205 PQ05RF1, 5.0 V printed)"],
  serviceSrc={"pdfPage": 60, "manualPage": "72", "bbox": [4320, 1160, 1570, 1500]},
  note="Label as printed on the block diagram. The service schematic (pdfPage 60) has two separate digital +5 V regulators: IC206 → +5D1 (5.2 V) and IC205 → +5D2 (5.0 V). Measure them by those names.")
T("rail-5d-neg", "-5D", "out", G, "power", 41, (3425, 1883), "internal supply rail",
  serviceNames=["−5V (IC204 NJM79M05FA, −4.8 V printed)"],
  serviceSrc={"pdfPage": 60, "manualPage": "72", "bbox": [4320, 1160, 1570, 1500]},
  note="Label as printed on the block diagram. The service schematic (pdfPage 60) has no output labelled −5D: the only negative 5 V regulator is IC204 → '−5V' (−4.8 V printed), which the block diagram may also be counting under '±5'. Do not look for a separate −5D test point.")
T("rail-15", "±15", "out", G, "power", 41, (3425, 1922), "internal supply rail")
T("rail-fl", "FL", "out", G, "power", 41, (3430, 1993), "internal supply winding (two wires)",
  beginner="A separate low-voltage transformer winding that heats the filament of the fluorescent display tube.")
# S-video
G = "S VIDEO"
for i, (tid, lab, d, y) in enumerate([("in-sv-aux", "AUX", "in", 2585), ("in-sv-ld", "LD", "in", 2655), ("in-sv-tv", "TV", "in", 2722),
                                      ("in-sv-vcr1", "VCR1 IN", "in", 2790), ("out-sv-vcr1", "VCR1 OUT", "out", 2860),
                                      ("in-sv-vcr2", "VCR2 IN", "in", 2928), ("out-sv-vcr2", "VCR2 OUT", "out", 2997),
                                      ("in-sv-vcr3", "VCR3 IN", "in", 3065), ("out-sv-vcr3", "VCR3 OUT", "out", 3135),
                                      ("out-sv-mon", "MON", "out", 3203)]):
    T(tid, lab, d, G, "video", 41, (910, y), "S-video (4-pin mini-DIN symbol)",
      **({"note": "The group has no printed heading; the mini-DIN jack symbol identifies it as S-video."} if i == 0 else {}))
G = "COMPOSITE VIDEO"
for i, (tid, lab, d, y) in enumerate([("in-cv-aux", "AUX", "in", 2525), ("in-cv-ld", "LD", "in", 2594), ("in-cv-tv", "TV", "in", 2662),
                                      ("in-cv-vcr1", "VCR1 IN", "in", 2730), ("out-cv-vcr1", "VCR1 OUT", "out", 2799),
                                      ("in-cv-vcr2", "VCR2 IN", "in", 2867), ("out-cv-vcr2", "VCR2 OUT", "out", 2936),
                                      ("in-cv-vcr3", "VCR3 IN", "in", 3005), ("out-cv-vcr3", "VCR3 OUT", "out", 3073),
                                      ("out-cv-mon", "MON", "out", 3142)]):
    T(tid, lab, d, G, "video", 41, (2638, y), "RCA (composite video)",
      **({"note": "The group has no printed heading; the round RCA jack symbol identifies it as composite video."} if i == 0 else {}))

# --------------------------------------------------------------------------------------------
# Off-sheet labels: the ten audio lines leave sheet 40 at its right edge and re-enter sheet 41 at its left edge under the same names.
SHEETLINKS = []
for name, y40, x40, y41, x41, lane in [("L", 1311, 4640, 555, 766, "main"), ("R", 1432, 4640, 761, 763, "main"), ("C", 1730, 4640, 978, 761, "center"),
                                        ("SW L", 1802, 4665, 1204, 731, "sub"), ("SW M", 1851, 4665, 1300, 726, "sub"), ("SW R", 1905, 4665, 1394, 728, "sub"),
                                        ("FL", 2012, 4645, 1510, 749, "front"), ("FR", 2130, 4645, 1718, 747, "front"),
                                        ("RL", 2297, 4645, 1919, 746, "rear"), ("RR", 2417, 4645, 2110, 743, "rear")]:
    SHEETLINKS.append({"label": name, "lane": lane,
                       "from": {"pdfPage": 40, "at": [x40, y40]}, "to": {"pdfPage": 41, "at": [x41, y41]},
                       "meaning": {"L": "main left", "R": "main right", "C": "center", "SW L": "subwoofer, left of the stereo ('split') pair",
                                   "SW M": "subwoofer, mono mix", "SW R": "subwoofer, right of the stereo ('split') pair",
                                   "FL": "front effect left", "FR": "front effect right", "RL": "rear (surround) left", "RR": "rear (surround) right"}[name],
                       "src": {"pdfPage": 40, "manualPage": "38-39", "at": [x40, y40]}})
