"""Shared helpers and source references for the SYNTH-diagnosis build (troubleshooting / journeys / symptoms).
Every src below was read from data/manual/*.json (bbox copied from the extraction) or, for sheets still being
extracted (pdfPage 56, 59, 60, 61 and the T07 block diagram), from my own crops of work/pages/full/p-NN.png
(those carry kind 'derived' at the point of use and are listed in data/notes/SYNTH-diagnosis.md).
"""
import json, os

ROOT = '/Users/karan-vijayakumar/Downloads/dsp-a1'
VIDEO_URL = 'https://www.youtube.com/watch?v=i4gIRO4OwXs'


def S(pdf, manual=None, bbox=None):
    d = {'pdfPage': pdf}
    if manual is not None:
        d['manualPage'] = manual
    if bbox is not None:
        d['bbox'] = bbox
    return d


# ---------------------------------------------------------------- manual references (kind manual unless noted)
R = {
    # front matter / procedures
    'internal-view': S(8, 6, [425, 405, 870, 1125]),
    'dis-rear-ground-note': S(9, 7, [1292, 399, 944, 193]),
    'dis-p1': S(8, 6, [270, 1922, 950, 132]),
    'dis-p2': S(8, 6, [270, 2104, 950, 130]),
    'dis-p3': S(8, 6, [270, 2286, 950, 176]),
    'dis-p4': S(9, 7, [205, 418, 950, 135]),
    'dis-p5': S(9, 7, [205, 1308, 960, 125]),
    'dis-p6': S(9, 7, [205, 2294, 960, 122]),
    'fig1': S(8, 6, [1370, 1900, 935, 1320]),
    'fig1-black': S(8, 6, [273, 2530, 842, 682]),
    'fig2': S(9, 7, [820, 620, 1290, 750]),
    'fig3': S(9, 7, [715, 1505, 955, 770]),
    'fig4': S(9, 7, [810, 2490, 900, 660]),
    'idle-precond': S(10, 8, [272, 600, 1070, 95]),
    'idle-table': S(10, 8, [277, 718, 1826, 399]),
    'idle-fig': S(10, 8, [322, 1466, 1175, 1620]),
    'idle-center-row': S(10, 8, [277, 868, 1825, 49]),
    'idle-rearl-row': S(10, 8, [277, 918, 1825, 49]),
    # DIAG
    'diag-intro': S(11, 9, [205, 410, 2010, 100]),
    'diag-start': S(11, 9, [205, 620, 2010, 150]),
    'diag-opening': S(11, 9, [205, 815, 2010, 690]),
    'prot-intro': S(11, 9, [205, 1530, 2010, 270]),
    'prot-I': S(11, 9, [334, 1870, 1940, 250]),
    'prot-PS': S(11, 9, [334, 2100, 1940, 520]),
    'prot-DC': S(11, 9, [334, 2323, 1940, 410]),
    'prot-TMP': S(11, 9, [334, 2543, 1940, 430]),
    'prot-history': S(11, 9, [226, 2798, 920, 412]),
    'prot-other': S(11, 9, [1150, 3020, 1130, 190]),
    'diag-operation': S(12, 10, [265, 420, 1900, 660]),
    'menu-table': S(12, 10, [272, 1168, 2030, 1260]),
    'diag-cancel': S(12, 10, [262, 2570, 1900, 290]),
    'diag-caution': S(12, 10, [262, 2892, 1900, 150]),
    'tc-digital': S(13, 11, [580, 560, 1700, 672]),
    'tc-path': S(13, 11, [580, 560, 1700, 65]),
    'tc-ac3dec': S(13, 11, [580, 625, 1700, 65]),
    'tc-dts': S(13, 11, [580, 692, 1700, 65]),
    'tc-subcpu': S(13, 11, [580, 775, 1700, 65]),
    'tc-dir': S(13, 11, [580, 842, 1700, 65]),
    'tc-cdsp': S(13, 11, [580, 905, 1700, 65]),
    'tc-dac': S(13, 11, [580, 970, 1700, 200]),
    'tc-con7': S(13, 11, [580, 1172, 1700, 60]),
    'tc-ac3': S(13, 11, [580, 1235, 1700, 335]),
    'tc-rf': S(13, 11, [580, 1300, 1700, 68]),
    'tc-ac3src': S(13, 11, [580, 1368, 1700, 200]),
    'tc-prologic': S(13, 11, [580, 1570, 1700, 130]),
    'tc-sram': S(13, 11, [580, 1702, 1700, 70]),
    'tc-evol': S(13, 11, [580, 1772, 1700, 68]),
    'tc-protect': S(13, 11, [580, 1842, 1700, 210]),
    'tc-footnote': S(13, 11, [580, 2125, 1710, 270]),
    'gen-cond': S(14, 12, [262, 418, 2040, 140]),
    'menu1': S(14, 12, [262, 598, 2090, 2560]),
    'menu2': S(15, 13, [220, 425, 2100, 280]),
    'menu3': S(17, 15, [222, 418, 2060, 2420]),
    'menu4': S(18, 16, [268, 408, 2060, 2490]),
    'menu5': S(19, 17, [215, 408, 2100, 2290]),
    'menu6': S(20, 18, [262, 395, 2040, 1445]),
    'menu7': S(20, 18, [262, 1950, 2040, 1100]),
    'menu8': S(21, 19, [226, 398, 1870, 790]),
    'menu9': S(21, 19, [215, 1400, 2040, 1680]),
    'menu9-normals': S(21, 19, [215, 2199, 1100, 230]),
    'menu9-thm': S(21, 19, [215, 2944, 2060, 88]),
    'menu9-reckey': S(21, 19, [215, 2851, 2060, 90]),
    'menu10': S(22, 20, [262, 400, 2040, 2790]),
    'menu10-check': S(23, 21, [233, 476, 2023, 222]),
    'menu11': S(23, 21, [226, 770, 1870, 705]),
    'display-data': S(23, 21, [228, 1612, 870, 142]),
    # SET MENU (pdfPage 7)
    'set-center': S(7, 5, [216, 509, 1682, 42]),
    'set-frontmix': S(7, 5, [216, 677, 1682, 42]),
    'set-mainlevel': S(7, 5, [216, 719, 1682, 42]),
    'set-lfe': S(7, 5, [216, 635, 1682, 42]),
    'set-memguard': S(7, 5, [216, 1466, 1682, 42]),
    'set-dimmer': S(7, 5, [216, 1593, 1682, 42]),
    'set-table': S(7, 5, [216, 468, 1682, 1167]),
    # IC data
    'ic1-pin65': S(26, 24, [270, 2365, 2080, 50]),
    'ic1-pin30': S(26, 24, [270, 617, 2080, 50]),
    'ic1-pin31': S(26, 24, [270, 666, 2080, 50]),
    'ic1-pin34': S(26, 24, [270, 815, 2080, 50]),
    # schematics already extracted (kind manual for printed facts; my readings are flagged derived)
    'sch-func-cpu': S(57, 69, [1090, 3320, 620, 720]),
    'sch-func-cpuan': S(57, 69, [560, 3570, 525, 500]),
    'sch-func-cpuprot': S(57, 69, [1760, 3740, 420, 500]),
    'sch-func-backup': S(57, 69, [1085, 4370, 350, 330]),
    'sch-func-reset': S(57, 69, [880, 4270, 205, 520]),
    'sch-func-pdd': S(57, 69, [590, 4400, 285, 480]),
    'sch-func-ic5': S(57, 69, [6560, 3950, 520, 390]),
    'sch-func-swctl': S(57, 69, [5280, 3910, 1800, 560]),
    'sch-func-hpfmain': S(57, 69, [5500, 1300, 500, 560]),
    'sch-func-audiomute': S(57, 69, [6150, 1380, 480, 480]),
    'sch-func-mainout': S(57, 69, [6650, 1340, 330, 690]),
    'sch-func-volume': S(57, 69, [3430, 1440, 200, 2960]),
    'sch-func-connectors': S(57, 69, [150, 1880, 560, 2440]),
    'sch-func-cb1': S(57, 69, [7551, 2258, 26, 484]),
    'sch-func-levels': S(57, 69, [4600, 2010, 490, 2390]),
    'sch-dsp3-tube': S(58, 70, [1880, 2040, 2260, 300]),
    'sch-dsp3-drvA': S(58, 70, [2920, 690, 790, 760]),
    'sch-dsp3-drvB': S(58, 70, [2180, 2960, 890, 790]),
    'sch-dsp3-fil': S(58, 70, [500, 2010, 880, 590]),
    'sch-dsp3-cpuif': S(58, 70, [4170, 2670, 1380, 480]),
    'sch-dsp3-remote': S(58, 70, [1150, 4100, 480, 200]),
    'sch-dsp3-psw': S(58, 70, [1020, 3820, 270, 120]),
    'sch-dsp4-keys': S(58, 70, [5404, 3434, 917, 507]),
    'sch-dsp2': S(55, 67, [380, 440, 1910, 2060]),
    'sch-dsp2-cb': S(55, 67, [3650, 370, 1130, 1340]),
    'sch-dsp5-sel': S(54, 66, [2398, 1570, 295, 810]),
    'sch-dsp5-inputs': S(54, 66, [1100, 1295, 600, 2150]),
    # sheets still being extracted: my own crops (derived)
    'sch-main-relay': S(61, 73, [1170, 1020, 960, 740]),  # region speaker-relay-drive
    'sch-main-relay-contacts': S(61, 73, [5990, 560, 350, 4500]),  # region relay-contacts-dc-detect
    'sch-main-prd': S(61, 73, [1080, 1720, 190, 240]),  # region prd-dc-detect-clamp
    'sch-main-pri': S(61, 73, [5370, 1480, 420, 180]),
    'sch-main-mute': S(61, 73, [1320, 1760, 420, 360]),
    'sch-main-amps': S(61, 73, [3560, 615, 2425, 4205]),
    'sch-main-ps': S(61, 73, [480, 3110, 1010, 890]),
    'sch-main-fan': S(61, 73, [570, 3990, 850, 620]),
    'sch-main-vp': S(61, 73, [640, 4610, 600, 330]),
    'sch-main-mainl-idle': S(61, 73, [4600, 1400, 600, 120]),
    'sch-video5-frontamp': S(60, 72, [2490, 1070, 1710, 1815]),
    'sch-video-reg': S(60, 72, [4350, 1038, 1650, 1702]),
    'sch-video6-subps': S(60, 72, [5785, 2940, 1200, 1135]),
    'sch-video9-th601': S(60, 72, [7210, 4310, 640, 290]),
    'sch-video-osd': S(60, 72, [2890, 4480, 1430, 1200]),
    'sch-video-selector': S(60, 72, [600, 3450, 4300, 2350]),
    # block diagram (T07, in progress): node bboxes from data/manual/block-diagram.json
    'blk-protection': S(40, '38-39', [3126, 854, 165, 124]),
    'blk-fl': S(40, '38-39', [2948, 469, 133, 161]),
    'blk-power': S(41, '40-41', [3300, 1080, 750, 870]),
    'blk-speaker-relay': S(41, '40-41', [2767, 479, 96, 1838]),
    'blk-poweramps': S(41, '40-41', [2463, 479, 253, 1640]),
    'blk-fan': S(41, '40-41', [3309, 1609, 338, 102]),
    'blk-osd': S(41, '40-41', [3858, 2503, 182, 264]),
    'blk-digital-in': S(40, '38-39', [1170, 555, 632, 130]),
    # PCB drawings (board outlines and part positions from data/manual/pcb-a.json / pcb-b.json)
    'pcb-function': S(45, None, [975, 962, 3235, 1505]),
    'pcb-function-c21-ic5': S(45, None, [1900, 1200, 330, 330]),
    'pcb-function-ic1': S(45, None, [2600, 1200, 280, 270]),
    'pcb-function-vr101': S(45, None, [3250, 1390, 960, 290]),
    'pcb-dsp3': S(42, None, [1368, 730, 2730, 548]),
    'pcb-dsp3-v901': S(42, None, [1690, 825, 1850, 440]),
    'pcb-dsp3-u901': S(42, None, [3605, 1045, 137, 172]),
    'pcb-dsp4': S(42, None, [915, 2428, 1578, 232]),
    'pcb-dsp1': S(44, None, [948, 660, 1634, 2270]),
    'pcb-dsp2': S(43, None, [3826, 610, 692, 828]),
    'pcb-main1': S(48, None, [1010, 690, 3430, 2215]),
    'pcb-main3': S(49, None, [740, 885, 1150, 1430]),
    'pcb-main2': S(50, None, [905, 765, 1450, 935]),
    'pcb-video3': S(51, None, [745, 672, 990, 2045]),
    'pcb-video5': S(51, None, [3683, 575, 845, 1310]),
    'pcb-tonecon1': S(47, None, [432, 648, 2298, 742]),
    'rear-coupler': S(3, 1, [1197, 2730, 131, 133]),
    # astra-C review additions (each bbox checked on the 300-dpi page)
    'rear-coupler-block': S(3, 1, [1040, 2620, 500, 360]),     # whole COUPLER block with the PRE OUT / MAIN IN / CENTER names
    'leakage': S(3, 1, [210, 320, 2060, 1420]),                # TO SERVICE PERSONNEL 2: leakage current measurement (120 V models)
    'internal-view-key': S(8, 6, [395, 390, 1580, 1160]),      # internal view photo-drawing with its numbered board key
    'menu2-p16': S(16, 14, [205, 370, 2100, 2700]),            # DIAG 2 CDSP DIRECT / E. VOL FULL page (undecoded output, boosted levels)
    'pcb-tonecon2': S(47, None, [415, 2095, 2215, 690]),       # TONE CON (2): VR801, VR802, VR803, SW801
    'pcb-tonecon3': S(47, None, [825, 2188, 495, 285]),        # TONE CON (3): SW803 REC OUT selector
    'pcb-tonecon4': S(47, None, [2850, 2165, 665, 830]),       # TONE CON (4): SW301 input selector encoder
    'sch-main-fuse-table': S(61, 73, [6880, 380, 1400, 320]),  # MAIN 'CIRCUIT CHANGES BY MARKET' row 4: F101/F102
    'sch-video3-ye': S(60, 72, [4350, 1100, 730, 1640]),       # VIDEO (3) CB201 GY-GY AC 31.5 V and CB202 YE-BR-YE AC 15.7 V
    'pcb-video6-juc': S(52, '62-63', [1000, 878, 1212, 625]),   # VIDEO (6) J, U, C drawing: F102 in clips CB106 / CB104
    'pcb-video6-rt': S(52, '62-63', [3015, 905, 1225, 620]),    # VIDEO (6) R, T drawing: F102 in clips CB106 / CB104, plus F101
    'pcb-video6-g': S(52, '62-63', [975, 2357, 1220, 630]),     # VIDEO (6) G drawing: F102 in holders CB106 / CB105, plus F101
    'pcb-video6-ab': S(52, '62-63', [3020, 2375, 1228, 628]),   # VIDEO (6) A, B drawing: F102 in holders CB106 / CB105
    'specs-weight': S(5, 3, [1285, 2393, 965, 44]),
}


def src(*keys):
    """Return one src dict or a list of src dicts for the named references."""
    out = [dict(R[k]) for k in keys]
    return out[0] if len(out) == 1 else out


def man(*keys, **extra):
    d = {'kind': 'manual', 'src': src(*keys)}
    d.update(extra)
    return d


def der(basis, confidence='medium', *keys):
    d = {'kind': 'derived', 'basis': basis, 'confidence': confidence}
    if keys:
        d['src'] = src(*keys)
    return d


def gen(basis, confidence='high'):
    return {'kind': 'general', 'basis': basis, 'confidence': confidence}


def ext(t, what, confidence='medium'):
    return {'kind': 'external', 'url': f'{VIDEO_URL}&t={t}s', 'sourceId': 'video-bughunter', 't': t,
            'basis': what, 'confidence': confidence,
            'corroboration': 'single first-hand source (repair filmed on camera)'}


def vtip(t, text):
    """A practical tip from the repair video, with a deep link."""
    m, s = divmod(t, 60)
    return {'text': text, 'label': f'video {m}:{s:02d}', 'kind': 'external', 'url': f'{VIDEO_URL}&t={t}s',
            't': t, 'sourceId': 'video-bughunter'}


# ---------------------------------------------------------------- parts lookup
_PARTS = None


def _load_parts():
    global _PARTS
    if _PARTS is None:
        _PARTS = []
        for f in ['parts-a', 'parts-b', 'parts-c', 'parts-d']:
            d = json.load(open(os.path.join(ROOT, 'data/manual', f + '.json')))
            for r in d.get('rows', []):
                if isinstance(r, dict) and r.get('ref') and r.get('partNo'):
                    _PARTS.append(r)
    return _PARTS


def part(board, ref, desc_hint=None, **extra):
    """Return a parts-list reference {ref, board, partNo, description, markets, src} from the parts files.
    Several rows can match (market variants); all variants are returned in 'variants'."""
    rows = [r for r in _load_parts() if r.get('board') == board and r.get('ref') == ref]
    if not rows:
        raise KeyError((board, ref))
    out = []
    for r in rows:
        s = r.get('src')
        if isinstance(s, list) and len(s) >= 5:
            pdf = s[0]
            sd = {'pdfPage': pdf, 'manualPage': r.get('manualPage') or (pdf + 12 if pdf <= 77 else None),
                  'bbox': s[1:5]}
            if sd['manualPage'] is None:
                del sd['manualPage']
        else:
            sd = s
        v = {'partNo': r['partNo'], 'type': r.get('type'), 'description': r.get('desc'), 'src': sd}
        if r.get('markets'):
            v['markets'] = r['markets']
        out.append(v)
    d = {'ref': ref, 'board': board, 'kind': 'manual'}
    if len(out) == 1:
        d.update(out[0])
    else:
        d['variants'] = out
    if desc_hint:
        d['role'] = desc_hint
    d.update(extra)
    return d


_PAGE_SIZE = {}


def _page_size(pdf):
    if pdf not in _PAGE_SIZE:
        try:
            from PIL import Image
            with Image.open(os.path.join(ROOT, 'work/pages/full', f'p-{pdf:02d}.png')) as im:
                _PAGE_SIZE[pdf] = im.size
        except Exception:
            _PAGE_SIZE[pdf] = None
    return _PAGE_SIZE[pdf]


def figure_box(pdf, bbox, max_ratio=4.5, min_w=560, min_h=300, tall_ratio=1.5):
    """Widen a crop for display so it never renders as a thin sliver or a blurry postage stamp.
    The provenance src keeps the exact bbox; only the figure gets the context around it."""
    if not bbox:
        return bbox
    x, y, w, h = bbox
    cx, cy = x + w / 2, y + h / 2
    w2 = max(w, min_w)
    h2 = max(h, min_h, w2 / max_ratio)
    if w2 / h2 < 1 / tall_ratio:  # tall columns (a whole schematic strip): show the surroundings too
        w2 = h2 / tall_ratio
    size = _page_size(pdf)
    x2, y2 = cx - w2 / 2, cy - h2 / 2
    if size:
        pw, ph = size
        w2, h2 = min(w2, pw), min(h2, ph)
        x2 = min(max(0, x2), pw - w2)
        y2 = min(max(0, y2), ph - h2)
    out = [round(x2), round(y2), round(w2), round(h2)]
    return bbox if out == list(bbox) else out


def fig(key, caption, kind='manual', note=None, bbox=None, **extra):
    """A figure crop for a journey step. `bbox` overrides the display crop; otherwise the reference box is
    widened for display (figure_box) and the exact box is kept as `highlight`."""
    exact = R[key].get('bbox')
    shown = bbox or figure_box(R[key]['pdfPage'], exact)
    d = {'pdfPage': R[key]['pdfPage'], 'bbox': shown, 'caption': caption, 'kind': kind}
    if exact and shown != exact and not bbox:
        d['highlight'] = exact
    if R[key].get('manualPage') is not None:
        d['manualPage'] = R[key]['manualPage']
    if note:
        d['note'] = note
    d.update(extra)
    return d


# ---------------------------------------------------------------- shared safety wording (astra-C review)
# One wording per fact, used by both the wizard (syn_tree.py) and the guides (syn_journeys.py). The site mirrors the
# same facts in site/src/lib/safety-facts.ts. Keep the two in step.

# MAIN IN direct test (astra-C-001/002). The rear coupler sits after the master volume (block diagram pdfPage 41), so the
# amplifier's own volume has no effect on a signal fed into MAIN IN.
MAININ_SOURCE = ('Only with a source that has its own volume control (a phone, a computer or a player with a variable '
                 'output) or an in-line attenuator, turned fully down before you start. Never a fixed-output CD player: '
                 'the amplifier’s volume knob is before these sockets and cannot turn this signal down.')
MAININ_STEPS = ('Switch the amplifier off and unplug it. First look at the coupler bars: if one is loose or dirty, clean it, push it '
                'fully home and try the amplifier normally again before going further. To test, pull out the coupler bar for '
                'the channel and plug the source into MAIN IN (for CENTER use the IN contact of the CENTER OUT/IN coupler, not a '
                'MAIN input). Plug in, switch on with the source turned fully down, then raise the source volume slowly. '
                'Afterwards switch off and unplug, remove the source and put every coupler bar back firmly before you use DIAG '
                'or play normally: without the bars no sound, not even the DIAG test noise, reaches those power amplifiers.')
MAININ_HOW = MAININ_SOURCE + ' ' + MAININ_STEPS
MAININ_SKIP = ('Skip this test if you do not have a source with its own volume control. Do not use a fixed-output CD player '
               'instead.')

# Current limiting for a first or post-repair switch-on (astra-C-007, refurbishment.json firstPowerUp / practices).
LIMITER = ('a real current limiter: a dim-bulb (series lamp) tester, or a variac that has its own current limit or ammeter. '
           'A plain variac only lowers the voltage; on its own it does not limit the current into a fault')
LIMITER_TRANSITION = ('When the limited switch-on has passed: switch off, unplug, take the limiter out of circuit and check '
                      'the big capacitors are discharged. All later checks (idling current, output DC, DIAG readings) are '
                      'made at normal mains voltage, because a lamp or a low variac setting changes relay operation, '
                      'idling current and the protection readings.')

# The settled safe idling-current (bias) order (astra-C-010/027, adjustments.json idlingCurrent.procedure).
BIAS_ORDER = ('Discharge first, clip the meter on with the power off, then watch the meter as you switch on. If a channel '
              'reads 0 mV, rises quickly or is far above 6 mV, switch off and unplug at once: repair it, do not trim it. '
              'Only a steady, plausible reading gets the 10-minute warm-up with no signal and then the adjustment to 2.5–6 mV. '
              'Switch off, unplug and check the capacitors again before moving the clips.')

# Gate for any energised internal step (astra-C-003).
LIVE_GATE = ('Qualified technician only: cover off, power on. Clip meter or scope leads on with the power off and the '
             'big capacitors checked discharged, then switch on. Switch off, unplug and check the discharge again before '
             'moving a probe, lifting, reconnecting or soldering anything. If you are not trained for live mains work, '
             'stop here and take the unit and your case file to a technician.')

# Ventilation (astra-C-011): owner's manual CAUTIONS item 5 (owner's manual page 1 of the English section).
VENT = ('at least 30 cm of free space above the top panel and 10 cm behind and on both sides (the owner’s manual figure); '
        'not in a closed cabinet, not on top of other hot equipment')

# Speaker wiring changes (astra-C-045/046): owner's manual CONNECTIONS ("Never plug in this unit ... until all
# connections are completed"; bare wires must not touch each other or metal parts).
SPEAKER_CHANGE = ('Switch the amplifier off and pull the mains plug before you move any speaker wire. Twist the strands '
                  'tight and check no stray strand touches the next terminal or the case. Make sure the speaker you connect '
                  'meets the minimum impedance printed on the rear panel for that channel. Then plug in, switch on with the '
                  'volume at minimum and raise it slowly. Switch off and unplug again before you put the wiring back.')

# Return-to-service leakage test (astra-C-008): TO SERVICE PERSONNEL, item 2 (pdfPage 3).
LEAKAGE = ('Before the amplifier goes back into use, a qualified service bench does the post-service safety test. For the '
           '120 V models (U, C) the manual requires a leakage-current test: an approved AC leakage tester (1500 Ω in '
           'parallel with 0.15 µF) from earth to every exposed metal part, at most 0.5 mA, repeated with the supply polarity '
           'reversed by the tester (never by forcing or modifying the plug). Other markets: the local electrical-safety test.')
