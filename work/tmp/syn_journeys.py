"""Guided repair journeys for data/synth/journeys.json."""
from syn_common import *

# ------------------------------------------------------------------ shared safety blocks
SAFE_UNPLUG = dict(
    plain='Switch off and pull the mains plug out of the wall before any screw comes out; do not rely on the POWER key. '
          'In standby the mains still reaches the standby supply, and the unswitched AC outlet on the back is live whenever the '
          'amplifier is plugged in. Pulling the plug does not drain the big smoothing capacitors on the MAIN (3) power-supply '
          'board: there are two pairs, C111/C112 (about ±47.6 V) and C113/C114 (about ±27.2 V). Take the cover off without '
          'touching any board, wire or heat sink, then measure each of the four from its supply to its return before anything '
          'inside is touched. If you cannot identify them for certain, stop and hand over to a technician.',
    **der('Disassembly safety (pdfPage 8-9 extraction) plus the MAIN (3) sheet: C111/C112 27000 µF / 71 V on about ±47.6 V and C113/C114 4700 µF / 45 V on about ±27.2 V (pdfPage 61); the standby primary on VIDEO (6) is permanently connected (pdfPage 60). The manual prints no discharge time, so measuring is the only safe rule.', 'high', 'sch-main-ps', 'sch-video6-subps'))
SAFE_LIVE = dict(
    plain='Some steps are done with the cover off and the power on. Mains voltage and supplies of about 48 V either side of '
          'ground are within reach. Those steps are for qualified people used to live mains work. Clip meter leads on with the '
          'power off and the capacitors checked discharged, keep one hand away from the chassis, and switch off, unplug and '
          're-check the discharge before moving a probe, lifting or soldering anything.',
    **der('Adjustments safety notes (pdfPage 10 extraction); rails printed on MAIN (3) and VIDEO (5) (pdfPage 61, 60)', 'high', 'idle-precond'))
SAFE_ESD = dict(plain='Touch the bare metal chassis before handling a board, and hold boards by their edges: static can destroy the chips.',
                **der('Cover-page WARNING about static discharge (pdfPage 2), as summarised in disassembly.json', 'high'))
SAFE_WEIGHT = dict(plain='It weighs 23 kg (black) or 25 kg (titanium/gold). Lift it with a helper and work on a firm table covered with a soft cloth.',
                   **man('specs-weight'))
SAFE_SAFETY_PARTS = dict(plain='Parts marked ⚠ in the manual are safety-critical (fuses, mains parts, some resistors). Replace them only with the exact part number listed.',
                         **der('Schematic notes: components with special characteristics are marked ⚠ and must be replaced with parts having the same specification (pdfPage 57-61 footnote)', 'high', 'sch-main-ps'))


def step(title, plain, technician=None, figures=(), tips=(), test=None, warning=None, prov=None, **kw):
    s = {'title': title, 'plain': plain}
    if technician:
        s['technician'] = technician
    if warning:
        s['warning'] = warning
    if figures:
        s['figures'] = list(figures)
    if tips:
        s['tips'] = list(tips)
    if test:
        s['test'] = test
    s.update(prov or gen('Workshop practice.', 'high'))
    s.update(kw)
    return s


def test(plain, diag=None, expect=None):
    t = {'plain': plain}
    if diag:
        t['diag'] = diag
    if expect:
        t['expect'] = expect
    return t


def tool(name, why=None, kind='general'):
    d = {'name': name}
    if why:
        d['why'] = why
    return d


def nf(label, target, why=None):
    d = {'label': label}
    if target.startswith('j-'):
        d['journey'] = target
    else:
        d['node'] = target
    if why:
        d['why'] = why
    return d


VIDEO_SOURCE = {'id': 'video-bughunter', 'kind': 'external', 'url': VIDEO_URL,
                'title': 'Servicing a Yamaha DSP-A1 Integrated Amplifier (Bughunter, 2014)',
                'note': 'First-hand repair video; single source. Refs it names were cross-checked against the manual data.'}

# ------------------------------------------------------------------ reusable steps
def s_diag_enter(extra=''):
    return step('Start the built-in self-test (DIAG)',
                'Put the amplifier in standby. Open the door on the front panel. Hold down SET MENU + and NEXT together, '
                'and while holding them press POWER (STANDBY/ON). Let go. For 2 seconds the display shows a message, then '
                'menu 1. ' + extra,
                technician='SET MENU + and NEXT (sealing panel) held, POWER pressed. FL line 2 for 2 s: protection history or DIAGNOSTIC MODE; then 1. ANALOG THR. / MAIN BYPASS. PROGRAM +/– = menu, SET MENU +/– = sub-menu.',
                figures=[fig('diag-start', 'Starting DIAG (manual p.9)'), fig('diag-opening', 'Opening message and monitor menu')],
                prov=man('diag-start', 'diag-opening', 'diag-operation'))


def s_diag_exit():
    return step('Leave DIAG without erasing the owner’s settings',
                'Go to menu 8 PRESET (PROGRAM + until 8). Make sure it says INHIBIT; if it says RESERVED, press SET MENU + to change it. '
                'Then switch off with POWER, or use menu 11 and press SET MENU + to return to normal use.',
                technician='Menu 8 INHIBIT keeps user memory; RESERVED initialises memory (and clears protection history) at next power-on. Exit by POWER/STANDBY or menu 11 EXIT.',
                warning='RESERVED erases every setting the owner has stored.',
                figures=[fig('diag-caution', 'Caution: check menu 8 before leaving DIAG'), fig('menu8', 'Menu 8 PRESET')],
                prov=man('diag-caution', 'diag-cancel', 'menu8'))


def s_unplug():
    return step('Switch off and unplug at the wall',
                'Switch off with POWER, then pull the mains plug out of the wall socket, and unplug every other cable. Do this '
                'before any screw comes out. Pulling the plug does not drain the big capacitors inside: a later step checks them '
                'before anything inside is touched.',
                technician='Mains plug out. In standby the VIDEO (6) standby transformer primary and the unswitched AC outlet stay live; the reservoirs C111/C112 (±B1) and C113/C114 (±B2) on MAIN (3) are checked after the cover is off, before any contact.',
                warning='Do not rely on the POWER key: the standby supply and the unswitched AC outlet stay live while the plug is in.',
                prov={k: v for k, v in SAFE_UNPLUG.items() if k != 'plain'})


def s_top_cover():
    return step('Take off the top cover',
                'Remove the 8 screws marked ①, the 2 marked ② and the 2 marked ③, then lift the top cover straight up and away. '
                'Keep each kind of screw in its own labelled pot. Do not touch any board, wire or heat sink yet: the big '
                'capacitors may still be charged.',
                technician='Disassembly 1: ①×8, ②×2, ③×2 (Fig. 1). Titanium/gold models: side panels held by the same ① screws. No contact inside until both reservoir pairs are verified discharged.',
                figures=[fig('fig1', 'Fig. 1: top cover, bottom cover and front panel screws'), fig('fig1-black', 'Fig. 1, black model'), fig('internal-view', 'Inside, seen from above: where each board is')],
                prov=man('dis-p1', 'fig1'))


def s_discharge(again=False):
    return step('Check the big capacitors are discharged' + (' again' if again else ''),
                'Before your hands or tools touch any connector, board or heat sink, check the stored charge. On the MAIN (3) '
                'power-supply board there are two pairs of large capacitors: C111/C112 (about ±47.6 V when running) and '
                'C113/C114 (about ±27.2 V). With the meter on DC volts (100 V range or more) and insulated probes, measure each '
                'of the four from its supply to its own return, touching nothing else. Wait until every reading is close to 0 V. '
                'If you cannot positively identify these capacitors or their terminals on the board drawing, stop here: this '
                'check, and everything after it, is for a qualified technician.',
                technician='MAIN (3): C111/C112 27000 µF / 71 V on +B1/−B1 (+47.7 / −47.6 V printed; W320A–W323A), C113/C114 4700 µF / 45 V on +B2/−B2 (+27.2 / −27.3 V). Measure each rail to circuit common at the capacitor terminals. The manual prints no discharge time; if a rail stays up, discharge it through a bleed resistor (about 220 Ω, 5 W, on insulated clip leads) and measure again. Repeat before soldering, lifting a part or moving a clip.',
                warning='Pulling the plug does not drain these capacitors, and cooling down does not either. Measure all four before touching anything inside, and again before soldering, lifting a part or moving a clip.',
                figures=[fig('sch-main-ps', 'MAIN (3) power supply: C111/C112 and C113/C114'), fig('pcb-main3', 'MAIN (3) board drawing')],
                prov=man('sch-main-ps', 'pcb-main3', basis='Reservoir values and rails from the MAIN sheet (schematic-p61.json supply-b1/supply-b2); the bleed-resistor value is general bench practice (safety page), not printed in the manual'))


def s_open():
    """Unplug, cover off without touching, then verify both reservoir pairs (astra-C-004)."""
    return [s_unplug(), s_top_cover(), s_discharge()]


def s_front_panel():
    return step('Take off the bottom cover, then the front panel',
                'The manual’s procedure: turn the amplifier onto its side on a soft cloth and remove the 12 screws marked ④ to take '
                'the bottom cover off (procedure 2). Pull the two knobs straight off, remove the 4 screws marked ⑤ and ease the front '
                'panel forward (procedure 3). The unit in the repair video needed more than this, so check yours: its side panel hooked '
                'onto the front panel and came off first, there were four extra screws (one on the front panel, two under the front '
                'controls cover, one into the DSP (3) board), and the repairer pulled only the volume knob, leaving the input selector '
                'on. Those details are from one filmed unit, not from the manual (see the video tips). If the panel does not come '
                'forward freely, stop: something is still screwed or tethered. Look for the extra screws and the cables before pulling harder.',
                technician='Manual: Disassembly 2 (④×12) and 3 (2 knobs, ⑤×4). Filmed variation (external, one unit): side panel off first on panels with side pieces; extra fixings not in the manual: one front-panel screw, two under the front controls cover, one into DSP (3); selector knob left in place; three cable ties, three flat cables and two wire connectors to free the panel.',
                figures=[fig('fig1', 'Fig. 1: screws ④ and ⑤')],
                tips=[vtip(45, 'Take the bottom panel off completely first; removing only its front screws works poorly.'),
                      vtip(110, 'The volume knob pulls straight off. A wrap of electrical tape gives grip. Leave the input selector knob on.'),
                      vtip(190, 'On panels with side pieces, the side panel hooks onto the front panel, so the side comes off first.'),
                      vtip(240, 'One front-panel screw is not listed in the service manual.'),
                      vtip(280, 'Two screws sit under the flip-down front controls cover.'),
                      vtip(290, 'One more screw behind the front goes straight into the DSP (3) board. Take it out before you pull the panel.'),
                      vtip(300, 'Three cable ties must be cut (have new ones ready), then three white flat cables and two green wire connectors unplug so the panel can lift away.')],
                prov=man('dis-p2', 'dis-p3', basis='manual procedures 2 and 3; extra screws and cable details from the video (external)'))


# ------------------------------------------------------------------ fuse cards (astra-C-035)
MAIN_FUSE_HOLDERS = {'F101': 'CB103 / CB102', 'F102': 'CB106 / CB105'}


def main_fuse(ref):
    """MAIN (3) F101/F102 from the parts list, with the rating corrected from the MAIN schematic market table.
    The literal parts-list text is kept as printedDescription (erratum), never as the rating."""
    d = part('MAIN', ref, f'±B2 (front-effect amplifier) supply fuse in one leg of the VI winding; holders {MAIN_FUSE_HOLDERS[ref]} on MAIN (3)')
    for v in d['variants']:
        v['printedDescription'] = v['description']
        if 'U' in (v.get('markets') or []):
            v['description'] = '4 A 125 V (marked 4A125V)'
            v['note'] = ('J, U, C. The parts list prints “4A 125A(UC)”: 125 A is a misprint for 125 V (MAIN schematic market '
                         'table row 4: [VU07910] 4A125V for J and U.C). The J model is not in this parts list.')
        else:
            v['description'] = 'T4.0AL250: 4 A, 250 V, time-lag (T), low breaking capacity (L)'
            v['note'] = ('R, T, A, B, G. Stock-code conflict, unresolved: the parts list gives VT943100 (“4A 250V”), the MAIN '
                         'schematic market table gives [KB00079] T4.0AL250. Confirm the number with Yamaha and fit only a '
                         '4 A 250 V time-lag, low-breaking-capacity fuse.')
    d['note'] = 'Never fit a higher rating or a fast-acting type. Check your market letter on the rear label before ordering.'
    d['ratingSrc'] = src('sch-main-fuse-table')
    return d


def video_fuse(ref):
    """VIDEO (6) mains fuses with market-specific holder pairs (pcb-b pdfPage 52)."""
    if ref == 'F102':
        d = part('VIDEO', 'F102', 'mains fuse after the power relay RY101 (primary of the main transformer)')
        for v in d['variants']:
            v['printedDescription'] = v['description']
            if 'A' in (v.get('markets') or []):
                v['description'] = 'T5AL250V: 5 A, 250 V, time-lag, low breaking capacity'
                v['note'] = 'A, B, G: sits in the fuse holders CB106 / CB105 (EYF-52BC).'
            else:
                v['description'] = '12 A 250 V'
                v['note'] = 'U, C, R, T: sits in the fuse clips CB106 / CB104 (EYF64BC). The J model uses VU23840 12A125V (schematic market table; not in this parts list).'
        d['note'] = 'Clip pair by board variant: J, U, C and R, T: CB106 / CB104 (clips). G and A, B: CB106 / CB105 (holders).'
        return d
    d = part('VIDEO', 'F101', 'second mains fuse on VIDEO (6), R, T and G models only')
    for v in d['variants']:
        v['printedDescription'] = v['description']
        if 'G' in (v.get('markets') or []):
            v['description'] = 'T2.5AH250V: 2.5 A, 250 V, time-lag, high breaking capacity (parts list prints “TH2.5A”)'
        else:
            v['description'] = 'T5AL250V: 5 A, 250 V, time-lag, low breaking capacity'
    d['note'] = 'Not fitted on J, U, C, A, B.'
    return d


LIMITER_TOOL = tool('A real current limiter: a dim-bulb (series lamp) tester, or a variac with its own current limit or ammeter',
                    'for the first switch-on after a repair; a plain variac only lowers the voltage and does not limit fault current')


def s_after_repair(extra=''):
    return step('After the repair: limited switch-on, then normal-voltage checks',
                'Qualified person only. With no speakers connected, switch on once through ' + LIMITER + '. A lamp that stays '
                'bright means a fault is still there: switch off and stop. ' + LIMITER_TRANSITION + ' Then set the idling '
                'current in the safe order: ' + BIAS_ORDER + ' Check the DC at every speaker output (no speakers connected). ' + extra,
                technician='Limiter for the preliminary check only; bias, output DC and DIAG readings at normal mains. Idling 2.5–6 mV across the emitter resistor(s) after 10 min, no signal (pdfPage 10). Connect speakers only with the set off and unplugged.',
                warning=LIVE_GATE, live=True,
                test=test('No protection message; idling current 2.5–6 mV on every channel; output DC near 0 V.'),
                prov=der('Idling-current table and precondition (pdfPage 10); limiter and transition as in refurbishment.json firstPowerUp / adjustments.json idlingCurrent.procedure (general bench practice)', 'high', 'idle-table', 'idle-precond'))


# ------------------------------------------------------------------ journeys
JOURNEYS = []
add = JOURNEYS.append


def journey(id, title, summary, safetyLevel, safety, tools, parts, steps, ifNotFixed, why, evidence, sources, entry=None, symptoms=(), explore=(), seenItDone=None, **kw):
    for i, s in enumerate(steps, 1):
        s['n'] = i
    d = dict(id=id, title=title, summary=summary, safetyLevel=safetyLevel, safety=safety, tools=tools, parts=parts,
             steps=steps, ifNotFixed=ifNotFixed, why=why, evidence=evidence, sources=sources)
    if entry:
        d['wizardEntry'] = entry
    if symptoms:
        d['symptoms'] = list(symptoms)
    if explore:
        d['explore'] = list(explore)
    if seenItDone:
        d['seenItDone'] = seenItDone
    d.update(kw)
    return d


def summ(plain, skill, time, cost, boards, keyCount=None, costProv=None):
    d = {'plain': plain, 'skill': skill, 'time': time, 'cost': cost, 'boards': boards,
         'timeProv': gen('Rough workshop estimate in words; the manual and video give no times.', 'low')}
    if keyCount:
        d['keyCount'] = keyCount
    if costProv:
        d['costProv'] = costProv
    return d


def exp(kind, **kw):
    d = {'type': kind}
    d.update(kw)
    return d


def why(beginner, technician, prov):
    d = {'beginner': beginner, 'technician': technician}
    d.update(prov)
    return d


def ev(strength, note):
    return {'strength': strength, 'note': note}


# ================================================================== 1. display flicker (video)
add(journey('j-display-flicker', 'The display flickers',
    summ('The amber display on the front shimmers or cuts in and out. The usual cause is tiny cracks in the solder that holds the display tube to its circuit board. You fix it by melting fresh solder onto each pin.',
         'Basic soldering', 'An afternoon', 'None (solder only)', ['DSP (3)'], keyCount='138 pins, two rows',
         costProv=ext(300, 'no parts; solder only')),
    'unplugged', [SAFE_UNPLUG, SAFE_ESD, SAFE_WEIGHT],
    [tool('Cross-head screwdriver'), tool('Soldering iron with a fine tip, and solder'), tool('Magnifier and good light', 'the cracks are hairline rings'),
     tool('Three small cable ties', 'the video cuts three ties to free the front panel'), tool('Desoldering braid (optional)', 'for joints with too much old solder')],
    [part('DSP', 'V901', 'the display tube itself, not normally replaced for flicker')],
    [step('Prove it with the built-in display test',
          'Start DIAG and go to menu 6 DISPLAY CHK. Press SET MENU + to run it: the display goes dark, lights every dot at full brightness, then half brightness, then a checkerboard. Watch for flicker in the all-on step.',
          technician='DIAG 6 DISPLAY CHECK: all off → all on (dimmer 100 %) → 50 % → lattice → initial screen.',
          figures=[fig('menu6', 'Menu 6 display check sequence')], tips=[vtip(500, 'The repairer used the DIAG display check before and after the repair.')],
          test=test('Note what you see so you can compare after the repair.', diag={'menu': 6, 'subMenu': 'DISPLAY CHECK'}),
          prov=man('menu6')),
     *s_open(), s_front_panel(),
     step('Unplug the cables and lift out the DSP (3) board',
          'The DSP (3) board sits behind the display window. Unplug its flat cable from the FUNCTION board and the wire connector from MAIN (3). Ease back the plastic holders one at a time and press out the black stopper at each side; the board then comes free.',
          technician='DSP (3) connectors: CB901 (13-pin flat, to FUNCTION CB4) and W901 (6-pin, to MAIN (3) CB109). Photograph before unplugging.',
          figures=[fig('pcb-dsp3', 'DSP (3) board drawing (manual board page)'), fig('sch-dsp3-cpuif', 'Connector CB901 on the DSP (3) schematic')],
          tips=[vtip(340, 'DSP (3) is held by a black plastic stopper at each side and plastic holders that you ease back one at a time.')],
          prov=man('sch-dsp3-cpuif', 'pcb-dsp3', basis='connector names from the DSP (3) schematic; removal method from the video (external)')),
     step('Find the cracked joints',
          'Turn the board over and look at the two long rows of display pins under a magnifier. A cracked joint shows a fine ring around the pin, like a hairline circle.',
          technician='V901 32-BT-04G, 138 pins in two rows; filament pins 1–3, 136–138 and 67–72 carry the heater current and crack first by general experience.',
          figures=[fig('pcb-dsp3-v901', 'V901 on the DSP (3) board drawing'), fig('display-data', 'Display tube V901 (32-BT-04G) with its pin 1, 69, 70 and 138 positions (manual p.21)', bbox=[228, 1600, 1560, 500])],
          tips=[vtip(365, 'Close-up of the circular cracks around each pin.')],
          prov=der('Pin count from the PIN CONNECTION table (display.json, 138 rows, pdfPage 24); filament pins from the same table; crack location from the video', 'high', 'display-data')),
     step('Re-solder both rows of display pins',
          'Re-melt every pin in both rows, adding a little fresh solder to each, not only the ones that look bad. Let each joint flow round the pin and set shiny. Do not bridge neighbouring pins.',
          technician='Reflow all 138 V901 pins with fresh flux-cored solder; inspect for bridges, especially between adjacent anode lines.',
          tips=[vtip(385, 'Re-soldering both rows on camera.')], prov=ext(385, 're-soldering both rows of display pins')),
     step('Put it back and fit new cable ties',
          'Refit the board, reconnect every cable exactly as photographed, replace the cut cable ties, and refit the front panel, bottom cover and top cover.',
          prov=gen('Reassembly.', 'high')),
     step('Check your work with the display test',
          'Run DIAG menu 6 again: all off, all on, half brightness, then the checkerboard. No flicker means you are done. Leave DIAG with menu 8 on INHIBIT.',
          test=test('No flicker in any step; every dot lights in the all-on step.', diag={'menu': 6, 'subMenu': 'DISPLAY CHECK'}),
          tips=[vtip(472, 'Testing the display after the repair.')], prov=man('menu6'))],
    [nf('The top line is steady but the bottom line is blank or garbled', 'j-display-second-line'),
     nf('The whole display is dim or dark', 'j-display-dark-dim'),
     nf('Single dots or symbols never light', 'j-display-dark-dim')],
    why('The display is a glass tube that warms up every time the amplifier is on and cools when it is off. Over the years that movement cracks the solder around its pins, so the connection comes and goes.',
        'Thermal cycling of a large glass VFD on a single-sided board fatigues the through-hole joints; the heater pins carry continuous current and run warm. Intermittent grid/anode/filament contact appears as flicker.',
        gen('Solder-joint fatigue from thermal cycling; the video calls this flicker "well-known".', 'medium')),
    ev('moderate', 'One first-hand filmed repair, and the repairer calls it a well-known fault. The board name DSP (3), the tube V901 and the 138-pin count are confirmed by the manual data.'),
    [VIDEO_SOURCE, {'kind': 'manual', 'src': src('menu6', 'display-data', 'sch-dsp3-tube')}],
    entry='q-disp-flicker', symptoms=['display-flicker'],
    explore=[exp('board', board='DSP (3)', pdfPage=42, bbox=R['pcb-dsp3-v901']['bbox']), exp('schematic', pdfPage=58, bbox=R['sch-dsp3-tube']['bbox']), exp('part', board='DSP', ref='V901')],
    seenItDone={'plain': 'An owner filmed this exact repair on a DSP-A1 and fixed three faults for about twelve dollars.', **ext(300, 'display flicker repair')}))

# ================================================================== 2. second display line blank
add(journey('j-display-second-line', 'The bottom line of the display is blank or garbled',
    summ('The top line works but the bottom line is empty or shows rubbish. The bottom line has its own driver chip, and that chip shares a control wire with several sound-switching chips on the FUNCTION board. In the filmed repair, a damaged sound chip was jamming that wire.',
         'Soldering; reading a schematic helps. The powered checks are for a technician', 'An afternoon', 'Low (one chip if needed)', ['DSP (3)', 'FUNCTION']),
    'live', [SAFE_UNPLUG, SAFE_LIVE, SAFE_ESD],
    [tool('Cross-head screwdriver'), tool('Soldering iron, solder, desoldering braid or pump'), tool('Magnifier'), tool('Multimeter (for the technician checks)')],
    [part('DSP', 'IC901', 'lower-line display driver (LC75710NE)'), part('FUNCTION', 'IC5', 'switch chip that shares the CEL2 select line (LC78213)')],
    [step('Confirm it with the display test',
          'Run DIAG menu 6. If the bottom line lights in the all-on step but normal text is still missing, the tube is fine and the problem is the data reaching it.',
          technician='If menu 6 lights row B fully, V901 grids/anodes and IC901 outputs work; suspect the serial interface (CELB/SCK/SDT) or bus contention.',
          test=test('Does the bottom row light fully in the all-on step?', diag={'menu': 6, 'subMenu': 'DISPLAY CHECK'}),
          prov=der('menu 6 lights all segments via the drivers; text needs serial data (pdfPage 20, 58)', 'medium', 'menu6', 'sch-dsp3-drvB')),
     step('Ask the linked questions',
          'Are main left and right silent or weak? Does MUTE do nothing on them? Has the amplifier been forgetting its settings? If yes, the corner of the FUNCTION board around IC5 and C21 is worth inspecting: in the filmed repair a damaged IC5 caused both faults. One matching symptom does not prove it, though. Other chips share the same control wire, so the checks below come first, and nothing is removed until a measurement points at one chip.',
          prov=ext(811, 'the serial-bus explanation linking IC5 and the second display line'), tips=[vtip(870, 'The repairer cut IC5 off the board as a test.'), vtip(900, 'With IC5 removed, the bottom line came back with correct text.')]),
     *s_open(),
     step('Check the flat cable between the boards',
          'Unplug, inspect and firmly reseat the 13-way flat cable between the FUNCTION board (CB4) and the DSP (3) board (CB901). Look for darkened or bent contacts.',
          technician='CB4/CB901 carry CEL1, SCK, CEL2, SDT, /FLR, PSW, REM, PRV1, KEY, +5M, G, +5V, FAN.',
          figures=[fig('sch-dsp3-cpuif', 'DSP (3) side of the cable (CB901)'), fig('sch-func-connectors', 'FUNCTION side (CB4)')],
          prov=man('sch-dsp3-cpuif', 'sch-func-connectors')),
     step('Re-solder the lower driver chip and its resistors',
          'On the DSP (3) board, look at the lower-line driver IC901 and the small resistor R926 next to the cable. Re-solder any dull or cracked joint.',
          technician='IC901 LC75710NE: pin 62 CE = CELB (from CEL2 via R926 470 Ω), 63 CL = SCK, 64 DI = SDT, 61 /RES = /FLR (4.8 V), 60 VDD +5D 5.1 V printed (service-sheet names for the logic rails: +5D1 from IC206, 5.2 V, and +5D2 from IC205, 5.0 V; there is no −5D test point), 55 VFL = VP −31.4 V.',
          figures=[fig('sch-dsp3-drvB', 'Lower-line driver IC901 on the schematic'), fig('pcb-dsp3', 'IC901 on the DSP (3) board drawing')],
          prov=man('sch-dsp3-drvB')),
     step('Technician (live): watch the select line',
          'This step is a hand-over to a qualified technician. With the power on, CELB (IC901 pin 62) should pulse when the bottom line changes. If CEL2 at the FUNCTION end is stuck or distorted, one of the chips sharing it may be dragging it down.',
          technician='CEL2 (IC1 pin 72) also enables IC3 (LC78211), IC4, IC5 (LC78213) and IC8, IC9 (LC7535) on FUNCTION. Compare CEL2/SCK/SDT on a scope at the CPU and at each chip. To isolate a chip, power down and verify discharge first, then lift that chip’s CE pin (IC5 first, as in the video), re-power and compare. Never lift or solder a pin while the set is powered, and reconnect only with the power off.',
          warning=LIVE_GATE, live=True, figures=[fig('sch-func-swctl', 'Chips that share CEL2 on the FUNCTION board')],
          prov=der('CEL2 fan-out read on the FUNCTION schematic (pdfPage 57 extraction, cpuLines pin 72)', 'high', 'sch-func-swctl', 'sch-func-cpu')),
     step('Check your work', 'Run DIAG menu 6 and then use the amplifier normally: both lines should show correct text.',
          test=test('Bottom line shows normal text.', diag={'menu': 6}), prov=man('menu6'))],
    [nf('Main left/right are also silent, or MUTE does nothing on them', 'j-main-lr-silent'),
     nf('The whole display flickers', 'j-display-flicker'), nf('Still blank after all checks', 'o-technician')],
    why('The display has two driver chips, one per line. The computer talks to all its chips over the same three wires and picks which one is listening with a separate “select” wire. The bottom line’s select wire is shared with several sound chips on the FUNCTION board, so a damaged sound chip can garble the bottom line.',
        'IC902 (row A) is enabled by CEL1, IC901 (row B) by CEL2 → R926 → CELB. CEL2 also enables IC3/IC4/IC5/IC8/IC9 on FUNCTION. A latched-up or leaky LC78213 on the shared SCK/SDT/CEL2 lines corrupts row-B frames.',
        der('FUNCTION and DSP (3) schematics (pdfPage 57, 58) confirm the video’s explanation', 'high', 'sch-func-cpu', 'sch-dsp3-drvB')),
    ev('moderate', 'The link to FUNCTION · IC5 is shown in one filmed repair and is fully consistent with the schematics (CEL2 → CELB). Other chips on CEL2 could cause the same symptom; that is reasoning, not a reported case.'),
    [VIDEO_SOURCE, {'kind': 'manual', 'src': src('sch-dsp3-drvB', 'sch-func-cpu', 'sch-func-ic5')}],
    entry='q-disp-line2', symptoms=['display-line2'],
    explore=[exp('schematic', pdfPage=58, bbox=R['sch-dsp3-drvB']['bbox']), exp('schematic', pdfPage=57, bbox=R['sch-func-swctl']['bbox']), exp('part', board='DSP', ref='IC901')],
    seenItDone={'plain': 'In the video, cutting IC5 off the FUNCTION board brought the bottom line straight back.', **ext(900, 'bottom line restored')}))

# ================================================================== 3. settings forgotten (C21)
add(journey('j-settings-forgotten', 'It forgets my settings after it has been unplugged',
    summ('Speaker set-up, levels and sound-field settings disappear soon after the amplifier loses power. A large memory capacitor (C21) on the FUNCTION board keeps the settings alive while unplugged. When it dries out or leaks, the memory lasts only minutes.',
         'Basic soldering', 'An afternoon (the FUNCTION board has to come out)', 'Low: one capacitor', ['FUNCTION'],
         costProv=ext(572, 'replacement bought from a parts distributor')),
    'unplugged', [SAFE_UNPLUG, SAFE_ESD],
    [tool('Cross-head screwdriver'), tool('Soldering iron, solder, desoldering pump or braid'), tool('Isopropyl alcohol and a soft brush', 'to clean leaked electrolyte'), tool('Magnifier')],
    [part('FUNCTION', 'C21', 'memory back-up capacitor 47000 µF (0.047 F) 5.5 V', note='Electrolytic: fit the replacement the same way round. The video used a 0.047 F 5.5 V super capacitor.')],
    [step('Rule out the simple causes',
          'Check SET MENU 9 MEMORY GUARD is OFF (ON locks the settings), and that DIAG was not left with menu 8 on RESERVED (that wipes everything at the next switch-on).',
          figures=[fig('set-memguard', 'SET MENU 9 MEMORY GUARD'), fig('menu8', 'DIAG menu 8 PRESET')], prov=man('set-memguard', 'menu8')),
     step('Time how long the memory lasts',
          'Change one setting you can recognise. Unplug for an hour, plug in and check. If it is lost, C21 is the prime suspect.',
          prov=ext(0, 'owner’s settings lost within about 15 minutes of losing power')),
     *s_open(),
     step('Take out the FUNCTION board',
          'The FUNCTION board stands on edge, right of centre, from the front panel backwards. Take off the side panel, unplug two flat cables and four wire connectors, remove two screws and a bracket, then one more flat cable.',
          technician='FUNCTION connectors: CB1 (to MAIN (1)), CB2 (VIDEO (1)), CB3 (TONE CON (4)), CB4 (DSP (3)), CB5 (DSP (5)), CB6/CB7 (DSP (1)), CB8 (TONE CON (1)), CB9 (VIDEO (6)), CB13 (VIDEO (9) sensor).',
          figures=[fig('internal-view', 'Inside view: FUNCTION is callout 12'), fig('pcb-function', 'FUNCTION board drawing')],
          tips=[vtip(580, 'Side panel, two ribbon cables, four wire connectors, two screws and a bracket, one more ribbon cable.'),
                vtip(595, 'Do NOT unplug one ribbon cable at its far end; it is very hard to get back in. Lift the board out first, then unplug that cable from the board.')],
          prov=der('Connector list from the FUNCTION board drawing (pdfPage 45 extraction); removal sequence from the video', 'medium', 'pcb-function')),
     step('Find C21 and look at it closely',
          'C21 is the large capacitor near the main computer chip (IC1), with IC5 right beside it. Look for residue on its legs, a brown crust underneath, and green or black corrosion on the chip next to it.',
          technician='FUNCTION · C21 VU545000 C.EL 47000 µF 5.5 V on +5BU (IC1 pins 8/47, 4.8 V; fed from IC2 via D9). Board drawing positions: C21 near (2125, 1305), IC5 near (2008, 1458) on pdfPage 45.',
          figures=[fig('pcb-function-c21-ic5', 'C21 and IC5 side by side on the FUNCTION board drawing'), fig('sch-func-backup', 'Back-up supply on the schematic')],
          tips=[vtip(660, 'First look at C21 and the residue on its terminals.'), vtip(720, 'The brown crust on its underside.')],
          prov=man('pcb-function-c21-ic5', 'sch-func-backup', basis='parts list FUNCTION C21 (pdfPage 63) and board drawing positions (pdfPage 45)')),
     step('Replace C21 and clean the area',
          'Note which leg is negative. Desolder C21, clean any residue from the board and from IC5’s pins with isopropyl alcohol, and solder in the new capacitor the same way round.',
          technician='Replace with 0.047 F / 5.5 V (VU545000 or equivalent super capacitor of the same footprint). Inspect IC5 (LC78213) pins and nearby vias for corrosion and clean them. Note any damage, but replace IC5 only if the main-left/right guide’s measurements show IC5 itself is faulty.',
          warning='Leaked electrolyte keeps corroding. Clean it all, even under IC5.',
          tips=[vtip(720, 'Fitting the replacement capacitor.')], prov=ext(720, 'C21 replacement; collateral IC5 damage')),
     step('Reassemble and test the memory',
          'Refit the board and cables. Switch on, set your preferences, then leave it unplugged for a few days. The settings should still be there.',
          test=test('Settings survive several days unplugged.'), prov=ext(572, 'unit left unplugged for several days kept its settings'))],
    [nf('Main left/right are silent or MUTE does nothing on them', 'j-main-lr-silent'),
     nf('Bottom display line blank', 'j-display-second-line'),
     nf('Settings vanish even while plugged in', 'o-mem-standby')],
    why('A capacitor stores a little electricity, like a tiny rechargeable battery. C21 keeps the computer’s memory alive while the mains is unplugged. After twenty-plus years its liquid dries out or leaks, so it holds charge for minutes instead of days. Leaked liquid can corrode nearby parts: in the filmed repair the chip next to it, IC5, was damaged, though the repairer was not sure the leak caused it.',
        '+5BU (IC2 AN78N05 → D9) supplies IC1 Vcc and is held up by C21 when +MB collapses. A high-ESR or leaky C21 discharges quickly. Leaked electrolyte may reach the adjacent IC5 LC78213; the video shows visible IC5 damage but the repairer was unsure of its cause (11:00), so treat electrolyte damage as a hypothesis.',
        der('FUNCTION schematic back-up circuit (pdfPage 57) and the video', 'high', 'sch-func-backup')),
    ev('moderate', 'One filmed repair; the ref, value and position of C21 match the manual’s parts list (FUNCTION C21 47000 µF 5.5 V) and board drawing exactly. The specified retention time is not in the service manual.'),
    [VIDEO_SOURCE, {'kind': 'manual', 'src': src('sch-func-backup', 'pcb-function-c21-ic5')}],
    entry='q-mem-1', symptoms=['forgets-settings'],
    explore=[exp('part', board='FUNCTION', ref='C21'), exp('board', board='FUNCTION', pdfPage=45, at=[2125, 1305]), exp('schematic', pdfPage=57, bbox=R['sch-func-backup']['bbox'])],
    seenItDone={'plain': 'The filmed repair replaced C21 and the unit kept its settings after several days unplugged.', **ext(720, 'C21 replacement')}))

# ================================================================== 4. main L/R silent (IC5)
add(journey('j-main-lr-silent', 'Main left and right are silent or very weak',
    summ('Both main speakers fail together while the centre and surrounds work, and MUTE may have no effect on them. That points to a part the two main channels share before the power amplifiers. In the filmed repair it was IC5, an LC78213 switch chip on the FUNCTION board, next to the memory capacitor C21; the repairer saw damage on IC5 but was not sure the capacitor’s leak caused it. Other shared parts can give the same signs, so this guide narrows the fault down before anything is removed.',
         'Cover-on checks for anyone; through-hole desoldering and live measurements for a technician', 'An afternoon', 'Low: one IC (about US$5 each in 2014) plus a socket, if IC5 is proven faulty', ['FUNCTION'], keyCount='one 30-pin chip',
         costProv=ext(925, 'two LC78213 bought for about US$5 each in 2014')),
    'live', [SAFE_UNPLUG, SAFE_LIVE, SAFE_ESD],
    [tool('Cross-head screwdriver'), tool('A source with its own volume control, or an in-line attenuator, and an RCA lead', 'for the MAIN IN test; never a fixed-output CD player'),
     tool('Multimeter and scope (technician)', 'to localise the fault before anything is removed'),
     tool('Solder sucker and desoldering braid (technician)', 'to clear every hole cleanly'), tool('IC socket of the right size (technician)', 'so a new chip can be swapped easily')],
    [part('FUNCTION', 'IC5', 'analog function switch LC78213 (mute control, MAIN LARGE/SMALL, FRONT MIX); replace only if proven faulty'), part('FUNCTION', 'C21', 'replace if it shows residue or has leaked')],
    [step('Read the three clues',
          'Do main left and right always fail together? Does MUTE work on the other channels but not on these two? Does the sound come back when the power amplifiers are fed directly (step 3)? Yeses point to a part shared by both main channels before the power amplifiers. They do not name the part.',
          tips=[vtip(735, 'The three clues, explained on camera.')], prov=ext(735, 'the three clues')),
     step('Confirm with the test noise, coupler bars in place',
          'With the coupler bars on the back pushed fully home, run DIAG menu 7 at low volume. MAIN L and MAIN R silent or weak while CENTER and the others hiss confirms the fault lies between the digital section and the main power amplifiers. Do this before step 3: with a coupler bar out, no test noise can reach that power amplifier.',
          test=test('MAIN L/R weak, others normal.', diag={'menu': 7, 'subMenu': 'MAIN L / MAIN R'}),
          prov=der('menu 7 noise source is the CDSP (pdfPage 13, 20); the main path crosses FUNCTION IC3 → IC11 → VR101 → IC14 → IC21 (IC5 switch) → IC22 → mute → CB1 (pdfPage 57) and then the rear coupler to the power amplifier (pdfPage 41)', 'medium', 'menu7', 'sch-func-hpfmain')),
     step('Prove the power amplifiers with a safe MAIN IN test',
          MAININ_SOURCE + ' ' + MAININ_STEPS + ' Normal sound through MAIN IN means the power amplifiers, relays and speakers work for that test.',
          technician='MAIN IN feeds the power amp directly, after the master volume (PRE OUT 1 V / 1.2 kΩ, MAIN IN 1 V / 47 kΩ). Start the source at zero; restore both couplers and retest normally before any repair.',
          warning='A fixed-output CD player or any source without its own volume control can drive the power amplifier to full output: the amplifier’s volume knob is before MAIN IN. Change connections only with the amplifier switched off and unplugged, and put every coupler bar back afterwards.',
          figures=[fig('rear-coupler', 'MAIN CH PRE OUT / MAIN IN and CENTER OUT / OUT+IN couplers', bbox=R['rear-coupler-block']['bbox'])], prov=man('rear-coupler', 'rear-coupler-block')),
     step('Find IC5 on the schematic and the board',
          'IC5 handles the main channels’ high-pass filter switch, the FRONT MIX summing and the mute control for main left/right. On the board it sits right beside the memory capacitor C21. It is one candidate: its supplies, the control lines from the computer, the volume control and the other switch stages on the main path can give the same signs.',
          technician='FUNCTION IC5 LC78213 (XP896A00), CE = CEL2, S = Hi. Sections: MAIN LARGE/SMALL (IC21 in/out), FRONT MIX/CENTER NONE into IC22, AUDIO MUTE CONTROL pins 20/21 → Q105–Q108. VDD 14.1 V, VEE −14.0 V, CL/DI 0.1 V printed. Other parts on the main path: IC3, IC11, VR101, IC14, IC21, IC22, Q105–Q108.',
          figures=[fig('sch-func-ic5', 'IC5 control pins on the FUNCTION schematic'), fig('sch-func-hpfmain', 'Main high-pass filter switched by IC5'), fig('pcb-function-c21-ic5', 'IC5 next to C21 on the board drawing')],
          tips=[vtip(780, 'IC5 on the schematic: the signal path and the mute.')], prov=man('sch-func-ic5', 'pcb-function-c21-ic5')),
     *s_open(),
     step('Take out the FUNCTION board', 'Follow the FUNCTION board removal from the memory-capacitor guide.',
          tips=[vtip(580, 'FUNCTION board removal.'), vtip(595, 'Lift the board first, then unplug the hard-to-refit ribbon from the board end.')],
          prov=ext(580, 'FUNCTION board removal')),
     step('Inspect the C21 / IC5 corner (unplugged)',
          'Under a magnifier, look at C21 and IC5: residue on C21’s legs, a crust underneath, green or black corrosion or damaged pins on IC5, cracked joints. Clean any residue with isopropyl alcohol. If C21 has leaked, replace it (memory-capacitor guide). Damage you can see makes IC5 a stronger suspect; it still does not prove IC5 is the cause. If you find nothing, do not remove IC5.',
          tips=[vtip(660, 'First look at C21, the residue, and the visible damage on IC5.')],
          prov=ext(660, 'C21 residue and visible IC5 damage; the repairer says they are not sure the electrolyte caused it')),
     step('Technician (live): localise the fault before removing anything',
          'This step is for a qualified technician. With the board back in place, check that IC5 has its supplies and its control signals, and follow the main left/right signal into and out of IC5. Only when the supplies and controls are right, the signal reaches IC5 and does not leave it (or IC5 is visibly damaged and is loading the shared control line), is IC5 the faulty part. Otherwise follow the fault to the stage that is failing.',
          technician='IC5: VDD 14.1 V, VEE −14.0 V; CE/CL/DI = CEL2/SCK/SDT activity at IC5 compared with IC1 (a stuck CEL2 shared with IC901 CELB also blanks display line 2). Signal: main L/R at the IC21 (MAIN LARGE/SMALL) and IC22 (FRONT MIX) sections in vs out; mute pins 20/21 → Q105–Q108 (MUTE off should release them). Also check VR101, IC14, the coupler bars and CB1 pins 1–10. If isolating IC5 is needed, power down and verify discharge first; never lift a pin while powered.',
          warning=LIVE_GATE, live=True,
          figures=[fig('sch-func-ic5', 'IC5 control and supply pins'), fig('sch-func-audiomute', 'Main L/R mute transistors')],
          prov=der('FUNCTION schematic (pdfPage 57): IC5 sections, supplies and control lines; the video’s check of the shared bus (14:00–14:30) and the repairer’s own uncertainty about the damage (11:00)', 'high', 'sch-func-ic5', 'sch-func-audiomute')),
     step('Technician: replace IC5 only once it is proven faulty',
          'Only after the measurements above point at IC5: switch off, unplug and check the big capacitors are discharged again. Cutting the old chip’s legs cannot be undone, so it is a technician’s job and only for a chip shown to be faulty. Cut the legs close to the body, remove each leg, clear every hole with the solder sucker and braid, solder in an IC socket and plug in a new LC78213 the right way round (notch matching the board print).',
          technician='Through-hole 30-pin; avoid lifting pads. Clean leaked electrolyte around IC5/C21 with IPA first. Replace C21 now if it shows residue.',
          warning='Never cut or desolder IC5 on a guess: if the measurements do not point at it, stop and take the case file to a technician.',
          tips=[vtip(870, 'The repairer cut IC5 off as a test after seeing visible damage.'), vtip(925, 'Desoldering, fitting the socket and the new chip.')], prov=ext(925, 'IC5 replacement with a socket')),
     step('Reassemble, restore the couplers and test',
          'Refit the board and covers. Check every coupler bar on the back is pushed fully home. Play stereo and a Pro Logic source at low volume: main left and right should be back, MUTE should work on them, and the bottom line of the display should show text again.',
          test=test('Main L/R normal in stereo and Pro Logic; MUTE works; display line 2 normal.', diag={'menu': 7}),
          tips=[vtip(990, 'Final test on camera.')], prov=ext(990, 'final test'))],
    [nf('MAIN IN is silent too', 'j-speaker-relays'), nf('Still weak after IC5', 'j-one-channel-silent'), nf('Settings are also forgotten', 'j-settings-forgotten'),
     nf('The measurements do not point at IC5', 'o-technician')],
    why('Main left and right share one small switching chip on the FUNCTION board, IC5. It sits right next to the memory capacitor C21. If IC5 fails it can hold the main channels muted or cut, and because it also listens on the computer’s control wires, it can upset the display’s bottom line too. In the filmed repair IC5 was visibly damaged; whether C21’s leaking liquid caused that is not known.',
        'IC5 LC78213 switches the main-channel HPF (IC21), sums FRONT MIX/CENTER into IC22 and drives the −20 dB / full mute transistors Q105–Q108 for main L/R. A faulty IC5 can also load the shared CEL2/SCK/SDT bus (CEL2 → CELB of IC901). The video shows visible IC5 damage next to a leaking C21, with the repairer unsure of the cause (11:00): electrolyte damage is a hypothesis, not a demonstrated mechanism.',
        der('FUNCTION schematic (pdfPage 57) and block diagram (pdfPage 40-41) confirm the video’s reasoning about the shared path; the cause of the IC5 damage is not established', 'high', 'sch-func-ic5', 'sch-func-audiomute')),
    ev('moderate', 'One first-hand filmed repair. The part number (LC78213, FUNCTION IC5), its role (main L/R mute and switching) and its position next to C21 are all confirmed by the manual’s parts list, schematic and board drawing. Other parts on the main path (IC3, IC11, IC14, IC21, IC22, Q105–Q108, VR101) could give a similar symptom, which is why the guide localises before replacing.'),
    [VIDEO_SOURCE, {'kind': 'manual', 'src': src('sch-func-ic5', 'sch-func-audiomute', 'pcb-function-c21-ic5')}],
    entry='q-ns-lr', symptoms=['main-lr-silent'],
    explore=[exp('part', board='FUNCTION', ref='IC5'), exp('schematic', pdfPage=57, bbox=R['sch-func-ic5']['bbox']), exp('board', board='FUNCTION', pdfPage=45, at=[2008, 1458])],
    seenItDone={'plain': 'The repairer restored stereo and Pro Logic on main left/right, and the bottom display line, by replacing a visibly damaged IC5.', **ext(990, 'final test')}))

# ================================================================== protection journeys
def prot_intro_step(msg, extra):
    return step('Read and write down the stored message',
                f'Start DIAG and note the message on the bottom line ({msg}). It is stored, so it may describe something that happened earlier. ' + extra,
                figures=[fig('prot-I' if msg == 'I PROTECTION' else {'PS PRT': 'prot-PS', 'DC PRT': 'prot-DC', 'TMP PRT': 'prot-TMP'}[msg], f'{msg} display (manual p.9)'), fig('prot-history', 'Protection history box')],
                prov=man('prot-history', 'diag-opening'))


add(journey('j-protect-i', 'It switches off instantly and shows I PROTECTION',
    summ('The amplifier measured far too much current in a power amplifier and cut the power at once. First rule out the speaker wiring; if it still trips with nothing connected, a power-amplifier channel has failed and must be found with the mains unplugged.',
         'Beginner for the first checks; technician for the repair', 'An hour to rule out wiring; longer for a repair', 'Depends on what has failed', ['MAIN (1)', 'VIDEO (5)']),
    'live', [SAFE_UNPLUG, SAFE_LIVE, SAFE_SAFETY_PARTS],
    [tool('Multimeter with diode test and DC millivolt ranges'), tool('Cross-head screwdriver'), LIMITER_TOOL],
    [part('MAIN', 'R333', 'MAIN L 0.22 Ω emitter resistor'), part('MAIN', 'R445', 'CENTER 0.22 Ω + 0.22 Ω emitter resistor'), part('MAIN', 'R511', 'REAR L 0.22 Ω + 0.22 Ω emitter resistor')],
    [prot_intro_step('I PROTECTION', 'With this message the power goes off instantly; the display only shows the history.'),
     step('Check the speaker cables and speakers',
          'Switch off and unplug at the wall before touching any speaker wire. Disconnect every speaker. Look at both ends of every cable for stray strands touching the next terminal or the case. A stored I PROTECTION can come from the speakers or setup in use at the time.',
          prov=man('prot-I', 'prot-history')),
     step('Try once with nothing connected',
          'With no speakers and no sources, switch on once. If it stays on, the cause was outside: reconnect one pair at a time, switching off and pulling the mains plug before each change. If it still trips instantly, stop: the fault is inside. Do not keep switching it on.',
          warning='Each attempt with a shorted output stage can destroy more parts.', prov=man('prot-I')),
     *s_open(),
     step('Look and smell',
          'With the cover off, look at the power-amplifier boards between the heat sinks: burnt or cracked resistors, scorched board, bulging parts. Note the channel.',
          figures=[fig('internal-view', 'Power amplifier boards MAIN (1) and VIDEO (5)'), fig('idle-fig', 'Test-point drawing: channel positions on the heat sinks')],
          prov=man('internal-view', 'idle-fig')),
     step('Technician: test each channel cold',
          'With the mains unplugged and the reservoirs discharged, check each of the seven output stages: output transistors with a diode test for shorts, and each 0.22 Ω emitter resistor for open circuit.',
          technician='Main L/R, centre and rear L/R on MAIN (1), ±47.6 V rails; front L/R on VIDEO (5), ±27.2 V rails. Emitter resistors (test points): MAIN L R333/R394, MAIN R R334/R393, CENTER R445, REAR L R511, REAR R R517, FRONT L R339, FRONT R R350. Current detectors on MAIN: Q340 MAIN L (senses R394/R333), Q339 MAIN R (R393/R334), Q355 CENTER (R445), Q375 REAR L (R511), Q376 REAR R (R517); their collectors are combined and Q356 (2SA970) drives PRI out of MAIN CB305 pin 6, which mates with FUNCTION CB1 pin 16 (MAIN CB305 pin = 22 − FUNCTION CB1 pin) and reaches FUNCTION IC1 pin 65. The front-effect detector is on VIDEO (5) and arrives over W311. W311 carries ±B2, FLI/FRI, FL/FR and PRI: unplug it only with the set off and discharged. The manual gives no “unplug W311 and look for 47.1 V” procedure; watch the detectors during the fault event, because a static reading after the trip proves nothing.',
          figures=[fig('idle-table', 'The seven channels and their emitter resistors'), fig('sch-main-amps', 'Power amplifiers on the MAIN schematic'), fig('sch-main-pri', 'Current-detect combiner Q356 on MAIN')],
          prov=man('idle-table', 'sch-main-pri', 'sch-main-amps', basis='Adjustment table (pdfPage 10, with the R445/R511 corrections) and the extracted MAIN sheet protection paths (schematic-p61.json protection.PRI)')),
     s_after_repair('Set all seven channels, not only the repaired one.'),
     step('Check the history is clear',
          'The old message stays stored until memory is initialised. Choosing RESERVED in DIAG menu 8 clears it but also erases the owner’s settings; decide with the owner before doing that.',
          prov=man('prot-history', 'menu8'))],
    [nf('It trips only with one speaker pair connected', 'o-speaker-wiring'), nf('A channel is dead but does not trip', 'j-one-channel-silent'),
     nf('Need the first-power-up routine', 'j-first-power-up'), nf('Need to set the idling current', 'j-idling-current')],
    why('The output transistors push large currents into the speakers. If a speaker cable shorts or a transistor fails short, the current shoots up and would destroy more parts, so the amplifier cuts the power instantly and remembers why.',
        'PRI (FUNCTION IC1 pin 65, digital input, 0 V normal) is the OR of per-channel current-detect circuits on the power amps; it arrives on FUNCTION CB1 pin 16 = MAIN CB305 pin 6. The CPU drops PRY immediately. The CPU cannot tell which channel tripped.',
        man('prot-I', 'ic1-pin65', 'sch-func-cb1')),
    ev('strong', 'The message, its meaning and the speaker-first advice are printed in the manual. The detector transistor for each channel is read from the MAIN sheet (schematic-p61.json). The CPU itself cannot tell which channel tripped.'),
    [{'kind': 'manual', 'src': src('prot-I', 'prot-history', 'idle-table', 'blk-protection')}],
    entry='q-ip-1', symptoms=['i-protection']))

add(journey('j-protect-ps', 'It switches off after 2 seconds and shows PS PRT',
    summ('One of the amplifier’s internal supply voltages is missing or wrong, so it switches off after 2 seconds. Speakers and sources cannot cause this. Check connectors and fuses first, then measure each supply.',
         'Technician (live measurements)', 'One to several hours', 'Low to moderate (fuse, regulator or connector)', ['MAIN (3)', 'VIDEO (3)', 'DSP (3)', 'FUNCTION']),
    'live', [SAFE_UNPLUG, SAFE_LIVE, SAFE_SAFETY_PARTS],
    [tool('Multimeter (DC and AC ranges)'), tool('Cross-head screwdriver'), tool('Insulated clip leads', 'clip on with the power off')],
    [main_fuse('F101'), main_fuse('F102')],
    [prot_intro_step('PS PRT', 'The number after PS PRT is the supply-monitor reading in per cent at the moment it tripped; normal is 3 to 20. If the display’s own supply failed, you may see no message at all.'),
     *s_open(),
     step('Reseat the connectors',
          'Only with the plug out and both capacitor pairs checked discharged: unplug, look at and firmly reseat every cable between boards, especially the flat cables #1, #3 and #4 and any you have touched. A connector that has come off gives the same alarm as a failed supply.',
          figures=[fig('tc-protect', 'Trouble causes: detection circuit and connectors #1, #3, #4')], prov=man('tc-protect', 'prot-other')),
     step('Check the fuses on MAIN (3)',
          'With the plug out and the capacitors checked discharged, find fuses F101 and F102 on the power-supply board MAIN (3) at the left side and check each with a meter on resistance (near 0 Ω). They feed the supply for the front-effect power amplifiers. The correct rating depends on your market: see the parts card (J, U, C: 4 A 125 V; R, T, A, B, G: T4.0AL250).',
          technician='MAIN (3): VI × 2 transformer winding (AC 42.7 V printed) → F101/F102 4 A → D102 D3SBA20 → ±27.2 V (+B2/–B2, C113/C114 4700 µF/45 V). R102/R103 56 kΩ from the two fused legs form the PRV1 mid-point: if one fuse opens, PRV moves out of its window and PS PRT is logged. ±B2 also feeds the speaker relays, the fan and the −15 V muting supply.',
          figures=[fig('sch-main-ps', 'MAIN (3) power supply'), fig('fig3', 'Fig. 3: reaching MAIN (3)')],
          prov=man('sch-main-ps', 'fig3', basis='MAIN sheet region supply-b2 (schematic-p61.json): F101/F102 in the VI winding legs; R102/R103 tap the fused legs to feed PRV1, so a blown fuse shifts PRV (derived there, medium confidence)')),
     step('Technician (live): measure the supplies the manual lists',
          'This step is a hand-over to a qualified technician. PS PRT watches two transformer windings and the regulated supplies. They are measured differently. The windings are AC, measured across their own two outer leads with the meter on AC: VI × 2 across the two violet leads at MAIN (3) CB104 (AC 42.7 V printed) and YE × 2 across the two yellow leads, the outer pins of YE/BR/YE, at VIDEO (3) CB202 (AC 15.7 V printed). A reading from one leg to ground cannot be compared with these. The regulated supplies are DC, measured from each output to circuit common with the meter on DC: ±15 V, +5V, −5V, +5D1, +5D2 and VP.',
          technician='AC (meter on AC, across the pair): CB104 VI–VI 42.7 V; CB202 YE–YE 15.7 V (BR is the centre tap: about half from each YE to BR); CB201 GY–GY 31.5 V. DC (meter on DC, to circuit common): printed values: ±47.6/47.7 V (+B1/–B1 main/centre/rear amps, D101 bridge, C111/C112 27000 µF/71 V); ±27.2 V (+B2/–B2); VP about −31.7 V at the –VP REGULATOR Q103 (−31.4 V at IC901/902 pin 55); low-level rails on the VIDEO sheet, by their service-sheet names: ±15 V (IC201/IC202), +5V (IC203, 4.8 V), −5V (IC204, −4.8 V), +5D2 (IC205, 5.0 V) and +5D1 (IC206, 5.2 V); the block diagram’s “+5D” means +5D1/+5D2 and its “−5D” is −5V (there is no −5D test point), and “+10” is unregulated, about 9.0 V. They are summed through R210–R215 and the YE-winding mid-point R204/R205 into PRV2. PRV (IC1 pin 30) = PRV1 (B2 mid-point + VP, via DSP (3) and CB4) joined with PRV2 (via TONE CON (4) and CB3); 0.5 V printed = 10 %.',
          warning=LIVE_GATE, live=True, figures=[fig('prot-PS', 'PS PRT: what is monitored'), fig('sch-video3-ye', 'VIDEO (3): CB201 GY–GY and CB202 YE–BR–YE windings'), fig('sch-video-reg', 'Low-voltage regulators and PRV2 network (VIDEO sheet)'), fig('blk-power', 'Power supply on the block diagram')],
          prov=man('prot-PS', 'sch-main-ps', 'sch-video-reg', 'sch-video3-ye', basis='Monitored list printed on pdfPage 11; rails and sensing networks from the extracted MAIN and VIDEO sheets (schematic-p61.json supply-b1/supply-b2/vp-regulator, schematic-p60.json ps-* regions)')),
     step('Check the monitor reading in DIAG menu 9',
          'Menu 9 page 2 shows PRV, normal 3 to 20. A value outside that range with all supplies correct means the sensing network or its connector is at fault.',
          test=test('PRV between 3 and 20.', diag={'menu': 9, 'subMenu': 'PRD PRV'}), prov=man('menu9', 'menu9-normals'))],
    [nf('A fuse blows again at once', 'j-fuses'), nf('Display is dark too', 'j-display-dark-dim'), nf('Still trips with good supplies', 'o-technician')],
    why('Inside, the transformer and regulators make several different voltages. The computer watches them through one sensing wire. If any goes missing (a blown internal fuse, a failed regulator, a loose plug), it switches off within 2 seconds to protect the rest.',
        'PRV (IC1 pin 30, AN0) combines detection of VI × 2 (CB104), YE × 2 (CB202), ±15, ±5 V, +5D1, +5D2 and VP. Normal 3–20 %. Shutdown after 2 s. Connector faults on #1/#3/#4 give the same result.',
        man('prot-PS', 'ic1-pin30', 'tc-protect')),
    ev('strong', 'What is monitored is printed (pdfPage 11) and the sensing networks are drawn on the MAIN and VIDEO sheets. That a single blown B2 fuse produces PS PRT is the MAIN-sheet extraction’s own reasoning, medium confidence.'),
    [{'kind': 'manual', 'src': src('prot-PS', 'tc-protect', 'menu9')}, {'kind': 'manual', 'src': src('sch-main-ps', 'sch-video-reg')}],
    entry='q-ps-1', symptoms=['ps-prt']))

add(journey('j-protect-dc', 'It switches off after about 3 seconds and shows DC PRT',
    summ('A speaker output should carry only music. The amplifier’s DC detector read a value outside its normal range, so it switched off after about 3 seconds to protect the speakers. Usually that means steady DC on a power-amplifier output, which would burn out a speaker; a fault in the detector itself or its wiring can cause it too, and the stored message may be from an earlier event.',
         'Technician', 'Several hours', 'Moderate: transistors and resistors in one channel', ['MAIN (1)', 'VIDEO (5)']),
    'live', [SAFE_UNPLUG, SAFE_LIVE, SAFE_SAFETY_PARTS],
    [tool('Multimeter with diode test'), LIMITER_TOOL, tool('Soldering iron and desoldering tools')],
    [],
    [prot_intro_step('DC PRT', 'The number after DC PRT is the DC-detect reading at the moment it tripped; normal is 1 to 13.'),
     step('Keep the speakers disconnected', 'Switch off and unplug, then disconnect every speaker so that none can be damaged. Do not keep switching it on.', prov=man('prot-DC')),
     *s_open(),
     step('Look for damage', 'Look along the power-amplifier boards for burnt resistors, cracked transistors or scorch marks; that is usually the channel.',
          figures=[fig('internal-view', 'Power amplifier boards'), fig('idle-fig', 'Channel positions')], prov=gen('Visual inspection.', 'high')),
     step('Technician: test each channel cold',
          'Test the output transistors, drivers and emitter resistors of each channel. The channel whose output transistor is shorted or whose emitter resistor is open is the faulty one.',
          technician='Seven channels; emitter resistors as in the idling-current table (R333/R394, R334/R393, R445, R511, R517, R339, R350). DC detect: PRD (IC1 pin 31) from MAIN CB305 pin 2 → FUNCTION CB1 pin 20; each amplifier output (amplifier side of its relay contact) feeds a common DC bus through R486 (MAIN L), R466 (MAIN R), R465 (CENTER), R531 (REAR L), R532 (REAR R), R534 (FRONT L), R533 (FRONT R); C385 filters it and D321/D322/D323 clamp it.',
          figures=[fig('idle-table', 'Channels and emitter resistors'), fig('sch-main-prd', 'DC-detect clamp on MAIN'), fig('sch-main-relay-contacts', 'Relay contacts and DC-detect resistors on MAIN')],
          prov=man('idle-table', 'sch-func-cb1', 'sch-main-prd', basis='Idling table (pdfPage 10); PRD path from schematic-p61.json protection.PRD and FUNCTION CB1 (pdfPage 57)')),
     step('Technician (live): compare the channels and the detector',
          'Qualified technician only, with the measurement set up before power is applied. With the speakers disconnected, clip the meter (power off, capacitors checked discharged) to PRD and to the amplifier side of one channel’s DC-sense resistor, switch on and read before the trip. A healthy channel sits within a few tens of millivolts of 0 V. A channel with DC well away from 0 V is the suspect; it does not have to be near a supply rail. If every channel reads near 0 V but PRD is still outside its window, suspect the detector, its reference or its wiring instead. Stop at the first abnormal reading. Do not hurry probe moves or keep restarting it: switch off, unplug and check the discharge before moving a clip.',
          technician='Pre-relay DC per channel at the amplifier-side ends of the DC-sense resistors R486 (MAIN L), R466 (MAIN R), R465 (CENTER), R531 (REAR L), R532 (REAR R), R534 (FRONT L), R533 (FRONT R); PRD at the clamp (0.4 V printed, DIAG 9 normal 1–13 %). PRD is a common node: compare per-channel DC with the detector path (C385, D321–D323, MAIN CB305 pin 2 → FUNCTION CB1 pin 20) before naming a channel.',
          warning=LIVE_GATE + ' Do not lift a DC-sense resistor and power the amplifier to find a channel. If a part must be lifted, do it unpowered and discharged, and refit it before power is applied again.', live=True,
          prov=der('DC PRT technician note (diag.json, general practice); DC-sense resistors from schematic-p61.json protection.PRD', 'medium', 'prot-DC', 'sch-main-prd')),
     s_after_repair('Then, at normal mains, check DIAG menu 9 PRD reads 1 to 13.')],
    [nf('Set the idling current', 'j-idling-current'), nf('First power-up after repair', 'j-first-power-up'), nf('Trips only now and then', 'j-speaker-relays')],
    why('Music swings above and below zero volts. A failed output transistor can lock the output at the full supply voltage instead. That steady push would overheat a speaker’s coil in seconds, so the amplifier keeps the speakers disconnected and switches off.',
        'PRD (IC1 pin 31, AN1): all channel outputs feed a common DC detector; normal 1–13 % (0.4 V printed = 8 %); out-of-window → shutdown after about 3 s. The CPU reads only the combined detector, so a detector, reference or connector fault can trip it as well as real output DC.',
        man('prot-DC', 'ic1-pin31')),
    ev('strong', 'Message and meaning printed in the manual; the DC-detect network is drawn on the MAIN sheet. The DC bus is shared, so the CPU cannot say which channel; the live measurement finds it.'),
    [{'kind': 'manual', 'src': src('prot-DC', 'menu9')}],
    entry='q-dc-1', symptoms=['dc-prt']))

add(journey('j-protect-tmp', 'It switches off when hot and shows TMP PRT',
    summ('A temperature sensor on a heat sink reported overheating. Most often the amplifier simply cannot get rid of its heat. If it trips while still cold, the sensor, its lead, or a channel running far too hot is to blame.',
         'Beginner for ventilation; technician for sensor and bias checks', 'An hour or two', 'None to low', ['VIDEO (9)', 'FUNCTION', 'MAIN (1)']),
    'live', [SAFE_UNPLUG, SAFE_LIVE],
    [tool('Multimeter'), tool('Cross-head screwdriver')],
    [part('VIDEO', 'TH601', 'heat-sink temperature sensor (posistor, 90 °C)')],
    [prot_intro_step('TMP PRT', 'The number after TMP PRT is the temperature reading in per cent: normal 6 to 40; below 5 trips the protection.'),
     step('Give it air', 'Switch it off and let it cool completely. Give it ' + VENT + ', and clear the vents.', prov=dict(kind='external', url='https://usa.yamaha.com/files/download/other_assets/6/313916/DSP-A1.pdf', basis='Owner’s manual CAUTIONS item 5: at least 10 cm behind, 10 cm on both sides and 30 cm above the top panel', confidence='high')),
     step('Has the fan been running?', 'From what you have noticed in normal use, does the fan at the left side run when the amplifier is warm? Do not play it for a long test to find out while the cooling is unresolved. If you are not sure, or if it trips again with proper ventilation, switch off, let it cool and follow the fan guide or hand it to a technician.', prov=der('FAN, internal view item 8 (pdfPage 8)', 'medium', 'internal-view')),
     step('Read the temperature value', 'In DIAG menu 9 page 1, read THM with the amplifier cold. 6 to 40 is normal. Near 0 points to the sensor or its lead; above 40 points to the sensing circuit.',
          test=test('THM between 6 and 40 when cold.', diag={'menu': 9, 'subMenu': 'REC KEY THM'}), figures=[fig('menu9', 'Menu 9 AD DATA CHK')], prov=man('menu9', 'menu9-thm')),
     *s_open(),
     step('Check the sensor lead',
          'The sensor TH601 sits on a tiny board, VIDEO (9), and reaches the FUNCTION board through a two-wire lead (#61, CB13). Reseat it at both ends and check it is not broken.',
          technician='TH601 PTH9M04BE471 (posistor, 90 °C) on VIDEO (9) → W601 → #61 → FUNCTION CB13 (TH1 = +5 V line, TH4 → R1 470 Ω → IC1 pin 34 THM; R2 100 kΩ to ground). By this circuit an open sensor or lead pulls THM low, which reads as overheating; the manual’s remark that >40 % means a detection fault would then correspond to a short. My reading, medium confidence.',
          figures=[fig('sch-video9-th601', 'TH601 heat-sink sensor (VIDEO sheet)'), fig('sch-func-cpuan', 'THM input on the FUNCTION schematic')],
          prov=der('TH601 is a PTC thermistor wired by W601/#61 to FUNCTION CB13 (schematic-p60.json heatsink-sensor); CB13 and THM on pdfPage 57; menu 9 abnormal text pdfPage 21. The open-lead behaviour is my inference from that topology', 'medium', 'sch-video9-th601', 'sch-func-cpuan', 'menu9-thm')),
     step('Technician (live): check idling current on all seven channels',
          'A channel set far above 6 mV, or one whose reading keeps climbing, heats its heat sink. Follow the idling-current guide in its safe order: ' + BIAS_ORDER,
          warning=LIVE_GATE, live=True, prov=man('idle-table'))],
    [nf('The fan does not run', 'j-fan'), nf('A channel’s idling current is too high or climbing', 'j-idling-current'), nf('Still trips', 'o-technician')],
    why('The output transistors make heat, which the finned heat sinks pass to the air. A sensor watches the temperature; if it gets too high the amplifier switches off before parts are damaged.',
        'THM (IC1 pin 34, AN4) falls as temperature rises: normal 6–40 %, protection below 5 %; above 40 % suspect the detection system. Sensor location per the manual: D101 heat sink of MAIN (3) on J, U, C models; power-amp heat sink on R, T, A, B, G models.',
        man('prot-TMP', 'menu9-thm', 'ic1-pin34')),
    ev('moderate', 'Thresholds are printed. The sensor (TH601, a PTC thermistor) is drawn on the VIDEO sheet. How an open lead reads is my inference from the circuit and conflicts with the DIAG text, so it is flagged. The manual’s sensor-location sentence (D101 heat sink on J/U/C models) has no sensor drawn beside D101.'),
    [{'kind': 'manual', 'src': src('prot-TMP', 'menu9')}, {'kind': 'manual', 'src': src('sch-video9-th601')}],
    entry='q-tmp-1', symptoms=['tmp-prt']))

# ================================================================== idling current
IDLE_ROWS = [('MAIN L', 'R333 or R394', 'both ends', 'VR304', 'MAIN'), ('MAIN R', 'R334 or R393', 'both ends', 'VR303', 'MAIN'),
             ('CENTER', 'R445 (printed R455)', 'centre and one end', 'VR305', 'MAIN'), ('REAR L', 'R511 (printed R551)', 'centre and one end', 'VR301', 'MAIN'),
             ('REAR R', 'R517', 'centre and one end', 'VR302', 'MAIN'), ('FRONT L', 'R339', 'centre and one end', 'VR301', 'VIDEO'),
             ('FRONT R', 'R350', 'centre and one end', 'VR302', 'VIDEO')]
add(journey('j-idling-current', 'Check and set the idling current',
    summ('Each of the seven power amplifiers needs a small steady current through its output transistors even in silence. You check it as a tiny voltage across a resistor and set it with a small trimmer. The target is 2.5 to 6 mV on every channel.',
         'Technician (live work)', 'An hour or two', 'None', ['MAIN (1)', 'VIDEO (5)'], keyCount='7 channels'),
    'live', [SAFE_UNPLUG, SAFE_LIVE],
    [tool('Multimeter reading tenths of a millivolt DC'), tool('Insulated clip probes'), tool('Small insulated trimming screwdriver')],
    [part('MAIN', 'R445', 'CENTER test point (the table misprints R455)'), part('MAIN', 'R511', 'REAR L test point (the table misprints R551)')],
    [*s_open(),
     step('Find the test points and trimmers',
          'Use the manual’s Test Point drawing. Main left, rear left and the front pair are on the left heat-sink side; main right, centre and rear right on the right. The front pair is on the smaller VIDEO (5) board.',
          technician='; '.join(f'{c}: {tp} ({how}) → {vr} ({b} P.C.B.)' for c, tp, how, vr, b in IDLE_ROWS) + '. Two different VR301/VR302 pairs exist (MAIN and VIDEO).',
          warning='The printed table has two misprints: CENTER is measured on R445 (not R455) and REAR L on R511 (not R551). The drawing, schematic and parts list agree.',
          figures=[fig('idle-table', 'Idling current table (manual p.8)'), fig('idle-fig', 'Test Point drawing')],
          prov=man('idle-table', 'idle-fig', 'idle-center-row', 'idle-rearl-row', basis='erratum settled in adjustments.json discrepancies (kind derived, high confidence)')),
     step('Clip the meter on with the power off',
          'Set the meter to its lowest DC millivolt range. Clip across both ends of R333 (main L), or from the centre leg to one end of the three-legged resistors (R445 for CENTER and R511 for REAR L, not the misprinted R455 / R551). Make sure the clips cannot touch anything else.',
          prov=man('idle-table')),
     step('Switch on and watch the meter at once',
          'Volume fully down, no source playing, no speakers connected. Switch on while watching the meter. If it stays at 0 mV, climbs quickly, or is far above 6 mV, switch off and unplug straight away: that channel has a fault (or a clip is on the wrong part). Repair it before touching any trimmer.',
          warning='Do not leave a channel that reads zero or keeps rising running for the 10-minute warm-up, and never trim it.',
          prov=gen('Added bench precaution (adjustments.json procedure steps 5-6); the manual defines only the warm, no-signal acceptance point.', 'high')),
     step('Wait 10 minutes with no signal',
          'If the reading is steady and sensible, leave it on with no signal for 10 minutes before judging it, and keep an eye on it.',
          prov=man('idle-precond')),
     step('Read and adjust',
          'The reading should be between 2.5 and 6 mV (ignore a minus sign). If not, turn that channel’s trimmer very slowly until it is; about 4 mV is a sensible middle.',
          technician='2.5–6 mV across one 0.22 Ω = about 11–27 mA per device.', test=test('2.5–6 mV DC.', expect='2.5mV~6mV'),
          prov=man('idle-table')),
     step('Repeat for every channel, then recheck warm',
          'Switch off, unplug and check both capacitor pairs are discharged again before moving the clips. Repeat the clip-on, watch-at-switch-on and warm-up order for each of the seven channels, then check each once more when fully warm.',
          prov=der('Adjustment procedure step 9 (adjustments.json, general)', 'high', 'idle-table')),
     step('If a channel will not adjust',
          'A channel that cannot be brought into range, or starts climbing on its own, has a fault. Switch off and repair it before adjusting.',
          prov=der('Adjustment procedure steps 6-8 (adjustments.json)', 'high', 'idle-table'))],
    [nf('A channel reads 0 mV or will not adjust', 'j-one-channel-silent'), nf('Reading keeps climbing / TMP PRT', 'j-protect-tmp')],
    why('If each output transistor switched fully off while the other worked, there would be a tiny gap each time the music crossed zero, heard as a gritty edge on quiet sounds. A small standing current closes the gap. Too little gives grit; too much gives heat.',
        'Class-AB bias: quiescent current set by VR per channel, measured as mV across one 0.22 Ω emitter resistor; 10 min warm-up, no signal.',
        man('idle-table', 'idle-precond')),
    ev('strong', 'Printed procedure with two misprints, both settled from the drawing, schematic and parts list.'),
    [{'kind': 'manual', 'src': src('idle-table', 'idle-fig', 'idle-precond')}],
    symptoms=['idling-current']))

# ================================================================== first power-up of stored unit
add(journey('j-first-power-up', 'Switch on a unit that has been stored for years: safely',
    summ('Before an amplifier that has sat for years gets full mains power, check it over, then bring it up through a real current limiter with nothing connected. After that, a qualified person checks the idling current and output DC at normal mains voltage, and only then are speakers connected, with the power off.',
         'Owner for the unplugged look-over; qualified person for every powered step', 'An afternoon', 'Low (a dim-bulb tester can be home-made by someone qualified to wire mains)', ['all']),
    'live', [SAFE_UNPLUG, SAFE_WEIGHT, SAFE_LIVE],
    [LIMITER_TOOL, tool('Multimeter with a DC millivolt range and insulated clip leads'), tool('Torch and magnifier'), tool('Old, cheap speakers for the first listen')],
    [],
    [*s_open(),
     step('Look before you plug in', 'With the plug out and the capacitors checked, look (do not poke) for leaked or bulging capacitors (especially C21 on the FUNCTION board), rodent damage, loose parts and burnt marks. Inspect the mains lead and plug for damage.',
          figures=[fig('internal-view', 'Inside view'), fig('pcb-function-c21-ic5', 'C21 on the FUNCTION board')], prov=gen('Pre-power inspection; C21 leakage reported in the video.', 'high')),
     step('Disconnect everything', 'With the mains plug still out, unplug all speakers and sources. The first switch-on is with nothing connected.', prov=gen('Standard practice.', 'high')),
     step('Qualified: first switch-on through a current limiter',
          'Plug in through ' + LIMITER + '. Volume at minimum, nothing connected. Press POWER. A dim-bulb lamp flashes and then dims; staying bright means something is drawing too much: switch off and stop.',
          warning='The supply-voltage protection can trip (PS PRT) just because the lamp limits the voltage. Treat a PS PRT that appears only on the limiter as “unproven”, not as a fault, and do not judge bias or DIAG readings on the limiter.',
          live=True,
          prov=der('General bench practice (refurbishment.json firstPowerUp); PS PRT behaviour from pdfPage 11 (inference about the lamp, medium confidence)', 'medium', 'prot-PS')),
     step('Switch off and take the limiter out',
          LIMITER_TRANSITION + ' Clip the idling-current meter on now, with the power off.',
          prov=gen('Transition from the preliminary limited check to normal-voltage checks (refurbishment.json firstPowerUp).', 'high')),
     step('Qualified: idling current and output DC at normal mains',
          BIAS_ORDER + ' Still with no speakers connected, check the DC at each speaker output.',
          technician='Idling 2.5–6 mV across the emitter resistor(s) after 10 min, no signal (pdfPage 10; CENTER R445, REAR L R511). Output DC at each speaker terminal near 0 V before any speaker is connected.',
          warning=LIVE_GATE, live=True, prov=man('idle-table', 'idle-precond')),
     s_diag_enter('If the amplifier ever shut itself down for protection, the bottom line names the reason; otherwise it reads DIAGNOSTIC MODE.'),
     step('Check the sensor readings', 'In DIAG menu 9: THM 6–40, PRD 1–13, PRV 3–20, read at normal mains voltage. All inside the ranges means the protection inputs look healthy.',
          test=test('All three inside their normal ranges.', diag={'menu': 9}), prov=man('menu9-normals')),
     step('Connect the old speakers with the power off', SPEAKER_CHANGE,
          prov=dict(kind='external', url='https://usa.yamaha.com/files/download/other_assets/6/313916/DSP-A1.pdf', basis='Owner’s manual CONNECTIONS: never plug in until all connections are completed; bare speaker wires must not touch each other or metal parts', confidence='high')),
     step('First listen at low volume', 'Use DIAG menu 7 to play test noise in each channel at low volume, then play music at low volume. Expect the settings to have been lost if C21 has failed.',
          test=test('Hiss from every channel in turn.', diag={'menu': 7}), prov=man('menu7')),
     s_diag_exit()],
    [nf('It showed a protection message', 'q-off-history'), nf('Settings were lost', 'j-settings-forgotten'), nf('Controls crackle', 'j-clean-controls'), nf('Display flickers', 'j-display-flicker')],
    why('Capacitors that sit unused for years can leak or short when suddenly given full voltage, and contacts oxidise. A current limiter lets you see a problem before it becomes a bigger one. It also lowers the voltage, so the real checks are done afterwards at normal mains.',
        'Inrush and fault-current limiting for the preliminary check only (a plain variac changes voltage, not current); the main transformer is relay-switched (RY101), so ramping the line voltage does not ramp each reservoir gradually. Bias, output DC and protection readings at normal mains; speakers connected only after that, with the set off.',
        gen('Vintage-equipment practice, as corrected in refurbishment.json.', 'high')),
    ev('moderate', 'General workshop practice combined with the manual’s DIAG checks and idling-current table.'),
    [{'kind': 'manual', 'src': src('menu9', 'menu7', 'diag-opening', 'idle-table')}],
    symptoms=['stored-unit']))

# ================================================================== opening the unit
add(journey('j-opening-unit', 'Open the amplifier and reach each board',
    summ('How to take the covers and panels off and reach every circuit board, following the manual’s six procedures plus the practical tips from the repair video.',
         'Beginner with a screwdriver', 'An hour', 'None', ['all'], keyCount='27 boards'),
    'unplugged', [SAFE_UNPLUG, SAFE_WEIGHT, SAFE_ESD],
    [tool('Cross-head screwdrivers'), tool('Labelled pots for screws ①–⑩'), tool('Phone camera', 'photograph every connector before unplugging'), tool('Spare cable ties')],
    [],
    [s_unplug(),
     step('Learn where the boards are', 'Use the inside view. FUNCTION stands right of centre front to back; DSP (1) and (2) along the right side under a frame; MAIN (3) power supply on the far left; MAIN (1) power amps flat between the heat sinks; VIDEO (5) front amps against the left heat sink; DSP (3) behind the display; VIDEO (3) across the front.',
          figures=[fig('internal-view-key', 'Internal view with the board key', bbox=R['internal-view-key']['bbox'])], prov=man('internal-view', 'internal-view-key')),
     s_top_cover(), s_discharge(), s_front_panel(),
     step('Reach DSP (1) and DSP (2)', 'Remove the 14 screws marked ⑥ and lift away the right upper frame.', figures=[fig('fig2', 'Fig. 2')], prov=man('dis-p4', 'fig2')),
     step('Reach the power supply MAIN (3)', 'Remove the 5 screws marked ⑦ and the one marked ⑧, then the left side frame.', figures=[fig('fig3', 'Fig. 3')], prov=man('dis-p5', 'fig3')),
     step('Reach VIDEO (3)', 'Remove the 7 screws marked ⑨ and the 2 marked ⑩, then the sub chassis that carries VIDEO (3).', figures=[fig('fig4', 'Fig. 4')], prov=man('dis-p6', 'fig4')),
     step('Reach the FUNCTION board', 'Side panel off, two flat cables, four wire connectors, two screws and a bracket, one more flat cable.',
          tips=[vtip(580, 'FUNCTION removal'), vtip(595, 'Lift the board out before unplugging the hard-to-refit ribbon at the board end.')], prov=ext(580, 'FUNCTION board removal')),
     step('If you remove the rear panel', 'The sockets’ ground wire comes loose. Connect it to the chassis with a lead wire before running the amplifier.',
          prov=man('dis-rear-ground-note')),
     step('Reassemble', 'Reverse the order, reconnect every connector as photographed, replace cut cable ties, and put each screw type back in its own holes.', prov=gen('Reassembly.', 'high'))],
    [nf('Something stopped working after reassembly', 'j-after-refurb')],
    why('The amplifier is built in layers: covers, front panel, frames, then boards. The manual describes how to uncover the boards; the video adds the screws and cable ties it does not mention.',
        'Disassembly 1–6 (screws ①–⑩, Figs. 1–4); board count: DSP (1)–(6), FUNCTION, MAIN (1)–(4), VIDEO (1)–(9), TONE CON (1)–(7) = 27.',
        der('Board count from the PCB drawings (pcb-a/pcb-b views) matching the video’s figure of 27', 'high', 'internal-view')),
    ev('strong', 'Manual procedures, with the video’s extra screws marked as external.'),
    [{'kind': 'manual', 'src': src('dis-p1', 'dis-p2', 'dis-p3', 'dis-p4', 'dis-p5', 'dis-p6')}, VIDEO_SOURCE],
    symptoms=['opening']))

# ================================================================== cleaning controls
add(journey('j-clean-controls', 'Scratchy volume, crackling controls or inputs that cut out',
    summ('Crackle when a knob turns, or a channel that drops in and out, is usually dirt inside the control or a tarnished socket. Contact cleaner and some patience fix most of it.',
         'Beginner', 'An hour or two', 'Low (contact cleaner)', ['FUNCTION', 'TONE CON']),
    'unplugged', [SAFE_UNPLUG],
    [tool('Contact cleaner suitable for potentiometers, with a thin straw'), tool('Cotton buds and isopropyl alcohol'), tool('Cross-head screwdriver')],
    [part('FUNCTION', 'VR101', 'motorised master volume'), part('TONE CONTROL', 'SW301', 'input selector rotary encoder'), part('TONE CONTROL', 'SW803', 'REC OUT selector'),
     part('TONE CONTROL', 'VR801', 'tone control'), part('TONE CONTROL', 'VR803', 'balance')],
    [step('First, just exercise them', 'With the amplifier off, turn every knob and switch end to end twenty times. This often wipes the contacts clean.', prov=gen('Exercising controls.', 'high')),
     step('Clean the sockets and coupler bars', 'With the amplifier switched off and unplugged, clean every RCA socket and plug you use and the MAIN and CENTER coupler bars on the back with contact cleaner; push them back firmly. Let any cleaner dry fully before switching on.', figures=[fig('rear-coupler', 'Coupler bars', bbox=R['rear-coupler-block']['bbox'])], prov=gen('Contact cleaning.', 'high')),
     *s_open(),
     step('Clean the master volume', 'The master volume VR101 is a motor-driven control on the FUNCTION board. Spray a little cleaner into its openings, then turn it end to end. Do not flood it.',
          technician='VR101 VZ621400 RK16Y18MCL, eight sections on one shaft (one per channel); motor driven by IC302 on TONE CONTROL.',
          figures=[fig('pcb-function-vr101', 'VR101 on the FUNCTION board drawing'), fig('sch-func-volume', 'Master volume sections on the schematic')], prov=man('pcb-function-vr101', 'sch-func-volume')),
     step('Clean the tone controls and selectors', 'On the TONE CONTROL boards: tone VR801/VR802, balance VR803, bass extension SW801, input selector SW301 and REC OUT selector SW803.',
          figures=[fig('pcb-tonecon2', 'TONE CON (2): tone VR801/VR802, balance VR803, bass extension SW801', bbox=R['pcb-tonecon2']['bbox']),
                   fig('pcb-tonecon3', 'TONE CON (3): REC OUT selector SW803'), fig('pcb-tonecon4', 'TONE CON (4): input selector SW301')],
          prov=der('Parts list TONE CONTROL (pdfPage 78); positions from the TONE CON (2), (3) and (4) drawings (pcb-a.json pdfPage 47)', 'high', 'pcb-tonecon2', 'pcb-tonecon3', 'pcb-tonecon4')),
     step('Check the selectors with DIAG', 'In DIAG menu 9 page 1, turn the REC OUT selector through its positions. REC should match the table (60 for TAPE1–CD, 50 SOURCE, 40 LD, 30 TV/DBS, 20 VCR2, 10 VCR3/DVD, 0 VIDEO AUX) within 4.',
          test=test('REC values within ±4 of the table.', diag={'menu': 9, 'subMenu': 'REC KEY THM'}), prov=man('menu9', 'menu9-reckey'))],
    [nf('A channel still drops out on its own', 'j-speaker-relays'), nf('Input selector still jumps', 'o-technician')],
    why('Controls have metal wipers sliding on tracks or contacts. Over the years dust and oxidation build up, so the connection breaks for an instant as the wiper moves, heard as crackle.',
        'Wiper contamination on carbon tracks / switch contacts; encoder SW301 bounce makes the input selector skip.', gen('General practice.', 'high')),
    ev('moderate', 'General practice; the controls and DIAG check are from the manual.'), [{'kind': 'manual', 'src': src('menu9', 'pcb-function-vr101')}],
    entry='q-noise-1', symptoms=['noise-controls']))

# ================================================================== speaker relays
add(journey('j-speaker-relays', 'Sound cuts in and out, crackles, or a channel stays silent: relay contacts',
    summ('The speakers are connected through relays. With age their contacts tarnish, so a channel drops out, crackles or sounds thin at low volume, then comes back when you tap the case or turn up the volume.',
         'Soldering', 'An afternoon', 'Low to moderate (relays)', ['MAIN']),
    'live', [SAFE_UNPLUG, SAFE_LIVE, SAFE_ESD],
    [tool('Soldering iron, desoldering pump or braid'), tool('Multimeter and scope (technician)'), tool('A source with its own volume control, or an in-line attenuator', 'for the MAIN IN test; never a fixed-output CD player')],
    [part('MAIN', 'RY301', 'speaker relay'), part('MAIN', 'RY302', 'speaker relay'), part('MAIN', 'RY303', 'speaker relay (M2 variant)'), part('MAIN', 'RY304', 'speaker relay')],
    [step('Confirm the pattern', 'Does a channel cut in and out, crackle at low volume, or come back with a tap? Does it hiss steadily in DIAG menu 7? Coming and going points to the relay.', test=test('Note which channel.', diag={'menu': 7}), prov=gen('Relay-contact symptom pattern.', 'medium')),
     step('Rule out the speaker, cable and coupler bars', 'Switch off and unplug, then check the speaker cable at both ends and push the coupler bars on the back fully home. ' + SPEAKER_CHANGE.split('. Then')[0] + '. Swap the speaker with a working channel to see whether the dropout follows the speaker.',
          prov=gen('Substitution and contact checks before opening.', 'high')),
     step('Optional: a safe MAIN IN test (main or centre)', MAININ_HOW + ' If the dropout persists through MAIN IN, the fault lies after the MAIN IN socket: power amplifier, muting, relay contact, output wiring or speaker. That alone does not prove the relay.',
          warning='A fixed-output source can drive the power amplifier to full output. Change connections only with the amplifier switched off and unplugged, and refit the coupler bars afterwards.',
          figures=[fig('rear-coupler', 'MAIN IN and CENTER couplers', bbox=R['rear-coupler-block']['bbox'])], prov=man('rear-coupler', 'rear-coupler-block')),
     *s_open(),
     step('Find the relays', 'Four speaker relays, RY301 to RY304, on the MAIN board.',
          technician='RY301/302/304 KC002020 DH24D2-OT/M, RY303 VK438300 DH24D2-OT/M2. Driven by SRY (IC1 pin 68) → Q361 2SC1740S, Q362/Q363 DTC143XS; coil about 21.1 V printed via R558/R559. The block diagram lists RY301 twice, RY302 once, RY303 twice, RY304 twice down the channel column (main L, main R, centre, front L, front R, rear L, rear R), and the MAIN sheet extraction reads the coil-to-contact links the same way: RY301 = main L/R, RY302 = centre, RY303 = front L/R, RY304 = rear L/R (Q362 drives RY301/RY302, Q363 drives RY303/RY304; medium confidence, read from the dashed mechanical-link lines).',
          figures=[fig('blk-speaker-relay', 'Speaker relay column on the block diagram'), fig('sch-main-relay', 'Speaker relay drive on MAIN'), fig('sch-main-relay-contacts', 'Relay contacts on MAIN')],
          prov=der('Parts list pdfPage 69; schematic-p61.json relays[] (coil assignment derived, medium); block diagram pdfPage 41', 'medium', 'blk-speaker-relay', 'sch-main-relay', 'sch-main-relay-contacts')),
     step('Technician (live): find which side of the contact fails',
          'Qualified technician only. During a dropout, compare the amplifier output before the relay with the output after the relay contact (no speakers, or a dummy load). A signal before the contact but not after it points at the contact. Also check the coil drive: SRY at FUNCTION CB1 pin 18 (4.8 V printed when on) and the driver transistors. A coil that is driven does not prove the contact closes. If SRY stays off, the computer is holding the speakers off because DC or over-current is detected.',
          warning=LIVE_GATE, live=True, prov=man('sch-func-cb1', 'sch-main-relay-contacts')),
     step('Replace only the part shown faulty', 'If the contact is the fault, replacing the relay is the lasting fix; cleaning sealed relay contacts is at best temporary. Replace it with the power off, unplugged and the capacitors checked discharged. If the fault is before the contact, follow the one-channel guide instead.', prov=gen('Relay contacts in sealed relays cannot be cleaned reliably.', 'medium')),
     step('Test', 'Play music at low volume on each channel and tap the case: no dropouts.', test=test('No dropouts at low volume.', diag={'menu': 7}), prov=gen('Verification.', 'high'))],
    [nf('A channel stays completely dead', 'j-one-channel-silent'), nf('It trips with DC PRT', 'j-protect-dc')],
    why('A relay is a switch worked by an electromagnet. The amplifier keeps the speakers disconnected for a moment at switch-on and whenever it senses trouble. The silver contacts tarnish over decades; at low volume the tiny signal cannot get through the film.',
        'Speaker relays RY301–RY304 driven via SRY; contact film resistance is most audible at low current.', gen('General relay ageing.', 'medium')),
    ev('thin', 'Relay ageing is general experience, not reported in the manual for this model. Which relay serves which channel is read from the block diagram and the MAIN sheet, which agree (medium confidence).'),
    [{'kind': 'manual', 'src': src('blk-speaker-relay')}, {'kind': 'manual', 'src': src('sch-main-relay', 'sch-main-relay-contacts')}],
    symptoms=['relay-dropout']))

# ================================================================== digital
add(journey('j-no-digital', 'No digital sound, or Dolby Digital / DTS / AC-3 RF does not play',
    summ('Digital sound passes a receiver chip, decoders, a sound processor and converters on the DSP boards. The self-test can route the sound around each chip and show status flags, so you can narrow the fault down to one section without opening the amplifier.',
         'Beginner for the cover-on checks; technician for the live measurements and repair', 'An hour of checks', 'Varies', ['DSP (1)', 'DSP (2)']),
    'live', [SAFE_UNPLUG, SAFE_LIVE, SAFE_ESD],
    [tool('A digital source you trust (CD or DVD player)'), tool('Spare coaxial and optical cables'), tool('Multimeter and scope (technician)')],
    [part('DSP', 'IC5', 'Dolby Digital / Pro Logic decoder YSS249 (not FUNCTION IC5)')],
    [step('Rule out the source', 'Try another cable, the other kind of digital socket, and check the player sends digital audio (bitstream for Dolby Digital and DTS).', prov=man('tc-ac3src')),
     step('Watch the DIGITAL SOURCE indicator', 'If it never lights, the receiver is not locking.', prov=man('menu10-check')),
     s_diag_enter(),
     step('Read STATUS (1) in menu 10', 'Second byte, bit 0: 1 = not locked (DIR YM3436 or the digital input selector). Bit 7 is DEM MUTO: it should read 0 while a valid AC-3 RF signal is coming in. Before reading anything into a 1, make sure an AC-3 LaserDisc is actually playing, the player’s AC-3 RF output and the AC-3 RF input are in use, and the cable is good; then a 1 points to the RF input circuit or the PM4007 demodulator section. Bit 5 = 1 plus STATUS (8) byte 2 bit 0 = 1: the stream is usable for AC-3. Treat each flag as a clue to a section, not proof that a chip has failed.',
          figures=[fig('menu10', 'Menu 10 STATUS'), fig('menu10-check', 'Digital-source check table')], test=test('Write down both bytes.', diag={'menu': 10, 'subMenu': 'STATUS (1)'}),
          prov=man('menu10', 'menu10-check', 'tc-rf', 'tc-ac3src')),
     step('Route around the chips with menu 2', 'AC3→CDSP→SRAM, then AC3PLav→CDSP, then CDSP DIRECT. A route that fails while another works points to the section only the failing route uses: check its supplies, clock, signals and connectors before condemning a chip.',
          warning='Speakers disconnected; measure at PRE OUT. CDSP DIRECT bypasses the decoders, so a Dolby Digital or DTS source comes out as loud undecoded noise: use an analog or PCM source for it. E. VOL FULL raises centre, rear and front-effect outputs by up to +21 dB.',
          test=test('Note which sub-menu first gives good sound.', diag={'menu': 2}), prov=man('menu2', 'tc-path')),
     step('Decoder status in menu 3', 'With a Dolby Digital source: a 1 in the right-hand digit and 0 in the error digits is healthy.', test=test('Healthy AC-3 status.', diag={'menu': 3}), prov=man('menu3')),
     step('Check the two computers agree (menu 11)', 'M: and S: versions must end in the same letter.', test=test('Same final letter.', diag={'menu': 11}), prov=man('menu11', 'tc-subcpu')),
     *s_open(),
     step('Technician (live): before and after the chips DIAG cannot test', 'Qualified technician only. The sound processor (YSS214) and converters (AK4324) are not testable by DIAG: compare the signals before and after them. If the test noise (menu 7) does not reach connector #7 of the DSP board, the fault is at or before that connector: the CDSP or DAC section, or its supply, clock or control, or the connector, cable, soldering or board pattern (the manual lists these too). Check those before naming a chip. If the noise does reach #7, the fault is after the DSP board.',
          warning=LIVE_GATE, live=True,
          technician='Digital chain (block diagram): coax/opt buffers IC20/IC21/IC28 → input selector IC24/25/27 → DIR IC8 YM3436; RF: Q1/Q2, IC17/18/23 → DEM IC6 PM4007; A/D IC9; YSS249 IC5; DTS IC301–303 on DSP (2) via CB301; CDSP IC2 YSS214 + RAM IC3/4/37; DACs IC10–13 AK4324.',
          prov=man('tc-cdsp', 'tc-dac', 'tc-con7', 'tc-footnote')),
     step('Technician (live): no centre (or no surround) in Dolby Digital only',
          'If Dolby Digital plays but the centre channel is missing while analog sources give a centre, a technician follows the centre data line from the decoder to the sound processor.',
          warning=LIVE_GATE, live=True,
          technician='Centre/LFE: DSP · IC5 YSS249 pin 46 → IC30 pin 5 → pin 7 → IC2 YSS214 pin 36 (SI1 = C/LFE, C/S in Pro Logic); surround: IC30 pins 11 → 9 → SI2 (SL/SR, Lt/Rt in Pro Logic). The YSS249 pin table (manual p.31) prints SDO1/SDO2 the other way round; the board wiring and the YSS214 input table on the DSP (1) schematic (manual p.68) agree with each other and are followed here.',
          prov=der('Block diagram IC30 sections (block-diagram.json, astra-B review 009); YSS249 table pdfPage 33 vs YSS214 table pdfPage 56', 'medium'))],
    [nf('Only DTS fails', 'o-dts-board'), nf('Effects garbled', 'j-effects-wrong'), nf('Still no digital sound', 'o-technician')],
    why('Digital audio arrives as a coded stream. One chip locks onto it, others decode surround formats, one adds the effects and the converters turn it back into sound. If any link fails, digital sources go silent while analog still works.',
        'Per the manual’s trouble-causes table: signal path (menu 2), YSS249 (menus 3, 10), DSPI56009 (3, 10), sub CPU (11, 10), DIR YM3436 (10), CDSP and DAC not DIAG-testable; connector #7.',
        man('tc-digital')),
    ev('strong', 'The manual’s own trouble-causes table and DIAG menus.'), [{'kind': 'manual', 'src': src('tc-digital', 'menu10', 'menu2', 'menu3', 'menu11')}],
    entry='q-dig-1', symptoms=['no-digital', 'no-ac3', 'no-pro-logic']))

# ================================================================== fan
add(journey('j-fan', 'The cooling fan does not run',
    summ('A small DC fan just behind the front panel on the left helps cool the amplifier. Its speed is set by the main computer through a drive circuit on the power-supply board.',
         'Beginner to check; technician to measure', 'An hour', 'Low (fan or transistor)', ['MAIN (3)', 'FUNCTION']),
    'live', [SAFE_UNPLUG, SAFE_LIVE],
    [tool('Multimeter'), tool('Cross-head screwdriver'), tool('Small brush', 'to clear dust')],
    [{'ref': 'FAN', 'kind': 'manual', 'partNo': 'V2063800', 'description': 'DC FAN MOTOR DC MMS-06D24DU-ROE', 'src': {'pdfPage': 82, 'manualPage': 96, 'bbox': [363, 2077, 1285, 38]}, 'role': 'fan unit (mechanical parts list item 18)'}],
    [step('Listen in normal use', 'During normal listening, with the ventilation space the owner’s manual asks for: ' + VENT + '. Listen at the left side once it is warm. The fan is speed-controlled, so it may be quiet or stopped when the amplifier is cool. If it has already switched off with TMP PRT, do not run it to find out: switch off, let it cool and go on to the checks below.', prov=der('FAN level set by IC1 pin 37 (FAN DAC) (pdfPage 57)', 'medium', 'sch-func-cpu')),
     *s_open(),
     step('Find the fan and spin it by hand', 'The fan is callout 8 on the inside view, in front of the transformer. Clear dust and check it spins freely.', figures=[fig('internal-view', 'FAN, callout 8')], prov=man('internal-view')),
     step('Technician (live): measure the fan drive', 'Measure the voltage at the fan plug (CB108 FAN+/FAN– on MAIN (3)) when warm. Measure only: never feed the fan from an outside supply while it is plugged into the board.',
          warning=LIVE_GATE + ' Measure only the signals (FAN DAC at FUNCTION CB4/CB901, FAN+/FAN− at CB108) with the set running. Never apply an external voltage to the fan while it is connected to MAIN (3). To test the motor itself: switch off, unplug, discharge, disconnect CB108, and test the motor side only.', live=True,
          technician='FUNCTION IC1 pin 37 FAN DAC → R13 4.7 kΩ, C1/C2 → CB4 pin 13 → DSP (3) CB901 pin 1 → W901 pin 6 → MAIN (3) CB109 → FAN CONTROL Q101 2SB1375 / Q102 2SC1815, D103 MTZJ27B → CB108. Q102 works as a voltage-to-current converter driving Q101 from +B2 through R113 33 Ω. The printed readings are the fan-OFF state: Q101 base/emitter 27.0 V, FAN+ 0 V, Q102 collector 26.9 V.',
          figures=[fig('sch-main-fan', 'Fan drive on MAIN (3)'), fig('blk-fan', 'Fan on the block diagram')],
          prov=man('sch-main-fan', 'sch-func-connectors', 'sch-dsp3-cpuif', basis='Fan path traced across pdfPages 57, 58 and 61 (schematic-p61.json fan-control)')),
     step('Replace a dead fan', 'A voltage at the plug alone does not prove the motor should turn: the computer sets the fan level and it may be low or off when cool. Check that the FAN DAC command is asking for speed, that CB108 is seated and that the voltage holds up with the fan connected. If the fan is commanded, gets its full loaded drive and still does not spin, test the motor on its own before you replace it: switch off, unplug, discharge, disconnect CB108, and test only the motor side of the lead. Then replace it if needed (24 V DC fan; part V2063800).',
          warning='Never apply an external voltage to the fan while it is still connected to MAIN (3).', prov=man('internal-view', basis='mechanical parts list item 18 (pdfPage 82)'))],
    [nf('Still trips TMP PRT', 'j-protect-tmp')],
    why('The fan pushes air over the heat sinks when the amplifier gets warm, so it can play loud for longer without overheating.',
        'FAN DAC output from the CPU, buffered by Q101/Q102 on MAIN (3); temperature input THM.', der('Schematics pdfPage 57, 61', 'medium', 'sch-main-fan')),
    ev('moderate', 'The fan drive is drawn on the MAIN sheet; when the CPU commands which speed is not documented.'), [{'kind': 'manual', 'src': src('sch-main-fan', 'internal-view')}],
    symptoms=['fan']))

# ================================================================== fuses
add(journey('j-fuses', 'Check and replace fuses',
    summ('The DSP-A1 has a mains fuse on the VIDEO (6) board and two fuses for the front-amplifier supply on MAIN (3). Ratings differ by market. A fuse that blows again has a fault behind it: never fit a bigger one.',
         'Beginner with a meter for the unplugged checks; qualified person for the test switch-on', 'An hour', 'Low', ['VIDEO (6)', 'MAIN (3)']),
    'live', [SAFE_UNPLUG, SAFE_LIVE, SAFE_SAFETY_PARTS],
    [tool('Multimeter (continuity)'), tool('Cross-head screwdriver')],
    [video_fuse('F102'), video_fuse('F101'), main_fuse('F101'), main_fuse('F102')],
    [*s_open(),
     step('Mains fuse on VIDEO (6)', 'With the plug out and the capacitors checked, find F102 near the mains input on VIDEO (6) and check it reads close to 0 Ω on the resistance range. Its holders depend on the board version: J, U, C and R, T models use the fuse clips CB106 / CB104; G and A, B models use the fuse holders CB106 / CB105.',
          technician='VIDEO (6): RY101 contact → F102 → transformer primary (AC3). F102 = 12A125V (J, VU23840), 12A250V (U, C, R, T, VU23830) or T5AL250V (A, B, G, KB00078). Holders: CB106/CB104 clips EYF64BC (J, U, C; R, T) or CB106/CB105 holders EYF-52BC (G; A, B). F101 (R, T: T5AL250V; G: T2.5AH250V) is not fitted on J, U, C, A, B.',
          figures=[fig('sch-video6-subps', 'Mains input, F101/F102 and RY101 (VIDEO sheet)'), fig('pcb-video6-juc', 'VIDEO (6), J, U, C: F102 in clips CB106 / CB104', bbox=R['pcb-video6-juc']['bbox']), fig('pcb-video6-g', 'VIDEO (6), G: F102 in holders CB106 / CB105', bbox=R['pcb-video6-g']['bbox'])],
          prov=man('sch-video6-subps', 'pcb-video6-juc', 'pcb-video6-rt', 'pcb-video6-g', 'pcb-video6-ab', basis='schematic-p60.json fuses[] (market rows 110/111), the parts list pdfPage 76 and the four VIDEO (6) drawings on pdfPage 52')),
     step('Front-amp supply fuses on MAIN (3)', 'On MAIN (3) at the left side, check F101 and F102.',
          technician='MAIN F101 (holders CB103/CB102) and F102 (CB106/CB105): 4A125V for J, U, C ([VU07910] on the schematic; parts list VU079100, printed “4A 125A”, a misprint) or T4.0AL250, time-lag, low breaking capacity, for R, T, A, B, G (schematic [KB00079]; parts list VT943100 “4A 250V”, an unresolved stock-code conflict). In the VI (B2) winding legs feeding D102 → ±27.2 V.',
          figures=[fig('sch-main-fuse-table', 'MAIN market table, row 4: F101/F102 ratings', bbox=R['sch-main-fuse-table']['bbox']), fig('sch-main-ps', 'MAIN (3) supply'), fig('fig3', 'Reaching MAIN (3)')], prov=man('sch-main-ps', 'sch-main-fuse-table', basis='schematic-p61.json fuses[], the MAIN market table (row 4) and parts list pdfPage 67')),
     step('Replace with the exact part', 'Fit the exact rating and type for your market, including the time-lag (T) and breaking-capacity (L or H) marking (see the parts cards). If it blows again at switch-on, stop: find the fault first.', warning='Never fit a higher-rated or fast-acting fuse.', prov=man('sch-main-ps', basis='⚠ safety parts note')),
     step('Qualified: test', 'With no speakers connected, switch on once through ' + LIMITER + '. ' + LIMITER_TRANSITION + ' Then check DIAG menu 9 for PS PRT and a PRV reading of 3 to 20.', warning=LIVE_GATE, live=True,
          test=test('No PS PRT; PRV 3–20 at normal mains.', diag={'menu': 9, 'subMenu': 'PRD PRV'}), prov=man('prot-PS'))],
    [nf('A fuse blows again', 'j-protect-ps'), nf('Still dead', 'j-wont-turn-on')],
    why('A fuse is a thin wire meant to melt before anything else overheats. It almost never fails on its own; something behind it drew too much current.', 'Fuse ratings by market as listed.', gen('General.', 'high')),
    ev('moderate', 'Fuse refs, ratings and positions are printed in the parts lists, schematics and board drawings; the MAIN “125A” is a parts-list misprint and the R/T/A/B/G stock code differs between the parts list and the schematic. Check your market letter on the rear label before ordering.'),
    [{'kind': 'manual', 'src': [part('VIDEO', 'F102')['variants'][0]['src']]}], symptoms=['fuses']))

# ================================================================== DIAG mode
DIAG_MENUS = [
    (1, 'ANALOG THR.', 'Routes a CD input round the digital section (MAIN BYPASS) or through it (DSP 0dB, DSP FULL BIT). First test when there is no sound.', 'menu1'),
    (2, 'DSP RAM THR.', 'Routes digital sound through or around the decoder and delay memory. Finds a faulty digital chip.', 'menu2'),
    (3, 'AC3/DTS THR.', 'Decodes Dolby Digital / DTS and shows the decoder’s status digits.', 'menu3'),
    (4, 'PRO LOGIC', 'Checks Pro Logic: a mono signal must come almost only from the centre.', 'menu4'),
    (5, 'SPEAKERS SET', 'Works each speaker-setting switch and filter one at a time.', 'menu5'),
    (6, 'DISPLAY CHK', 'Display lamp test: dark, all on, half, checkerboard.', 'menu6'),
    (7, 'MANUAL TEST', 'Test hiss into one channel at a time. No source needed.', 'menu7'),
    (8, 'PRESET', 'INHIBIT keeps the settings; RESERVED wipes them at the next switch-on.', 'menu8'),
    (9, 'AD DATA CHK', 'Shows REC, KEY, THM (temperature), PRD (DC) and PRV (supply) readings.', 'menu9'),
    (10, 'STATUS', 'Status bytes of the digital section: lock, format, decoder errors.', 'menu10'),
    (11, 'VER./EXIT', 'Shows both computers’ versions; leaves DIAG.', 'menu11'),
]
SAFE_DIAG_LEVEL = dict(
    plain='Some DIAG tests can play loud or harsh sound. In menu 2, CDSP DIRECT passes a Dolby Digital or DTS source through undecoded as loud noise, and E. VOL FULL raises the centre, rear and front-effect outputs by up to about +21 dB. Keep the volume low, use an analog or ordinary PCM source for the routing tests, and for menu 2 disconnect the speakers (with the power off) and have a qualified person measure at the PRE OUT jacks.',
    **man('menu2', 'menu2-p16'))
DIAG_WARN = {
    2: 'Before you choose any menu 2 sub-menu: switch off, disconnect the speakers, and measure at PRE OUT instead (a qualified, low-level measurement). CDSP DIRECT plays a Dolby Digital or DTS source undecoded as loud noise: use an analog or PCM source. E. VOL FULL raises centre, rear and front-effect outputs by up to about +21 dB. The manual’s test levels are for a meter at PRE OUT.',
    1: 'Keep the volume low and use an analog source. The manual’s readings (volume at maximum) are PRE OUT measurements for a technician, not a listening level.',
    7: 'Start with the volume low: the test noise is a full-band hiss.',
}
add(journey('j-diag-mode', 'Use the built-in self-test (DIAG)',
    summ('The amplifier has a hidden service mode that remembers why it last shut itself down, plays test hiss into each channel, shows its sensor readings and routes the sound around each chip. It needs no tools and no opening.',
         'Beginner', 'Minutes', 'None', ['none (front panel only)'], keyCount='11 menus'),
    'none', [SAFE_DIAG_LEVEL], [tool('A TV on MONITOR OUT (optional: DIAG shows its menu list there)'), tool('An analog or ordinary PCM (not Dolby Digital or DTS) source', 'for the routing tests in menus 1 and 2')], [],
    [s_diag_enter('Write down that message: it is the stored reason for the last protection shutdown, if any.'),
     step('Move between menus', 'PROGRAM + / PROGRAM – change menu. SET MENU + / SET MENU – step through a menu’s sub-menus. On the remote: cursor keys, or the PROGRAM keys to jump straight to a menu. Volume, input and mute still work; EFFECT / INPUT MODE do not.',
          figures=[fig('menu-table', 'DIAG menu table')], prov=man('diag-operation', 'menu-table')),
     *[step(f'Menu {n}: {name}', plain, warning=DIAG_WARN.get(n), figures=[fig(key, f'Menu {n} {name}')] + ([fig('menu2-p16', 'Menu 2 CDSP DIRECT and E. VOL FULL (manual p.14)')] if n == 2 else []),
            prov=man(key, 'menu2-p16') if n == 2 else man(key)) for n, name, plain, key in DIAG_MENUS],
     step('Know what DIAG forces', 'In every menu, speakers are treated as LARGE, levels at 0 dB, CENTER GEQ and CINEMA EQ flat, D-RANGE MAX, LFE 0 dB (−10 dB at AC-3), centre delay 0 ms, unless a menu says otherwise.', prov=man('gen-cond')),
     s_diag_exit()],
    [nf('A protection message was shown', 'q-off-history'), nf('No sound', 'q-ns-scope')],
    why('The designers built a service mode into the main computer so a repairer can find the faulty section before opening the case.', 'DIAG run by main CPU IC1 with the sub CPU; 11 menus.', man('diag-intro')),
    ev('strong', 'Entirely from the manual.'), [{'kind': 'manual', 'src': src('diag-start', 'menu-table', 'diag-caution', 'menu2-p16')}],
    symptoms=['diag']))

# ================================================================== won't turn on
add(journey('j-wont-turn-on', 'It won’t turn on',
    summ('Work from the mains inwards: the wall socket and lead, then the always-on standby supply that keeps the computer alive, the computer itself, and the power relay that switches on the big transformer.',
         'Beginner for the outside checks; technician inside', 'An hour to several', 'Low to moderate', ['VIDEO (6)', 'FUNCTION', 'DSP (3)']),
    'live', [SAFE_UNPLUG, SAFE_LIVE, SAFE_SAFETY_PARTS],
    [tool('Multimeter'), tool('Lamp to prove the wall socket')],
    [part('VIDEO', 'RY101', 'power relay'), part('FUNCTION', 'IC2', 'standby 5 V regulator AN78N05') if False else part('VIDEO', 'D101', 'standby rectifier S1NB20')],
    [step('Prove the mains', 'Lamp in the same socket; lead pushed fully into both ends; not plugged into another unit’s switched outlet.', prov=gen('First check.', 'high')),
     step('Listen for the relay', 'Press POWER and listen for a click. A click means the computer is alive.', prov=der('PRY drives RY101 (pdfPage 57, 60)', 'medium', 'sch-video6-subps')),
     *s_open(),
     step('Fuses', 'With the plug out and the capacitors checked, check the fuses (see the fuse guide).', prov=gen('Fuses.', 'high')),
     step('Technician (live): standby supply', 'Qualified technician only. With the plug in (live), check +MB at FUNCTION CB9 pin 2 (11.3 V printed), IC2 output (5.5 V), and +5BU at IC1 pins 8/47 (4.8 V).',
          technician='VIDEO (6): T101 (AC 11.3 V) → D101 S1NB20 → C101 1000 µF/25 V → +MB 11.3 V (W103A/W101) → FUNCTION CB9 → IC2 AN78N05 (OUT 5.5 V, COM 0.6 V via D8) → D9 → +5BU (C21) / D10 → +5M.',
          warning=LIVE_GATE, live=True,
          figures=[fig('sch-video6-subps', 'Standby supply and power relay (VIDEO sheet)'), fig('sch-func-backup', 'Standby regulator on FUNCTION')],
          prov=man('sch-video6-subps', 'sch-func-backup', basis='schematic-p57.json and schematic-p60.json standby-supply')),
     step('Technician (live): computer running?', 'Reset pin 1 high, 8 MHz clock on pins 2/3, mode pins near 5 V, power-detect PDT pin 18 about 4.7 V.', figures=[fig('sch-func-cpu', 'Main CPU'), fig('sch-func-reset', 'Reset'), fig('sch-func-pdd', 'Power-down detect')],
          warning=LIVE_GATE, live=True,
          prov=der('T05 notes "Completely dead" checklist from IC1 pin table (pdfPage 25-26) and schematic voltages (pdfPage 57)', 'medium', 'sch-func-cpu')),
     step('Technician (live): POWER key and relay drive', 'PSW (IC1 pin 17) must change when POWER is pressed (key SW909 on DSP (3), via the front flat cable). PRY (pin 69) then drives Q101/Q102 and RY101 on VIDEO (6) (coil 11.3 V printed).',
          warning=LIVE_GATE, live=True,
          figures=[fig('sch-dsp3-psw', 'POWER key on DSP (3)')], prov=der('pdfPage 57, 58 and 60', 'medium', 'sch-dsp3-psw', 'sch-video6-subps'))],
    [nf('A fuse is blown', 'j-fuses'), nf('It switches on then off', 'q-off-1'), nf('Still dead', 'o-technician')],
    why('Even when off, a small always-on supply keeps the computer awake to watch the POWER key and the remote. Pressing POWER makes the computer pull in a relay that connects the big transformer. A break anywhere in that chain leaves the amplifier dead.',
        'Standby chain VIDEO (6) → FUNCTION IC2 → IC1; PSW → PRY → RY101.', der('Schematics pdfPage 57, 60', 'medium', 'sch-video6-subps', 'sch-func-cpu')),
    ev('moderate', 'Chain traced on the FUNCTION and VIDEO schematics. R and T models route the standby feed differently (+SUB via VIDEO (8)).'), [{'kind': 'manual', 'src': src('sch-video6-subps', 'sch-func-backup', 'sch-func-cpu')}],
    entry='q-dead-1', symptoms=['wont-turn-on']))

# ================================================================== one channel silent
add(journey('j-one-channel-silent', 'One channel is silent, or the fault is in the preamp or power amp',
    summ('Find where the sound stops by splitting the channel in half: test noise from the processor, the PRE OUT socket, the MAIN IN socket, and the speaker. Each answer halves the search.',
         'Beginner for the splits; technician for the repair', 'An hour of checks', 'Varies', ['FUNCTION', 'MAIN (1)', 'VIDEO (5)']),
    'live', [SAFE_UNPLUG, SAFE_LIVE],
    [tool('RCA lead and a source with its own volume control, or an in-line attenuator', 'for the MAIN IN test; never a fixed-output CD player'), tool('A spare amplifier or powered speaker', 'to listen at PRE OUT'), tool('Multimeter and scope (technician)')],
    [],
    [step('Rule out the speaker', 'Swap the silent speaker with a working channel at the amplifier’s terminals to see whether the silence follows the speaker. ' + SPEAKER_CHANGE,
          warning='Never move speaker wires with the amplifier switched on.',
          prov=dict(kind='external', url='https://usa.yamaha.com/files/download/other_assets/6/313916/DSP-A1.pdf', basis='Substitution test; owner’s manual CONNECTIONS: complete connections before plugging in, keep bare wires apart, observe the minimum speaker impedance', confidence='high')),
     step('Check the settings', 'CENTER SPEAKER NONE, FRONT MIX ON-5ch, LFE/BASS OUT on MAIN and MAIN LEVEL −10 dB all change what comes out.', figures=[fig('set-table', 'SET MENU table')], prov=man('set-table')),
     step('Test noise for that channel', 'With the coupler bars in place, run DIAG menu 7 at low volume, that channel only. Hiss = the channel works from the processor onwards.', test=test('Hiss?', diag={'menu': 7}), prov=man('menu7')),
     step('Split at MAIN IN or PRE OUT', 'Main and centre: a MAIN IN test. ' + MAININ_HOW + ' Front effect and rear have no MAIN IN: with everything switched off, connect that PRE OUT to another amplifier or powered speaker turned down, then switch on and raise its volume slowly. Sound at MAIN IN = power amp fine; sound at PRE OUT = preamp fine.',
          warning='A fixed-output source can drive the power amplifier to full output. Change connections only with the amplifier switched off and unplugged, and refit the coupler bars afterwards.',
          figures=[fig('rear-coupler', 'Rear couplers', bbox=R['rear-coupler-block']['bbox'])], prov=man('rear-coupler', 'rear-coupler-block')),
     step('Technician (live): preamp side', 'Qualified technician only, cover off and power on. Follow the channel on the FUNCTION board: source switch IC3, buffers IC11–IC13, master volume VR101, post-volume amps IC14–IC17, high-pass filters IC19–IC21 (switched by IC4/IC5), level controls LC7535 IC6–IC9, mute transistors, out on CB1 pins 1–10.',
          technician='Manual: check before the volume (FUNCTION connector #7) and after it (#1), then pre-out; a dead stage may be soldering, pattern, CPU control, connector or supply, not the IC.',
          warning=LIVE_GATE, live=True,
          figures=[fig('tc-footnote', 'Manual: where to check in the analog section'), fig('sch-func-cb1', 'CB1 outputs to the power amps')], prov=man('tc-footnote', 'sch-func-cb1')),
     step('Technician (live): power-amp side', 'Measure the channel’s idling current in the safe order (' + BIAS_ORDER + ') A reading of 0 mV means the output stage is not conducting (open emitter resistor, driver or bias). Then check the relay contact for that channel.',
          warning=LIVE_GATE, live=True,
          technician='Main/centre/rear on MAIN (1), ±47.6 V; front on VIDEO (5), ±27.2 V. MAIN LEVEL 0/−10 dB Q348/Q365; muting Q301–Q309/Q368 on MAIN (block diagram).',
          figures=[fig('idle-fig', 'Test points'), fig('sch-video5-frontamp', 'Front-effect power amps (VIDEO sheet)')],
          prov=der('Idling table pdfPage 10; block diagram pdfPage 41; schematic-p60.json and schematic-p61.json', 'high', 'idle-table', 'sch-video5-frontamp')),
     step('Technician (live): phantom centre lost, centre speaker fine',
          'With CENTER SPEAKER set to NONE the centre sound is shared out to the main left and right speakers. If that phantom centre is lost while a connected centre speaker plays normally, the fault is in the fold-down branch, not in the centre channel.',
          technician='Check FUNCTION IC5 (LC78213) pins 5→6 and 26→25, R286/R293 and C240/C241 (path IC19-7/C231 → R276/R283 → C240/C241 → R286/R293 → IC5 → IC22 pins 2/6). The fold-down is taken after the centre level control, so the centre level setting also changes the phantom centre.',
          warning=LIVE_GATE, live=True,
          prov=der('Block diagram center-none-phantom servicePath (block-diagram.json, astra-B review 021)', 'medium', 'sch-func-ic5'))],
    [nf('It comes and goes', 'j-speaker-relays'), nf('Main L and R together', 'j-main-lr-silent'), nf('Still silent', 'o-technician')],
    why('Sound passes through a chain of stages. Testing in the middle of the chain tells you which half holds the fault, the same way the repair video used MAIN IN to clear the power amplifiers.', 'Half-split fault-finding along the signal chain.',
        gen('Standard half-split method, as in the video.', 'high')),
    ev('moderate', 'Method is general; the test points (menu 7, MAIN IN, PRE OUT, connectors #7/#1) are from the manual.'), [{'kind': 'manual', 'src': src('menu7', 'tc-footnote', 'rear-coupler')}],
    entry='q-ns-pair', symptoms=['one-channel']))

# ================================================================== hum
add(journey('j-hum', 'There is a hum or buzz',
    summ('Most hum comes from how other equipment is earthed, not from the amplifier. If the hum stays with every cable unplugged, it is inside: before the volume control (input side) or after it (power amplifier and supply).',
         'Beginner for the cover-on checks; technician for the live supply checks', 'An hour', 'None to moderate', ['MAIN (3)', 'FUNCTION']),
    'live', [SAFE_UNPLUG, SAFE_LIVE],
    [tool('Nothing for the first checks'), tool('Multimeter / scope for the technician checks')], [],
    [step('Unplug every source', 'With the amplifier switched off, unplug every source cable and leave only the speakers. Switch on at low volume. Hum gone = it came in with a source; reconnect them one at a time, switching off before each change.', prov=gen('Ground loop isolation.', 'high')),
     step('After a repair?', 'If the rear panel has been off, reconnect the sockets’ ground wire to the chassis.', prov=man('dis-rear-ground-note')),
     step('Does it follow the volume?', 'Yes: the source is before the volume control (input or preamp). No: power amplifier or its supply.', prov=gen('Locating hum.', 'high')),
     step('One channel or all?', 'Use DIAG menu 7 at low volume, and the safe MAIN IN test from the one-channel guide, to find the channel and the half.', prov=man('menu7')),
     *s_open(),
     step('Technician (live): supply ripple', 'Qualified technician only. Check ripple on the main rails (C111/C112 27000 µF / 71 V on ±47.6 V; C113/C114 4700 µF / 45 V on ±27.2 V) and the low-voltage regulators.',
          warning=LIVE_GATE, live=True,
          figures=[fig('sch-main-ps', 'MAIN (3) supply')], prov=man('sch-main-ps'))],
    [nf('It hums in one channel only', 'j-one-channel-silent'), nf('Still hums', 'o-technician')],
    why('Mains electricity alternates 50 or 60 times a second. If a little of it leaks into the sound (through earth wiring between boxes, or through tired smoothing capacitors), you hear a hum at that pitch.', 'Ground loops, reservoir ESR, regulator failure.', gen('General.', 'high')),
    ev('thin', 'General practice; nothing DSP-A1 specific is reported except the manual’s rear-panel ground note.'), [{'kind': 'manual', 'src': src('dis-rear-ground-note')}],
    entry='q-hum-1', symptoms=['hum']))

# ================================================================== buttons / remote
add(journey('j-buttons-remote', 'Front buttons or the remote don’t respond',
    summ('The keys behind the front door are read as one voltage by the computer, and the remote arrives through a sensor behind the display window. Both pass through one flat cable. DIAG menu 9 shows exactly which voltage each key gives.',
         'Beginner for the checks; soldering for switches', 'An hour', 'Low', ['DSP (3)', 'DSP (4)', 'FUNCTION']),
    'unplugged', [SAFE_UNPLUG, SAFE_ESD],
    [tool('Fresh batteries; a phone camera'), tool('Soldering iron'), tool('Multimeter')],
    [part('DSP', 'SW901', 'tact switch SKHVAA (same type for SW901–SW909)'), part('DSP', 'U901', 'remote sensor SPS-424-1')],
    [step('MEMORY GUARD off?', 'SET MENU 9 MEMORY GUARD ON locks the settings.', prov=man('set-memguard')),
     step('Read the key values in DIAG menu 9', 'Page 1 shows KEY. No key: 100. TAPE2 MONITOR 0, NEXT 30, SET MENU – 50, INPUT MODE 60, EFFECT 70, PROGRAM + 80, PROGRAM – 90. SET MENU + has no number: it is fine if it steps the menu from 9 to 10. More than 4 off is a fault.',
          test=test('Each key within ±4.', diag={'menu': 9, 'subMenu': 'REC KEY THM'}), figures=[fig('menu9', 'Menu 9 KEY table')], prov=man('menu9', 'menu9-reckey')),
     step('Remote: camera test', 'Point the remote at a phone camera and press a key: a flashing light means it sends.', prov=gen('IR check.', 'high')),
     *s_open(),
     step('Reseat the front flat cable', 'Reseat the 13-way cable between FUNCTION CB4 and DSP (3) CB901 at both ends.', figures=[fig('sch-dsp3-cpuif', 'CB901')], prov=man('sch-dsp3-cpuif')),
     step('Replace a worn key or the sensor', 'Re-solder or replace the key switch whose number was wrong; for the remote, check the sensor U901 and its joints.',
          technician='Keys: SW901–SW909 (SKHVAA) on DSP (3)/(4) ladder; KEY = IC1 pin 32 (R11 10 kΩ pull-up). U901 SPS-424-1 → REM IC1 pin 19.',
          figures=[fig('sch-dsp4-keys', 'Key ladder DSP (4)'), fig('sch-dsp3-remote', 'Remote sensor U901'), fig('pcb-dsp3-u901', 'U901 on the board')], prov=man('sch-dsp4-keys', 'sch-dsp3-remote'))],
    [nf('Display is also blank', 'j-display-dark-dim'), nf('Still dead', 'o-technician')],
    why('Each front key connects a different resistor, so the computer can tell keys apart by voltage on one wire. Worn switches or dirty contacts change that voltage.', 'Resistor-ladder key scan on AN2; IR receiver output on IRQ1.', man('menu9-reckey')),
    ev('strong', 'Key values from the manual; parts from the parts lists.'), [{'kind': 'manual', 'src': src('menu9', 'sch-dsp4-keys', 'sch-dsp3-remote')}],
    entry='q-ctrl-1', symptoms=['controls']))

# ================================================================== display dark / dim
add(journey('j-display-dark-dim', 'The display is dark, dim, or missing dots',
    summ('The display tube needs a heater supply and a negative supply of about –31 V from the power-supply board, plus data from the computer. Check the dimmer setting, then the supplies, before blaming the tube.',
         'Beginner for the cover-on checks; technician to measure', 'An hour', 'None to high (a new tube)', ['DSP (3)', 'MAIN (3)']),
    'live', [SAFE_UNPLUG, SAFE_LIVE],
    [tool('Multimeter')], [part('DSP', 'V901', 'display tube 32-BT-04G')],
    [step('Dimmer', 'SET MENU 12 DIMMER: 0 is brightest, down to –4.', prov=man('set-dimmer')),
     step('Display test', 'DIAG menu 6: compare full and half brightness, and look for dots or columns that never light in the checkerboard.', test=test('', diag={'menu': 6}) if False else None, figures=[fig('menu6', 'Menu 6')], prov=man('menu6')),
     step('Read the pattern', 'A whole column dark: one grid pin. The same dot missing everywhere in a row: one anode line. A whole row: that row’s driver. Evenly dim: aged tube or low heater voltage.', prov=der('display.json faultGuide (pdfPage 23-24, 58)', 'high', 'display-data')),
     *s_open(),
     step('Technician (live): measure the supplies', 'Qualified technician only. VP about −31.4 V DC at IC901/IC902 pin 55; +5D 5.1 V printed at pin 60 (service-sheet names for the logic rails: +5D1 from IC206, 5.2 V, and +5D2 from IC205, 5.0 V; there is no −5D test point); /FLR 4.8 V at pin 61, all to circuit common. The filament needs two separate checks. Its DC level (about −25 V at F1/F2, to circuit common) only shows the bias: both ends can sit at that level with no heating at all. Whether it is heated is shown by the AC voltage across the two filament ends, F1 to F2 at the tube, meter on AC. Then check the connector and lead continuity, the drivers and the DIMMER setting.',
          technician='Differential AC across F1–F2 at V901 (not each end to common). The 6.9 V AC printed at MAIN (3) CB107 is the winding annotation, not a specified loaded at-tube reading (R112 2.2 Ω in series). MAIN (3) –VP REGULATOR Q103 2SB1375 (about −31.7 V printed), filament winding via R112 to W901/CB109 (per DSP (3) extraction).',
          warning=LIVE_GATE, live=True,
          figures=[fig('sch-dsp3-fil', 'Filament supply on DSP (3)'), fig('sch-main-vp', '–VP regulator on MAIN (3)')], prov=der('schematic-p58.json and schematic-p61.json vp-regulator / fl-filament-and-cb109', 'high', 'sch-dsp3-fil', 'sch-main-vp')),
     step('Re-solder or replace', 'Switch off, unplug and check the big capacitors are discharged before any soldering. Re-solder the tube pins (see the flicker guide). Replace the tube (VZ524400) only when the filament AC across F1–F2, VP and +5D, the connector, the drivers and the dimmer have all checked out and it is still dim.', prov=man('display-data'))],
    [nf('Flicker', 'j-display-flicker'), nf('Bottom line only', 'j-display-second-line'), nf('Keys and remote dead too', 'j-buttons-remote')],
    why('The display is a vacuum tube: a heated wire gives off electrons and a negative voltage steers them onto glowing dots. Without the heater or the negative supply it stays dark; with age the glow fades.', 'VFD: filament, grid/anode drive from LC75710NE, VP supply.', man('sch-dsp3-tube')),
    ev('moderate', 'Display circuit and its supplies are drawn on the DSP (3) and MAIN sheets.'), [{'kind': 'manual', 'src': src('sch-dsp3-tube', 'menu6')}],
    entry='q-disp-darkdim', symptoms=['display-dark']))

# ================================================================== effects wrong
add(journey('j-effects-wrong', 'Surround effects sound wrong or are missing',
    summ('Sound-field effects are made by the sound processor with its delay memory, then set in level by electronic volume chips. DIAG menu 2 tests the route with and without the memory.',
         'Beginner for the cover-on checks; technician for the live measurements and repair', 'An hour of checks', 'Varies', ['DSP (1)', 'FUNCTION']),
    'live', [SAFE_UNPLUG, SAFE_LIVE, SAFE_ESD], [tool('A source you know well'), tool('Scope (technician)')], [],
    [step('Settings first', 'FRONT MIX ON-5ch silences the front effect speakers; EFFECT off plays main only; SET MENU 8 PARAMETER INITIALIZE resets one program.', figures=[fig('set-table', 'SET MENU')], prov=man('set-frontmix', 'set-table')),
     step('Test noise', 'DIAG menu 7 FRONT L/R and REAR L/R: hiss means the outputs work.', test=test('Hiss on all four?', diag={'menu': 7}), prov=man('menu7')),
     step('Menu 2 with and without SRAM', 'Bad in AC3→CDSP→SRAM but good in AC3PLav→CDSP points to the SRAM section (the manual’s trouble table); check its supply and connections before replacing the chip.',
          warning='Speakers disconnected; measure at PRE OUT. CDSP DIRECT passes Dolby Digital / DTS undecoded as loud noise, and E. VOL FULL raises the effect outputs by up to +21 dB.',
          test=test('Compare.', diag={'menu': 2}), prov=man('menu2', 'tc-sram')),
     *s_open(),
     step('Technician (live): electronic volume', 'Qualified technician only. DIAG cannot test the level chips: check the signal before and after them, and the CPU control.', warning=LIVE_GATE, live=True, technician='LC7535: IC6/IC7 centre and subwoofer, IC8 front, IC9 rear (FUNCTION); E. VOL FULL in menu 2 drives them to the top.', prov=man('tc-evol', 'menu2'))],
    [nf('No digital sound at all', 'j-no-digital'), nf('Still wrong', 'o-technician')],
    why('Effects are made by delaying and mixing copies of the sound using fast memory. If that memory or the level chips fail, effects go silent or garbled.', 'CDSP YSS214 with SRAM; LC7535 electronic volume.', man('tc-sram', 'tc-evol')),
    ev('strong', 'Manual trouble-causes table.'), [{'kind': 'manual', 'src': src('tc-sram', 'tc-evol', 'menu2')}],
    entry='q-fx-1', symptoms=['no-effect']))

# ================================================================== video / OSD
add(journey('j-video-osd', 'No picture through the amplifier, or no on-screen menus',
    summ('The amplifier switches S-video and composite video separately and writes its menus over the picture with one chip. Starting DIAG puts a menu on the TV, which tests that chip without tools.',
         'Beginner for the cover-on checks; technician for the live measurements and repair', 'An hour', 'Varies', ['VIDEO (1)']),
    'live', [SAFE_UNPLUG, SAFE_LIVE], [tool('TV, video source, S-video and composite leads'), tool('Scope (technician)')], [],
    [step('Same kind in and out', 'Source and TV both on S-video, or both on composite: the amplifier does not convert between them.', prov=der('Separate chains on the block diagram (pdfPage 41)', 'high', 'sch-video-selector')),
     step('DIAG on the TV', 'Start DIAG: the DIAGNOSTIC MENU should appear on the TV.', prov=man('diag-opening')),
     step('PAL/NTSC', 'On R and T models a PAL/NTSC switch (SW301 on MAIN) must match your TV system.', prov=der('Parts list SW301 SSAA22 (R, T), pdfPage 69; PAL/NTSC SW301 on pdfPage 61', 'medium', 'sch-main-relay')),
     *s_open(),
     step('Technician (live): OSD chip', 'Qualified technician only, cover off and power on (VIDEO (6) carries the always-live standby primary). IC12 M35013 on VIDEO; chip enable CES (IC1 pin 76, 4.8 V printed); V-sync detect VSY (pin 80); E/I (pin 77). Waveform point ⑧ at pin 16 of IC12.', figures=[fig('blk-osd', 'Superimpose and sync detector'), fig('sch-video-osd', 'OSD on the VIDEO sheet')],
          warning=LIVE_GATE, live=True,
          prov=man('blk-osd', 'sch-func-cpu', 'sch-video-osd', basis='pdfPage 57 CPU lines; schematic-p60.json osd-superimpose (point ⑧ = OSCOUT, pin 16)'))],
    [nf('Still no picture', 'o-technician')],
    why('Video is switched by electronic switches and buffered by small amplifiers; menus are written by a character chip that locks onto the incoming picture.', 'Video selector/amp chains; M35013 superimpose with sync detection.', man('blk-osd')),
    ev('moderate', 'Block diagram, CPU pin data and the VIDEO sheet.'), [{'kind': 'manual', 'src': src('blk-osd', 'diag-opening')}],
    entry='q-vid-1', symptoms=['video']))

# ================================================================== after refurbishment
add(journey('j-after-refurb', 'After a repair or refurbishment: what to check',
    summ('Before the amplifier goes back into use: restore every insulator, ground and fastener, bring it up through a real current limiter, then check the idling current and output DC at normal mains voltage before any speaker is connected, read the self-test, listen to each channel, and finish with the post-service safety test (the leakage test on 120 V models).',
         'Technician', 'An hour or two', 'None', ['all']),
    'live', [SAFE_UNPLUG, SAFE_LIVE],
    [tool('Multimeter with a DC millivolt range and insulated clip leads'), LIMITER_TOOL, tool('Spare cable ties'), tool('AC leakage tester (120 V models; qualified service bench)', 'the manual’s post-service test')], [],
    [step('Restore insulation, grounds and fasteners', 'With the plug out and the capacitors checked discharged: every flat cable and wire connector seated and the same way round as photographed; every insulating sheet, washer and sleeve back in place; mains wiring routed away from heat sinks and sharp edges; cut cable ties replaced; every screw back, including the ground screws; rear-panel ground wire connected.', prov=man('dis-rear-ground-note')),
     step('Qualified: limited first switch-on', 'No speakers connected. Switch on once through ' + LIMITER + '. A lamp that stays bright means a fault: switch off and stop.', warning=LIVE_GATE, live=True, prov=gen('Bench practice (refurbishment.json firstPowerUp).', 'high')),
     step('Switch off and take the limiter out', LIMITER_TRANSITION + ' Clip the idling-current meter on now, with the power off.', prov=gen('Transition to normal-voltage checks (refurbishment.json firstPowerUp).', 'high')),
     step('Qualified: idling current and output DC at normal mains', BIAS_ORDER + ' Do all seven channels, then check the DC at each speaker output, still with no speakers connected.', warning=LIVE_GATE, live=True, prov=man('idle-table', 'idle-precond')),
     s_diag_enter(),
     step('Sensor readings', 'Menu 9: THM 6–40, PRD 1–13, PRV 3–20, REC and KEY within ±4, read at normal mains voltage.', test=test('All in range.', diag={'menu': 9}), prov=man('menu9-normals', 'menu9-reckey')),
     step('Connect the speakers with the power off', SPEAKER_CHANGE,
          prov=dict(kind='external', url='https://usa.yamaha.com/files/download/other_assets/6/313916/DSP-A1.pdf', basis='Owner’s manual CONNECTIONS: never plug in until all connections are completed; bare speaker wires must not touch each other or metal parts', confidence='high')),
     step('Every channel', 'Menu 7 at low volume: hiss in each channel in turn.', test=test('All seven plus LFE.', diag={'menu': 7}), prov=man('menu7')),
     step('Display', 'Menu 6: no flicker, every dot lights.', prov=man('menu6')),
     step('Processors agree', 'Menu 11: the M: and S: versions end in the same letter, especially after replacing a computer chip.', prov=man('menu11')),
     s_diag_exit(),
     step('Supervised listening test', 'Play music at moderate volume while you stay with it, for about an hour. Check nothing runs unusually hot and no protection message appears. If it trips or anything smells hot, switch off and unplug at once.', prov=gen('Practice.', 'high')),
     step('Post-service safety test before release', LEAKAGE + ' If any reading is over the limit, the amplifier does not go back into use until the insulation fault is found.',
          warning='Playing music does not test for leakage. This is a qualified service-bench test with the unit live on an insulating surface.', live=True,
          figures=[fig('leakage', 'Leakage current measurement (manual p.1)', bbox=R['leakage']['bbox'])], prov=man('leakage'))],
    [nf('A protection message appears', 'q-off-history'), nf('A channel is silent', 'j-one-channel-silent')],
    why('Most new faults after a repair are a connector put back wrong or a step missed. The self-test checks almost everything in a few minutes. The leakage test proves no metal part a person can touch is connected to the mains, which no listening test can show.', 'Verification with DIAG menus 6, 7, 9, 11, the idling-current adjustment and the TO SERVICE PERSONNEL leakage test (120 V models, ≤ 0.5 mA, both polarities).', man('menu9', 'menu7', 'leakage')),
    ev('strong', 'DIAG checks and the leakage test are from the manual; the order is workshop practice.'), [{'kind': 'manual', 'src': src('menu9', 'menu7', 'menu6', 'menu11', 'idle-table', 'leakage')}],
    entry='q-refurb-1', symptoms=['after-refurb']))

# ================================================================== Pro Logic (astra-C-022)
add(journey('j-pro-logic', 'Pro Logic does not work',
    summ('Pro Logic makes a centre and a surround channel from an ordinary two-channel source that was recorded with Dolby Surround. First prove the source and the settings, then use DIAG menu 4, which tests the Pro Logic decoder on its own. The result tells you whether the source, one channel, or the decoder is at fault.',
         'Beginner for the checks; technician for the repair', 'An hour', 'None to moderate', ['DSP (1)', 'FUNCTION']),
    'none', [SAFE_DIAG_LEVEL],
    [tool('A Dolby Surround (matrix-encoded) stereo source', 'a film on VHS or TV marked Dolby Surround, played through an analog input'), tool('A mono source, or the same signal fed to both left and right', 'for the DIAG menu 4 test')], [],
    [step('Prove the source', 'Play a film or programme that is marked Dolby Surround, through an analog input or as ordinary PCM. A plain stereo music recording gives little or no surround, which is normal.', prov=man('tc-prologic', basis='Pro Logic decodes a two-channel matrix source; the manual’s trouble table for Pro Logic (pdfPage 13)')),
     step('Check the settings', 'Choose a Pro Logic sound-field program. In SET MENU 1A, CENTER SPEAKER must be LARGE or SMALL if you have a centre speaker (NONE sends the centre sound to the main speakers on purpose). With the amplifier switched off, check the CENTER SPEAKERS switch on the back: A OR B for one centre speaker, A + B for two.',
          figures=[fig('set-table', 'SET MENU table')], prov=man('set-center', 'set-table')),
     s_diag_enter(),
     step('Run DIAG menu 4 PRO LOGIC at low volume', 'With the volume low, choose menu 4 and feed the same signal to both left and right (a mono source, or one source split to both CD inputs). In CENTER LARGE the sound should come almost only from the centre; left, right and rear should be much quieter. In EFFECT OFF only main left and right play.',
          technician='Manual levels with 1 kHz −30 dBV in phase on CD L+R, volume MAX, read at PRE OUT (speakers disconnected): CENTER −14 dBV, MAIN L −44 dBV, MAIN R −45 dBV, REAR −48 dBV, FRONT no output. A technician measurement, not a listening level.',
          test=test('Mono in: almost all from the centre.', diag={'menu': 4}), figures=[fig('menu4', 'Menu 4 PRO LOGIC')], prov=man('menu4')),
     step('Read the result', 'Centre-only in menu 4 means the decoder works: go back to the source and the settings. The centre silent in menu 4 while the others behave: follow the centre channel (centre speaker guide, or the one-channel guide). Sound not steered to the centre at all, or left and right not much quieter: the Pro Logic decoder inside the YSS249 (DSP · IC5) or its route is suspect, a technician’s repair.',
          prov=man('menu4', 'tc-prologic')),
     s_diag_exit()],
    [nf('The centre is silent in menu 4', 'q-ns-center'), nf('Not steered to the centre: decoder suspect', 'o-pl'), nf('Still not right', 'o-technician')],
    why('A Dolby Surround recording hides the centre and surround sound inside the two ordinary channels. The decoder pulls them out again: sound that is the same in left and right goes to the centre. DIAG menu 4 tests exactly that, so it separates a decoder fault from a source or settings problem.',
        'YSS249 (DSP · IC5) Pro Logic decodes analog/PCM/AC-3 2/0 to L/R, C and S; CDSP passes L/R and C to their DACs and S via the SRAM delay to the RL/RR DAC (menu 4, pdfPage 18).', man('menu4', 'tc-prologic')),
    ev('strong', 'Test and expected levels are printed in the manual (DIAG menu 4 and the trouble-causes table).'), [{'kind': 'manual', 'src': src('menu4', 'tc-prologic')}],
    entry='q-pl-1', symptoms=['no-pro-logic']))
