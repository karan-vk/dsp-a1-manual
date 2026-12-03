# T15 build part 3: channel region generator, other regions, component lists, paths, assembler.
# Run:  python3 -I work/tmp/T15-b3.py   (execs b1 and b2 first)
import json, math, os
ROOT = '/Users/karan-vijayakumar/Downloads/dsp-a1'
exec(open(ROOT + '/work/tmp/T15-b1.py').read())
exec(open(ROOT + '/work/tmp/T15-b2.py').read())

def D(basis, conf='high'):
    return {"kind": "derived", "basis": basis, "confidence": conf}

# ---------------------------------------------------------------- channel regions
ORDER = ['main-l', 'main-r', 'center', 'rear-l', 'rear-r']
DUAL = {'center', 'rear-l', 'rear-r'}

def chan_tech(k, c):
    T, P = c['T'], c['P']
    g = lambda r: T[r][0] if r in T else P[r][0]
    if k == 'main-l':
        return ("Discrete class-AB amplifier on ±B1 (+47.7 V / -47.6 V). Input: MAIN IN jack -> R345 220 Ω -> C328 10 µF -> R350 220 Ω, "
                "RF shunts C325/C330 100 pF, R347 47 kΩ bleed. Stage 1: PNP differential pair Q312/Q314 (2SA970), emitters joined at +0.6 V and fed from +B through "
                "R352+R354 27 kΩ (mid-point decoupled by C332); collector load is the current mirror Q316/Q318 (2SC1815, emitter resistors R360/R362 220 Ω). "
                "Stage 2 (VAS): Q320 (2SC1815) common-emitter with R372 100 Ω, cascoded by Q322 (2SC2705, base held 1.5 V above by D306/R374); "
                "its load is the constant-current source Q324 (2SA1145, reference D302+D304, R364 150 Ω -> about 4 mA). Compensation C346/C348 100 pF to the rails. "
                "Bias: Q326 (2SC1846) Vbe multiplier between the VAS collectors (+1.7 V / -1.7 V = 3.4 V), set by R380 3.3 kΩ, R382 560 Ω and trimmer VR304 B330 Ω "
                "('IDLING CURRENT ADJ. (MAIN L ch)'); C344 22 µF across it. Output: triple emitter follower - pre-drivers Q330/Q328 (2SC2705/2SA1145, R386 1.2 kΩ between emitters), "
                "drivers Q379C/Q379A (2SC4793/2SA1837, R388 330 Ω and 2 V zener D336 between emitters), outputs Q380C/Q380A (2SC5200/2SA1943) with base stoppers R390/R392 4.7 Ω "
                "and emitter resistors R394 (NPN side) and R333 (PNP side), each 0.22 Ω 5 W, joining at the output node (0 V). Output network: Zobel C350 0.047 µF + R402 4.7 Ω, "
                "snubbers R406/C356 and R408/C358 to the rails, second Zobel R496 390 Ω + C498 0.15 µF, output coil L302 0.95 µH with R404 10 Ω 1 W across it. "
                "Feedback: DC/audio feedback R499 390 Ω from the speaker side of L302 plus C497 0.01 µF from the amplifier side, into R376 33 kΩ (C342 15 pF lead) at the base of Q314; "
                "R378 1.2 kΩ + C340 100 µF to ground give AC gain 1 + 33k/1.2k = 28.5 (29.1 dB) and DC gain 1; R356 33 kΩ returns Q312's base bias to the same R378/C340 junction. "
                "Over-current detector: Q340 (2SC2240), base fed from Q380C's emitter through R396 4.7 kΩ, emitter returned to Q380A's emitter through R427 4.7 kΩ, R398 5.6 kΩ base-emitter: "
                "Vbe ≈ (voltage across R394+R333) × 5.6/15, so it conducts at roughly 7 A output current in either direction; D324/D325 (MA185) with R357 56 kΩ to ground make the threshold "
                "fall as the output voltage rises (a simple V-I / safe-area characteristic). Q340's collector (47.1 V idle) goes through R400 100 kΩ to the I-protection node. "
                "DC detect: the output (before relay contact RY301) feeds the PRD bus through R486 56 kΩ.")
    ref = 'Same circuit as MAIN L (see main-l-power-amp); refs for this channel: '
    parts = (f"input {g('rin1')}/{g('cin')}/{g('rin2')}; differential pair {g('ltpIn')}/{g('ltpFb')}; mirror {g('mirA')}/{g('mirB')}; VAS {g('vas')} cascode {g('casc')}; "
             f"current source {g('ccs')}; bias {g('bias')} with {g('vr')}; pre-drivers {g('preN')}/{g('preP')}; drivers {g('drvN')}/{g('drvP')}; "
             f"outputs {g('outN')}/{g('outP')}; detector {g('det')} (R {g('rdA')}/{g('rdB')}/{g('rdC')}, D {g('ddA')}/{g('ddB')}, collector resistor {g('rdO')}); "
             f"feedback {g('rfb')} 33 kΩ / {g('rg')} 1.2 kΩ / {g('cfbdc')}.")
    extra = ''
    if k in DUAL:
        extra += f" The two 0.22 Ω emitter resistors are one dual 5 W part, {g('reN')} ('5P0.22×2', parts list 0.22Ω+0.22 5W), with the centre leg at the output."
    else:
        extra += f" Emitter resistors {P['reN'][0]} (NPN side) and {P['reP'][0]} (PNP side), 0.22 Ω 5 W each."
    if k == 'center':
        extra += " Its input comes from the MAIN IN C jack through R421/C372/R423 (drawn left of the MAIN (4) link) and C373 at the base of Q341; output coil L303 0.95 µH / R450, feedback take-off R500 / C499."
    if k in ('rear-l', 'rear-r'):
        extra += (" Unlike the front three, no output coil or second Zobel is drawn on MAIN (1) for this channel: feedback is taken straight from the amplifier output node, and the output coil "
                  + ('L304 1.5 µH / R520 10 Ω' if k == 'rear-l' else 'L305 1.5 µH / R527 10 Ω') + " sits on MAIN (2) after the relay.")
    if k == 'rear-r':
        extra += " No output snubbers or local rail capacitors are drawn for this channel (only the Zobel C406/R530)."
    extra += f" DC detect resistor {c['dcR'][0]} {c['dcR'][1]}Ω to the PRD bus; speaker relay {c['relay']}."
    return ref + parts + extra

def chan_beg(k, c):
    if k == 'main-l':
        return ("This is the amplifier for the front-left loudspeaker. Think of it as a chain of helpers, each stronger than the last. The first pair of small transistors "
                "compares the incoming music with a scaled-down copy of what is actually going to the speaker and reacts to any difference (this 'feedback' is what keeps the "
                "sound clean). The next transistor turns that small difference into a big voltage swing, almost from one supply rail to the other. Three pairs of followers then "
                "add current, ending in two big transistors on the heat sink (one pushes, one pulls). A small trimmer, VR304, sets how much current flows through those big transistors "
                "when no music plays - the 'idling current'. Too little gives harsh sound at low volume; too much makes the amplifier run hot. A watchdog transistor (Q340) watches the "
                "current in the output resistors and tells the microprocessor if it ever gets dangerous. Failing signs: the unit switches off with 'I PROTECTION' or 'DC PRT', one channel "
                "is silent, or one heat-sink area runs much hotter than the others.")
    nm = c['name']
    T, P = c['T'], c['P']
    vr = P['vr'][0]
    out = f"{T['outN'][0]}/{T['outP'][0]}"
    return (f"{nm}. It is built exactly like the MAIN L amplifier (see that block for the step-by-step story): a feedback-controlled chain that ends in two big output transistors "
            f"({out}) on the heat sink. Its idling-current trimmer is {vr}, its current watchdog is {T['det'][0]}, and it reaches the loudspeaker through relay {c['relay']}. "
            "If this channel is faulty the unit may refuse to stay on (I PROTECTION or DC PRT in the protection history) or this one speaker stays silent.")

def chan_fail(k, c):
    T, P = c['T'], c['P']
    out = [T['outN'][0], T['outP'][0], T['drvN'][0], T['drvP'][0]]
    re_ = [P['reN'][0]] + ([P['reP'][0]] if 'reP' in P else [])
    fm = [
        {"symptom": "Unit switches off at once after power-on; protection history shows I PROTECTION",
         "suspects": out + re_ + [P['rbn'][0], P['rbp'][0]],
         "why": "A shorted output or driver transistor makes the current through the 0.22 Ω emitter resistors huge; the detector " + T['det'][0] + " pulls the I node low, Q356 drives PRI high and the CPU cuts the power instantly.",
         "check": "Mains off and reservoir capacitors discharged: diode-test each output and driver transistor in circuit (C-E should not read near 0 Ω both ways); check each 0.22 Ω reads 0.2-0.3 Ω and the 4.7 Ω base stoppers are not open. Compare with a healthy channel.",
         "kind": "derived", "confidence": "high"},
        {"symptom": "Unit switches off after about 3 s; history shows DC PRT",
         "suspects": [T['ltpIn'][0], T['ltpFb'][0], T['vas'][0], T['casc'][0], T['ccs'][0], P['cfbdc'][0]] + ([P['rdec'][0]] if 'rdec' in P else []),
         "why": "If the input pair, VAS, its current source or the feedback capacitor fails, the output sits at a DC voltage instead of 0 V; through " + c['dcR'][0] + " this moves the PRD line out of its 0.05-0.65 V window.",
         "check": "With the relays open (they never close while DC is present) measure the output node (junction of the emitter resistors) to ground: it should be within a few tens of mV of 0 V. Then compare the printed stage voltages (e.g. differential-pair emitters +0.6 V, VAS collector rails ±1.7 V).",
         "kind": "derived", "confidence": "high"},
        {"symptom": "Idling current will not adjust, drifts, or channel runs hot",
         "suspects": [P['vr'][0], T['bias'][0], P['rbt'][0], P['rbb'][0]],
         "why": "The trimmer track wears or goes open with age; an open wiper raises the bias-network voltage and can push the output stage into heavy idle current (thermal run-away risk).",
         "check": f"Warm up 10 minutes with no signal and measure across {c['idleSpec']}: the manual's limit is 2.5-6 mV (≈ 11-27 mA). The bias network voltage (printed +1.7 V to -1.7 V across {T['bias'][0]}) should be about 3.4 V and change smoothly while turning {P['vr'][0]}. Start with the trimmer at minimum current after any repair.",
         "kind": "derived", "confidence": "high"},
        {"symptom": "Channel silent but no protection trip",
         "suspects": [c['relay'] + ' contact', P['cin'][0], 'jumper/plug between PRE OUT and MAIN IN'],
         "why": "Oxidised relay contacts (very common on 25-year-old DH24 relays) or a missing PRE OUT-MAIN IN link stop the signal although the amplifier itself is healthy.",
         "check": "Signal at the amplifier output node but not at the speaker terminal = relay contact. No signal at the input coupling capacitor = check the rear-panel PRE OUT/MAIN IN link and the muting transistors.",
         "kind": "derived", "confidence": "high"},
    ]
    return fm

# astra-B-008: resistor construction from the MAIN rows of the electrical parts list (pdfPage 68/69).
# R.CAR.FP = fire-proof carbon film (half-filled square on the sheet); R.FUS = fusible resistor. Both are safety parts.
PARTS_CLASS = {
    'R111': ('R.CAR.FP', 'HV455100', '100 Ω 1/4 W', [68, 1284, 1470, 908, 36]),
    'R382': ('R.FUS', 'VK188700', '560 Ω 1/4 W', [68, 1282, 2720, 907, 35]),
    'R383': ('R.CAR.FP', 'HV454470', '47 Ω 1/4 W', [68, 1281, 2770, 907, 36]),
    'R384': ('R.CAR.FP', 'HV454470', '47 Ω 1/4 W', [68, 1281, 2820, 907, 36]),
    'R439': ('R.FUS', 'VK188700', '560 Ω 1/4 W', [69, 162, 1575, 908, 36]),
    'R440': ('R.CAR.FP', 'HV454470', '47 Ω 1/4 W', [69, 162, 1625, 908, 36]),
    'R441': ('R.FUS', 'VK189100', '1.2 kΩ 1/4 W', [69, 162, 1675, 908, 36]),
    'R480': ('R.CAR.FP', 'HV455680', '680 Ω 1/4 W', [69, 162, 2574, 909, 36]),
    'R481': ('R.CAR.FP', 'HV454470', '47 Ω 1/4 W', [69, 162, 2624, 908, 36]),
    'R482': ('R.FUS', 'VK188000', '150 Ω 1/4 W', [69, 162, 2674, 909, 37]),
}
PARTS_CLASS_NAME = {'R.CAR.FP': 'fire-proof carbon film resistor', 'R.FUS': 'fusible resistor'}

def part_class(ref):
    row = PARTS_CLASS.get(ref)
    if not row:
        return {}
    t, pn, rating, (pg, x, y, w, h) = row
    return {"partsListType": t, "construction": PARTS_CLASS_NAME[t], "partNo": pn, "rating": rating, "safety": True,
            "partsListSrc": {"pdfPage": pg, "bbox": [x, y, w, h]}}

def kc(role, ent, istr):
    ref, typ, at = ent
    d = {"ref": ref, ("type" if istr else "value"): typ, "role": (TROLE if istr else PROLE).get(role, role)}
    d.update(part_class(ref))
    d["at"] = snap(*at) if istr else [int(at[0]), int(at[1])]
    if not istr and typ.startswith('s') and typ[1:].isdigit():
        d["value"] = "see market table row " + typ[1:]
        d["marketRow"] = int(typ[1:])
    return d

regions = []
transistors = []
trimmers = []
idling = []
for k in ORDER:
    c = CH[k]
    keys = [kc(r, e, True) for r, e in c['T'].items()] + [kc(r, e, False) for r, e in c['P'].items()]
    volts = []
    for (w, v, at) in c['V']:
        vv = {"where": w, "value": v, "unit": "V", "at": [int(at[0]), int(at[1])]}
        if c.get('Vnotes', {}).get(w):
            vv["note"] = c['Vnotes'][w]; vv["uncertain"] = True
        volts.append(vv)
    vr = c['P']['vr']
    adj = [{"ref": vr[0], "value": "B330 (330 Ω)", "purpose": "idling current (" + c['channel'] + ")", "caption": c['caption'],
            "captionAt": c['captionAt'], "at": [int(vr[2][0]), int(vr[2][1])]}]
    reg = {
        "id": c['id'], "name": c['name'], "printedLabel": c['caption'] + " (trimmer caption); the whole amplifier area is headed 'MAIN/CENTER/REAR POWER AMP'",
        "bbox": [c['bbox'][0], c['bbox'][1], 5985 - c['bbox'][0], c['bbox'][3]], "board": "MAIN (1)", "category": "power-amp", "channel": c['channel'],
        "beginner": chan_beg(k, c), "technician": chan_tech(k, c),
        "keyComponents": keys,
        "signalsIn": [{"name": "line-level audio", "from": c['inJack']}],
        "signalsOut": [{"name": "speaker output", "to": f"{c['relay']} contact -> {c['outWire']} -> {c['outTo']}"},
                       {"name": "over-current flag (through " + c['P']['rdO'][0] + " 100 kΩ)", "to": "protection-current-combiner"},
                       {"name": "output DC sample (through " + c['dcR'][0] + " " + c['dcR'][1] + "Ω)", "to": "relay-contacts-dc-detect"}],
        "supplies": ["+B1 (+47.7 V)", "-B1 (-47.6 V)"],
        "voltages": volts, "adjustments": adj,
        "idlingCurrentTestPoint": {"refs": [c['P']['reN'][0]] + ([c['P']['reP'][0]] if 'reP' in c['P'] else []),
                                   "measure": c['idleSpec'], "rating": "2.5 mV ~ 6 mV (pdfPage 10)", "adjust": vr[0],
                                   "at": [int(c['P']['reN'][2][0]), int(c['P']['reN'][2][1])]},
        "failureModes": chan_fail(k, c),
        "src": src([c['bbox'][0], c['bbox'][1], 5985 - c['bbox'][0], c['bbox'][3]])}
    if k == 'center':
        reg["idlingCurrentTestPoint"]["erratum"] = "The adjustment table on pdfPage 10 prints 'R455' for CENTER; the drawing on pdfPage 10, this schematic and the parts list give R445 (dual 0.22 Ω 5 W). R455 on this sheet is a 4.7 kΩ resistor in the MAIN R over-current detector - measuring there gives a meaningless reading."
    if k == 'rear-l':
        reg["idlingCurrentTestPoint"]["erratum"] = "The adjustment table on pdfPage 10 prints 'R551' for REAR L; the drawing on pdfPage 10, this schematic and the parts list give R511 (dual 0.22 Ω 5 W). R551 on this sheet is a 2.2 Ω RF-filter resistor on the MAIN (2) speaker-terminal board."
    regions.append(reg)
    for r, (ref, typ, at) in c['T'].items():
        base = typ.split('(')[0]
        fl, pol = full(base)
        t = {"ref": ref, "type": typ, "fullType": fl, "polarity": pol, "role": TROLE[r], "at": snap(*at), "region": c['id']}
        if r in ('outN', 'outP', 'drvN', 'drvP'): t["safety"] = True
        if r == 'det': t["alternate"] = "MARK 7: C2240(GR/BL), C2909(S/T)"
        transistors.append(t)
    trimmers.append({"ref": vr[0], "value": "B330", "type": "semi-variable resistor (330 Ω, linear)", "purpose": "IDLING CURRENT ADJ. (" + c['channel'] + ")",
                     "at": [int(vr[2][0]), int(vr[2][1])], "region": c['id'], "partsList": "VJ692700 VR.TRIM B330Ω (pdfPage 69)"})
    idling.append({"channel": c['channel'], "trimmer": vr[0], "testResistors": [c['P']['reN'][0]] + ([c['P']['reP'][0]] if 'reP' in c['P'] else []),
                   "measure": c['idleSpec'], "printedInTable": {"main-l": "R333, or R394", "main-r": "R334, or R393", "center": "R455 (sic, = R445)", "rear-l": "R551 (sic, = R511)", "rear-r": "R517"}[k],
                   "at": [int(c['P']['reN'][2][0]), int(c['P']['reN'][2][1])], "region": c['id']})

# ---------------------------------------------------------------- other regions
def K(ref, typ, role, at, **kw):
    d = {"ref": ref, "type": typ, "role": role, "at": [int(at[0]), int(at[1])]}
    d.update(part_class(ref)); d.update(kw); return d
def V(where, val, at, **kw):
    d = {"where": where, "value": val, "unit": "V", "at": [int(at[0]), int(at[1])]}; d.update(kw); return d

CB305_PINS = [(1, '+5M', 1962), (2, 'PRD', 1996), (3, 'P/N', 2031), (4, 'SRY', 2065), (5, '/FMT', 2100), (6, 'PRI', 2134), (7, 'MLV', 2169), (8, 'E', 2203), (9, 'E', 2238), (10, 'E', 2272), (11, 'E', 2307), (12, 'RR', 2341), (13, 'RL', 2376), (14, 'FR', 2410), (15, 'FL', 2445), (16, 'SWR', 2479), (17, 'SWM', 2514), (18, 'SWL', 2548), (19, 'C', 2583), (20, 'R', 2617), (21, 'L', 2652)]  # astra-B-003: MAIN-end numbering (+5M = 1), = 22 - FUNCTION CB1 pin
CB305_MEAN = {'+5M': '+5 V logic supply from FUNCTION (feeds the muting driver Q367 and the PRD clamp network)',
              'PRD': 'power-amplifier output DC detect -> main CPU IC1 pin 31 (A/D); 100 kΩ pull-up R10 to +5M on FUNCTION',
              'P/N': 'PAL/NTSC setting -> CPU pin 64 (RP/N), set by SW301 (R/T models) or jumper J776 (J/U/C models)',
              'SRY': 'speaker-relay command from CPU pin 68 (4.8 V = relays on)',
              '/FMT': 'full mute from CPU pin 66 (low = mute)',
              'PRI': 'power-amplifier over-current detect -> CPU pin 65 (0 V normal, high = trip)',
              'MLV': 'main level 0 / -10 dB control (from Q6/Q7 on FUNCTION, driven by CPU pin 67)',
              'E': 'signal ground', 'L': 'MAIN L line signal', 'R': 'MAIN R line signal', 'C': 'CENTER line signal', 'SWL': 'subwoofer L', 'SWM': 'subwoofer mono',
              'SWR': 'subwoofer R', 'FL': 'front effect L', 'FR': 'front effect R', 'RL': 'rear L', 'RR': 'rear R'}

LINK_PINS = ['FL', 'G', 'FR', 'G', 'C', 'G', 'RR', 'G', 'RL', 'G', '-B2', 'SPR', 'PRD']
LINK_Y = [2968, 3003, 3037, 3072, 3107, 3141, 3176, 3211, 3245, 3280, 3302, 3336, 3371]

others = []
others.append({
    "id": "function-connector-cb305", "name": "Connector CB305 from FUNCTION (1)", "printedLabel": "CB305 / FE-BT",
    "bbox": [465, 1925, 120, 775], "board": "MAIN (1)", "category": "connector-field",
    "beginner": "A 21-wire flat cable from the FUNCTION board (where the main microprocessor lives) plugs in here. It brings the ten line-level music signals in, and carries the control and alarm wires between the microprocessor and this board: mute, speaker relays, main level, and the two alarm lines PRD (DC on a speaker output) and PRI (too much current). A loose or cracked cable here can cause false protection trips or dead channels.",
    "technician": "CB305 (21-pin, cable 'FE-BT') mates with CB1 on FUNCTION (pdfPage 57, 'CB1 #1 52045 / MAIN(1) P-E73/J71 [A-4]'). Pin numbers are not printed at CB305 itself. The numbered cable-end drawing of #1 on the FUNCTION sheet (pdfPage 57) numbers the two ends in opposite directions: FUNCTION CB1 has L = 1 ... +5M = 21, while the MAIN end has +5M = 1 (the double-circle contact on this sheet) ... L = 21. MAIN CB305 pin n therefore meets FUNCTION CB1 pin 22-n: PRD 2 -> CB1 20 -> CPU pin 31; P/N 3 -> CB1 19; SRY 4 -> CB1 18; /FMT 5 -> CB1 17; PRI 6 -> CB1 16 -> CPU pin 65; MLV 7 -> CB1 15. Match by signal name when probing either end. Control lines branch off immediately: P/N to SW301/J776, PRD to the clamp D321-D323/C385 and down to the DC bus, SRY down to the MAIN (4) link (SPR) and back to Q361, /FMT to R491/Q336, PRI up to the Q356 collector via R464, MLV to Q348/Q365.",
    "keyComponents": [K('CB305', '21-pin connector', 'from FUNCTION (1) CB1', [519, 2300])],
    "signalsIn": [{"name": "L, R, C, SWL, SWM, SWR, FL, FR, RL, RR", "from": "FUNCTION CB1 (pdfPage 57)"}, {"name": "SRY, /FMT, MLV, P/N(sense), +5M", "from": "FUNCTION CB1"}],
    "signalsOut": [{"name": "PRD, PRI", "to": "FUNCTION CB1 pins 20/16 -> main CPU IC1 pins 31/65"}],
    "supplies": ["+5M"],
    "failureModes": [{"symptom": "Random protection trips (DC PRT or I PROTECTION) or several channels dead at once", "suspects": ["CB305", "FE-BT cable", "CB1 on FUNCTION"],
                      "why": "PRD has a 100 kΩ pull-up on FUNCTION: if the PRD wire opens, PRD rises toward +5 V and the CPU sees 'DC'. The manual itself warns the cause may be 'the connector which has come off' (pdfPage 11).",
                      "check": "Measure PRD at CB305 (0.4 V) and at the CPU pin 31 on FUNCTION; they must be equal. Reseat both ends with mains off.", "kind": "derived", "confidence": "high"}],
    "src": src([465, 1925, 120, 775])})

others.append({
    "id": "speaker-relay-drive", "name": "Speaker relay driver", "printedLabel": "SPEAKER RELAY / SP RELAY",
    "bbox": [1170, 1020, 960, 740], "board": "MAIN (1)", "category": "relay",
    "beginner": "The loudspeakers are only connected once the microprocessor is satisfied that every amplifier is healthy. It then raises the SRY wire; a small transistor passes this on to two switching transistors, which energise the coils of the four speaker relays. When there is a fault, or at switch-off, SRY drops and the relays let go within milliseconds, so a damaged amplifier never sends DC into your speakers. Failing signs: no sound from some or all speakers although the display works, or clicking/crackling as the relays work.",
    "technician": "SRY (CPU pin 68, 4.8 V when on) leaves CB305, goes through the MAIN (4) link (CB307 'SPR' -> CB308 'SPR') and drives the base of Q361 (2SC1740S, 4.8 V). Q361 is an emitter follower (emitter 4.1 V; collector to the SP RELAY rail through R461 22 kΩ) feeding the bases of the digital transistors Q362 and Q363 (DTC143XS, 4.7 kΩ/10 kΩ built in; base 4.1 V, collector 0.1 V, emitter 0 V). Q362 sinks coil group 1 (two coils in parallel, fed from SP RELAY through R558, D311 1SS133 flyback); Q363 sinks coil group 2 (R559, D312). Coil top 21.1 V, bottom 0.1 V. R558/R559 are market dependent (row 11: 180 Ω 1 W for J, 220 Ω 1 W others). The SP RELAY rail is the +B2 (+27.2 V) supply (derived from the rail labels; medium confidence). Dashed links show the coil-to-contact assignment: from the drawing, group 1 = RY301 (MAIN L/R) + RY302 (CENTER), group 2 = RY303 (FRONT L/R) + RY304 (REAR L/R).",
    "keyComponents": [K('Q361', 'C1740S(R/S)', 'emitter-follower buffer for SRY', snap(1215, 1230), alternate="MARK 8: C1740S(R/S), C2603(E/F), C3311A(Q/R/S)"),
                      K('R461', '22K', 'Q361 collector resistor from SP RELAY rail', [1230, 1135]),
                      K('Q362', 'DTC143XS', 'relay coil switch, group 1 (RY301, RY302)', snap(1399, 1641)),
                      K('Q363', 'DTC143XS', 'relay coil switch, group 2 (RY303, RY304)', snap(1687, 1548)),
                      K('R558', 's11', 'series resistor, coil group 1 (market row 11)', [1408, 1140]),
                      K('R559', 's11', 'series resistor, coil group 2 (market row 11)', [1694, 1140]),
                      K('D311', '1SS133', 'flyback diode, coil group 1', [1491, 1251]),
                      K('D312', '1SS133', 'flyback diode, coil group 2', [1761, 1251]),
                      K('RY301', 'DH24D2-OT(M)MG coil', 'relay coil (MAIN L/R)', [1326, 1251], uncertain=True, note="coil-to-relay assignment read from the dashed link lines; medium confidence"),
                      K('RY302', 'DH24D2-OT(M)MG coil', 'relay coil (CENTER)', [1416, 1251], uncertain=True),
                      K('RY303', 'DH24D2-OT(M) coil', 'relay coil (FRONT L/R)', [1602, 1251], uncertain=True),
                      K('RY304', 'DH24D2-OT(M)MG coil', 'relay coil (REAR L/R)', [1703, 1251], uncertain=True)],
    "signalsIn": [{"name": "SRY", "from": "CB305 pin 4 via main4-link (SPR)"}, {"name": "SP RELAY supply", "from": "+B2 rail"}],
    "signalsOut": [{"name": "relay contacts", "to": "relay-contacts-dc-detect"}],
    "supplies": ["SP RELAY (+B2, about +27 V)"],
    "voltages": [V('Q361 base (SRY)', '4.8', [1180, 1253]), V('Q361 emitter', '4.1', [1252, 1265]), V('Q361 collector', '4.1', [1248, 1197], note="printed 4.1 at the collector side as well; reads like the emitter value (sic?)", uncertain=True),
                 V('coil group 1 top (after R558)', '21.1', [1438, 1180]), V('coil group 1 bottom / Q362 collector', '0.1', [1438, 1325]),
                 V('coil group 2 top (after R559)', '21.1', [1726, 1180]), V('coil group 2 bottom', '0.1', [1726, 1330]),
                 V('Q362 base', '4.1', [1283, 1628]), V('Q362 collector', '0.1', [1437, 1593]), V('Q362 emitter', '0', [1430, 1723]),
                 V('Q363 base', '4.1', [1555, 1535]), V('Q363 collector', '0.1', [1720, 1500]), V('Q363 emitter', '0', [1717, 1628])],
    "failureModes": [{"symptom": "Display normal, power stays on, but no sound from any speaker (or only one group)", "suspects": ["Q361", "Q362", "Q363", "R558", "R559", "RY301-RY304"],
                      "why": "If the coil voltage never appears the relays stay open; R558/R559 run warm for decades and can go open.",
                      "check": "With SRY at 4.8 V, coil tops should read about 21 V and coil bottoms about 0.1 V. 21 V at both ends = Q362/Q363 not switching; 0 V at the top = R558/R559 open or SP RELAY rail missing.", "kind": "derived", "confidence": "high"},
                     {"symptom": "Crackling or a channel dropping in and out", "suspects": ["RY301", "RY302", "RY303", "RY304"],
                      "why": "Silver-alloy contacts oxidise at the low currents of quiet listening.", "check": "Replace the relay (DH24D2-OT/M, or DH24D2-OT/M2 for RY303 per the parts list); cleaning is only temporary.", "kind": "derived", "confidence": "high"}],
    "src": src([1170, 1020, 960, 740])})

others.append({
    "id": "muting-control", "name": "Muting control driver and -15 V mute bias", "printedLabel": "MUTING CONTROL / MUTING",
    "bbox": [1320, 1760, 420, 360], "bboxExtra": [1520, 2700, 280, 260], "bboxNote": "The -15 V mute-bias parts (R536, D320, C425, R340) are drawn lower down, inside bboxExtra.", "board": "MAIN (1)", "category": "muting",
    "beginner": "When the microprocessor wants silence (at switch-on, switch-off and while changing inputs or programs) it pulls the /FMT wire low. These transistors then swing the shared 'mute line' from about -14 V to about +5 V, which turns on the twelve small muting transistors in the signal paths and shorts the music to ground before it reaches the power amplifiers and the PRE OUT sockets. A fault here gives either no sound at all (stuck muted) or loud thumps at switch-on/off (never muted).",
    "technician": "/FMT (CPU pin 66) -> R491 10 kΩ -> base of Q336 (A933S PNP, 4.8 V when not muting); Q336's emitter drives the base of Q367 (A933S, emitter on +5M 4.9 V, base 4.4 V). Q367's collector (-14.2 V when off) feeds the mute line through R493 100 Ω (C397 2.2 µF). The mute line is held at about -14.3 V by R494 100 kΩ from the -15 V bias node: R536 4.7 kΩ from -15 V into zener D320 (MTZJ15B) with C425 47 µF. R340 100 kΩ pulls the MLV line toward the same node. Mute line -14.2 V = shunt transistors off (signal passes); /FMT low -> Q336, Q367 on -> mute line ≈ +4.5 V -> all 2SD1915F shunts on. C399 2200 µF on +5M keeps the mute applied briefly after mains loss.",
    "keyComponents": [K('Q336', 'A933S(Q/R)', 'mute driver input (from /FMT)', snap(1447, 1914), alternate="MARK 6: A933S(Q/R), A1115(E/F), A1309A(Q/R/S)"),
                      K('Q367', 'A933S(Q/R)', 'mute driver output to the mute line', snap(1529, 1834), alternate="MARK 6"),
                      K('R491', '10K', 'base resistor from /FMT', [1368, 1925]), K('R493', '100', 'series resistor to the mute line', [1610, 1957]),
                      K('C397', '2.2/50', 'mute-line capacitor', [1671, 1885]), K('C399', '2200/6.3', '+5M reservoir', [1268, 1919]),
                      K('R494', '100K', 'mute-line pull-down to -14.3 V', [1672, 2085]), K('D320', 'MTZJ15B', '15 V zener: -15 V bias reference', [1730, 2780]),
                      K('C425', '47/25', 'bias filter', [1720, 2860]), K('R536', '4.7K', 'feed from -15V', [1715, 2930]), K('R340', '100K', 'MLV line pull-down', [1600, 2775]),
                      K('G301', 'TP', 'ground test point', [1404, 2088])],
    "signalsIn": [{"name": "/FMT", "from": "CB305 pin 5"}, {"name": "+5M", "from": "CB305 pin 1"}, {"name": "-15V", "from": "-B2 side (label '-15V' at R536)"}],
    "signalsOut": [{"name": "mute line (bases of the 2SD1915F shunts via 10 kΩ)", "to": "main-line-muting, sub-center-muting, front-rear-muting"}],
    "supplies": ["+5M", "-15V"],
    "voltages": [V('Q367 emitter', '4.9', [1555, 1775]), V('Q367 base', '4.4', [1478, 1825]), V('Q367 collector / mute line', '-14.2', [1580, 1862]),
                 V('Q336 base', '4.8', [1420, 1925]), V('Q336 collector side', '-14.2', [1500, 1945]),
                 V('D320 anode / -15 V bias node', '-14.3', [1670, 2745], note="minus sign not clearly printed; negative by circuit", uncertain=True), V('D320 cathode', '0', [1770, 2760])],
    "failureModes": [{"symptom": "No sound on any output including PRE OUT, relays click on normally", "suspects": ["Q367", "Q336", "D320", "R536", "R494"],
                      "why": "If the mute line does not reach about -14 V the shunt transistors stay on.", "check": "Mute line should read -14.2 V when playing; +4 to +5 V while muted. Check -14.3 V at D320.", "kind": "derived", "confidence": "high"},
                     {"symptom": "Loud thump at switch-on or input change", "suspects": ["Q336", "Q367", "C397", "C399"],
                      "why": "Mute line never goes positive, so transients pass.", "check": "Watch the mute line while switching inputs: it should jump to about +4.5 V briefly.", "kind": "derived", "confidence": "medium"}],
    "src": src([1320, 1760, 420, 360])})

others.append({
    "id": "prd-dc-detect-clamp", "name": "PRD (DC detect) clamp and filter", "printedLabel": None,
    "bbox": [1080, 1720, 190, 240], "board": "MAIN (1)", "category": "protection",
    "beginner": "This little group sits on the 'DC alarm' wire (PRD) on its way to the microprocessor. A big capacitor smooths out the music so that only a steady (DC) voltage moves the alarm, and three diodes stop the wire from going so far up or down that it could damage the microprocessor input.",
    "technician": "PRD node (0.4 V printed) = sum of all amplifier outputs through 47-82 kΩ resistors (R486, R466, R465, R531, R532, R533, R534) loaded by the 100 kΩ pull-up R10 to +5M on FUNCTION: with all outputs at 0 V the seven resistors in parallel (≈8.8 kΩ) divide 5 V to ≈0.4 V, matching the printed value. C385 100 µF/6.3 V averages out the audio. D321+D322 (1SS133 in series) clamp positive excursions at ≈1.2 V; D323 (RB441Q-40 Schottky) clamps negative excursions at ≈-0.3 V. CPU window 0.05-0.65 V (DIAG 1-13 %): positive DC on any output raises PRD above 0.65 V, negative DC pulls it below 0.05 V -> DC PRT after about 3 s.",
    "keyComponents": [K('D321', '1SS133', 'positive clamp (with D322)', [1126, 1751], alternate="MARK 1: 1SS133, HSS104TD"), K('D322', '1SS133', 'positive clamp', [1165, 1751], alternate="MARK 1"),
                      K('D323', 'RB441Q-40', 'negative clamp (Schottky)', [1128, 1854]), K('C385', '100/6.3', 'audio filter on PRD', [1126, 1926])],
    "signalsIn": [{"name": "DC bus (all amplifier outputs via 47-82 kΩ)", "from": "relay-contacts-dc-detect"}],
    "signalsOut": [{"name": "PRD", "to": "CB305 pin 2 -> FUNCTION CB1 pin 20 -> CPU pin 31"}],
    "voltages": [V('PRD node (D321 anode)', '0.4', [1100, 1740]), V('D321/D323 node', '0.4', [1100, 1840]), V('D322 cathode / D323 anode (ground)', '0', [1210, 1745])],
    "failureModes": [{"symptom": "DC PRT with all outputs at 0 V", "suspects": ["C385", "D321", "D322", "D323", "CB305 PRD wire"],
                      "why": "A leaky C385 or shorted D323 pulls PRD below 0.05 V; an open wire lets the 100 kΩ pull-up raise it.", "check": "With the unit running, PRD should read 0.4 V at the common node (C385 / D321 anode) and at CPU pin 31 on FUNCTION. Measure the amplifier-side end of each of the seven intact sense resistors (R486, R466, R465, R531-R534): each output should sit at 0 V; a channel with DC on its output shows here. Do not lift a sense resistor and run the unit: these resistors sample the outputs ahead of the speaker relays, so lifting one hides that channel's DC fault from PRD. If a part has to be lifted to measure it, do it with the unit switched off, unplugged and the supply capacitors discharged, and refit it before switching on again.", "kind": "derived", "confidence": "high"}],
    "src": src([1080, 1720, 190, 240])})

others.append({
    "id": "pal-ntsc-select", "name": "PAL/NTSC selection", "printedLabel": "PAL/NTSC",
    "bbox": [585, 1650, 330, 300], "board": "MAIN (1)", "category": "other",
    "beginner": "Tells the microprocessor whether the on-screen display should use the PAL or NTSC TV standard. General (R) and China (T) models have a small switch SW301; Japanese and North-American units have a fixed wire link J776 set to NTSC.",
    "technician": "P/N (CB305 pin 3 -> FUNCTION CB1 pin 19 -> CPU pin 64 RP/N, 100 kΩ pull-up on FUNCTION) is grounded through SW301 (NTSC position, s10: fitted only for R.T) or jumper J776 'S15 NTSC' (s15: fitted for J and U.C).",
    "keyComponents": [K('SW301', 's10 (VT90390, R.T only)', 'PAL/NTSC switch', [770, 1740]), K('J776', 's15 (J, U.C only)', 'fixed NTSC link', [669, 1899])],
    "signalsOut": [{"name": "P/N", "to": "CB305 pin 3"}],
    "src": src([585, 1650, 330, 300])})

others.append({
    "id": "main-line-muting", "name": "MAIN L/R line muting and -10 dB main-level attenuator", "printedLabel": "MUTING",
    "bbox": [2300, 930, 850, 730], "board": "MAIN (1)", "category": "muting",
    "beginner": "The front-left and front-right signals from the FUNCTION board pass here on their way to the PRE OUT sockets. Two transistors short them to ground when the unit mutes. Two more transistors, controlled by the MLV wire, can turn the level down by 10 dB (the 'main level' setting in the menu).",
    "technician": "L: C301 22 µF -> R418 1 kΩ -> node -> R305 220 Ω -> PJ551 PRE OUT L. Q348 (2SD1915F) with R303 470 Ω from the R418 node to ground forms the MLV attenuator: 470/(1000+470) = -9.9 dB (base via R341 10 kΩ from MLV). Q301 (2SD1915F) shunts the R305 node (base via R307 10 kΩ from the mute line). R301 22 kΩ bleed, C305 100 pF RF. R: C302/R419/R304/Q365(MLV)/Q302(mute)/R306/R302/C306/R342/R308. Shunt bases idle at -14.2 V.",
    "keyComponents": [K('Q348', 'D1915F(S/T)', 'MLV -10 dB shunt, L', snap(2689, 1170)), K('Q301', 'D1915F(S/T)', 'mute shunt, L', snap(2908, 1170)),
                      K('Q365', 'D1915F(S/T)', 'MLV -10 dB shunt, R', snap(2689, 1485)), K('Q302', 'D1915F(S/T)', 'mute shunt, R', snap(2908, 1485)),
                      K('C301', '22/25', 'input coupling L', [2389, 1007]), K('R418', '1K', 'attenuator series resistor L', [2533, 1001]), K('R303', '470', 'attenuator shunt resistor L', [2663, 1077]),
                      K('R305', '220', 'output resistor to PRE OUT L', [2988, 995]), K('C302', '22/25', 'input coupling R', [2389, 1608]), K('R419', '1K', 'attenuator series resistor R', [2533, 1608]),
                      K('R304', '470', 'attenuator shunt resistor R', [2663, 1567]), K('R306', '220', 'output resistor to PRE OUT R', [2990, 1602])],
    "signalsIn": [{"name": "L, R", "from": "CB305 pins 21, 20"}, {"name": "MLV", "from": "CB305 pin 7"}, {"name": "mute line", "from": "muting-control"}],
    "signalsOut": [{"name": "PRE OUT L/R", "to": "preout-mainin-jacks (PJ551)"}],
    "voltages": [V('Q348 base', '-14.2', [2790, 1140]), V('Q301 base', '-14.2', [3000, 1140]), V('Q365 base', '-14.2', [2790, 1450]), V('Q302 base', '-14.2', [3000, 1450]),
                 V('Q348/Q301/Q365/Q302 emitters and collectors', '0', [2680, 1130])],
    "failureModes": [{"symptom": "Front L or R permanently 10 dB quieter", "suspects": ["Q348", "Q365", "R340"], "why": "MLV shunt stuck on.", "check": "Base should be -14.2 V with main level at 0 dB.", "kind": "derived", "confidence": "medium"}],
    "src": src([2300, 930, 850, 730])})

others.append({
    "id": "sub-center-muting", "name": "Subwoofer and center line muting", "printedLabel": "CENTER",
    "bbox": [2300, 1720, 850, 1000], "board": "MAIN (1)", "category": "muting",
    "beginner": "The same muting arrangement for the three subwoofer outputs (left, mono, right) and the center channel on their way to the PRE OUT sockets.",
    "technician": "Each row: C 10 µF -> R 1 kΩ -> node with 22 kΩ bleed and 470 pF RF capacitor -> 2SD1915F shunt (base 10 kΩ from mute line, -14.2 V) -> R 220 Ω -> jack. SWL: C463/R540/R542/C462/Q368/R538/R539 -> PJ554 SWL. SWR: C317/R330/R329/C318/Q308/R331/R332 -> PJ554 SWR. SW MONO: C319/R339/R336/C320/Q309/R337/R338 -> PJ554 SW MONO. CENTER: C315/R326/R325/C316/Q307/R327/R328 -> PJ552 PRE OUT C (two parallel PRE OUT C jacks).",
    "keyComponents": [K('Q368', 'D1915F(S/T)', 'mute shunt SWL', snap(2862, 1823)), K('Q308', 'D1915F(S/T)', 'mute shunt SWR', snap(2862, 2010)),
                      K('Q309', 'D1915F(S/T)', 'mute shunt SW MONO', snap(2862, 2251)), K('Q307', 'D1915F(S/T)', 'mute shunt CENTER', snap(2862, 2618)),
                      K('R538', '220', 'output resistor SWL', [2990, 1765]), K('R331', '220', 'output resistor SWR', [2990, 2082]), K('R337', '220', 'output resistor SW MONO', [2990, 2158]), K('R327', '220', 'output resistor CENTER', [2990, 2537])],
    "signalsIn": [{"name": "SWL, SWR, SWM, C", "from": "CB305 pins 18, 16, 17, 19"}, {"name": "mute line", "from": "muting-control"}],
    "signalsOut": [{"name": "PRE OUT SWL/SWR/SW MONO/C", "to": "preout-mainin-jacks (PJ554, PJ552)"}],
    "voltages": [V('Q368 base', '-14.2', [2965, 1812]), V('Q308 base', '-14.2', [2965, 2000]), V('Q309 base', '-14.2', [2965, 2240]), V('Q307 base', '-14.2', [2965, 2607])],
    "src": src([2300, 1720, 850, 1000])})

others.append({
    "id": "front-rear-muting", "name": "Front-effect and rear line muting with PRE OUT FL/FR/RL/RR jacks", "printedLabel": "FRONT (L ch) / REAR (L ch) (grey path labels)",
    "bbox": [2300, 3640, 1180, 1140], "board": "MAIN (1)", "category": "muting",
    "beginner": "The four effect channels (front-effect left/right and rear left/right) are muted the same way. Their PRE OUT sockets are 'switching' jacks: with nothing plugged in, a spring contact inside the socket passes the signal on to the internal power amplifier; plugging a cable in breaks that contact so you can use an external amplifier instead.",
    "technician": "FL: C307/R311/R309/C309/Q303/R313/R315 -> PJ555 FL; FR: C308/R312/R310/C310/Q304/R314/R316 -> PJ555 FR; RL: C311/R319/R317/C313/Q305/R321/R323 -> PJ556 RL; RR: C312/R320/R318/C314/Q306/R322/R324 -> PJ556 RR. The jack switch contacts feed: FL/FR -> W311 FLI/FRI (front-effect amplifier on VIDEO (5)); RL/RR -> MAIN (4) link pins RL/RR -> REAR L/R power amplifiers. C571/C572 (s13, A/B/G only) are RF capacitors on the FL/FR contacts.",
    "keyComponents": [K('Q303', 'D1915F(S/T)', 'mute shunt FL', snap(2947, 3793)), K('Q304', 'D1915F(S/T)', 'mute shunt FR', snap(2947, 4002)),
                      K('Q305', 'D1915F(S/T)', 'mute shunt RL', snap(2953, 4477)), K('Q306', 'D1915F(S/T)', 'mute shunt RR', snap(2953, 4650)),
                      K('PJ555', 's9', 'PRE OUT FL/FR switching jacks', [3391, 3890]), K('PJ556', 's9', 'PRE OUT RL/RR switching jacks', [3397, 4565]),
                      K('C571', 's13', 'RF capacitor FL contact', [3280, 3854]), K('C572', 's13', 'RF capacitor FR contact', [3280, 3953])],
    "signalsIn": [{"name": "FL, FR, RL, RR", "from": "CB305 pins 15, 14, 13, 12"}, {"name": "mute line", "from": "muting-control"}],
    "signalsOut": [{"name": "FLI, FRI", "to": "front-effect-link-w311"}, {"name": "RL, RR", "to": "main4-link -> rear-l-power-amp, rear-r-power-amp"}],
    "voltages": [V('Q303 base', '-14.2', [3020, 3780]), V('Q304 base', '-14.2', [3020, 3990]), V('Q305 base', '-14.2', [3025, 4465]), V('Q306 base', '-14.2', [3025, 4637])],
    "failureModes": [{"symptom": "One rear or front-effect speaker silent, PRE OUT works", "suspects": ["PJ555", "PJ556"], "why": "The internal switch contact of the jack oxidises or bends.", "check": "Insert and remove a plug a few times; measure continuity of the switch contact with mains off.", "kind": "derived", "confidence": "high"}],
    "src": src([2300, 3640, 1180, 1140])})

others.append({
    "id": "preout-mainin-jacks", "name": "PRE OUT / MAIN IN jacks (front, subwoofer, center)", "printedLabel": "PRE OUT / MAIN IN",
    "bbox": [3340, 940, 150, 1900], "board": "MAIN (1)", "category": "connector-field",
    "beginner": "Rear-panel sockets. PRE OUT carries the processed line-level signal out; MAIN IN feeds the internal power amplifier. For MAIN L/R and CENTER the two are separate sockets that are normally joined by link plugs on the back panel - if a link plug is missing, that channel is silent.",
    "technician": "PJ551 (s8): PRE OUT L/R, MAIN IN L/R -> R345/R346 of MAIN L/R amps. PJ552 (s6): MAIN IN C -> R421 (center amp), two PRE OUT C jacks. PJ554 (s7): PRE OUT SWL, SWR, SW MONO. Grounds of all jacks join the signal-ground bus.",
    "keyComponents": [K('PJ551', 's8', 'PRE OUT L/R, MAIN IN L/R', [3410, 1300]), K('PJ554', 's7', 'PRE OUT SWL/SWR/SW MONO', [3410, 1970]), K('PJ552', 's6', 'MAIN IN C, PRE OUT C ×2', [3410, 2580])],
    "src": src([3340, 940, 150, 1900])})

others.append({
    "id": "center-input-network", "name": "Center amplifier input network", "printedLabel": None,
    "bbox": [2770, 2800, 380, 190], "board": "MAIN (1)", "category": "power-amp", "channel": "CENTER",
    "beginner": "The center amplifier's input parts are drawn here, away from the amplifier, because the signal from the MAIN IN C socket is filtered here first and then carried across to the amplifier through the small MAIN (4) link board.",
    "technician": "MAIN IN C -> R421 220 Ω -> C372 10 µF -> R423 220 Ω -> MAIN (4) link pin C -> C373 100 pF / base of Q341. C371 100 pF, R422 47 kΩ, C567 (s12) to chassis.",
    "keyComponents": [K('R421', '220', 'input series resistor', [2827, 2834]), K('C372', '10/50', 'input coupling capacitor', [2979, 2834]), K('R423', '220', 'RF stopper', [3049, 2834]),
                      K('C371', '100P/100', 'RF shunt', [2873, 2951]), K('R422', '47K', 'bleed', [2943, 2951]), K('C567', 's12', 'RF capacitor to chassis (A/B/G only)', [2792, 2951])],
    "signalsIn": [{"name": "MAIN IN C", "from": "PJ552"}], "signalsOut": [{"name": "C", "to": "main4-link -> center-power-amp"}],
    "src": src([2770, 2800, 380, 190])})

others.append({
    "id": "main4-link", "name": "MAIN (4) link board (CB306/CB307/CB308/CB312)", "printedLabel": "MAIN (4)",
    "bbox": [3160, 2880, 340, 530], "board": "MAIN (4)", "category": "connector-field",
    "beginner": "A tiny board with two 13-way connectors that bridges signals between the socket/muting area and the amplifier area: the center, rear and front-effect signals, the -B2 supply, the speaker-relay command and the DC alarm wire.",
    "technician": "Four 13-pin columns: CB307 and CB308 (type 52418) on MAIN (1), CB306 and CB312 (type 53290) on MAIN (4) (assignment derived from the bracket lines; medium confidence). Rows top to bottom (as labelled at CB307 and CB308): FL, G, FR, G, C, G, RR, G, RL, G, -B2, SPR, PRD. SPR = the SRY relay command (CB305 SRY in, Q361 base out). Pin numbers are not printed (the bold top circles mark pin 1 on CB306/CB307; the bold bottom circles on CB312/CB308).",
    "keyComponents": [K('CB307', '52418, 13-pin', 'link connector on MAIN (1), socket side', [3235, 3170]), K('CB306', '53290, 13-pin', 'link connector on MAIN (4)', [3294, 3170]),
                      K('CB312', '53290, 13-pin', 'link connector on MAIN (4)', [3352, 3170]), K('CB308', '52418, 13-pin', 'link connector on MAIN (1), amplifier side', [3410, 3170])],
    "signalsIn": [{"name": "C, RL, RR, FL, FR, SPR(SRY), PRD, -B2", "from": "socket/muting area"}],
    "signalsOut": [{"name": "C, RL, RR, SPR, PRD", "to": "amplifier area"}],
    "src": src([3160, 2880, 340, 530])})

others.append({
    "id": "protection-current-combiner", "name": "Over-current (I PROTECTION) combiner Q356", "printedLabel": "I (beside the Q356 collector)",
    "bbox": [5370, 1480, 420, 180], "board": "MAIN (1)", "category": "protection",
    "beginner": "All seven amplifiers' current watchdogs are wired to one shared alarm wire here. Normally it sits close to the +48 V supply. If any watchdog sees too much current it pulls the wire down; transistor Q356 then switches on and sends a 'high' signal on the PRI wire to the microprocessor, which cuts the power instantly and shows 'I PROTECTION' in its history.",
    "technician": "I node (≈ +47 V idle, the detector collectors are printed 47.1-47.2 V) = R451 47 kΩ and C384 3.3 µF to +B1, joined by R400 (MAIN L), R399 (MAIN R) directly, and by a bus down x≈5460 with R448 (CENTER), R507 (REAR L), R513 (REAR R) and the W311 PRI pin (front-effect amplifier on VIDEO (5)), each detector collector through 100 kΩ. Q356 (2SA970 PNP): emitter +B1 47.7 V, base 47.5 V via R502 10 kΩ from the I node; collector -> R464 47 kΩ -> PRI line (up x≈5921, along y≈605/903) -> CB305 pin 6 -> FUNCTION CB1 pin 16 -> CPU pin 65 (100 kΩ R49 to ground and 4.7 V zener D11 there). PRI 0 V = normal; a detector conducting pulls the I node down by >0.6 V across R451 -> Q356 on -> PRI high. C384 delays/filters short spikes.",
    "keyComponents": [K('Q356', 'A970(GR/BL)', 'PNP combiner driving PRI', snap(5604, 1582)), K('R451', '47K', 'I-node pull-up to +B', [5458, 1526]),
                      K('C384', '3.3/50', 'I-node filter', [5397, 1530]), K('R502', '10K', 'base resistor', [5507, 1571]), K('R464', '47K', 'collector resistor to the PRI line', [5770, 1634])],
    "signalsIn": [{"name": "detector collectors (via 100 kΩ R400, R399, R448, R507, R513)", "from": "five power-amp regions"}, {"name": "PRI from front-effect amplifier", "from": "W311 pin PRI"}],
    "signalsOut": [{"name": "PRI", "to": "CB305 pin 6 -> FUNCTION CB1 pin 16 -> CPU pin 65"}],
    "supplies": ["+B1"],
    "voltages": [V('Q356 emitter', '47.7', [5647, 1544]), V('Q356 base', '47.5', [5556, 1591])],
    "failureModes": [{"symptom": "I PROTECTION at every switch-on but no shorted output transistor", "suspects": ["Q356", "C384", "R451", "one of Q340/Q339/Q355/Q375/Q376", "front-effect amplifier on VIDEO (5)"],
                      "why": "A leaky detector transistor, a leaky C384 or a leaky Q356 holds PRI high.", "check": "Factory hint (pdfPage 11, I PROTECTION): the power turns off instantly, and the abnormal channel can be found by checking the transistor where a current is detected. The manual gives no unplug-and-measure sequence and no pass/fail voltage. Practical approach (derived): the detector collectors are printed at 47.1-47.2 V only for the normal operating state; after a trip the supply is off, so a static reading taken afterwards does not identify the channel. Monitor the detector collectors (Q340, Q339, Q355, Q375, Q376 here; Q317/Q318 on VIDEO (5)) during the event, or check the output and detector transistors out of circuit with the unit unplugged and discharged. W311 carries +B2/-B2, FLI/FRI, FL/FR and the shared PRI line for both FRONT channels: disconnecting it removes those two channels completely, so change it only with the unit switched off, unplugged and discharged, and do not condemn a transistor from a post-trip voltage alone.", "kind": "derived", "confidence": "medium"}],
    "src": src([5370, 1480, 420, 180])})

others.append({
    "id": "relay-contacts-dc-detect", "name": "Speaker relay contacts and DC-detect bus", "printedLabel": None,
    "bbox": [5990, 560, 350, 4500], "board": "MAIN (1)", "category": "relay",
    "beginner": "Each amplifier output passes a relay contact on its way to the speaker terminals. Just before the contact, a high-value resistor from each output joins a shared wire (the DC bus) that goes to the microprocessor's DC alarm input. Music averages to nothing on this wire, but a steady voltage on any output shifts it and the microprocessor switches off.",
    "technician": "Contacts (two-pole relays): RY301 = MAIN L and MAIN R, RY302 = CENTER, RY304 = REAR L and REAR R, RY303 = FRONT L/R (two contacts, front-effect outputs returning from VIDEO (5) via W311). DC resistors from each output (amplifier side of the contact) to the vertical DC bus at x≈6150-6170: R486 56 kΩ (MAIN L), R466 68 kΩ (MAIN R), R465 47 kΩ (CENTER), R531 56 kΩ (REAR L), R532 47 kΩ (REAR R), R534 82 kΩ (FL), R533 68 kΩ (FR). The bus runs up and left along the top of the sheet (label PRD) to the PRD node at CB305 and also through the MAIN (4) link (PRD row). Front-effect output Zobels C409/R535 (FR) and C410/R537 (FL), 0.047 µF + 4.7 Ω.",
    "keyComponents": [K('R486', '56K', 'DC detect MAIN L', [6065, 950]), K('R466', '68K', 'DC detect MAIN R', [6060, 1783]), K('R465', '47K', 'DC detect CENTER', [6062, 2632]),
                      K('R531', '56K', 'DC detect REAR L', [6065, 3465]), K('R532', '47K', 'DC detect REAR R', [6076, 4310]), K('R534', '82K', 'DC detect FRONT L', [6158, 4608]), K('R533', '68K', 'DC detect FRONT R', [6098, 4608]),
                      K('RY301', 'DH24D2-OT(M)MG', 'contacts MAIN L / MAIN R', [6209, 995]), K('RY302', 'DH24D2-OT(M)MG', 'contact CENTER', [6272, 2675]),
                      K('RY304', 'DH24D2-OT(M)MG', 'contacts REAR L / REAR R', [6304, 4368]), K('RY303', 'DH24D2-OT(M)', 'contacts FRONT L / FRONT R', [6304, 4940], alternate="MARK 9: DH24D2-OT(M), JR2AD-DC24V"),
                      K('C409', '0.047', 'front-effect Zobel FR', [6252, 4692]), K('R535', '4.7', 'front-effect Zobel FR', [6368, 4692]), K('C410', '0.047', 'front-effect Zobel FL', [6252, 4772]), K('R537', '4.7', 'front-effect Zobel FL', [6368, 4772])],
    "signalsIn": [{"name": "amplifier outputs", "from": "five power-amp regions and W311 FL/FR"}, {"name": "relay coil drive", "from": "speaker-relay-drive"}],
    "signalsOut": [{"name": "speaker lines", "to": "output-wiring-to-main2"}, {"name": "DC bus -> PRD", "to": "prd-dc-detect-clamp"}],
    "failureModes": [{"symptom": "DC PRT; you need to find which channel", "suspects": ["R486", "R466", "R465", "R531", "R532", "R533", "R534"],
                      "why": "The bus sums all seven outputs, so PRD alone does not say which channel.", "check": "Measure DC at the amplifier side of each relay contact (relays open): every output should be near 0 V. If all are 0 V but PRD is wrong, look at the bus resistors, C385 and the clamp diodes.", "kind": "derived", "confidence": "high"}],
    "src": src([5990, 560, 350, 4500])})

others.append({
    "id": "output-wiring-to-main2", "name": "Rail and speaker wires between MAIN (1), MAIN (2) and MAIN (3)", "printedLabel": "TO MAIN(3) P-E73/J71 C-6 / TO MAIN(2)",
    "bbox": [6480, 580, 200, 3850], "board": "MAIN (1)", "category": "connector-field",
    "beginner": "Plug-on wires: the thick supply wires from the power-supply board arrive here, and the speaker wires leave for the speaker-terminal board.",
    "technician": "Rail inputs (B side, from MAIN (3) W3xxA): W321B +B (RE), W320B -B (BE), W319B G (BL), W323B +B (RE), W301B +B (RE), W302B -B (BE), W303B G (BL) and others. Speaker outputs to MAIN (2): W326A (BE, MAIN L+), W327A (GY), W324A (RE, MAIN R+), W328A (YE, CENTER), W329A (GY), W315A (SCN350PA2: RL, G, G, RR), W314A (SCN350PA2: FL, G, G, FR). Wire colours: RE red, BE beige, BL black, GY grey, YE yellow.",
    "keyComponents": [K('W321B', '+B (RE)', 'rail in', [6578, 644]), K('W326A', 'BE', 'MAIN L + out', [6578, 990]), K('W327A', 'GY', 'speaker return', [6578, 1071]), K('W319B', 'G (BL)', 'ground', [6578, 1175]),
                      K('W320B', '-B (BE)', 'rail in', [6578, 1422]), K('W323B', '+B (RE)', 'rail in', [6578, 1485]), K('W301B', '+B (RE)', 'rail in', [6592, 3165]), K('W302B', '-B (BE)', 'rail in', [6592, 3270]),
                      K('W303B', 'G (BL)', 'ground', [6592, 3405]), K('W315A', 'SCN350PA2', 'REAR L/R to MAIN (2)', [6592, 3905]), K('W314A', 'SCN350PA2', 'FRONT L/R to MAIN (2)', [6592, 4327])],
    "src": src([6480, 580, 200, 3850])})

others.append({
    "id": "front-effect-link-w311", "name": "W311 link to the front-effect amplifier (VIDEO (5))", "printedLabel": "W311",
    "bbox": [3120, 5030, 420, 90], "board": "MAIN (1)", "category": "connector-field",
    "beginner": "The front-effect (presence) amplifiers are not on this board: they sit on the VIDEO (5) board. This 9-wire lead sends them their input signals and ±27 V supply, brings their outputs back to relay RY303, and carries their current alarm back to the shared I PROTECTION line.",
    "technician": "W311 XH180PA2, 9 pins, left to right as drawn: FRI, G, FLI, G2, PRI, -B2, +B2, FR, FL; pin 1 is FL at the right end (bold, '1' printed beneath). FLI/FRI come from the PJ555 switch contacts; FL/FR return to RY303; PRI joins the I node of Q356; ±B2 = ±27.2 V from MAIN (3) W313A.",
    "keyComponents": [K('W311', 'XH180PA2, 9-pin', 'link to VIDEO (5) front amplifier', [3283, 5063])],
    "signalsOut": [{"name": "FLI, FRI, ±B2", "to": "VIDEO (5) front-effect amplifier"}], "signalsIn": [{"name": "FL, FR, PRI", "from": "VIDEO (5)"}],
    "src": src([3120, 5030, 420, 90])})

others.append({
    "id": "main-supply-b1", "name": "Main power supply ±B1 (power amplifier rails)", "printedLabel": "POWER SUPPLY",
    "bbox": [480, 3110, 1010, 500], "board": "MAIN (3)", "category": "power-supply",
    "beginner": "The big transformer's high-current winding (about 74 V AC end to end, centre-tapped) is turned into DC by the bridge rectifier D101 and stored in two huge 27000 µF capacitors: about +48 V and -48 V for the five power amplifiers. DANGER: these capacitors hold a lethal-energy charge (almost 100 V between the rails) long after the plug is pulled; discharge them through a resistor before working.",
    "technician": "CB101 (7.5L, RE-BL-RE): AC 74.4 V between the RE leads, BL = centre tap to ground (R101 4.7 Ω to chassis). D101 D15XB20 (parts list: RBV1306 for U/C) with C101-C103 0.1 µF snubbers; C111/C112 27000 µF 71 V; +47.7 V / -47.6 V printed. Distributed by W320A/W322A/W302A (-B1, BE), W321A/W323A/W301A (+B1, RE), W318A/W319A/W303A (G, BL) to MAIN (1).",
    "keyComponents": [K('CB101', '7.5L 3-pin', 'transformer winding RE-BL-RE', [526, 3255]), K('D101', 'D15XB20', 'bridge rectifier (safety part)', [1089, 3226], safety=True, note="parts list: D15XB20 for R/T/A/B/G, RBV1306 for U/C"),
                      K('C111', '27000/71', '+B1 reservoir', [1206, 3287]), K('C112', '27000/71', '-B1 reservoir', [1206, 3356]), K('R101', '4.7', 'ground to chassis link', [734, 3410]),
                      K('C101', '0.1/100', 'rectifier snubber', [734, 3307]), K('C102', '0.1/100', 'rectifier snubber', [880, 3195]), K('C103', '0.1/100', 'rectifier snubber', [880, 3307])],
    "signalsOut": [{"name": "+B1, -B1, G", "to": "output-wiring-to-main2 (W3xxB on MAIN (1))"}],
    "voltages": [V('AC across CB101 RE-RE', 'AC 74.4', [757, 3213]), V('+B1', '47.7', [1225, 3238]), V('-B1 (at D101)', '-47.6', [991, 3211])],
    "failureModes": [{"symptom": "Hum, early clipping or protection trips under load", "suspects": ["C111", "C112"], "why": "Ageing electrolytics lose capacity; ripple rises.", "check": "Measure ripple on ±B1 at volume; compare capacitance out of circuit.", "kind": "derived", "confidence": "medium"},
                     {"symptom": "Mains fuse blows instantly", "suspects": ["D101", "output transistors"], "why": "A shorted bridge diode or a shorted output pair on either rail.", "check": "Diode-test D101 out of circuit; check ±B1 to ground resistance with the amplifier wires unplugged.", "kind": "derived", "confidence": "high"}],
    "src": src([480, 3110, 1010, 500])})

others.append({
    "id": "supply-b2", "name": "Secondary supply ±B2 (relays, fan, mute bias, front-effect amplifier) and PRV1 sense", "printedLabel": None,
    "bbox": [480, 3620, 1010, 380], "board": "MAIN (3)", "category": "power-supply",
    "beginner": "A second pair of taps on the same transformer winding (about 43 V AC between them) is fused, rectified by D102 and smoothed to about +27 V and -27 V. This runs the speaker relays, the fan, the -15 V muting supply and the front-effect amplifier. Two resistors also average the two fused leads so the microprocessor can notice if one of the fuses has blown.",
    "technician": "CB104 (7.5L, VI-VI) AC 42.7 V -> F101/F102 (s4: 4A 125V for J/U.C, T4.0AL250 for others) via CB102/CB103 and CB105/CB106 -> D102 D3SBA20 (4 A 200 V) with C104/C105/C106 0.1 µF -> C113/C114 4700 µF 45 V -> +27.2 V / -27.3 V on W313A (+B2, -B2, G; SCN500PA2). CB104 carries only the two VI taps. The VIDEO-sheet transformer drawing (pdfPage 60) shows them on the same tapped winding as BL and the outer RE/BE (B1) taps; BL enters on CB101 and is the real centre tap, the common (G) for both the B1 and the B2 capacitor pairs. R102/R103 56 kΩ from the two fused VI legs form an electrical averaging node (a sensing point, not a winding tap) which feeds the PRV1 sense line (with VP through R115 47 kΩ, see vp-regulator); if one fuse opens the mid-point shifts and the CPU (PRV, 0.15-1.0 V window) reports PS PRT (derived; medium confidence). R104 4.7 Ω links this ground to chassis.",
    "keyComponents": [K('CB104', '7.5L 2-pin', 'transformer winding VI-VI', [526, 3780]), K('F101', 's4', 'fuse, leg 1 (safety part)', [642, 3671], safety=True), K('F102', 's4', 'fuse, leg 2 (safety part)', [642, 3899], safety=True),
                      K('D102', 'D3SBA20', 'bridge rectifier (safety part)', [1091, 3780], safety=True), K('C113', '4700/45', '+B2 reservoir', [1218, 3820]), K('C114', '4700/45', '-B2 reservoir', [1218, 3893]),
                      K('R102', '56K', 'PRV1 sense divider', [826, 3725]), K('R103', '56K', 'PRV1 sense divider', [826, 3847]), K('R104', '4.7', 'ground to chassis link', [746, 3932]),
                      K('W313A', 'SCN500PA2', '+B2/-B2/G out', [1398, 3824])],
    "signalsOut": [{"name": "+B2, -B2", "to": "MAIN (1) (relays, mute bias, W311)"}, {"name": "R102/R103 averaging node (fused VI legs)", "to": "PRV1 (CB109)"}],
    "voltages": [V('AC across CB104', 'AC 42.7', [658, 3796]), V('+B2', '27.2', [1187, 3738]), V('-B2 (at D102)', '-27.3', [1003, 3770])],
    "failureModes": [{"symptom": "PS PRT; relays and fan dead", "suspects": ["F101", "F102", "D102"], "why": "A blown secondary fuse removes one B2 rail and unbalances the PRV1 sense.", "check": "Check F101/F102 continuity; +B2 ≈ 27 V, -B2 ≈ -27 V. A fuse that blows again points to a short on B2 (front-effect amplifier on VIDEO (5), fan, relay driver).", "kind": "derived", "confidence": "high"}],
    "src": src([480, 3620, 1010, 380])})

others.append({
    "id": "fan-control", "name": "Fan drive", "printedLabel": "FAN CONTROL",
    "bbox": [570, 3990, 850, 620], "board": "MAIN (3)", "category": "fan",
    "beginner": "The microprocessor sets the cooling-fan speed with a control voltage (FAN). These two transistors turn that small voltage into the current the fan needs, taken from the +27 V supply.",
    "technician": "FAN (CPU pin 37 DAC via FUNCTION and DSP (3)) -> CB109 FAN -> R106 5.6 kΩ / R107 8.2 kΩ -> base of Q102 (2SC1815 Y); emitter degeneration R108 100 Ω + R109 10 Ω 1 W makes Q102 a voltage-to-current converter; its collector pulls the base of Q101 (2SB1375 PNP, via R105 4.7 kΩ, R114 3.3 kΩ base-emitter) which feeds FAN+ on CB108 (#101 PHI 'TO FAN UNIT') from +B2 through R113 33 Ω 1 W. D103 MTZJ27B limits the fan voltage; C107 1000 µF, C108 1 µF, C115 4.7 µF, C116 100 µF, C117 10 µF filter. Printed condition: Q101 emitter 27.0 V and base 27.0 V, collector (= FAN+) 0 V; Q102 base 0 V, emitter 0 V, collector 26.9 V. Both transistors are therefore off and the fan is not driven in the printed state (FAN command low). FAN- on CB108 returns to the R108/R109 junction, so fan current flows back through R109 (10 Ω 1 W) to the local common.",
    "keyComponents": [K('Q101', 'B1375', 'fan pass transistor (PNP)', snap(1120, 4130), safety=True), K('Q102', 'C1815(Y)', 'fan control V-to-I stage', snap(1102, 4286)),
                      K('R113', '1P33', 'feed resistor from +B2 (33 Ω 1 W)', [1292, 4038]), K('R114', '3.3K', 'Q101 base-emitter', [1188, 4170]), K('R105', '4.7K', 'Q101 base resistor', [1120, 4202]),
                      K('D103', 'MTZJ27B', 'fan voltage limit', [1032, 4198]), K('R106', '5.6K', 'FAN input', [952, 4290]), K('R107', '8.2K', 'FAN divider', [998, 4370]),
                      K('R108', '100', 'emitter resistor', [1120, 4366]), K('R109', '1P10', 'emitter resistor (10 Ω 1 W)', [1120, 4438]), K('CB108', '#101 PHI 2-pin', 'TO FAN UNIT (FAN-, FAN+)', [1402, 4558])],
    "signalsIn": [{"name": "FAN", "from": "CB109 pin FAN"}], "signalsOut": [{"name": "FAN+, FAN-", "to": "fan unit via CB108"}],
    "supplies": ["+B2"],
    "voltages": [V('Q101 emitter', '27.0', [1212, 4098]), V('Q101 base', '27.0', [1176, 4134]), V('Q101 collector / FAN+', '0', [1087, 4103], note="printed as a small 'O' beside the collector; fan off in the printed condition"), V('Q102 base', '0', [1062, 4276]), V('Q102 emitter', '0', [1130, 4318]), V('Q102 collector', '26.9', [1200, 4230])],
    "failureModes": [{"symptom": "Fan never runs; amplifier overheats and trips TMP PRT", "suspects": ["Q101", "Q102", "R113", "R109", "fan motor"], "why": "Open feed resistor, failed transistor or seized fan.", "check": "In circuit, treat everything as signal measurements only: confirm the FAN command arrives at CB109 FAN and at the Q102 base, and compare FAN+ and FAN- at CB108 with the printed off-state values (FAN+ 0 V, Q101 emitter/base 27.0 V, Q102 collector 26.9 V). Do not apply an external voltage to CB108 or the fan wiring with the motor connected to the board: FAN+ is tied directly to the Q101 collector and the D103/C107/C108 network, and FAN- to R108/R109. To test the motor on its own, switch off, unplug, let the supply capacitors discharge, disconnect CB108, and test only the motor-side lead at a voltage within the motor's rating (the manual gives no motor test voltage).", "kind": "derived", "confidence": "medium"}],
    "src": src([570, 3990, 850, 620])})

others.append({
    "id": "vp-regulator", "name": "-VP regulator (display negative supply)", "printedLabel": "-VP REGULATOR",
    "bbox": [640, 4610, 600, 330], "board": "MAIN (3)", "category": "regulator",
    "beginner": "Makes the steady -32 V supply that the front-panel fluorescent display needs, from the main -48 V rail.",
    "technician": "-B1 (-47.6 V) -> R111 100 Ω 1/4 W (fire-proof carbon film R.CAR.FP HV455100, safety part; not a fusible resistor) -> -34.9 V node (C110 47 µF 63 V) -> Q103 2SB1375 series pass element; base held by zener D104 MTZJ30D (C109 10 µF, R110 8.2 kΩ); output VP -31.7 V (C118 100 µF) -> CB109 VP -> DSP (3) -> FL tube. R115 47 kΩ from VP to the PRV1 sense line. The base voltage is printed '-23.4'; for an emitter follower giving -31.7 V it should be about -32.4 V, so the print probably transposes the digits (uncertain).",
    "keyComponents": [K('Q103', 'B1375', 'series pass transistor', snap(1016, 4858), safety=True), K('D104', 'MTZJ30D', 'reference zener', [1016, 4750]), K('R111', '100', 'series feed from -B1 (fire-proof carbon film, safety part HV455100)', [812, 4882], safety=True),
                      K('R110', '8.2K', 'zener bias', [924, 4818]), K('C109', '10/50', 'reference filter', [924, 4758]), K('C110', '47/63', 'input filter', [856, 4774]), K('C118', '100/50', 'output filter', [1120, 4782]),
                      K('R115', '47K', 'VP sample to PRV1', [1188, 4778])],
    "signalsIn": [{"name": "-B1", "from": "main-supply-b1"}], "signalsOut": [{"name": "VP", "to": "CB109 VP -> DSP (3)"}, {"name": "VP sample", "to": "PRV1"}],
    "voltages": [V('Q103 input (after R111)', '-34.9', [956, 4894]), V('Q103 base', '-23.4', [988, 4822], uncertain=True, note="printed -23.4; expected about -32.4 V (digit transposition?)"), V('VP output', '-31.7', [1140, 4898])],
    "failureModes": [{"symptom": "Display dark or very dim, possibly PS PRT", "suspects": ["R111", "Q103", "D104", "C110"], "why": "An open R111 (it can open under a fault, though it is a fire-proof carbon resistor rather than a specified fuse) or a failed pass transistor removes VP, which also shifts PRV1.", "check": "VP ≈ -31.7 V at CB109; -34.9 V before Q103.", "kind": "derived", "confidence": "high"}],
    "src": src([640, 4610, 600, 330])})

others.append({
    "id": "fl-filament-and-cb109", "name": "FL filament feed and CB109 to DSP (3)", "printedLabel": "MAIN (3) / DSP(3) P-E70/J68",
    "bbox": [480, 4840, 1000, 250], "board": "MAIN (3)", "category": "display",
    "beginner": "A separate low-voltage winding (6.9 V AC) heats the filament of the front-panel display. CB109 carries this, the -VP supply, the fan control and the PRV1 supply-check line to the display board.",
    "technician": "CB107 (7.5L, OR-OR) AC 6.9 V -> R112 2.2 Ω (safety) -> CB109 FL1/FL2. CB109 (#91 PHL, 6 pins): FAN, DG, PRV1, VP, FL1, FL2 -> DSP (3) (pdfPage 58, P-E70/J68).",
    "keyComponents": [K('CB107', '7.5L 2-pin', 'filament winding OR-OR', [532, 5035]), K('R112', '2.2', 'filament series resistor (safety part)', [736, 5018], safety=True), K('CB109', '#91 PHL 6-pin', 'to DSP (3)', [1408, 4961])],
    "voltages": [V('AC across CB107', 'AC6.9', [668, 5038])],
    "src": src([480, 4840, 1000, 250])})

others.append({
    "id": "main2-main-terminals", "name": "MAIN L/R speaker terminals (TE551 MAIN)", "printedLabel": "MAIN",
    "bbox": [7060, 2960, 600, 410], "board": "MAIN (2)", "category": "connector-field",
    "beginner": "The MAIN L and R loudspeaker binding posts, with small capacitors that keep radio interference out.",
    "technician": "TE551 (s5) MAIN: L+ from W326 (BE), R+ from W324 (RE), returns GY. C551/C552 (s1, A/B/G only, 0.01 µF) across L/R; returns go to chassis through R551/R552 2.2 Ω + C553/C554 (s2) 0.022 µF.",
    "keyComponents": [K('TE551', 's5', 'speaker terminals MAIN L/R (and FRONT)', [7609, 3110]), K('C551', 's1', 'RF capacitor', [7480, 3042]), K('C552', 's1', 'RF capacitor', [7359, 3165]),
                      K('R551', '2.2', 'return-to-chassis RF resistor (not the REAR L idling test point - see erratum)', [7473, 3245]), K('R552', '2.2', 'return-to-chassis RF resistor', [7400, 3245]),
                      K('C553', 's2', 'RF capacitor', [7473, 3313]), K('C554', 's2', 'RF capacitor', [7400, 3313])],
    "src": src([7060, 2960, 600, 410])})

others.append({
    "id": "main2-center-mode", "name": "Center speaker mode switch (SW303) and center terminals", "printedLabel": "CENTER SPEAKER MODE",
    "bbox": [6990, 3380, 670, 330], "board": "MAIN (2)", "category": "relay",
    "beginner": "Lets you use one center speaker or two. The switch SW303 selects 'A or B' (one speaker on either pair of terminals) or 'A+B' (two speakers in series, so the amplifier still sees a safe load).",
    "technician": "W328B (YE) center output and W329B (GY) return -> SW303 (positions A+B / AorB) -> TE552 CENTER terminals A and B. C555 (s1)/R553 2.2 Ω/C556 (s2) RF filter. The A+B position puts the two speakers in series (derived from the contact drawing; medium confidence).",
    "keyComponents": [K('SW303', 'slide switch', 'CENTER SPEAKER MODE A+B / AorB', [7184, 3517]), K('TE552', 's5', 'center speaker terminals A/B', [7621, 3510]),
                      K('C555', 's1', 'RF capacitor', [7415, 3517]), K('R553', '2.2', 'RF resistor', [7415, 3615]), K('C556', 's2', 'RF capacitor', [7415, 3689])],
    "src": src([6990, 3380, 670, 330])})

others.append({
    "id": "main2-rear-terminals", "name": "REAR L/R output coils and terminals", "printedLabel": "REAR",
    "bbox": [6990, 3760, 670, 470], "board": "MAIN (2)", "category": "connector-field",
    "beginner": "The rear-speaker terminals and the small output coils that keep the rear amplifiers stable with long speaker cables.",
    "technician": "W315B (RL, G, G, RR) -> L304 1.5 µH ∥ R520 10 Ω (RL), L305 1.5 µH ∥ R527 10 Ω (RR) -> TE552 REAR. C557/C558 (s1), R554/R555 2.2 Ω, C559/C560 (s2).",
    "keyComponents": [K('W315B', 'SCN350PA2', 'from MAIN (1) W315A', [7039, 3905]), K('L304', '1.5uH', 'output coil REAR L', [7214, 3837]), K('R520', '10', 'damping resistor (safety)', [7214, 3870], safety=True),
                      K('L305', '1.5uH', 'output coil REAR R', [7214, 4065]), K('R527', '10', 'damping resistor (safety)', [7214, 4098], safety=True), K('TE552', 's5', 'speaker terminals REAR (and CENTER)', [7621, 3948])],
    "src": src([6990, 3760, 670, 470])})

others.append({
    "id": "main2-front-terminals", "name": "FRONT (effect) L/R output coils and terminals", "printedLabel": "FRONT",
    "bbox": [6990, 4220, 670, 450], "board": "MAIN (2)", "category": "connector-field",
    "beginner": "Terminals for the front-effect (presence) speakers, fed by the amplifier on the VIDEO (5) board through relay RY303.",
    "technician": "W314B (FL, G, G, FR) -> L306 1.5 µH ∥ R545 10 Ω (FL), L307 1.5 µH ∥ R546 10 Ω (FR) -> TE551 FRONT. C561/C562 (s1), R556/R557 2.2 Ω, C563/C564 (s2).",
    "keyComponents": [K('W314B', 'SCN350PA2', 'from MAIN (1) W314A', [7039, 4315]), K('L306', '1.5uH', 'output coil FRONT L', [7214, 4244]), K('R545', '10', 'damping resistor (safety)', [7214, 4277], safety=True),
                      K('L307', '1.5uH', 'output coil FRONT R', [7214, 4472]), K('R546', '10', 'damping resistor (safety)', [7214, 4505], safety=True), K('TE551', 's5', 'speaker terminals FRONT', [7621, 4361])],
    "src": src([6990, 4220, 670, 450])})

regions += others

# ---------------------------------------------------------------- lists
for r in others:
    for c in r['keyComponents']:
        if c['ref'].startswith('Q'):
            base = c['type'].split('(')[0]
            fl, pol = full(base)
            t = {"ref": c['ref'], "type": c['type'], "fullType": fl, "polarity": pol, "role": c['role'], "at": c['at'], "region": r['id']}
            if c.get('alternate'): t['alternate'] = c['alternate']
            if c.get('safety'): t['safety'] = True
            transistors.append(t)

connectors = [
    {"ref": "CB305", "at": [519, 2300], "bbox": [500, 1945, 45, 725], "pinCount": 21, "label": "CB305 / FE-BT (FUNCTION (1) P-E69/J67 M-5)", "toBoard": "FUNCTION", "toRef": "CB1",
     "pinNumbering": D("pin numbers not printed at CB305; taken from the MAIN end of the numbered #1 cable-end drawing on FUNCTION (pdfPage 57, [7430,2160,640,655]), where +5M (the double-circle contact here) is 1 and L is 21. FUNCTION CB1 numbers the same wires the other way (L = 1, +5M = 21), so MAIN CB305 pin n = FUNCTION CB1 pin 22-n (astra-B-003; an earlier version wrongly copied the FUNCTION numbers)", "high"),
     "mateMap": {str(p): 22 - p for (p, _s, _y) in CB305_PINS},
     "pins": [{"pin": p, "signal": s, "at": [519, y], "meaning": CB305_MEAN[s]} for (p, s, y) in CB305_PINS], "region": "function-connector-cb305"},
    {"ref": "CB307/CB306/CB312/CB308", "at": [3322, 3170], "bbox": [3215, 2950, 215, 440], "pinCount": 13, "label": "CB307 52418 / CB306 53290 / CB312 53290 / CB308 52418", "toBoard": "MAIN (4)",
     "pins": [{"row": i + 1, "signal": s, "y": y} for i, (s, y) in enumerate(zip(LINK_PINS, LINK_Y))], "region": "main4-link",
     "note": "Rows listed top to bottom as labelled; pin numbers are not printed."},
    {"ref": "W311", "at": [3295, 5110], "bbox": [3135, 5040, 320, 110], "pinCount": 9, "label": "W311 XH180PA2", "toBoard": "VIDEO (5)",
     "pins": [{"pin": 9 - i, "signal": s, "at": [x, 5125]} for i, (s, x) in enumerate(zip(['FRI', 'G', 'FLI', 'G2', 'PRI', '-B2', '+B2', 'FR', 'FL'], [3158, 3192, 3227, 3261, 3295, 3330, 3364, 3399, 3433]))], "region": "front-effect-link-w311",
     "note": "Pin 1 = FL at the right end (bold triangle, '1' printed beneath). The digit beneath the left-most pin (FRI) looks like '6'; with nine pins it should be 9 (print or scan damage). Numbers 2-8 assumed sequential."},
    {"ref": "CB101", "at": [526, 3255], "pinCount": 3, "label": "CB101 7.5L (TRANS)", "toBoard": "power transformer", "pins": [{"pin": 1, "signal": "RE"}, {"pin": 2, "signal": "BL (centre tap)"}, {"pin": 3, "signal": "RE"}], "region": "main-supply-b1"},
    {"ref": "CB104", "at": [526, 3780], "pinCount": 2, "label": "CB104 7.5L (TRANS)", "toBoard": "power transformer", "pins": [{"pin": 1, "signal": "VI"}, {"pin": 2, "signal": "VI"}], "region": "supply-b2"},
    {"ref": "CB107", "at": [532, 5035], "pinCount": 2, "label": "CB107 7.5L (TRANS)", "toBoard": "power transformer", "pins": [{"pin": 1, "signal": "OR"}, {"pin": 2, "signal": "OR"}], "region": "fl-filament-and-cb109"},
    {"ref": "CB108", "at": [1402, 4558], "pinCount": 2, "label": "CB108 #101 PHI  TO FAN UNIT", "toBoard": "fan unit", "pins": [{"pin": 1, "signal": "FAN-"}, {"pin": 2, "signal": "FAN+"}], "region": "fan-control"},
    {"ref": "CB109", "at": [1408, 4961], "pinCount": 6, "label": "CB109 #91 PHL  DSP(3) P-E70/J68", "toBoard": "DSP (3)", "toRef": "(see pdfPage 58)",
     "pins": [{"pin": None, "signal": s, "at": [1408, y]} for s, y in [('FAN', 4874), ('DG', 4910), ('PRV1', 4944), ('VP', 4978), ('FL1', 5012), ('FL2', 5048)]], "region": "fl-filament-and-cb109",
     "note": "Pin numbers not printed; listed top to bottom."},
    {"ref": "CB102/CB103, CB105/CB106", "at": [690, 3780], "label": "fuse-holder clips for F101 / F102", "region": "supply-b2"},
    {"ref": "W313A", "at": [1398, 3824], "pinCount": 3, "label": "W313A SCN500PA2", "pins": [{"signal": "+B2"}, {"signal": "-B2"}, {"signal": "G"}], "region": "supply-b2"},
    {"ref": "W301A-W303A, W318A-W323A", "at": [1398, 3357], "label": "rail wires TO MAIN(1)", "pins": [{"signal": s} for s in ['W320A -B1 (BE)', 'W321A +B1 (RE)', 'W318A G (BL)', 'W319A G (BL)', 'W303A G (BL)', 'W322A -B1 (BE)', 'W323A +B1 (RE)', 'W302A -B1 (BE)', 'W301A +B1 (RE)']], "region": "main-supply-b1"},
    {"ref": "W314A/W314B", "at": [6592, 4327], "label": "W314 SCN350PA2 (FL, G, G, FR)", "toBoard": "MAIN (2)", "region": "output-wiring-to-main2"},
    {"ref": "W315A/W315B", "at": [6592, 3905], "label": "W315 SCN350PA2 (RL, G, G, RR)", "toBoard": "MAIN (2)", "region": "output-wiring-to-main2"},
]

jacks = [
    {"ref": "PJ551", "label": "PRE OUT L", "at": [3410, 1001], "market": "s8"}, {"ref": "PJ551", "label": "PRE OUT R", "at": [3410, 1228], "market": "s8"},
    {"ref": "PJ551", "label": "MAIN IN L", "at": [3410, 1380], "market": "s8"}, {"ref": "PJ551", "label": "MAIN IN R", "at": [3410, 1608], "market": "s8"},
    {"ref": "PJ554", "label": "PRE OUT SWL", "at": [3410, 1771], "market": "s7"}, {"ref": "PJ554", "label": "PRE OUT SWR", "at": [3410, 1999], "market": "s7"},
    {"ref": "PJ554", "label": "PRE OUT SW MONO", "at": [3410, 2163], "market": "s7"},
    {"ref": "PJ552", "label": "MAIN IN C", "at": [3410, 2391], "market": "s6"}, {"ref": "PJ552", "label": "PRE OUT C", "at": [3410, 2537], "market": "s6"}, {"ref": "PJ552", "label": "PRE OUT C (second)", "at": [3410, 2764], "market": "s6"},
    {"ref": "PJ555", "label": "PRE OUT FL (switching)", "at": [3391, 3780], "market": "s9"}, {"ref": "PJ555", "label": "PRE OUT FR (switching)", "at": [3391, 4005], "market": "s9"},
    {"ref": "PJ556", "label": "PRE OUT RL (switching)", "at": [3397, 4452], "market": "s9"}, {"ref": "PJ556", "label": "PRE OUT RR (switching)", "at": [3397, 4683], "market": "s9"},
    {"ref": "TE551", "label": "SPEAKERS MAIN L/R", "at": [7609, 3110], "market": "s5"}, {"ref": "TE552", "label": "SPEAKERS CENTER A/B", "at": [7621, 3510], "market": "s5"},
    {"ref": "TE552", "label": "SPEAKERS REAR L/R", "at": [7621, 3948], "market": "s5"}, {"ref": "TE551", "label": "SPEAKERS FRONT L/R", "at": [7621, 4361], "market": "s5"},
]
for j in jacks: j["region"] = "preout-mainin-jacks" if j['ref'] in ('PJ551', 'PJ552', 'PJ554') else ("front-rear-muting" if j['ref'] in ('PJ555', 'PJ556') else
                  {"SPEAKERS MAIN L/R": "main2-main-terminals", "SPEAKERS CENTER A/B": "main2-center-mode", "SPEAKERS REAR L/R": "main2-rear-terminals", "SPEAKERS FRONT L/R": "main2-front-terminals"}[j['label']])

relays = [
    {"ref": "RY301", "type": "DH24D2-OT(M)MG (printed); parts list DH24D2-OT/M KC002020", "coil": "24 V, group 1 (Q362, R558)", "purpose": "MAIN L and MAIN R speaker contacts", "coilAt": [1326, 1251], "at": [6209, 995], "region": "relay-contacts-dc-detect"},
    {"ref": "RY302", "type": "DH24D2-OT(M)MG (printed); parts list DH24D2-OT/M KC002020", "coil": "24 V, group 1 (Q362, R558)", "purpose": "CENTER speaker contact", "coilAt": [1416, 1251], "at": [6272, 2675], "region": "relay-contacts-dc-detect"},
    {"ref": "RY303", "type": "DH24D2-OT(M) (printed); parts list DH24D2-OT/M2 VK438300; alternate JR2AD-DC24V (MARK 9)", "coil": "24 V, group 2 (Q363, R559)", "purpose": "FRONT (effect) L and R speaker contacts", "coilAt": [1602, 1251], "at": [6304, 4940], "region": "relay-contacts-dc-detect"},
    {"ref": "RY304", "type": "DH24D2-OT(M)MG (printed); parts list DH24D2-OT/M KC002020", "coil": "24 V, group 2 (Q363, R559)", "purpose": "REAR L and REAR R speaker contacts", "coilAt": [1703, 1251], "at": [6304, 4368], "region": "relay-contacts-dc-detect"},
]
for r in relays:
    r["coilAssignment"] = D("which coil drives which contact is read from the dashed mechanical-link lines between coils and the RY301-RY304 labels", "medium")

fuses = [{"ref": "F101", "value": "s4: 4A125V (J, U.C) / T4.0AL250 (R.T, A, B.G)", "purpose": "B2 winding, leg 1", "at": [642, 3671], "region": "supply-b2", "safety": True,
          "partsListNote": "parts list (pdfPage 67): '4A 250V(RTABG)' and '4A 125A(UC)' (sic)"},
         {"ref": "F102", "value": "s4: as F101", "purpose": "B2 winding, leg 2", "at": [642, 3899], "region": "supply-b2", "safety": True}]

switches = [{"ref": "SW301", "type": "PAL/NTSC slide switch (s10: R.T only)", "purpose": "TV system for OSD", "at": [770, 1740], "region": "pal-ntsc-select"},
            {"ref": "SW303", "type": "slide switch", "purpose": "CENTER SPEAKER MODE A+B / AorB", "at": [7184, 3517], "region": "main2-center-mode"},
            {"ref": "J776", "type": "wire jumper (s15: J, U.C)", "purpose": "fixed NTSC setting", "at": [669, 1899], "region": "pal-ntsc-select"}]

diodes = [
    {"ref": "D101", "type": "D15XB20", "purpose": "±B1 bridge rectifier", "at": [1089, 3226], "region": "main-supply-b1", "safety": True},
    {"ref": "D102", "type": "D3SBA20", "purpose": "±B2 bridge rectifier", "at": [1091, 3780], "region": "supply-b2", "safety": True, "note": "MARK 3 printed beside it; the MARK 3 row of the alternate-use table is blank"},
    {"ref": "D103", "type": "MTZJ27B", "purpose": "fan voltage limit", "at": [1032, 4198], "region": "fan-control"},
    {"ref": "D104", "type": "MTZJ30D", "purpose": "-VP reference", "at": [1016, 4750], "region": "vp-regulator"},
    {"ref": "D311", "type": "1SS133", "purpose": "relay flyback group 1", "at": [1491, 1251], "region": "speaker-relay-drive"},
    {"ref": "D312", "type": "1SS133", "purpose": "relay flyback group 2", "at": [1761, 1251], "region": "speaker-relay-drive"},
    {"ref": "D320", "type": "MTZJ15B", "purpose": "-15 V mute bias reference", "at": [1730, 2780], "region": "muting-control"},
    {"ref": "D321", "type": "1SS133", "purpose": "PRD positive clamp", "at": [1126, 1751], "region": "prd-dc-detect-clamp"},
    {"ref": "D322", "type": "1SS133", "purpose": "PRD positive clamp", "at": [1165, 1751], "region": "prd-dc-detect-clamp"},
    {"ref": "D323", "type": "RB441Q-40", "purpose": "PRD negative clamp (Schottky)", "at": [1128, 1854], "region": "prd-dc-detect-clamp"},
]
for k in ORDER:
    c = CH[k]
    for role in ('dccs1', 'dccs2', 'dcas', 'zdrv', 'ddA', 'ddB'):
        ref, typ, at = c['P'][role]
        diodes.append({"ref": ref, "type": typ, "purpose": PROLE[role], "at": [int(at[0]), int(at[1])], "region": c['id']})

inductors = [{"ref": CH[k]['P']['lout'][0], "value": "0.95µH", "purpose": "output coil " + CH[k]['channel'], "at": [int(CH[k]['P']['lout'][2][0]), int(CH[k]['P']['lout'][2][1])], "region": CH[k]['id']} for k in ('main-l', 'main-r', 'center')]
inductors += [{"ref": r, "value": "1.5µH", "purpose": p, "at": a, "region": g} for r, p, a, g in [
    ('L304', 'output coil REAR L', [7214, 3837], 'main2-rear-terminals'), ('L305', 'output coil REAR R', [7214, 4065], 'main2-rear-terminals'),
    ('L306', 'output coil FRONT L', [7214, 4244], 'main2-front-terminals'), ('L307', 'output coil FRONT R', [7214, 4472], 'main2-front-terminals')]]

# ---------------------------------------------------------------- protection paths
protection = {
    "_about": "How each protection input of the main CPU (FUNCTION board IC1) is fed from this sheet. Window values from the DIAG section (pdfPage 11-21, see data/manual/diag.json).",
    "PRI": {"display": "I PROTECTION", "cpuPin": 65, "normal": "0 V", "behaviour": "power off instantly",
            "path": ["each channel's detector transistor (Q340 MAIN L, Q339 MAIN R, Q355 CENTER, Q375 REAR L, Q376 REAR R; front-effect detector on VIDEO (5) via W311 pin PRI)",
                     "100 kΩ collector resistors R400 / R399 / R448 / R507 / R513 -> common I node (R451 47 kΩ + C384 3.3 µF to +B1)",
                     "R502 10 kΩ -> Q356 (2SA970) base; Q356 collector -> R464 47 kΩ -> PRI line",
                     "CB305 pin 6 -> FUNCTION CB1 pin 16 -> R49 100 kΩ / D11 4.7 V -> IC1 pin 65"],
            "detectors": {CH[k]['channel']: {"transistor": CH[k]['T']['det'][0], "fromNPNemitter": CH[k]['P']['rdA'][0] + " 4.7 kΩ", "baseEmitter": CH[k]['P']['rdB'][0] + " 5.6 kΩ",
                                             "fromPNPemitter": CH[k]['P']['rdC'][0] + " 4.7 kΩ", "diodes": [CH[k]['P']['ddA'][0], CH[k]['P']['ddB'][0]], "toGround": CH[k]['P']['rdG'][0] + " 56 kΩ",
                                             "collector": CH[k]['P']['rdO'][0] + " 100 kΩ", "senses": [CH[k]['P']['reN'][0]] + ([CH[k]['P']['reP'][0]] if 'reP' in CH[k]['P'] else [])} for k in ORDER},
            "tripEstimate": D("Vbe(on) ≈ 0.6 V = 0.373 × I × 0.22 Ω -> about 7 A peak output current at 0 V output, lower at large output voltages because of D324/D325 and the 56 kΩ to ground", "medium"),
            "src": src([5370, 600, 600, 1100])},
    "PRD": {"display": "DC PRT", "cpuPin": 31, "normal": "0.4 V (window 0.05-0.65 V)", "behaviour": "power off after about 3 s",
            "path": ["each amplifier output (amplifier side of its relay contact) -> R486 56k (MAIN L), R466 68k (MAIN R), R465 47k (CENTER), R531 56k (REAR L), R532 47k (REAR R), R534 82k (FRONT L), R533 68k (FRONT R)",
                     "vertical DC bus x≈6150-6170 -> along the top of the sheet (label 'PRD') -> PRD node",
                     "C385 100 µF filter, clamps D321+D322 (+1.2 V) and D323 (-0.3 V)",
                     "CB305 pin 2 -> FUNCTION CB1 pin 20 (R10 100 kΩ pull-up to +5M) -> IC1 pin 31 (A/D)"],
            "whyPoint4V": D("5 V × 8.8 kΩ / (100 kΩ + 8.8 kΩ) ≈ 0.40 V with all seven outputs at 0 V", "high"),
            "src": src([1080, 840, 5100, 1100])},
    "PRV": {"display": "PS PRT", "cpuPin": 30, "normal": "0.5 V (window 0.15-1.0 V)", "behaviour": "power off after 2 s",
            "path": ["R102/R103 56 kΩ averaging node across the two fused VI legs (after F101/F102) and VP via R115 47 kΩ -> PRV1",
                     "CB109 PRV1 -> DSP (3) (pass-through) -> FUNCTION CB4 pin 8 (C6 0.1 µF, D3 4.7 V) -> IC1 pin 30; joined there by PRV2 from TONE CON (4)"],
            "confidence": "medium", "src": src([700, 3640, 600, 1320])},
    "THM": {"display": "TMP PRT", "cpuPin": 34, "normal": "1.3 V (window 0.3-2.0 V; trip below 0.25 V)", "behaviour": "power off",
            "path": ["Not drawn on this sheet. The heat-sink temperature sensor connects to FUNCTION CB13 (TH1/TH4, pdfPage 57) and reaches IC1 pin 34 there."],
            "note": "The DIAG text (pdfPage 11) says the sensed point is the heat sink of D101 on MAIN P.C.B. (3) for J/U/C models and the power-amplifier heat sink for R/T/A/B/G. D101 itself is drawn here only as the bridge rectifier; no sensor part is drawn beside it."}
}

signalPaths = [
    {"id": "main-l-audio", "name": "MAIN L, line level to speaker", "beginner": "The front-left signal arrives from the FUNCTION board, passes the mute switch and the -10 dB level switch, goes out of the PRE OUT socket and back in through the MAIN IN socket (joined on the back panel), is amplified about 28 times, and reaches the speaker through relay RY301.",
     "steps": [{"region": "function-connector-cb305", "what": "CB305 pin 21 (L)", "refs": ["CB305"]}, {"region": "main-line-muting", "what": "C301, R418, MLV shunt Q348, mute shunt Q301, R305", "refs": ["Q348", "Q301"]},
               {"region": "preout-mainin-jacks", "what": "PJ551 PRE OUT L -> link -> MAIN IN L", "refs": ["PJ551"]}, {"region": "main-l-power-amp", "what": "R345/C328/R350 -> Q312 ... Q380C/Q380A -> L302", "refs": ["Q312", "Q320", "Q326", "Q380C", "Q380A"]},
               {"region": "relay-contacts-dc-detect", "what": "RY301 contact; R486 to DC bus", "refs": ["RY301", "R486"]}, {"region": "main2-main-terminals", "what": "W326 -> TE551 MAIN L+", "refs": ["TE551"]}]},
    {"id": "center-audio", "name": "CENTER, line level to speaker", "beginner": "Same journey for the center channel; its input parts sit next to the MAIN (4) link board, and the output goes through the center-speaker-mode switch.",
     "steps": [{"region": "sub-center-muting", "what": "C315/R326/Q307/R327", "refs": ["Q307"]}, {"region": "preout-mainin-jacks", "what": "PJ552 PRE OUT C -> MAIN IN C", "refs": ["PJ552"]},
               {"region": "center-input-network", "what": "R421/C372/R423", "refs": ["R421", "C372"]}, {"region": "main4-link", "what": "row C", "refs": ["CB307", "CB308"]},
               {"region": "center-power-amp", "what": "Q341 ... Q382C/Q382A, R445, L303", "refs": ["Q341", "Q382C", "Q382A", "R445"]}, {"region": "relay-contacts-dc-detect", "what": "RY302", "refs": ["RY302", "R465"]},
               {"region": "main2-center-mode", "what": "W328 -> SW303 -> TE552", "refs": ["SW303", "TE552"]}]},
    {"id": "rear-audio", "name": "REAR L/R, line level to speaker", "beginner": "Rear signals are muted, pass the switching PRE OUT jacks, cross the MAIN (4) link, are amplified, pass relay RY304 and the output coils on MAIN (2).",
     "steps": [{"region": "front-rear-muting", "what": "Q305/Q306, PJ556 switch contacts", "refs": ["Q305", "Q306", "PJ556"]}, {"region": "main4-link", "what": "rows RL, RR", "refs": []},
               {"region": "rear-l-power-amp", "what": "REAR L amplifier (R511)", "refs": ["Q369C", "Q369A", "R511"]}, {"region": "rear-r-power-amp", "what": "REAR R amplifier (R517)", "refs": ["Q374C", "Q374A", "R517"]},
               {"region": "relay-contacts-dc-detect", "what": "RY304; R531/R532", "refs": ["RY304"]}, {"region": "main2-rear-terminals", "what": "W315 -> L304/L305 -> TE552 REAR", "refs": ["L304", "L305"]}]},
    {"id": "front-effect-audio", "name": "FRONT (effect) L/R", "beginner": "Front-effect signals leave this sheet through W311 to their amplifier on VIDEO (5) and come back through W311 to relay RY303 and the FRONT terminals.",
     "steps": [{"region": "front-rear-muting", "what": "Q303/Q304, PJ555", "refs": ["Q303", "Q304", "PJ555"]}, {"region": "front-effect-link-w311", "what": "FLI/FRI out, FL/FR back", "refs": ["W311"]},
               {"region": "relay-contacts-dc-detect", "what": "RY303; R533/R534; Zobels C409/R535, C410/R537", "refs": ["RY303"]}, {"region": "main2-front-terminals", "what": "W314 -> L306/L307 -> TE551 FRONT", "refs": ["L306", "L307"]}]},
    {"id": "protection-pri", "name": "Over-current alarm (PRI)", "beginner": "Any channel's current watchdog pulls the shared alarm node down; Q356 turns that into a high PRI signal for the microprocessor.",
     "steps": [{"region": "main-l-power-amp", "what": "Q340 via R400", "refs": ["Q340", "R400"]}, {"region": "main-r-power-amp", "what": "Q339 via R399", "refs": ["Q339", "R399"]},
               {"region": "center-power-amp", "what": "Q355 via R448", "refs": ["Q355", "R448"]}, {"region": "rear-l-power-amp", "what": "Q375 via R507", "refs": ["Q375", "R507"]}, {"region": "rear-r-power-amp", "what": "Q376 via R513", "refs": ["Q376", "R513"]},
               {"region": "front-effect-link-w311", "what": "PRI from VIDEO (5)", "refs": ["W311"]}, {"region": "protection-current-combiner", "what": "Q356, R464", "refs": ["Q356"]}, {"region": "function-connector-cb305", "what": "CB305 pin 6 (PRI)", "refs": ["CB305"]}]},
    {"id": "protection-prd", "name": "DC alarm (PRD)", "beginner": "Every output is sampled through a high-value resistor onto one wire; a steady voltage on any output shifts that wire out of its normal 0.4 V.",
     "steps": [{"region": "relay-contacts-dc-detect", "what": "R486, R466, R465, R531, R532, R533, R534 -> DC bus", "refs": ["R486", "R466", "R465", "R531", "R532", "R533", "R534"]},
               {"region": "prd-dc-detect-clamp", "what": "C385, D321-D323", "refs": ["C385", "D321", "D322", "D323"]}, {"region": "function-connector-cb305", "what": "CB305 pin 2 (PRD)", "refs": ["CB305"]}]},
    {"id": "relay-drive", "name": "Speaker relay command (SRY)", "beginner": "The microprocessor's 'speakers on' command crosses the MAIN (4) link and switches the relay coils.",
     "steps": [{"region": "function-connector-cb305", "what": "CB305 pin 4 SRY", "refs": ["CB305"]}, {"region": "main4-link", "what": "row SPR", "refs": []}, {"region": "speaker-relay-drive", "what": "Q361 -> Q362/Q363 -> coils", "refs": ["Q361", "Q362", "Q363"]}]},
]

crossSheet = [
    {"signal": "L, R, C, SWL, SWM, SWR, FL, FR, RL, RR, MLV, /FMT, SRY, P/N, +5M", "leavesVia": "CB305", "goesTo": "FUNCTION CB1 (pdfPage 57)"},
    {"signal": "PRD (DC detect), PRI (over-current)", "leavesVia": "CB305 pins 2 (PRD), 6 (PRI)", "goesTo": "FUNCTION CB1 -> main CPU IC1 pins 31, 65 (pdfPage 57)"},
    {"signal": "FAN, DG, PRV1, VP, FL1, FL2", "leavesVia": "CB109", "goesTo": "DSP (3) (pdfPage 58); PRV1 and FAN continue to FUNCTION CB4 (pdfPage 57)"},
    {"signal": "FLI, FRI, ±B2, PRI, FL, FR", "leavesVia": "W311", "goesTo": "front-effect power amplifier on VIDEO (5) (sheet not in this task; see pdfPage 59/60)"},
    {"signal": "THM (heat-sink temperature)", "leavesVia": "not on this sheet", "goesTo": "FUNCTION CB13 (pdfPage 57)"},
    {"signal": "transformer windings RE-BL-RE, VI-VI, OR-OR", "leavesVia": "CB101, CB104, CB107", "goesTo": "power transformer (primary side drawn on the FUNCTION/power sheet)"},
]

sheet["boardOutlines"] = sheet.get("boardOutlines")
out = {
    "_doc": ("Schematic sheet pdfPage 61 (SCHEMATIC DIAGRAM (MAIN), printed page E-73/J-71) following work/tasks/SCHEMATIC_SCHEMA.md. Coordinates are page pixels of work/pages/full/p-61.png. "
             "Extra fields: sheet.boardOutlines (dash-dot board outlines), regions[].idlingCurrentTestPoint (the emitter resistors named in the idling-current procedure, with the pdfPage 10 errata), "
             "keyComponents[].marketRow (part value given by the market table row), idlingCurrent (one row per channel, trimmer + test resistors), protection (how PRI/PRD/PRV/THM reach the CPU, per-channel detector parts), "
             "diodes and inductors lists, transistors[].safety (△ parts) and .alternate (MARK table). Voltage 'at' points mark the printed number. Voltages with uncertain=true have a note. "
             "Coordinates of passive parts inside the amplifier channels are read from crops to about ±20 px; transistor points are snapped to the detected symbol circles."),
    "_task": "T15", "_pages": [61],
    "sheet": sheet, "summary": summary, "regions": regions,
    "ics": [], "icsNote": "No integrated circuits are drawn on this sheet.",
    "transistors": transistors, "connectors": connectors, "jacks": jacks, "relays": relays, "fuses": fuses, "trimmers": trimmers,
    "switches": switches, "crystals": [], "diodes": diodes, "inductors": inductors, "idlingCurrent": idling, "protection": protection,
    "waveforms": [], "tables": tables, "notes": notes, "symbols": symbols, "signalPaths": signalPaths, "crossSheet": crossSheet,
}
p = ROOT + '/data/manual/schematic-p61.json'
json.dump(out, open(p, 'w'), ensure_ascii=False, indent=2)
print('wrote', p, 'regions', len(regions), 'transistors', len(transistors), 'connectors', len(connectors))
