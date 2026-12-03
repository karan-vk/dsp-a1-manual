#!/usr/bin/env python3
"""T16: build data/manual/parts-a.json from the proofread transcription files (work/tmp/T16-tx-NN.txt),
row positions from the OCR draft (work/tmp/T16-draft.json) refined by pixel analysis of the page images."""
import json, re, sys
from PIL import Image
import numpy as np
Image.MAX_IMAGE_PIXELS = None
ROOT = '/Users/karan-vijayakumar/Downloads/dsp-a1'
TMP = f'{ROOT}/work/tmp'
MANUAL = {62: 74, 63: 75, 64: 76, 65: 77, 66: 78}
HEADER = {63: 'P.C.B. FUNCTION', 64: 'P.C.B. FUNCTION', 65: 'P.C.B. FUNCTION & MAIN', 66: 'P.C.B. MAIN'}
# left border x of the L / R table on each page; the inner rules sit at fixed offsets from it
LB = {63: (234, 1339), 64: (256, 1361), 65: (212, 1318), 66: (260, 1363)}
RULE_OFF = {'L': (0, 128, 321, 556, 930), 'R': (0, 128, 318, 549, 927)}

def load_tx(suffix=''):
    tx = {}
    for pg in (63, 64, 65, 66):
        key = None
        for ln in open(f'{TMP}/T16-tx-{pg}{suffix}.txt'):
            ln = ln.rstrip('\n')
            if not ln or ln.startswith('#'): continue
            if ln.startswith('@'): key = ln[1:]; tx[key] = []; continue
            mark, ref, pn, typ, desc = ln.split('|')
            tx[key].append(dict(mark=mark, ref=ref, partNo=pn, type=typ, desc=desc))
    return tx

def micro(s):
    """the list's printer font has no micro sign and prints 'u'; store the real character"""
    s = re.sub(r'(?<=\d)u(?=[FH]\b)', 'µ', s)
    s = re.sub(r'^uPC', 'µPC', s)
    return s

MARKET_RE = re.compile(r'\(([UCRTABGJ]+)\)$')
def parse_desc(typ, desc, is_assy):
    out = {}
    d = desc
    m = MARKET_RE.search(d)
    if m:
        out['remarks'] = '(' + m.group(1) + ')'
        out['markets'] = list(m.group(1))
        d = d[:m.start()].strip()
    if is_assy:
        out['assembly'] = d
        return out
    toks = d.split(' ')
    if typ.startswith('C.') and len(toks) == 2 and re.fullmatch(r'[\d.]+[pµ]F', toks[0]) and re.fullmatch(r'[\d.]+V', toks[1]):
        out['value'], out['rating'] = toks
    elif typ.startswith('R.') and len(toks) == 2 and re.fullmatch(r'[\d.]+[KM]?Ω', toks[0]) and re.fullmatch(r'[\d/.]+W', toks[1]):
        out['value'], out['rating'] = toks
    elif typ == 'DIODE.ZENR' and re.fullmatch(r'UDZ [\d.]+BTE-17 [\d.]+V', d):
        out['model'] = ' '.join(toks[:2]); out['rating'] = toks[2]
    elif typ in ('TR', 'TR.DGT') :
        out['model'] = toks[0]
        if len(toks) == 2: out['rank'] = toks[1]
        elif len(toks) > 2: raise SystemExit('unexpected TR desc ' + d)
    elif typ in ('IC', 'DIODE', 'VR.MTR', 'C.MYLAR.ML', 'HOLDER.FUS', 'PIN') and len(toks) == 1:
        if d != 'CPU': out['model'] = d
    elif typ in ('CN', 'CN.BS.PIN', 'TERM.WRAP'):
        pm = [t for t in toks if re.fullmatch(r'\d+P', t)]
        if len(pm) != 1: raise SystemExit('unexpected connector desc ' + d)
        out['pins'] = int(pm[0][:-1])
        rest = [t for t in toks if t not in pm]
        if typ == 'TERM.WRAP' and rest: out['model'] = ' '.join(rest)
    elif typ == 'RSNR.CE':
        out['value'] = d
    elif typ == 'SCR.TERM':
        out['size'] = d
    else:
        raise SystemExit(f'unparsed desc: {typ!r} {d!r}')
    return out

def ink_extent(sub):
    """(first,last) column and row of real ink in a boolean crop, ignoring isolated scan specks:
    a column/row counts only if the 5-px window around it holds enough dark pixels."""
    k = np.ones(5, dtype=int)
    cs = np.convolve(sub.sum(axis=0), k, mode='same'); rs = np.convolve(sub.sum(axis=1), k, mode='same')
    xs = np.where((cs >= 10) & (sub.sum(axis=0) >= 1))[0]; ys = np.where((rs >= 14) & (sub.sum(axis=1) >= 1))[0]
    return (xs[0], xs[-1]), (ys[0], ys[-1])

def row_bbox(im, pg, col, cy, marked, shaded):
    lb = LB[pg][0 if col == 'L' else 1]
    rules = [lb + o for o in RULE_OFF[col]]
    x0 = lb - 62 if marked else lb + 6
    x1 = rules[-1] - 6
    y0, y1 = cy - 25, cy + 25
    if shaded:
        return [lb - 62 if marked else lb, y0, rules[-1] - (lb - 62 if marked else lb), 50]
    sub = im[y0:y1, x0:x1].copy()
    for r in rules:
        a, b = r - 7 - x0, r + 8 - x0
        sub[:, max(0, a):max(0, b)] = False
    xs, ys = ink_extent(sub)
    return [int(x0 + xs[0]), int(y0 + ys[0]), int(xs[1] - xs[0] + 1), int(ys[1] - ys[0] + 1)]

ABBR = [
 # left column of pdfPage 62
 ('C.A.EL.CHP', 'CHIP ALUMI. ELECTROLYTIC CAP', 'Surface-mount aluminium electrolytic capacitor: a small polarised can soldered flat onto the board. Fit it the right way round (it has a + and a − side).'),
 ('C.CE', 'CERAMIC CAP', 'Ceramic capacitor: a small non-polarised capacitor, usually a disc, used for small values and for bypassing high-frequency noise.'),
 ('C.CE.ARRAY', 'CERAMIC CAP ARRAY', 'Several ceramic capacitors built into one package.'),
 ('C.CE.CHP', 'CHIP CERAMIC CAP', 'Surface-mount (chip) ceramic capacitor.'),
 ('C.CE.ML', 'MULTILAYER CERAMIC CAP', 'Multilayer ceramic capacitor: many thin ceramic layers stacked to get more capacitance in a small body.'),
 ('C.CE.M.CHP', 'CHIP MULTILAYER CERAMIC CAP', 'Surface-mount multilayer ceramic capacitor (MLCC), the tiny unmarked brown/grey blocks used for supply decoupling.'),
 ('C.CE.SAFTY', 'RECOGNIZED CERAMIC CAP', 'Safety-agency-recognised ceramic capacitor, the kind allowed on mains-connected circuits. Replace only with the same safety-rated type.'),
 ('C.CE.TUBLR', 'CERAMIC TUBULAR CAP', 'Tubular ceramic capacitor.'),
 ('C.CE.SMI', 'SEMI CONDUCTIVE CERAMIC CAP', 'Semiconductive ceramic capacitor: a ceramic disc type that packs a relatively large capacitance into a small body.'),
 ('C.EL', 'ELECTROLYTIC CAP', 'Aluminium electrolytic capacitor: a polarised can-shaped capacitor used for power-supply smoothing and audio coupling. It is the part type that most often wears out with age and heat.'),
 ('C.MICA', 'MICA CAP', 'Mica capacitor: a very stable, low-loss capacitor used for small precise values.'),
 ('C.ML.FLM', 'MULTILAYER FILM CAP', 'Multilayer (stacked) plastic-film capacitor.'),
 ('C.MP', 'METALLIZED PAPER CAP', 'Metallized paper capacitor, typically used for mains interference suppression.'),
 ('C.MYLAR', 'MYLAR FILM CAP', 'Mylar (polyester) film capacitor: a non-polarised general-purpose film capacitor.'),
 ('C.MYLAR.ML', 'MULTILAYER MYLAR FILM CAP', 'Multilayer Mylar (polyester) film capacitor: a compact box-shaped film capacitor.'),
 ('C.PAPER', 'PAPER CAPACITOR', 'Paper capacitor.'),
 ('C.PLS', 'POLYSTYRENE FILM CAP', 'Polystyrene film capacitor: precise and low-loss, used in filters and timing circuits.'),
 ('C.POL', 'POLYESTER FILM CAP', 'Polyester film capacitor: a non-polarised general-purpose film capacitor.'),
 ('C.POLY', 'POLYETHYLENE FILM CAP', 'Polyethylene film capacitor (the list\'s own wording): a non-polarised film capacitor.'),
 ('C.PP', 'POLYPROPYLENE FILM CAP', 'Polypropylene film capacitor: a low-loss, low-distortion film capacitor favoured in audio signal paths.'),
 ('C.TNTL', 'TANTALUM CAP', 'Tantalum capacitor: a small polarised capacitor. It fails short-circuit if fitted backwards or over-voltaged.'),
 ('C.TNTL.CHP', 'CHIP TANTALUM CAP', 'Surface-mount tantalum capacitor (polarised).'),
 ('C.TRIM', 'TRIMMER CAP', 'Trimmer capacitor: a small adjustable capacitor set once at the factory.'),
 ('CN', 'CONNECTOR', 'Connector.'),
 ('CN.BS.PIN', 'CONNECTOR, BASE PIN', 'Board-mounted pin header (the "base" a wire-harness plug pushes onto). The description gives the number of pins, e.g. 21P = 21 pins.'),
 ('CN.CANNON', 'CONNECTOR, CANNON', 'Cannon (XLR-style) connector.'),
 ('CN.DIN', 'CONNECTOR, DIN', 'DIN connector: a round multi-pin socket.'),
 ('CN.FLAT', 'CONNECTOR, FLAT CABLE', 'Connector for a flat (ribbon / flexible) cable.'),
 ('CN.POST', 'CONNECTOR, BASE POST', 'Board-mounted post header.'),
 ('COIL.MX.AM', 'COIL, AM MIX', 'Mixer coil of an AM tuner.'),
 ('COIL.AT.FM', 'COIL, FM ANTENNA', 'Antenna coil of an FM tuner.'),
 ('COIL.DT.FM', 'COIL, FM DETECT', 'Detector coil of an FM tuner.'),
 ('COIL.MX.FM', 'COIL, FM MIX', 'Mixer coil of an FM tuner.'),
 ('COIL.OUTPT', 'OUTPUT COIL', 'Output coil: the few turns of thick wire in series with a power amplifier\'s speaker output that keep it stable into awkward loads.'),
 ('DIOD.ARRAY', 'DIODE ARRAY', 'Several diodes in one package.'),
 ('DIODE.BRG', 'DIODE BRIDGE', 'Bridge rectifier: four diodes in one package that turn the transformer\'s AC into DC.'),
 ('DIODE.CHP', 'CHIP DIODE', 'Surface-mount diode.'),
 ('DIODE.VAR', 'VARACTOR DIODE', 'Varactor (variable-capacitance) diode, used for electronic tuning.'),
 ('DIOD.Z.CHP', 'CHIP ZENER DIODE', 'Surface-mount zener diode.'),
 ('DIODE.ZENR', 'ZENER DIODE', 'Zener diode: a diode that holds a fixed voltage across itself; the description ends with that voltage (e.g. 6.8V).'),
 ('DSCR.CE', 'CERAMIC DISCRIMINATOR', 'Ceramic discriminator: a ceramic part used in FM demodulation.'),
 ('FER.BEAD', 'FERRITE BEADS', 'Ferrite bead: a small ferrite sleeve that blocks radio-frequency interference on a wire.'),
 ('FER.CORE', 'FERRITE CORE', 'Ferrite core.'),
 ('FET.CHP', 'CHIP FET', 'Surface-mount field-effect transistor.'),
 ('FL.DSPLY', 'FLUORESCENT DISPLAY', 'Vacuum fluorescent display: the glass front-panel display tube.'),
 ('FLTR.CE', 'CERAMIC FILTER', 'Ceramic filter: passes one fixed frequency band.'),
 ('FLTR.COMB', 'COMB FILTER MODULE', 'Comb filter module (video luminance/chroma separation).'),
 ('FLTR.LC.RF', 'LC FILTER ,EMI', 'Coil-and-capacitor (LC) filter that blocks radio-frequency interference (EMI).'),
 ('GND.MTL', 'GROUND PLATE', 'Metal ground plate.'),
 ('GND.TERM', 'GROUND TERMINAL', 'Ground terminal.'),
 ('HOLDER.FUS', 'FUSE HOLDER', 'Fuse holder: the spring clip a fuse snaps into (two clips per fuse).'),
 ('IC.PRTCT', 'IC PROTECTOR', 'IC protector: a small fuse-like part in a supply line. It measures open-circuit when it has blown; replace only with the same rating.'),
 ('JUMPER.CN', 'JUMPER CONNECTOR', 'Jumper connector.'),
 ('JUMPER.TST', 'JUMPER, TEST POINT', 'Jumper wire that doubles as a test point.'),
 ('L.DTCT', 'LIGHT DETECTING MODULE', 'Light-receiving module, for example an infrared remote-control sensor or an optical digital-audio input.'),
 # right column
 ('L.EMIT', 'LIGHT EMITTING MODULE', 'Light-emitting module, for example an optical digital-audio output.'),
 ('LED.DSPLY', 'LED DISPLAY', 'LED display.'),
 ('LED.INFRD', 'LED, INFRARED', 'Infrared LED (as used in a remote-control transmitter).'),
 ('MODUL.RF', 'MODULATOR, RF', 'RF modulator.'),
 ('PHOT.CPL', 'PHOTO COUPLER', 'Photocoupler (opto-isolator): passes a signal across an electrical isolation gap using light.'),
 ('PHOT.INTR', 'PHOTO INTERRUPTER', 'Photo-interrupter: a slotted light sensor that detects something passing through the slot.'),
 ('PHOT.RFLCT', 'PHOTO REFLECTOR', 'Photo-reflector: a light sensor that detects a reflecting surface in front of it.'),
 ('PIN.TEST', 'PIN, TEST POINT', 'Test-point pin.'),
 ('PLST.RIVET', 'PLASTIC RIVET', 'Plastic rivet.'),
 ('R.ARRAY', 'RESISTOR ARRAY', 'Several resistors in one package.'),
 ('R.CAR', 'CARBON RESISTOR', 'Carbon-film resistor: the ordinary small resistor. The 1/6W and 1/4W ones are not listed individually (see the note on this page).'),
 ('R.CAR.CHP', 'CHIP RESISTOR', 'Surface-mount (chip) resistor.'),
 ('R.CAR.FP', 'FLAME PROOF CARBON RESISTOR', 'Flame-proof carbon resistor: a carbon-film resistor with a coating that will not catch fire if a fault overheats it. Replace only with a flame-proof type.'),
 ('R.FUS', 'FUSABLE RESISTOR', 'Fusible resistor: a resistor designed to open safely, like a fuse, when overloaded. Never replace it with an ordinary resistor.'),
 ('R.MTL.CHP', 'CHIP METAL FILM RESISTOR', 'Surface-mount metal-film resistor (close tolerance).'),
 ('R.MTL.FLM', 'METAL FILM RESISTOR', 'Metal-film resistor: more precise and quieter than carbon film.'),
 ('R.MTL.OXD', 'METAL OXIDE FILM RESISTOR', 'Metal-oxide film resistor: a power resistor that tolerates heat.'),
 ('R.MTL.PLAT', 'METAL PLATE RESISTOR', 'Metal-plate resistor: a low-value power resistor, typically the emitter resistors of a power amplifier.'),
 ('RSNR.CE', 'CERAMIC RESONATOR', 'Ceramic resonator: sets the clock frequency of a microprocessor (cheaper and less exact than a crystal).'),
 ('RSNR.CRYS', 'CRYSTAL RESONATOR', 'Quartz crystal: sets an exact clock frequency.'),
 ('R.TW.CEM', 'TWIN CEMENT FIXED RESISTOR', 'Two cement-cased power resistors in one body.'),
 ('R.WW', 'WIRE WOUND RESISTOR', 'Wire-wound power resistor.'),
 ('SCR.BND.HD', 'BIND HEAD B-TITE SCREW', 'Bind-head B-tite (thread-forming) screw.'),
 ('SCR.BW.HD', 'BW HEAD TAPPING SCREW', 'Self-tapping screw with a washer-style (BW) head.'),
 ('SCR.CUP', 'CUP TITE SCREW', 'Cup-tite screw.'),
 ('SCR.TERM', 'SCREW TERMINAL', 'Screw terminal: a board-mounted threaded post a wire or bar is screwed to.'),
 ('SCR.TR', 'SCREW, TRANSISTOR', 'Transistor mounting screw.'),
 ('SUPRT.PCB', 'SUPPORT, P.C.B.', 'Circuit-board support (stand-off).'),
 ('SURG.PRTCT', 'SURGE PROTECTOR', 'Surge protector: absorbs voltage spikes.'),
 ('SW.TACT', 'TACT SWITCH', 'Tact switch: the small click-action push-button behind a front-panel key.'),
 ('SW.LEAF', 'LEAF SWITCH', 'Leaf switch.'),
 ('SW.LEVER', 'LEVER SWITCH', 'Lever switch.'),
 ('SW.MICRO', 'MICRO SWITCH', 'Micro switch.'),
 ('SW.PUSH', 'PUSH SWITCH', 'Push switch.'),
 ('SW.RT.ENC', 'ROTARY ENCODER', 'Rotary encoder: an endlessly turning knob that sends step pulses to the microprocessor.'),
 ('SW.RT.MTR', 'ROTARY SWITCH WITH MOTOR', 'Motor-driven rotary switch.'),
 ('SW.RT', 'ROTARY SWITCH', 'Rotary switch.'),
 ('SW.SLIDE', 'SLIDE SWITCH', 'Slide switch.'),
 ('TERM.SP', 'SPEAKER TERMINAL', 'Speaker terminal.'),
 ('TERM.WRAP', 'WRAPPING TERMINAL', 'Wire-wrap terminal: a row of square posts that wires are wrapped (or soldered) onto.'),
 ('THRMST.CHP', 'CHIP THERMISTOR', 'Surface-mount thermistor (a resistor whose value changes with temperature).'),
 ('TR.CHP', 'CHIP TRANSISTOR', 'Surface-mount transistor.'),
 ('TR.DGT', 'DIGITAL TRANSISTOR', 'Digital transistor: a transistor with its bias resistors built in, used as an on/off switch.'),
 ('TR.DGT.CHP', 'CHIP DIGITAL TRANSISTOR', 'Surface-mount digital transistor.'),
 ('TRANS', 'TRANSFORMER', 'Transformer.'),
 ('TRANS.PULS', 'PULSE TRANSFORMER', 'Pulse transformer (e.g. on a coaxial digital-audio input or output).'),
 ('TRANS.PWR', "POWER TRANSFORMER ASS'y", 'Power transformer assembly: the mains transformer.'),
 ('TUNER.AM', 'TUNER PACK, AM', 'AM tuner module.'),
 ('TUNER.FM', 'TUNER PACK, FM', 'FM tuner module.'),
 ('TUNER.PK', 'FRONT-END TUNER PACK', 'Tuner front-end module.'),
 ('VR', 'ROTARY POTENTIOMETER', 'Rotary potentiometer (a variable resistor turned by a knob).'),
 ('VR.MTR', 'POTENTIOMETER WITH MOTOR', 'Motor-driven potentiometer: the main volume control that the remote can turn.'),
 ('VR.SW', 'POTENTIOMETER WITH ROTARY SW', 'Potentiometer combined with a rotary switch.'),
 ('VR.SLIDE', 'SLIDE POTENTIOMETER', 'Slide potentiometer.'),
 ('VR.TRIM', 'TRIMMER POTENTIOMETER', 'Trimmer potentiometer: a small preset adjusted with a screwdriver (e.g. for idling current).'),
]
# description types that appear on pdf pages 63-66 but are NOT in the printed abbreviation table
UNLISTED = [
 ('P.C.B.', 'Printed circuit board assembly: the complete board with its parts fitted, orderable as one item (shaded rows).'),
 ('IC', 'Integrated circuit.'),
 ('TR', 'Transistor. The letters after the type number (e.g. "Q,R") are the allowed gain (hFE) ranks.'),
 ('DIODE', 'Diode.'),
 ('PIN', 'Pin (here IMSA-6024-03E, a board-mounted contact pin).'),
]

HOMO = str.maketrans('СВЗРЕМАОТНКХІ', 'CB3PEMAOTHKXI')
def ocr_fix_counts(tx, by):
    """how many OCR-draft rows differ from the proofread transcription (pass-1 corrections), by field"""
    c = dict(rows=0, ref=0, partNo=0, type=0, desc=0, mark=0, homoglyphOnly=0)
    for key, t in tx.items():
        for i, r in enumerate(t):
            o = by[key][i]
            od = ''.join(w[1] for w in o['desc'])
            pairs = dict(ref=(o['ref'], r['ref']), partNo=(o['partNo'], r['partNo']), type=(o['type'], r['type']),
                         desc=(od, r['desc']), mark=(o['mark'].replace('★', '*'), r['mark']))
            bad = False; hard = False
            for f, (a, b) in pairs.items():
                a = a.replace(' ', ''); b = b.replace(' ', '')
                if a != b:
                    c[f] += 1; bad = True
                    if a.translate(HOMO) != b: hard = True
            if bad:
                c['rows'] += 1
                if not hard: c['homoglyphOnly'] += 1
    return c

CONF = {'SCR.BW.HD': 'low', 'SCR.CUP': 'low', 'SCR.BND.HD': 'medium', 'L.DTCT': 'medium', 'L.EMIT': 'medium', 'FLTR.COMB': 'medium',
        'C.CE.SMI': 'medium', 'C.MP': 'medium', 'TRANS.PULS': 'medium', 'R.MTL.PLAT': 'medium', 'COIL.OUTPT': 'medium', 'C.POLY': 'medium',
        'DSCR.CE': 'medium', 'CN.CANNON': 'medium', 'JUMPER.TST': 'medium', 'SW.RT.MTR': 'medium'}
EXPL_OVERRIDE = {
    'SCR.BW.HD': 'A tapping (self-threading) screw with a "BW" head: Yamaha\'s code for the head style; the manual does not expand it.',
    'SCR.CUP': '"Cup tite" screw: one of Yamaha\'s self-tapping screw styles; the manual does not describe it further.',
    'SCR.BND.HD': 'Bind-head B-tite screw: a thread-forming screw with a low, rounded ("bind") head.',
}

def abbr_boxes(im62):
    """tight, speck-proof ink boxes of the 2 x 55 abbreviation lines on pdf page 62"""
    out = []
    for (x0, x1) in ((215, 1290), (1300, 2420)):
        prof = im62[715:3030, x0:x1].sum(axis=1); bands = []; inb = False
        for i, c in enumerate(prof):
            y = i + 715
            if c > 1 and not inb: inb = True; s = y
            elif c <= 1 and inb:
                inb = False
                if y - s >= 10: bands.append((s, y))
        assert len(bands) == 55, len(bands)
        for (s, e) in bands:
            sub = im62[s:e, x0:x1]
            cs = np.convolve(sub.sum(axis=0), np.ones(7, dtype=int), mode='same')
            xs = np.where((cs >= 12) & (sub.sum(axis=0) >= 1))[0]
            out.append([int(x0 + xs[0]), int(s), int(xs[-1] - xs[0] + 1), int(e - s)])
    return out

def main():
    tx = load_tx()
    draft = json.load(open(f'{TMP}/T16-draft.json'))
    by = {}
    for r in draft: by.setdefault(f"{r['page']}{r['col']}", []).append(r)
    rows = []; board = None
    stats = dict(rows=0, rowsPerPage={}, rowsPerPageColumn={}, rowsPerBoard={}, rowsPerBoardPage={})
    imgs = {}
    for key in ('63L', '63R', '64L', '64R', '65L', '65R', '66L', '66R'):
        pg = int(key[:2]); col = key[2]
        if pg not in imgs: imgs[pg] = np.array(Image.open(f'{ROOT}/work/pages/full/p-{pg}.png').convert('L')) < 128
        t = tx[key]; d = by[key]
        assert len(t) == len(d), (key, len(t), len(d))
        for i, r in enumerate(t):
            is_assy = r['type'] == 'P.C.B.'
            printed = r['desc']                       # exactly as printed, single-spaced ('u' for micro, remark attached)
            full = micro(printed)
            p = parse_desc(r['type'], full, is_assy)
            desc = MARKET_RE.sub('', full).strip()     # trailing market restriction lives in remarks/markets
            if is_assy: board = desc
            o = dict(board=board, ref=(r['ref'] or None), partNo=r['partNo'], type=r['type'], desc=desc)
            if printed != desc: o['descPrinted'] = printed
            p.pop('assembly', None)
            for k in ('value', 'rating', 'model', 'rank', 'pins', 'size', 'remarks', 'markets'):
                if k in p: o[k] = p[k]
            assert r['mark'] in ('', '*'), r
            o['new'] = r['mark'] == '*'
            o['safety'] = False; o['notInAssy'] = False
            o['isAssembly'] = is_assy
            o['manualPage'] = MANUAL[pg]; o['col'] = col; o['row'] = i
            o['src'] = [pg] + row_bbox(imgs[pg], pg, col, d[i]['cy'], bool(r['mark']), is_assy)
            rows.append(o)
            sp = str(pg)
            stats['rowsPerPage'][sp] = stats['rowsPerPage'].get(sp, 0) + 1
            stats['rowsPerPageColumn'].setdefault(sp, {}); stats['rowsPerPageColumn'][sp][col] = stats['rowsPerPageColumn'][sp].get(col, 0) + 1
            stats['rowsPerBoard'][board] = stats['rowsPerBoard'].get(board, 0) + 1
            stats['rowsPerBoardPage'].setdefault(board, {}); stats['rowsPerBoardPage'][board][sp] = stats['rowsPerBoardPage'][board].get(sp, 0) + 1
    # ---- extractor's remarks on individual rows (kind: derived / general; never manual text) ----
    MK = {'U': 'U.S.A.', 'C': 'Canada', 'R': 'General', 'T': 'China', 'A': 'Australia', 'B': 'British', 'G': 'European'}
    fr = set(r['ref'] for r in rows if r['board'] == 'FUNCTION' and r['ref']); mr = set(r['ref'] for r in rows if r['board'] == 'MAIN' and r['ref'])
    both = fr & mr
    for r in rows:
        if r['isAssembly']:
            r['explain'] = dict(text=f"Shaded row: the complete P.C.B. {r['board']} circuit-board assembly (board with its parts fitted) for the "
                                     + ', '.join(MK[m] for m in r['markets']) + f" model{'s' if len(r['markets']) > 1 else ''}. Order the assembly that matches the set's market code.",
                                kind='derived', basis='shaded assembly row + market codes listed in the extraction guide', confidence='high')
        if r['ref'] in both:
            other = 'MAIN' if r['board'] == 'FUNCTION' else 'FUNCTION'
            r['refAlsoOn'] = [other]
            r['note'] = f"The parts list also prints a {r['ref']} under P.C.B. {other}, with a different part number. Always pair this reference with its board."
        if r['ref'] is None and not r['isAssembly']:
            r['note'] = 'Printed with an empty Schm Ref. cell: board hardware with no schematic reference.'
        if r['ref'] == 'IC1' and r['board'] == 'FUNCTION':
            r['function'] = 'CPU'
            r['note'] = 'The manual gives only "CPU" as the description (no maker type number): this is the programmed system-control microprocessor, so it can only be ordered by the Yamaha part number.'
        if r['ref'] == 'CB305':
            r['note'] = 'Printed as "FE" at the left of the cell and "21P TE" at the right, with a wide gap between.'
        if r['ref'] == 'C21' and r['board'] == 'FUNCTION':
            r['note'] = '47000 µF (0.047 F) at 5.5 V is the size and rating of a memory back-up "super capacitor", not an ordinary smoothing capacitor. (General electronics knowledge, medium confidence; not stated on this page.)'
        if r['type'] == 'DIODE.ZENR':
            r['note'] = 'Printed as type number, taping code and zener voltage run together (UDZ x.xB + TE-17, then the voltage).'
    for (b, ref) in set((r['board'], r['ref']) for r in rows if r['ref']):
        grp = [r for r in rows if r['board'] == b and r['ref'] == ref]
        if len(grp) > 1:
            for r in grp:
                others = [g for g in grp if g is not r]
                r['marketVariantOf'] = ref
                r['note'] = (f"{ref} is fitted with a different part depending on market: this row applies to {r['remarks']}; "
                             + '; '.join(f"{g['partNo']} {g['type']} applies to {g['remarks']}" for g in others) + '.')
    c563 = [r for r in rows if r['ref'] == 'C563'][0]
    c563['note'] = ('Last row of pdf page 66. The (UC) alternative for C563 (the C.MYLAR part, as for C553-C560) is the first row of the next page, '
                    'pdf page 67 (manual page 79), which belongs to the next parts file.')
    c563['marketVariantOf'] = 'C563'
    stats['rows'] = len(rows)
    stats['assemblyRows'] = sum(r['isAssembly'] for r in rows)
    stats['newParts'] = sum(r['new'] for r in rows)
    stats['safetyParts'] = 0; stats['notInAssy'] = 0
    stats['marketRestrictedRows'] = sum(1 for r in rows if r.get('markets'))
    stats['rowsWithoutRef'] = sum(1 for r in rows if r['ref'] is None and not r['isAssembly'])
    stats['distinctPartNos'] = len(set(r['partNo'] for r in rows))
    stats['refsUsedOnBothBoards'] = sorted(both, key=lambda x: (re.match(r'[A-Z]+', x).group(), int(re.search(r'\d+', x).group())))
    dup = {}
    for r in rows:
        if r['ref']: dup.setdefault((r['board'], r['ref']), []).append(r.get('remarks', ''))
    stats['refsWithMarketVariants'] = {f'{b} {ref}': v for (b, ref), v in dup.items() if len(v) > 1}
    used = sorted(set(r['type'] for r in rows))
    stats['typesUsed'] = {t: sum(1 for r in rows if r['type'] == t) for t in used}
    stats['imageRowCountCheck'] = ('Rows were counted on the page images independently of the OCR: the text bands in the PART NO. column of each table column were '
                                   'detected by pixel projection (53 bands per full column, 49 in 65L; the 2 shaded rows of 63L and the 4 of 65R each merge into one band) '
                                   'and agree with the row counts here. The margin left of every row was also tested for ink: exactly the 32 rows flagged new have a mark there, each '
                                   'an asterisk (seen on the proof sheets); the only other margin ink is scan specks and the binding shadow at the page edge, so no row on these pages '
                                   'carries the safety triangle or "#". 65L has 49 rows because the FUNCTION list ends there (the rest of the column is blank).')
    fx = ocr_fix_counts(tx, by)
    stats['proofreading'] = dict(
        pass1=dict(method='Every row read from 1.4x image crops of each table column and typed out; then diffed against the OCR draft.',
                   ocrDraftRowsCorrected=fx['rows'], ofWhichHomoglyphOnly=fx['homoglyphOnly'],
                   byField=dict(ref=fx['ref'], partNo=fx['partNo'], type=fx['type'], desc=fx['desc'], mark=fx['mark'])),
        pass2=dict(method='Independent second pass: every one of the 420 rows re-compared, JSON text rendered beside the strip cut from the page image (24 sheets), '
                          'plus enlarged sheets for the rows whose description did not fit the sheet (zeners, market-restricted rows).', corrections=0),
        pass3=dict(method='Third reading by a different OCR engine (tesseract) on every ref / part-number / description cell; each of its 40 part-number and 21 ref '
                          'disagreements was re-examined on the image (the non-trivial ones at 3x zoom) and every one was a tesseract misread (it confuses i/1, T/I, U/V, 0/Q, 5/S '
                          'on this typeface; its description readings were too noisy to arbitrate). All 37 rows whose part number occurs only once, and the 20 longest descriptions, '
                          'were also checked on enlarged crops. Structural checks: every part number maps to exactly one type+description within this file, and the 236 rows '
                          'in parts-c.json / parts-d.json that share a part number with this file agree with it.', corrections=0))
    # ---- abbreviations (pdf page 62) ----
    im62 = np.array(Image.open(f'{ROOT}/work/pages/full/p-62.png').convert('L')) < 128
    boxes = abbr_boxes(im62)
    assert len(boxes) == len(ABBR) == 110
    abbreviations = []
    for i, (a, m, e) in enumerate(ABBR):
        abbreviations.append(dict(abbr=a, meaning=m, explain=EXPL_OVERRIDE.get(a, e), explainKind='general', explainConfidence=CONF.get(a, 'high'),
                                  col='L' if i < 55 else 'R', usedInThisFile=stats['typesUsed'].get(a, 0), src=[62] + boxes[i]))
    stats['abbreviations'] = len(abbreviations)
    listed = set(a for a, _, _ in ABBR)
    unlisted = [dict(abbr=a, explain=e, kind='general', confidence='high', usedInThisFile=stats['typesUsed'][a],
                     note='Used in the Description column of pdf pages 63-66 but absent from the printed abbreviation table on pdf page 62.') for a, e in UNLISTED]
    assert set(a for a, _ in UNLISTED) == set(used) - listed, (set(used) - listed)
    # ---- page notes ----
    def N(pg, role, text, bbox, **kw):
        d = dict(pdfPage=pg, manualPage=MANUAL[pg], role=role, text=text)
        d.update(kw); d['src'] = dict(pdfPage=pg, manualPage=MANUAL[pg], bbox=bbox)
        return d
    page_notes = [
        N(62, 'title', 'PARTS LIST', [247, 343, 601, 72]),
        N(62, 'title', '■ ELECTRICAL PARTS', [247, 441, 643, 62]),
        N(62, 'warning', '■ WARNING\nComponents having special characteristics are marked ⚠ and must be replaced with parts having specifications equal to those originally installed.',
          [1054, 307, 1205, 123],
          plain='Warning: a part marked with the warning triangle is safety-critical. Replace it only with the exact Yamaha part, or one whose specifications are identical, never a "near enough" substitute. These are the parts that protect against fire and electric shock.',
          note='The mark is printed as a triangle with an exclamation mark inside it (the "safety" flag of each row). No row on pdf pages 63-66 carries it; later pages of the list do.'),
        N(62, 'note', '● Carbon resistors (1/6W or 1/4W) are not included in the ELECTRICAL PARTS List. For the part Nos. of the carbon resistors refer to the last page.',
          [1054, 450, 1209, 75],
          plain='Ordinary small carbon resistors (1/6 W and 1/4 W) are not listed board by board. To order one, read its value from the schematic and look that value up in the carbon-resistor table on the last page of the manual.',
          refs=[dict(what='PARTS LIST FOR CARBON RESISTORS', manualPage=104, pdfPage=90, kind='derived', basis='"the last page" = the carbon-resistor list, per the page map in the extraction guide', confidence='high')]),
        N(62, 'note', '● Chip resistors and chip metal film resistors are listed on page 91.', [1054, 547, 1009, 38],
          plain='Surface-mount (chip) resistors, including chip metal-film ones, are not listed board by board either: they are all in one table on manual page 91.',
          refs=[dict(what='chip resistor table', manualPage=91, pdfPage=78, kind='derived', basis='manual page 91 is on the A3 spread at pdf page 78, per the page map in the extraction guide', confidence='high')]),
        N(62, 'heading', 'ABBREVIATIONS IN THIS LIST ARE AS FOLLOWS :', [245, 634, 991, 30],
          plain='The short codes in the Description column of the list (C.EL, R.CAR.FP, …) stand for the part types in this table.'),
        N(62, 'note', 'Note) Those parts marked with "#" are not included in the P.C.B. ass\'y.', [241, 3116, 1145, 44],
          plain='A part marked "#" does not come with the replacement circuit-board assembly. If you order a complete board, order that part separately or move it over from the old board.',
          note='No row on pdf pages 63-66 carries the "#" mark.'),
    ]
    for pg in (63, 64, 65, 66):
        im = imgs[pg]
        xs, ys = ink_extent(im[290:400, 700:1800])
        page_notes.append(N(pg, 'boardHeading', HEADER[pg], [int(700 + xs[0]), int(290 + ys[0]), int(xs[1] - xs[0] + 1), int(ys[1] - ys[0] + 1)],
                            plain={63: 'Parts fitted on the FUNCTION circuit board.', 64: 'Parts fitted on the FUNCTION circuit board (continued).',
                                   65: 'Left column: the end of the FUNCTION board list. Right column: the MAIN board list begins at the four shaded assembly rows.',
                                   66: 'Parts fitted on the MAIN circuit board (continued; the list carries on over the following pages).'}[pg]))
        for ci, col in enumerate('LR'):
            lb = LB[pg][ci]
            hx = lb + 1; page_notes.append(N(pg, 'columnHeader', 'Schm Ref. | PART NO. | Description', [hx, 418, 928, 97], col=col))
            xs, ys = ink_extent(im[3196:3250, lb - 10:lb + 260])
            page_notes.append(N(pg, 'footnote', '* New Parts', [int(lb - 10 + xs[0]), int(3196 + ys[0]), int(xs[1] - xs[0] + 1), int(ys[1] - ys[0] + 1)], col=col,
                                plain='A "*" in the margin left of a row marks a "New Part": a part number newly registered for this model when the manual was issued, so older Yamaha parts catalogues will not list it.',
                                plainKind='derived', basis='the footnote says only "New Parts"; the explanation is the usual meaning of this mark in Yamaha service manuals', confidence='medium'))
    for pg in (62, 63, 64, 65, 66):
        o = json.load(open(f'{ROOT}/work/ocr/p-{pg}.json'))
        for l in o['lines']:
            if l['t'] == 'DSP-A1':
                page_notes.append(N(pg, 'sideTab' if l['h'] > l['w'] else 'runningHead', 'DSP-A1', [l['x'], l['y'], l['w'], l['h']]))
            elif l['t'] == str(MANUAL[pg]) and l['y'] > 3200:
                page_notes.append(N(pg, 'pageNumber', str(MANUAL[pg]), [l['x'], l['y'], l['w'], l['h']]))
    doc = ("Electrical parts list, part A: pdf pages 62-66 (manual pages 74-78, as printed on the pages). `rows` holds every printed row of the P.C.B. FUNCTION list "
           "(pdf 63, 64 and the left column of 65; 261 rows) and the first part of the P.C.B. MAIN list (right column of 65 and all of 66; 159 rows; MAIN continues on "
           "pdf page 67 in the next parts file), in printed order: page, then left column top-to-bottom, then right column. One printed row = one object, fields per "
           "work/tasks/PARTS_SCHEMA.md: board; ref (null when the Schm Ref. cell is empty: the shaded assembly rows and the two un-referenced hardware rows that end the "
           "FUNCTION list); partNo; type (the abbreviation column); desc (everything printed after the type EXCEPT a trailing market restriction, which is in "
           "`remarks`/`markets`); value/rating when the row has them; new ('*' = New Parts), safety (warning-triangle mark) and notInAssy ('#'), the last two occur on "
           "no row of these pages; isAssembly (shaded P.C.B. assembly rows); src = [pdfPage, x, y, w, h] in 300-dpi page pixels (tight ink box of the row including its "
           "'*'; for shaded rows the whole shaded band). "
           "Transcription conventions (same as the sibling parts files): part numbers are exactly as printed, including the lower-case 'i' this typeface uses in numbers "
           "such as Vi845900, iA093320, iC174020, upper-case it when searching a parts database; the list prints micro as 'u' (0.1uF, uPC4570G2) and it is stored as 'µ'; "
           "the typeface pads '.' and ',' to full width ('0. 1uF', 'C. CE. M. CHP', 'Q, R') and that padding is removed; '1.5KΩ' keeps the printed capital K. "
           "Fields added beyond the schema: `descPrinted` (only where it differs from `desc`: the description exactly as printed, single-spaced; with the printed 'u' and "
           "with the market restriction attached the way the list prints it, e.g. '0.022uF 50V(RTABG)'); `manualPage`; `col` ('L'/'R' table column on the page) and `row` "
           "(0-based position from the top of that column; 53 rows per full column at 50 px pitch); `model` (manufacturer type number when the description carries one: "
           "ICs, transistors, diodes, the motor-driven pot, the ECQ film capacitors, fuse clips, wrap terminal); `rank` (transistor hFE rank letters printed after the "
           "type, e.g. 'Q,R'); `pins` (pole count for connector rows printed 'nP'); `size` (the SCR.TERM dimension); `function` (the function word the manual prints "
           "instead of a type number: IC1 'CPU'); for DIODE.ZENR rows `model` is the type with its taping code and `rating` the printed zener voltage; `refAlsoOn` (the "
           "other board on which the list prints the same reference for a different part; C107 and C112-C118 exist on both FUNCTION and MAIN, so a reference is only "
           "unique together with its board); `marketVariantOf` (rows that are one of several market-dependent alternatives for the same reference); `note` (the "
           "extractor's remark on that row; derived/general, never manual text); `explain` on the assembly rows ({text, kind, basis, confidence}). "
           "`abbreviations` is the complete 'ABBREVIATIONS IN THIS LIST' table of pdf page 62 to 110 entries, left printed column (55) then right (55), printed order: "
           "`abbr` and `meaning` are verbatim (including the manual's own spellings such as 'FUSABLE', 'C.CE.SAFTY', 'LC FILTER ,EMI', \"ASS'y\"); `explain` is a "
           "plain-language gloss added by the extractor (`explainKind` 'general' + `explainConfidence`; not from the manual); `usedInThisFile` = rows of this file using "
           "it; src = [62, x, y, w, h]. `typesNotInAbbreviationTable` lists the Description-column type words used on these pages that the printed table does not define "
           "(P.C.B., IC, TR, DIODE, PIN). `pageNotes` holds every other piece of printed text on the five pages (titles, the WARNING, the two bullet notes, the '#' note, "
           "each page's board heading, the table column headers, the '* New Parts' footnote under each table column, running head, side tab and page number): `role` says "
           "which, `text` is verbatim, `plain` is a rewrite for non-technical readers, `src` = {pdfPage, manualPage, bbox}. `stats` gives row counts per page, per page "
           "column, per board and per board+page, counts of marks and of each type, the cross-board duplicate references, and the proofreading record.")
    out = {'_doc': doc, '_task': 'T16', '_pages': [62, 63, 64, 65, 66],
           'pages': [dict(pdfPage=p, manualPage=MANUAL[p], heading=('PARTS LIST / ■ ELECTRICAL PARTS' if p == 62 else HEADER[p]),
                          boards=({62: [], 63: ['FUNCTION'], 64: ['FUNCTION'], 65: ['FUNCTION', 'MAIN'], 66: ['MAIN']}[p]),
                          rows=stats['rowsPerPage'].get(str(p), 0)) for p in (62, 63, 64, 65, 66)],
           'markets': MK,
           'rows': rows, 'abbreviations': abbreviations, 'typesNotInAbbreviationTable': unlisted, 'pageNotes': page_notes, 'stats': stats}
    json.dump(out, open(f'{ROOT}/data/manual/parts-a.json', 'w'), ensure_ascii=False, indent=2)
    print(json.dumps({k: v for k, v in stats.items() if k not in ('typesUsed',)}, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    main()
