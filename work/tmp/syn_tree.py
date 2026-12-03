"""Decision graph for data/synth/troubleshooting.json."""
from syn_common import *

NS = 'Not sure / can’t check'

# ------------------------------------------------------------------ cause catalogue (for the re-ranking list)
CAUSES = [
    dict(id='c-setting', label='A front-panel or SET MENU setting', plain='Something is switched or set so the amplifier is doing what it was told: MUTE, TAPE 2 MON, headphones plugged in, CENTER SPEAKER set to NONE, FRONT MIX on 5 ch, MEMORY GUARD on, DIMMER turned down.', journey=None, **man('set-table')),
    dict(id='c-speaker-wiring', label='Speaker cable or speaker short', plain='A stray strand of speaker wire touching its neighbour or the case, or a damaged speaker, makes the amplifier see a short circuit.', journey='j-protect-i', **man('prot-I', 'prot-history')),
    dict(id='c-output-stage', label='Failed power-amplifier channel', plain='One of the seven power amplifiers has a failed output transistor, driver or emitter resistor.', journey='j-one-channel-silent', **der('I PROTECTION / DC PRT descriptions plus general amplifier practice', 'medium', 'prot-I', 'prot-DC')),
    dict(id='c-bias', label='Idling current wrong or drifting', plain='The small standing current through the output transistors has drifted too low (gritty sound) or too high (heat).', journey='j-idling-current', **man('idle-table')),
    dict(id='c-psu-rail', label='Missing internal supply voltage', plain='A fuse, rectifier, regulator or connector inside has failed so one internal voltage is missing.', journey='j-protect-ps', **man('prot-PS')),
    dict(id='c-detect', label='Protection sensing circuit or a loose connector', plain='The circuit that watches for trouble, or a cable between boards (#1, #3, #4 and others), is itself faulty and raises a false alarm.', journey='j-protect-ps', **man('tc-protect', 'prot-other')),
    dict(id='c-vent', label='Overheating from poor ventilation', plain='The amplifier cannot get rid of its heat: closed cabinet, covered vents, or something hot underneath.', journey='j-protect-tmp', **gen('Heat-sink cooling needs free air flow; TMP PRT is the over-temperature shutdown (pdfPage 11).', 'high')),
    dict(id='c-fan', label='Cooling fan not running', plain='The small fan at the front left inside the chassis has stopped or its drive circuit has failed.', journey='j-fan', **der('FAN item 8 on the internal view (pdfPage 8) and FAN CONTROL Q101/Q102 on MAIN (3) (pdfPage 61, schematic-p61.json fan-control)', 'medium', 'internal-view', 'sch-main-fan')),
    dict(id='c-temp-sensor', label='Temperature sensor or its lead', plain='The heat-sink temperature sensor (TH601) or the two-wire lead #61 to the FUNCTION board is broken or unplugged.', journey='j-protect-tmp', **der('TH601 PTH9M04BE471 on VIDEO (9) wired by #61 to FUNCTION CB13 (THM input): pdfPage 60 and 57', 'medium', 'sch-video9-th601', 'sch-func-cpuan')),
    dict(id='c-standby', label='Standby power supply', plain='The small always-on supply that keeps the computer alive (standby transformer, rectifier, 5 V regulator) has failed.', journey='j-wont-turn-on', **der('VIDEO (6) SUB POWER SUPPLY (T101, D101, C101, +MB 11.3 V; pdfPage 60) feeding FUNCTION CB9 and IC2 AN78N05 (pdfPage 57)', 'medium', 'sch-video6-subps', 'sch-func-backup')),
    dict(id='c-mains-fuse', label='Mains fuse', plain='The fuse in the mains supply to the big transformer has blown.', journey='j-fuses', **der('F102 (and on R/T/G models F101) on the VIDEO sheet after the power relay RY101 (schematic-p60.json fuses[]); parts list pdfPage 76', 'high', 'sch-video6-subps')),
    dict(id='c-power-relay', label='Power relay or its driver', plain='The relay that connects the big transformer to the mains, or the transistors that switch it, has failed.', journey='j-wont-turn-on', **der('RY101 with Q101/Q102 on VIDEO (6) driven by PRY (IC1 pin 69): pdfPage 60 and 57', 'medium', 'sch-video6-subps')),
    dict(id='c-cpu', label='Main computer not running', plain='The main microprocessor on the FUNCTION board is not starting: no 5 V, no reset release or no clock.', journey='j-wont-turn-on', **der('T05 notes "Which pins to probe first", IC1 pin table pdfPage 25-26', 'medium', 'sch-func-cpu')),
    dict(id='c-display-joints', label='Cracked solder joints on the display', plain='The solder around the display tube’s pins on the DSP (3) board has cracked with age.', journey='j-display-flicker', **ext(365, 'cracked joints shown on the DSP (3) board')),
    dict(id='c-display-driver', label='Display driver chip or its control line', plain='One of the two chips that light the display (IC901 lower line, IC902 upper line), or the wire that selects it, has failed.', journey='j-display-second-line', **der('DSP (3) schematic pdfPage 58: IC902 = upper row (CELA from CEL1), IC901 = lower row (CELB from CEL2)', 'high', 'sch-dsp3-drvA', 'sch-dsp3-drvB')),
    dict(id='c-ic5', label='FUNCTION · IC5 (LC78213) damaged', plain='A switching chip on the FUNCTION board that carries the main left/right sound and their mute has failed. In the filmed repair it sat next to the leaking memory capacitor C21 and the repairer suspected the leak, but that link was not proven. Suspect it only after the electrical checks; never remove it to test the idea.', journey='j-main-lr-silent', **ext(735, 'IC5 diagnosis (the three clues) and replacement')),
    dict(id='c-c21', label='FUNCTION · C21 memory capacitor', plain='The large 0.047 F memory back-up capacitor has dried out or leaked, so settings vanish soon after the mains is unplugged.', journey='j-settings-forgotten', **ext(572, 'C21 replacement')),
    dict(id='c-keys', label='Front key switch or key-ladder resistor', plain='A push key behind the front door, or the resistor chain that tells the computer which key is pressed, is faulty.', journey='j-buttons-remote', **man('menu9-reckey')),
    dict(id='c-remote', label='Remote handset or remote sensor', plain='The remote control itself (batteries, contacts) or the infrared sensor U901 behind the display window is faulty.', journey='j-buttons-remote', **der('U901 SPS-424-1 on DSP (3) (pdfPage 58, parts list pdfPage 74); REM input IC1 pin 19 (pdfPage 57)', 'medium', 'sch-dsp3-remote')),
    dict(id='c-ribbon', label='Front ribbon cable FUNCTION ↔ DSP (3)', plain='The flat cable that carries the display data, keys and remote signal is loose or oxidised.', journey='j-buttons-remote', **der('CB4 (FUNCTION) / CB901 (DSP (3)) carry SCK, SDT, CEL1, CEL2, /FLR, PSW, REM, KEY (pdfPage 57, 58)', 'high', 'sch-func-connectors', 'sch-dsp3-cpuif')),
    dict(id='c-relay-contacts', label='Speaker relay contacts', plain='The relays that connect the speakers have tarnished contacts, so sound cuts in and out or crackles.', journey='j-speaker-relays', **gen('Contact oxidation in sealed speaker relays is a common age fault in amplifiers of this era; relays RY301-RY304 on MAIN (parts list pdfPage 69).', 'medium')),
    dict(id='c-controls', label='Dirty volume, tone or selector controls', plain='The volume control, tone/balance controls, input or REC OUT selector are dirty inside.', journey='j-clean-controls', **gen('Wiper and contact contamination in potentiometers and rotary switches is the usual cause of crackle on movement.', 'high')),
    dict(id='c-jacks', label='Dirty or loose sockets and coupler bars', plain='Tarnished RCA sockets or the U-shaped coupler bars between PRE OUT and MAIN IN.', journey='j-clean-controls', **gen('Contact resistance at RCA plugs and jumper bars causes intermittent channels and crackle.', 'high')),
    dict(id='c-preamp', label='Preamplifier stage on the FUNCTION board', plain='A chip in the low-level sound path after the digital section (switches, volume control, small amplifiers, level controls) has failed.', journey='j-one-channel-silent', **der('FUNCTION schematic signal path (pdfPage 57) and the troubleCauses footnote (pdfPage 13)', 'medium', 'tc-footnote')),
    dict(id='c-input-section', label='Analog input selector (DSP (5) board)', plain='The board behind the rear audio sockets that picks the source has a fault.', journey='j-one-channel-silent', **der('DSP (5) input selector IC403/IC405, TAPE2 MON IC404 (pdfPage 54)', 'medium', 'sch-dsp5-sel')),
    dict(id='c-dir', label='Digital receiver (DIR, YM3436) or digital input selector', plain='The chip that locks onto the digital signal, or the switch in front of it, is faulty.', journey='j-no-digital', **man('tc-dir', 'menu10-check')),
    dict(id='c-ac3', label='Dolby Digital decoder (DSP · IC5 YSS249)', plain='The Dolby Digital / Pro Logic decoder chip on the DSP board is faulty.', journey='j-no-digital', **man('tc-ac3dec', 'tc-prologic')),
    dict(id='c-dts', label='DTS decoder board DSP (2)', plain='The small plug-in DTS board or its 20-wire cable is faulty.', journey='j-no-digital', **man('tc-dts', 'sch-dsp2')),
    dict(id='c-rf', label='AC-3 RF demodulator (PM4007)', plain='The part that decodes the LaserDisc AC-3 RF signal is faulty.', journey='j-no-digital', **man('tc-rf')),
    dict(id='c-subcpu', label='Sub computer on the DSP board', plain='The second microprocessor that runs the digital section is not working or does not match the main one.', journey='j-no-digital', **man('tc-subcpu', 'menu11')),
    dict(id='c-sram', label='Effect delay memory (SRAM)', plain='The memory chips that create the sound-field echoes are faulty.', journey='j-effects-wrong', **man('tc-sram')),
    dict(id='c-evol', label='Electronic level controls (LC7535)', plain='The chips that set the centre, subwoofer, front-effect and rear levels are faulty.', journey='j-effects-wrong', **man('tc-evol')),
    dict(id='c-dac', label='Sound processor (YSS214) or D/A converter (AK4324)', plain='The sound-field chip or a digital-to-analog converter on the DSP board is faulty.', journey='j-no-digital', **man('tc-cdsp', 'tc-dac')),
    dict(id='c-source', label='The source, cable or player setting', plain='The player is not sending what you think (digital output off, PCM instead of bitstream), or the cable is faulty.', journey=None, **man('tc-ac3src')),
    dict(id='c-osd', label='On-screen display chip (VIDEO · IC12 M35013)', plain='The chip that writes menus over the picture, or its sync detector, is faulty.', journey='j-video-osd', **der('Block diagram SUPERIMPOSE IC12 / SYNC SIGNAL DETECTOR (pdfPage 41); IC data pdfPage 37-39; CES line IC1 pin 76', 'medium', 'blk-osd')),
    dict(id='c-video-path', label='Video selector or video amplifier', plain='The video switching chips on the VIDEO (1) board are faulty or a video socket is dirty.', journey='j-video-osd', **der('Block diagram video section (pdfPage 41) and VIDEO schematic (pdfPage 60)', 'medium', 'sch-video-selector')),
    dict(id='c-tube', label='Display tube worn out', plain='The display tube itself has lost brightness with age.', journey='j-display-dark-dim', **gen('Vacuum fluorescent display phosphor and cathode emission decline with operating hours.', 'medium')),
    dict(id='c-display-supply', label='Display supply voltages', plain='The heater (filament) supply or the negative display supply (VP) is missing or low.', journey='j-display-dark-dim', **der('DSP (3) filament supply and VP (-31.4 V at IC901/902 pin 55) on pdfPage 58; -VP REGULATOR Q103 on MAIN (3) pdfPage 61', 'medium', 'sch-dsp3-fil', 'sch-main-vp')),
    dict(id='c-ground-loop', label='Ground loop from a connected source', plain='Hum that comes from the way other equipment (often a cable-TV or satellite box) is earthed, not from the amplifier.', journey='j-hum', **gen('Ground loops through source equipment are the commonest cause of hum in AV systems.', 'high')),
    dict(id='c-reservoir', label='Aged power-supply capacitors', plain='The big smoothing capacitors in the power supply have aged so the sound carries a hum.', journey='j-hum', **gen('Electrolytic capacitors lose capacitance and gain resistance with age; reservoir values from MAIN (3), pdfPage 61.', 'medium')),
]

# ------------------------------------------------------------------ helpers


def Q(id, question, why, answers, tier='no-tools', help=None, do=None, diag=None, prov=None, **kw):
    n = {'id': id, 'type': 'question', 'tier': tier, 'question': question, 'whyWeAsk': why}
    if help:
        n['help'] = help
    if do:
        n['do'] = do
    if diag:
        n['diag'] = diag
    n['answers'] = answers
    n.update(prov or gen('Diagnostic reasoning: this question splits the possible causes so the cheapest, safest check comes first.', 'high'))
    n.update(kw)
    return n


def A(label, next, id=None, raises=(), lowers=(), detail=None):
    a = {'id': id or label.lower().replace(' ', '-')[:30], 'label': label, 'next': next}
    if detail:
        a['detail'] = detail
    if raises:
        a['raises'] = list(raises)
    if lowers:
        a['lowers'] = list(lowers)
    return a


def N(next, how):
    return {'id': 'not-sure', 'label': NS, 'next': next, 'notSure': True, 'how': how}


def O(id, outcome, title, plain, prov, technician=None, journey=None, journeys=None, diag=None, measure=None,
      confidence='medium', ifNotFixed=None, stop=None, **kw):
    n = {'id': id, 'type': 'outcome', 'outcome': outcome, 'title': title, 'plain': plain}
    if technician:
        n['technician'] = technician
    if journey:
        n['journey'] = journey
    if journeys:
        n['alsoSee'] = journeys
    if diag:
        n['diag'] = diag
    if measure:
        n['measure'] = measure
    if stop:
        n['stop'] = stop
    n['confidence'] = confidence
    if ifNotFixed:
        n['ifNotFixed'] = ifNotFixed
    n.update(prov)
    n.update(kw)
    return n


DIAG_HOW = ('Start DIAG: put the amplifier in standby, open the front door, hold SET MENU + and NEXT together and '
            'press POWER (STANDBY/ON). Change menu with PROGRAM + / PROGRAM –; step through sub-menus with '
            'SET MENU + / SET MENU –. Leave by switching off (check menu 8 says INHIBIT first, or the owner’s settings are erased).')
# MAININ_HOW, MAININ_SKIP, VENT, SPEAKER_CHANGE, LIMITER and BIAS_ORDER come from syn_common (astra-C-001/011/045).
OM = lambda basis: dict(kind='external', url='https://usa.yamaha.com/files/download/other_assets/6/313916/DSP-A1.pdf', basis=basis, confidence='high')
STOP_LINE = 'Switch off, pull the mains plug, and do not switch it on again until the cause is found.'

NODES = []
add = NODES.append

# ================================================================== triage (generic entry)
add(Q('q-triage', 'What best describes the problem?', 'We start with the area so every later question is about one thing.', [
    A('Power: won’t turn on, switches itself off, or smells', 'q-tri-power', 'power'),
    A('Sound: missing, hum, distortion or crackle', 'q-tri-sound', 'sound'),
    A('Display, front buttons or remote', 'q-tri-front', 'front'),
    A('Something else: memory, video, digital, after a repair', 'q-tri-other', 'other'),
    N('q-tri-power', 'Start with power: it is the safest place to begin, and the questions will lead you on.')]))
add(Q('q-tri-power', 'Which power problem?', 'Each one has a different, quick first check.', [
    A('It won’t turn on at all', 'q-dead-1', 'dead'),
    A('It turns on, then switches itself off', 'q-off-1', 'shuts-off'),
    A('I smell burning, see smoke, or hear crackling sparks', 'o-stop-smoke', 'smoke', raises=['c-output-stage', 'c-psu-rail']),
    N('q-dead-1', 'Press POWER once and watch and listen: does anything happen at all? The next question asks exactly that.')]))
add(Q('q-tri-sound', 'Which sound problem?', 'Missing sound, unwanted noise and digital-format problems are found in different places.', [
    A('No sound from some or all speakers', 'q-ns-scope', 'no-sound'),
    A('Hum, buzz, distortion or crackle', 'q-dist-kind', 'noise'),
    A('Digital, Dolby Digital, DTS or Pro Logic not working', 'q-dig-1', 'digital'),
    A('Surround effects sound wrong or missing', 'q-fx-1', 'effects'),
    N('q-ns-scope', 'Start with missing sound; the questions check the simple settings first.')]))
add(Q('q-tri-front', 'Which part of the front?', 'The display, the keys and the remote share one cable, but each also has its own parts.', [
    A('The display (flicker, dark, dim, missing or garbled)', 'q-disp-kind', 'display'),
    A('Front buttons or remote don’t respond', 'q-ctrl-1', 'controls'),
    A('A knob crackles, jumps or skips', 'q-noise-1', 'knobs'),
    N('q-disp-kind', 'Start with the display.')]))
add(Q('q-tri-other', 'Which of these?', 'These problems each have their own short path.', [
    A('It forgets my settings', 'q-mem-1', 'memory'),
    A('Picture or on-screen menus on the TV', 'q-vid-1', 'video'),
    A('It has been stored or unused for years', 'o-first-power', 'stored'),
    A('I’ve just repaired or refurbished it', 'q-refurb-1', 'refurb'),
    N('q-tri-power', 'Go back to the power questions; they are the safest starting point.')]))

# ================================================================== won't turn on
add(Q('q-dead-1', 'What happens when you press POWER on the amplifier?',
      'A click means the computer is alive and switching the main power on; no click points to the always-on standby supply or the mains.', [
          A('Nothing at all: no click, no light', 'q-dead-mains', 'nothing', raises=['c-standby', 'c-cpu'], lowers=['c-output-stage']),
          A('A click, but the display stays dark', 'q-dead-click', 'click-dark', raises=['c-mains-fuse', 'c-display-supply']),
          A('It comes on briefly, then switches off', 'q-off-1', 'on-off', raises=['c-detect', 'c-psu-rail']),
          A('The display lights, but there is no sound', 'q-ns-scope', 'no-sound'),
          N('q-dead-mains', 'Stand close in a quiet room and press POWER: the power relay inside makes a clear click when it switches. If you heard nothing, choose the first answer.')],
      prov=der('Power-on sequence read from the schematics: standby supply VIDEO (6) → FUNCTION CB9 → main CPU; PRY (IC1 pin 69) pulls in RY101 (pdfPage 57, 60)', 'medium', 'sch-video6-subps', 'sch-func-cpu')))
add(Q('q-dead-mains', 'Have you proved the wall socket and the mains lead?',
      'Most “dead” amplifiers turn out to be a switched-off outlet, a loose lead, or a power strip.', [
          A('Yes: lamp works in that socket, lead is pushed fully home', 'q-dead-stored', 'proved', raises=['c-standby', 'c-cpu']),
          A('I found a loose lead or a switched-off socket, and fixing it brought the amplifier on', 'o-fixed-user', 'found', raises=['c-setting']),
          A('I found one, but fixing it did not help', 'q-dead-stored', 'found-no-help', raises=['c-standby', 'c-cpu']),
          N('q-dead-stored', 'Plug a lamp into the same socket to prove it, and push the amplifier’s mains lead firmly into both ends. If the amplifier is plugged into the switched AC outlet of another component, plug it straight into the wall instead. If you cannot check, go on: the next questions still apply.')],
      prov=gen('First check in any no-power diagnosis.', 'high')))
add(Q('q-dead-stored', 'Has the amplifier been stored or unused for a long time?',
      'An amplifier that has sat for years should be woken up gently before any repair, so a small fault does not become a big one.', [
          A('Yes, for a year or more', 'o-first-power', 'stored'),
          A('No, it was working recently', 'o-wont-turn-on', 'recent', raises=['c-standby', 'c-cpu', 'c-power-relay']),
          N('o-wont-turn-on', 'If you do not know its history, treat it as stored: the safe first power-up guide is linked from the next page.')],
      prov=gen('Long-stored electrolytic capacitors and oxidised contacts are the main risks at first power-up.', 'high')))
add(Q('q-dead-click', 'After the click, do you get any sound at all from a speaker?',
      'If there is sound, only the display has a problem. If there is nothing, the main transformer may not be getting power.', [
          A('Yes, sound works; only the display is dark', 'q-disp-darkdim', 'sound-ok', raises=['c-display-supply'], lowers=['c-mains-fuse']),
          A('No sound either, and it may switch off after a few seconds', 'o-wont-turn-on', 'nothing', raises=['c-mains-fuse', 'c-power-relay', 'c-psu-rail']),
          N('o-wont-turn-on', 'Play a CD through the CD input with the volume about a quarter up and listen at each speaker.')],
      prov=der('The display tube is fed from the main transformer through MAIN (3) (filament AC and -VP regulator, pdfPage 61, 58), so a dark display plus silence after the relay click points to the main transformer supply (F102 on VIDEO (6), pdfPage 60)', 'medium', 'sch-main-vp', 'sch-video6-subps')))

# ================================================================== shuts off / protection
add(Q('q-off-1', 'Switch off and pull the mains plug, then disconnect every speaker cable and every source cable. Plug in and switch on again. Does it still switch itself off?',
      'A short in the speaker wiring is the commonest outside cause, and it is free to rule out.', [
          A('Yes, it still switches off with nothing connected', 'q-off-history', 'still', raises=['c-output-stage', 'c-psu-rail', 'c-detect'], lowers=['c-speaker-wiring']),
          A('No, now it stays on', 'q-off-reconnect', 'stays', raises=['c-speaker-wiring'], lowers=['c-output-stage']),
          N('q-off-history', 'If you cannot disconnect everything right now, go straight to reading the stored reason in the next step.')],
      help='Switch off and pull the mains plug first. Pull the speaker wires out of every terminal on the back, and unplug every input cable. Keep the loose wire ends apart and away from the case.',
      prov=man('prot-I', 'prot-history', basis='I PROTECTION text: abnormality may be in the user’s speaker or setting')))
add(Q('q-off-reconnect', 'Reconnect the speakers one pair at a time, switching off and pulling the mains plug before each change. Does one pair make it switch off?',
      'The pair that brings the fault back has the short in its cable or speaker.', [
          A('Yes, one pair makes it trip', 'o-speaker-wiring', 'one-pair', raises=['c-speaker-wiring']),
          A('No, it now works with everything connected', 'o-intermittent', 'none'),
          N('o-speaker-wiring', 'Look closely at both ends of each speaker cable for stray strands touching the next terminal or the metal case.')],
      help=SPEAKER_CHANGE,
      prov=gen('Half-splitting the load to find a shorted speaker cable.', 'high')))
add(Q('q-off-history', 'Read the stored reason. What does the bottom line of the display say for the first 2 seconds?',
      'The amplifier remembers why it last shut itself down. Reading it costs nothing and tells us which circuit to look at.', [
          A('I PROTECTION', 'q-ip-1', 'I', detail='Too much current in a power amplifier', raises=['c-output-stage', 'c-speaker-wiring']),
          A('PS PRT : n%', 'q-ps-1', 'PS', detail='A supply voltage is wrong', raises=['c-psu-rail', 'c-detect']),
          A('DC PRT : n%', 'q-dc-1', 'DC', detail='DC on a speaker output', raises=['c-output-stage']),
          A('TMP PRT : n%', 'q-tmp-1', 'TMP', detail='Heat sink too hot', raises=['c-vent', 'c-fan', 'c-temp-sensor']),
          A('DIAGNOSTIC MODE', 'q-off-nohistory', 'none', detail='No shutdown is stored'),
          A('The display stayed dark, or it switched off before I could read it', 'q-off-timing', 'unreadable'),
          N('q-off-timing', 'If you cannot start DIAG, timing the shutdown tells us almost as much: the next question asks how quickly it switches off.')],
      do=DIAG_HOW.split(' Change menu')[0], diag={'menu': 'opening message', 'what': 'protection history on line 2'},
      prov=man('diag-start', 'diag-opening', 'prot-intro', 'prot-history'), readingList=True))
add(Q('q-off-timing', 'How long after you press POWER does it switch off?',
      'Each safety circuit has its own delay, so the timing points to the one that tripped.', [
          A('Instantly, in under a second', 'q-ip-1', 'instant', raises=['c-output-stage', 'c-speaker-wiring']),
          A('After about 2 seconds', 'q-ps-1', '2s', raises=['c-psu-rail', 'c-detect']),
          A('After about 3 seconds', 'q-dc-1', '3s', raises=['c-output-stage']),
          A('After playing for a while, or when hot', 'q-tmp-1', 'hot', raises=['c-vent', 'c-fan', 'c-temp-sensor']),
          N('o-technician', 'Count “one thousand, two thousand” from pressing POWER until the click of it switching off.')],
      prov=man('prot-I', 'prot-PS', 'prot-DC', 'prot-TMP', basis='printed delays: I PROTECTION instantly, PS PRT after 2 s, DC PRT after about 3 s')))
add(Q('q-off-nohistory', 'No shutdown is stored. Has the amplifier also been forgetting its settings, or been unplugged for a long time?',
      'The shutdown history is kept in the same backed-up memory as your settings. If that memory was lost, “no history” proves nothing: a protection circuit may still have tripped.', [
          A('Yes: it forgets settings, or it was unplugged for a long time', 'o-off-nohistory', 'lost', raises=['c-c21', 'c-output-stage', 'c-psu-rail', 'c-detect']),
          A('No: settings are kept, and it still switches off', 'o-off-nohistory', 'kept', raises=['c-standby', 'c-power-relay']),
          A('It has not switched off again since', 'o-intermittent', 'no'),
          N('o-off-nohistory', 'Do not keep switching it on to find out. Treat the missing history as unknown.')],
      prov=man('prot-history', basis='history is kept in backed-up memory and lost if the backup data is erased')))
# --- I PROTECTION
add(Q('q-ip-1', 'With all speakers disconnected (switch off and pull the mains plug before you remove them), does it still switch off instantly?',
      'If it trips with no speakers at all, the over-current is inside the amplifier, not in the wiring.', [
          A('Yes, even with nothing connected', 'o-ip-internal', 'yes', raises=['c-output-stage'], lowers=['c-speaker-wiring']),
          A('No, only with speakers connected', 'q-off-reconnect', 'no', raises=['c-speaker-wiring']),
          N('o-ip-internal', 'Treat it as an internal fault and do not keep switching it on: each attempt can damage more parts.')],
      prov=man('prot-I', basis='I PROTECTION beginner guidance and history note (pdfPage 11)')))
# --- PS PRT
add(Q('q-ps-1', 'Has anyone recently opened the amplifier or unplugged cables inside it?',
      'A cable left loose inside gives exactly the same alarm as a failed supply.', [
          A('Yes, it has been opened recently', 'o-ps-connectors', 'opened', raises=['c-detect']),
          A('No, it failed on its own', 'o-ps', 'no', raises=['c-psu-rail']),
          N('o-ps', 'Treat it as a supply fault; the guide starts with the connectors anyway.')],
      prov=man('prot-other', 'tc-protect')))
# --- DC PRT
add(Q('q-dc-1', 'Does it trip even with the volume at minimum and no source playing?',
      'DC on a speaker output that appears with no music at all almost always means a failed power-amplifier channel.', [
          A('Yes, even at minimum volume', 'o-dc', 'yes', raises=['c-output-stage']),
          A('Only when playing loud', 'o-dc', 'loud', raises=['c-output-stage', 'c-speaker-wiring']),
          N('o-dc', 'Do not test it at high volume. Treat it as an internal fault.')],
      prov=man('prot-DC')))
# --- TMP PRT
add(Q('q-tmp-1', 'Does it trip when the amplifier is still cold, within a minute or two of switching on?',
      'A real overheat takes time. A trip when cold points to the sensor, its lead, or a channel drawing far too much current.', [
          A('Yes, even when cold', 'q-tmp-cold', 'cold', raises=['c-temp-sensor', 'c-bias'], lowers=['c-vent']),
          A('No, only after playing for a while', 'q-tmp-vent', 'warm', raises=['c-vent', 'c-fan'], lowers=['c-temp-sensor']),
          N('q-tmp-vent', 'Start with the simple ventilation check.')],
      prov=man('prot-TMP', 'menu9-thm')))
add(Q('q-tmp-cold', 'Read the temperature value in DIAG menu 9 (page 1, THM) with the amplifier cold. What does it show?',
      'THM is the sensor reading in per cent. Normal is 6 to 40; below 5 the amplifier shuts down.', [
          A('Between 6 and 40 (normal)', 'o-tmp-bias', 'normal', raises=['c-bias', 'c-output-stage'], lowers=['c-temp-sensor']),
          A('Below 6, near zero', 'o-tmp-sensor', 'low', raises=['c-temp-sensor']),
          A('Above 40', 'o-tmp-sensor', 'high', raises=['c-temp-sensor', 'c-detect']),
          N('o-tmp-sensor', 'If it switches off before you can reach menu 9, choose this and follow the sensor guide.')],
      do='Start DIAG, press PROGRAM + until the display shows 9. AD DATA CHK, then press SET MENU + once for page 1 (REC, KEY, THM).',
      diag={'menu': 9, 'subMenu': 'REC KEY THM'}, prov=man('menu9', 'menu9-normals', 'menu9-thm')))
add(Q('q-tmp-vent', 'Does it have less than 30 cm of free space above, or less than 10 cm behind or at either side, or is it in a closed cabinet or on top of another hot unit?',
      'The heat sinks need free air. The owner’s manual asks for ' + VENT + '. Blocked vents are the most common cause of a heat trip.', [
          A('Yes, it has less space than that, or is boxed in or covered', 'o-tmp-vent', 'yes', raises=['c-vent']),
          A('No, it has at least that much space', 'q-tmp-fan', 'no', raises=['c-fan', 'c-bias'], lowers=['c-vent']),
          N('o-tmp-vent', 'Measure the space with a ruler: the owner’s manual asks for ' + VENT + '.')],
      prov=OM('Owner’s manual CAUTIONS: ventilation clearance 30 cm above, 10 cm behind and at both sides; TMP PRT is the over-temperature shutdown (service manual pdfPage 11)')))
add(Q('q-tmp-fan', 'When the amplifier was warm from normal use, before the trip, did you hear or feel air from the cooling fan?',
      'The fan sits just behind the front panel on the left. If it never runs, heat builds up.', [
          A('No, I never hear it', 'o-tmp-fan', 'no', raises=['c-fan']),
          A('Yes, it runs', 'o-tmp-bias', 'yes', raises=['c-bias', 'c-output-stage'], lowers=['c-fan']),
          N('o-tmp-fan', 'Do not run the amplifier on purpose to find out after a heat trip. The fan is speed-controlled, so it may be very quiet or still when the amplifier is cool; the fan guide checks it safely.')],
      prov=der('FAN on internal view (pdfPage 8, item 8); FAN level set by main CPU pin 37 and FAN CONTROL Q101/Q102 on MAIN (3) (pdfPage 57, 61)', 'medium', 'internal-view', 'sch-main-fan')))

# ================================================================== no sound
add(Q('q-ns-scope', 'Where is the sound missing?', 'Whether one channel, a pair or everything is silent tells us how far back the fault is.', [
    A('Every speaker is silent', 'q-ns-basic', 'all'),
    A('Main left AND right are both silent or weak; other channels work', 'q-ns-lr', 'main-lr', raises=['c-ic5', 'c-preamp']),
    A('One speaker, or one pair (centre, front effect or rear)', 'q-ns-pair', 'one'),
    A('Only the subwoofer output', 'q-ns-sub', 'sub'),
    N('q-ns-menu7', 'The built-in test noise checks every channel one at a time without any source. The next step shows how.')]))
add(Q('q-ns-basic', 'Check the simple things: MUTE off, volume up, TAPE 2 MON off, headphones unplugged, the right input chosen. Did one of them fix it?',
      'Each of these silences the speakers on purpose. TAPE 2 MON with nothing connected to TAPE 2 gives total silence.', [
          A('Yes, that fixed it', 'o-fixed-user', 'yes', raises=['c-setting']),
          A('No, still silent', 'q-ns-click', 'no', lowers=['c-setting']),
          N('q-ns-click', 'Go on to the next question; it needs no tools.')],
      prov=der('TAPE2 monitor switch IC404 (pdfPage 54) and key TAPE 2 MON on DSP (3) (pdfPage 58); headphone detect /HPI (IC1 pin 40) and /HMT (pdfPage 57)', 'medium', 'sch-dsp5-sel', 'sch-func-cpuprot')))
add(Q('q-ns-click', 'A few seconds after switching on, do you hear a second click from inside?',
      'The second click is the speaker relays connecting the speakers. If it never comes, the amplifier is keeping the speakers off on purpose or the relay drive has failed.', [
          A('Yes, I hear it', 'q-ns-menu7all', 'yes', lowers=['c-relay-contacts']),
          A('No second click', 'q-ns-phones', 'no', raises=['c-relay-contacts', 'c-output-stage', 'c-detect']),
          N('q-ns-menu7all', 'Skip it; the test-noise check in the next step works either way.')],
      prov=der('Speaker relays RY301-RY304 driven by SRY (IC1 pin 68) via Q361-Q363 (pdfPage 57, 61); the delay after switch-on is general practice and not printed', 'medium', 'sch-main-relay')))
add(Q('q-ns-phones', 'Plug headphones into the front PHONES socket. Do you hear sound in them?',
      'The headphone amplifier sits before the power amplifiers and the speaker relays. Sound in the headphones clears everything up to that point.', [
          A('Yes, headphones work', 'o-ns-relays', 'yes', raises=['c-relay-contacts', 'c-output-stage', 'c-detect'], lowers=['c-preamp', 'c-input-section']),
          A('No, nothing in the headphones either', 'q-ns-menu7all', 'no', raises=['c-preamp', 'c-input-section']),
          N('q-ns-menu7all', 'Go on to the built-in test noise.')],
      prov=der('Block diagram: headphone amp IC804 and muting on TONE CONTROL, before the power amps (pdfPage 40)', 'medium', 'blk-poweramps')))
add(Q('q-ns-menu7all', 'Run DIAG menu 7 (MANUAL TEST, sub-menu ALL). Do you hear hiss from the speakers?',
      'The hiss is made inside the amplifier, so no source is needed. It tests everything from the sound processor to the speakers.', [
          A('Yes, hiss comes out', 'q-ns-bypass', 'yes', raises=['c-input-section', 'c-source'], lowers=['c-relay-contacts', 'c-output-stage']),
          A('No hiss at all', 'q-ns-mainin', 'no', raises=['c-preamp', 'c-relay-contacts', 'c-dac']),
          N('q-ns-mainin', 'If you cannot get into DIAG, go on to the MAIN IN test instead.')],
      do=DIAG_HOW + ' Press PROGRAM + until the display shows 7. MANUAL TEST; the first sub-menu is ALL. Start with the volume low.',
      diag={'menu': 7, 'subMenu': 'ALL'}, prov=man('menu7', 'tc-dac')))
add(Q('q-ns-bypass', 'Play a CD player into the CD input and choose DIAG menu 1 (ANALOG THR., MAIN BYPASS). Do main left and right play?',
      'MAIN BYPASS sends the CD signal round the digital section. Sound here proves the input sockets, selector and volume control.', [
          A('Yes, main left and right play', 'o-ns-digital-only', 'yes', raises=['c-dir', 'c-dac'], lowers=['c-input-section']),
          A('No, still silent', 'o-ns-input', 'no', raises=['c-input-section', 'c-preamp']),
          N('o-ns-input', 'Try another source and cable on the CD input first.')],
      diag={'menu': 1, 'subMenu': 'MAIN BYPASS'}, prov=man('menu1')))
add(Q('q-ns-mainin', 'Test the power amplifiers through MAIN IN, using a source with its own volume control turned fully down (see how). Do you get sound?',
      'MAIN IN goes straight to the power amplifier. Sound here means the power amplifier and relays work and the fault is earlier.', [
          A('Yes, sound through MAIN IN', 'o-ns-preamp', 'yes', raises=['c-preamp', 'c-evol'], lowers=['c-output-stage', 'c-relay-contacts']),
          A('No, silent even through MAIN IN', 'o-ns-relays', 'no', raises=['c-relay-contacts', 'c-output-stage', 'c-detect'], lowers=['c-preamp']),
          N('o-technician', MAININ_SKIP + ' The case summary helps a technician.')],
      help=MAININ_HOW, prov=man('rear-coupler', 'rear-coupler-block', basis='MAIN CH PRE OUT / MAIN IN coupler (rear panel, pdfPage 3); MAIN IN is after the volume control (block diagram)')))
add(Q('q-ns-lr', 'When you press MUTE, do the other channels go quiet while main left and right stay as they are?',
      'In the filmed DSP-A1 repair, MUTE stopped working on main left/right only. That pointed to the one chip that handles both their sound and their mute.', [
          A('Yes, MUTE does nothing on main L/R', 'q-ns-lr-links', 'mute-dead', raises=['c-ic5']),
          A('No, MUTE behaves normally', 'q-ns-lr-links', 'mute-ok'),
          N('q-ns-lr-links', 'Go on to the coupler-bar check; it needs no tools.')],
      prov=ext(735, 'the three clues: L and R fail together, MAIN IN works, MUTE ineffective on L/R')))
add(Q('q-ns-lr-links', 'With the amplifier switched off and unplugged, look at the MAIN coupler bars on the back. Are both pushed fully home and clean?',
      'A loose, dirty or missing coupler bar silences main left and right exactly like an internal fault, and it costs nothing to check.', [
          A('One was loose, missing or dirty; refitted firmly, both now play normally', 'o-fixed-user', 'fixed', raises=['c-jacks']),
          A('They are firmly in place and clean, and both are still silent', 'q-ns-lr-mainin', 'ok', lowers=['c-jacks']),
          N('q-ns-lr-mainin', 'The MAIN IN test starts with the same check.')],
      prov=man('rear-coupler', 'rear-coupler-block', basis='MAIN CH PRE OUT / MAIN IN coupler bars (rear panel, pdfPage 3)')))
add(Q('q-ns-lr-mainin', 'Test MAIN IN left and right with a source that has its own volume control, turned fully down (see how). Is the sound normal?',
      'If the power amplifiers play normally from MAIN IN, the fault is in the preamplifier on the FUNCTION board, not in two separate power amplifiers.', [
          A('Yes, normal through MAIN IN', 'q-ns-lr-display', 'yes', raises=['c-ic5', 'c-preamp'], lowers=['c-output-stage']),
          A('No, still silent or weak', 'o-ns-lr-power', 'no', raises=['c-relay-contacts', 'c-output-stage']),
          N('o-technician', MAININ_SKIP + ' Without this test the cause cannot be narrowed safely.')],
      help=MAININ_HOW, prov=ext(735, 'MAIN IN test proved the power amps good')))
add(Q('q-ns-lr-display', 'Is the bottom line of the display blank or garbled, or has the amplifier been forgetting its settings?',
      'Both are linked to the same corner of the FUNCTION board: the leaking memory capacitor C21 and the switch chip IC5 beside it.', [
          A('Yes, one or both', 'o-ic5', 'yes', raises=['c-ic5', 'c-c21']),
          A('No, display and memory are fine', 'o-ns-preamp', 'no', raises=['c-preamp']),
          N('o-ns-preamp', 'Without either clue, treat it as a preamplifier fault: the guide checks that corner of the board among the others.')],
      prov=der('Video repair plus schematic: IC5 shares CEL2 with the lower-line display driver IC901 (CELB); C21 sits next to IC5 on the FUNCTION board drawing', 'high', 'sch-func-ic5', 'sch-dsp3-drvB', 'pcb-function-c21-ic5')))
add(Q('q-ns-pair', 'Which speaker is silent?', 'The settings that silence a channel are different for each group.', [
    A('Centre', 'q-ns-center', 'center'),
    A('Front effect pair', 'q-ns-effects', 'front'),
    A('Rear pair', 'q-ns-rear', 'rear'),
    A('A single speaker (one side of a pair)', 'q-ns-swap', 'single'),
    N('q-ns-menu7', 'Use the test noise in the next step to find out which channel is silent.')]))
add(Q('q-ns-menu7', 'Run DIAG menu 7 and step through MAIN L, CENTER, MAIN R, REAR R, REAR L, FRONT L, FRONT R. Which are silent?',
      'One channel at a time shows exactly which output is dead.', [
          A('Only one channel', 'q-ns-swap', 'one'),
          A('Main L and main R', 'q-ns-lr', 'lr'),
          A('Several or all', 'q-ns-mainin', 'many'),
          A('None: all channels hiss', 'q-ns-bypass', 'none'),
          N('q-ns-basic', 'Go back to the simple settings checks.')],
      do=DIAG_HOW + ' Press PROGRAM + until 7. MANUAL TEST, then SET MENU + to step channel by channel.', diag={'menu': 7}, prov=man('menu7')))
add(Q('q-ns-center', 'Check SET MENU 1A CENTER SP. Then switch off and unplug, and check the CENTER SPEAKERS switch on the back: A OR B for one centre speaker, A + B for two. Was the centre set to NONE, or the switch wrong?',
      'With CENTER SP set to NONE the centre sound is sent to the main speakers on purpose. The switch must match how many centre speakers are connected, and each speaker must meet the minimum impedance printed on the rear panel.', [
          A('Yes; after correcting it the centre plays normally', 'o-fixed-user', 'yes', raises=['c-setting']),
          A('No, the settings are right', 'q-ns-swap', 'no', lowers=['c-setting']),
          N('q-ns-swap', 'Go on to the speaker-swap test.')],
      help='Move the switch, and any speaker wire, only with the amplifier switched off and unplugged.',
      prov=man('set-center', basis='SET MENU 1A CENTER SPEAKER LARGE/SMALL/NONE; CENTER SPEAKER SW303 on MAIN (parts list pdfPage 69); owner’s manual: A OR B (bottom) for one centre speaker, A + B (top) for two, minimum impedance on the rear panel')))
add(Q('q-ns-rear', 'Is a sound-field program switched on (not EFFECT off), and is the rear level turned up in the speaker-level settings?',
      'With the effect switched off the rear speakers get nothing, and the rear level can be turned right down in the owner’s level settings (the remote’s TEST tone helps). FRONT MIX does not affect the rear.', [
          A('One of those was wrong; after correcting it the rear plays', 'o-fixed-user', 'yes', raises=['c-setting']),
          A('Effect on and level up, and the rear is still silent', 'q-ns-fx-menu7', 'no', lowers=['c-setting']),
          N('q-ns-fx-menu7', 'The test noise in the next step works without any settings.')],
      prov=man('set-frontmix', 'set-table', basis='FRONT MIX ON-5ch mixes only the front-effect channels into the mains; EFFECT off gives main channels only (owner’s manual, set menu)')))
add(Q('q-ns-effects', 'Check SET MENU 1E FRONT MIX, and that a sound-field program is on (not EFFECT OFF). Is FRONT MIX set to ON-5ch, or EFFECT off?',
      'FRONT MIX ON-5ch sends the front effect sound to the main speakers by design, so the front effect speakers stay silent, and with EFFECT off they get nothing either.', [
          A('Yes; after correcting it the front effect speakers play', 'o-fixed-user', 'yes', raises=['c-setting']),
          A('No, settings are right and they are still silent', 'q-ns-fx-menu7', 'no', lowers=['c-setting']),
          N('q-ns-fx-menu7', 'Go on to the test noise.')],
      prov=man('set-frontmix', 'menu4')))
add(Q('q-ns-fx-menu7', 'In DIAG menu 7, do FRONT L/R or REAR L/R give hiss?',
      'If the test noise reaches them, the speakers, amplifiers and level controls work and the problem is in how the effects are made.', [
          A('Yes, the test noise plays', 'o-fx', 'yes', raises=['c-sram', 'c-subcpu'], lowers=['c-output-stage']),
          A('No, silent in the test too', 'q-ns-preout', 'no', raises=['c-evol', 'c-output-stage', 'c-relay-contacts']),
          N('q-ns-preout', 'Go on to the PRE OUT test.')],
      diag={'menu': 7, 'subMenu': 'FRONT L / FRONT R / REAR R / REAR L'}, prov=man('menu7', 'tc-sram', 'tc-evol')))
add(Q('q-ns-swap', 'Switch off and pull the mains plug, then swap the silent speaker with a working channel at the amplifier’s terminals. Switch on at low volume. Does the silence move with the speaker?',
      'If the silence follows the speaker, the amplifier is fine and the speaker or its cable is faulty.', [
          A('Yes, the silence follows the speaker', 'o-speaker-fault', 'follows', lowers=['c-output-stage', 'c-preamp']),
          A('No, the same amplifier channel stays silent', 'q-ns-one-group', 'stays', raises=['c-output-stage', 'c-relay-contacts', 'c-preamp']),
          N('q-ns-one-group', 'Go on; the next checks also find it.')],
      help=SPEAKER_CHANGE,
      prov=OM('Substitution test; owner’s manual CONNECTIONS: complete all connections before plugging in, bare wires must not touch, minimum speaker impedance')))
add(Q('q-ns-one-group', 'Which channel is it?',
      'Main and centre have a MAIN IN socket on the back for a direct power-amplifier test; the front effect and rear channels only have PRE OUT.', [
          A('Main left or main right, or centre', 'q-ns-one-mainin', 'has-mainin'),
          A('Front effect or rear', 'q-ns-preout', 'preout-only'),
          N('q-ns-menu7', 'Use the test noise to find out which.')],
      prov=man('rear-coupler', basis='rear panel couplers: MAIN CH PRE OUT/MAIN IN and CENTER OUT/OUT+IN; FRONT and REAR are PRE OUT only (pdfPage 3, block diagram pdfPage 41)')))
add(Q('q-ns-one-mainin', 'Test that channel through MAIN IN (for the centre, the IN contact of its coupler) with a source that has its own volume control, turned fully down. Do you get sound?',
      'This splits the channel in half: preamplifier before the socket, power amplifier after it.', [
          A('Yes, sound through MAIN IN', 'o-ns-preamp', 'yes', raises=['c-preamp', 'c-jacks'], lowers=['c-output-stage']),
          A('No, still silent', 'q-ns-relay', 'no', raises=['c-output-stage', 'c-relay-contacts']),
          N('o-technician', MAININ_SKIP)],
      help=MAININ_HOW + ' If the channel works again simply after you put the coupler bar back firmly, the bar or its sockets were the fault.',
      prov=man('rear-coupler')))
add(Q('q-ns-preout', 'With everything switched off, connect that channel’s PRE OUT socket to a spare amplifier or a powered speaker turned down. Switch on and raise its volume slowly. Is there sound there?',
      'PRE OUT is the end of the preamplifier. Sound there and silence at the speaker means the power amplifier or relay is at fault.', [
          A('Yes, sound at PRE OUT', 'q-ns-relay', 'yes', raises=['c-output-stage', 'c-relay-contacts'], lowers=['c-evol', 'c-preamp']),
          A('No sound at PRE OUT', 'o-ns-preamp', 'no', raises=['c-evol', 'c-preamp']),
          N('o-technician', 'Without a second amplifier this split needs a technician’s meter or scope.')],
      prov=man('rear-coupler', basis='FRONT and REAR PRE OUT sockets on the rear panel')))
add(Q('q-ns-relay', 'Does that channel cut in and out, crackle, or come back if you tap the top of the case or turn up the volume?',
      'Coming and going is the classic sign of tarnished relay contacts; a channel that is completely dead points to the power amplifier itself.', [
          A('Yes, it comes and goes', 'o-ns-relays', 'intermittent', raises=['c-relay-contacts']),
          A('No, it is completely dead', 'o-poweramp-channel', 'dead', raises=['c-output-stage']),
          N('o-poweramp-channel', 'Treat it as a power-amplifier channel fault.')],
      prov=gen('Relay contact failure is intermittent and level-dependent; an output-stage failure is usually permanent.', 'medium')))
add(Q('q-ns-sub', 'Check SET MENU 1D LFE/BASS OUT. Is it set to MAIN?',
      'With LFE/BASS OUT on MAIN, the deep bass goes to the main speakers and the subwoofer output gets nothing.', [
          A('It was on MAIN; after setting SW or BOTH the subwoofer plays', 'o-fixed-user', 'main', raises=['c-setting']),
          A('It was on MAIN, but changing it did not help', 'q-ns-sub-menu7', 'main-no-help'),
          A('No, it is on SW or BOTH', 'q-ns-sub-menu7', 'sw', lowers=['c-setting']),
          N('q-ns-sub-menu7', 'Go on to the test noise.')],
      prov=man('set-lfe', basis='SET MENU 1D LFE/BASS OUT SUBWOOFER/MAIN/BOTH')))
add(Q('q-ns-sub-menu7', 'In DIAG menu 7 choose LFE. Does the subwoofer play the hiss?',
      'The subwoofer output is a line-level signal for a powered subwoofer; the amplifier has no subwoofer power amplifier of its own.', [
          A('Yes, it plays the hiss', 'q-ns-sub-normal', 'yes', raises=['c-setting', 'c-source']),
          A('No, silent', 'o-ns-sub', 'no', raises=['c-preamp', 'c-evol', 'c-jacks']),
          N('o-ns-sub', 'Check that the subwoofer itself works on another source first.')],
      diag={'menu': 7, 'subMenu': 'LFE'},
      prov=der('Subwoofer outputs SWL/SWM/SWR leave the FUNCTION board on CB1 pins 4-6 to rear jacks; the seven power amps are MAIN L/R, C, FRONT L/R, REAR L/R (block diagram pdfPage 41)', 'high', 'sch-func-cb1', 'blk-poweramps')))

add(Q('q-ns-sub-normal', 'The output works. Now set 1D LFE/BASS OUT to BOTH, leave DIAG, and play music with plenty of deep bass. Does the subwoofer play it?',
      'With 1C MAIN SP on LARGE and 1D on SW (the factory setting), ordinary stereo music sends nothing to the subwoofer: only the LFE channel of a Dolby Digital or DTS source does. BOTH sends the main channels’ deep bass to the subwoofer as well.', [
          A('Yes, it plays now', 'o-fixed-user', 'yes', raises=['c-setting', 'c-source']),
          A('No, still silent with music', 'o-ns-sub', 'no', raises=['c-preamp', 'c-evol', 'c-jacks']),
          N('o-ns-sub', 'Also check the subwoofer’s own power, level and input with another source.')],
      prov=OM('Owner’s manual SET MENU 1C MAIN SP LARGE/SMALL and 1D LFE/BASS OUT SW/MAIN/BOTH (preset SW): with MAIN SP LARGE and SW no main-channel signal reaches the SUBWOOFER terminals')))

# ================================================================== distortion / hum
add(Q('q-dist-kind', 'What do you hear?', 'Hum, distortion and crackle come from different places.', [
    A('A steady hum or buzz', 'q-hum-1', 'hum', raises=['c-ground-loop', 'c-reservoir']),
    A('One channel sounds distorted or gritty', 'q-dist-one', 'one', raises=['c-bias', 'c-relay-contacts']),
    A('Every channel sounds distorted', 'q-dist-all', 'all'),
    A('Crackle when I turn a knob or press a switch', 'q-noise-1', 'crackle', raises=['c-controls']),
    N('q-hum-1', 'Start with the hum question: it needs no tools.')]))
add(Q('q-hum-1', 'Switch the amplifier off, unplug every source cable (leave only the speakers), then switch on at low volume. Is the hum still there?',
      'If the hum goes away, it came in with a source (often a cable-TV or satellite box), not from the amplifier.', [
          A('No, the hum is gone', 'o-hum-groundloop', 'gone', raises=['c-ground-loop'], lowers=['c-reservoir']),
          A('Yes, still there', 'q-hum-volume', 'still', raises=['c-reservoir'], lowers=['c-ground-loop']),
          A('It started after the rear panel was off for a repair', 'o-hum-rear-ground', 'after-repair'),
          N('q-hum-volume', 'Go on to the volume question.')],
      prov=gen('Isolation test for ground-loop hum.', 'high')))
add(Q('q-hum-volume', 'With nothing connected, does the hum get louder when you turn up the volume?',
      'Hum that follows the volume starts before the volume control; hum that stays the same comes from the power amplifier or its supply.', [
          A('Yes, it follows the volume', 'o-hum', 'follows', raises=['c-input-section', 'c-preamp']),
          A('No, it stays the same', 'o-hum', 'fixed', raises=['c-reservoir', 'c-output-stage']),
          N('o-hum', 'The hum guide covers both cases.')],
      prov=gen('Locating a hum source relative to the volume control.', 'high')))
add(Q('q-dist-one', 'Switch off and pull the mains plug, swap that speaker with a working channel at the amplifier, then play at low volume. Does the distortion stay with the amplifier channel?',
      'It rules out a damaged speaker before you open anything.', [
          A('Yes, it stays with the channel', 'q-dist-level', 'stays', raises=['c-bias', 'c-relay-contacts', 'c-output-stage']),
          A('No, it follows the speaker', 'o-speaker-fault', 'follows'),
          N('q-dist-level', 'Go on.')], help=SPEAKER_CHANGE,
      prov=OM('Substitution test; owner’s manual CONNECTIONS: complete all connections before plugging in, bare wires must not touch')))
add(Q('q-dist-level', 'When is it worst?', 'Grit on quiet passages points to the idling current; crackle and dropouts point to relay contacts.', [
    A('On quiet passages, at low volume', 'o-dist-bias', 'quiet', raises=['c-bias']),
    A('It crackles or drops out, worse at low volume', 'o-ns-relays', 'crackle', raises=['c-relay-contacts']),
    A('At high volume, or all the time', 'o-poweramp-channel', 'loud', raises=['c-output-stage']),
    N('o-dist-bias', 'Start with the idling-current check; it also shows whether the output stage is alive.')],
    prov=man('idle-table', basis='idling current is the standing current that prevents crossover distortion (adjustments beginner text, general practice)')))
add(Q('q-dist-all', 'Is it the same with an analog source (CD on the CD input) in DIAG menu 1 MAIN BYPASS?',
      'MAIN BYPASS skips the whole digital section, so a clean sound there puts the distortion in the digital part.', [
          A('Clean in MAIN BYPASS', 'o-ns-digital-only', 'clean', raises=['c-dac', 'c-ac3']),
          A('Distorted there too', 'o-dist-all', 'distorted', raises=['c-psu-rail', 'c-preamp']),
          N('o-dist-all', 'Go on to the supply checks.')],
      diag={'menu': 1, 'subMenu': 'MAIN BYPASS'}, prov=man('menu1')))

# ================================================================== display
add(Q('q-disp-kind', 'What is wrong with the display?', 'Flicker, darkness and missing parts each have their own causes.', [
    A('It flickers or shimmers', 'q-disp-flicker', 'flicker', raises=['c-display-joints']),
    A('It is dark or dim', 'q-disp-darkdim', 'dark'),
    A('Part of it is missing or garbled', 'q-disp-partial', 'partial'),
    A('It shows wrong or random characters everywhere', 'q-disp-garbled', 'garbled'),
    N('q-disp-flicker', 'Run the built-in display test (next step) and watch.')]))
add(Q('q-disp-flicker', 'Run DIAG menu 6 DISPLAY CHECK. In the all-segments-on step, does the display flicker or cut out?',
      'With every dot lit, a bad connection shows clearly. This is also the test you will repeat after the repair.', [
          A('Yes, it flickers in the test', 'o-disp-joints', 'yes', raises=['c-display-joints']),
          A('No, the test looks steady', 'q-disp-tap', 'no'),
          N('q-disp-tap', 'Try the tap test instead.')],
      do=DIAG_HOW + ' Press PROGRAM + until 6. DISPLAY CHK, then SET MENU + to start: all off, all on at full brightness, half brightness, then a checkerboard.',
      diag={'menu': 6, 'subMenu': 'DISPLAY CHECK'}, prov=man('menu6')))
add(Q('q-disp-tap', 'Tap the front panel gently with a finger, or watch as it warms up. Does the flicker change?',
      'A flicker that reacts to tapping or warmth is a cracked joint.', [
          A('Yes, it changes', 'o-disp-joints', 'yes', raises=['c-display-joints']),
          A('No, it does not change', 'o-disp-joints', 'no'),
          N('o-disp-joints', 'The solder joints are the usual cause either way.')],
      prov=gen('Mechanically sensitive intermittents indicate cracked solder joints.', 'high')))
add(Q('q-disp-darkdim', 'Is the display completely dark, or just dim?', 'Dark and dim have different causes.', [
    A('Completely dark, but the amplifier plays', 'o-disp-dark', 'dark', raises=['c-display-supply', 'c-ribbon']),
    A('Dim', 'q-disp-dimmer', 'dim', raises=['c-tube', 'c-setting']),
    A('Dark, and nothing else works either', 'q-dead-1', 'all-dead'),
    N('q-disp-dimmer', 'Check the dimmer setting first; it is free.')], prov=man('display-data', basis='display fault guide (pdfPage 23-24 extraction)')))
add(Q('q-disp-dimmer', 'Check SET MENU 12 DIMMER. Is it set below 0?', 'The dimmer can be turned down to –4.', [
    A('Yes, it was turned down', 'o-fixed-user', 'yes', raises=['c-setting']),
    A('No, it is at 0', 'q-disp-dim-even', 'no', lowers=['c-setting']),
    N('q-disp-dim-even', 'Go on.')], prov=man('set-dimmer')))
add(Q('q-disp-dim-even', 'In DIAG menu 6, is the full-brightness step brighter than the half-brightness step, and is the dimness even across the display?',
      'Even dimness that still changes between the two steps points to an aged tube or low heater voltage; uneven dimness points to joints at the tube’s ends.', [
          A('Evenly dim, but full is brighter than half', 'o-disp-dim', 'even', raises=['c-tube', 'c-display-supply']),
          A('Dimmer towards one end', 'o-disp-joints', 'uneven', raises=['c-display-joints']),
          A('No difference between full and half', 'o-disp-dim', 'nodiff', raises=['c-display-supply', 'c-display-driver']),
          N('o-disp-dim', 'The display guide covers all three.')],
      diag={'menu': 6, 'subMenu': 'DISPLAY CHECK'},
      prov=der('display fault guide (data/manual/display.json faultGuide) and menu 6 sequence (pdfPage 20)', 'medium', 'menu6')))
add(Q('q-disp-partial', 'Which part is missing?', 'Each missing pattern belongs to a particular chip, line or pin.', [
    A('The whole bottom line is blank or garbled', 'q-disp-line2', 'line2', raises=['c-display-driver', 'c-ic5']),
    A('The whole top line or the symbols', 'o-disp-line1', 'line1', raises=['c-display-driver', 'c-display-joints']),
    A('Single dots, a column or a stripe', 'o-disp-segments', 'dots', raises=['c-display-joints']),
    N('o-disp-segments', 'Run DIAG menu 6 and look closely during the checkerboard step.')],
    prov=der('Two driver halves: IC902 upper row and symbols (CELA), IC901 lower row (CELB) (pdfPage 58)', 'high', 'sch-dsp3-drvA', 'sch-dsp3-drvB')))
add(Q('q-disp-line2', 'Are main left and right also silent or weak, or does MUTE not work on them?',
      'In the filmed repair, a damaged FUNCTION · IC5 caused both faults, because it shares a control wire with the bottom-line display chip.', [
          A('Yes', 'o-ic5', 'yes', raises=['c-ic5']),
          A('No, the sound is fine', 'q-disp-line2-mem', 'no', raises=['c-display-driver']),
          N('q-disp-line2-mem', 'Go on to the memory question.')],
      prov=der('Video repair (IC5 removal restored the bottom line) cross-checked: CEL2 drives IC3/IC4/IC5/IC8/IC9 on FUNCTION and, via R926, CELB of IC901 (lower row)', 'high', 'sch-func-ic5', 'sch-dsp3-drvB')))
add(Q('q-disp-line2-mem', 'Has it also been forgetting settings soon after being unplugged?',
      'Settings that vanish point to the memory capacitor C21 next to IC5. In the filmed repair the repairer suspected the C21 leak had damaged IC5, but was not sure.', [
          A('Yes', 'o-ic5', 'yes', raises=['c-c21', 'c-ic5']),
          A('No', 'o-disp-line2', 'no', raises=['c-display-driver', 'c-ribbon']),
          N('o-disp-line2', 'Go on to the display guide; it checks that corner of the board too.')],
      prov=ext(660, 'C21 residue and IC5 corrosion')))
add(Q('q-disp-garbled', 'Pull the mains plug for a minute, then switch on again. Does the display come back normal?',
      'A garble that clears on a restart points to the computer or its memory; one that stays points to the display wiring.', [
          A('Yes, it clears, but comes back sometimes', 'q-mem-1', 'clears', raises=['c-c21', 'c-ribbon']),
          A('No, it stays garbled', 'o-disp-line2', 'stays', raises=['c-ribbon', 'c-display-driver', 'c-ic5']),
          N('o-disp-line2', 'Go to the display wiring guide.')],
      prov=der('Both driver chips share SCK/SDT and /FLR from the main CPU through CB4/CB901 (pdfPage 57, 58)', 'medium', 'sch-dsp3-cpuif')))

# ================================================================== memory
add(Q('q-mem-1', 'Is SET MENU 9 MEMORY GUARD set to ON?',
      'MEMORY GUARD locks the settings so they cannot be changed. That can look like the amplifier not remembering.', [
          A('Yes, it was ON', 'o-fixed-user', 'on', raises=['c-setting']),
          A('No, it is OFF', 'q-mem-2', 'off', lowers=['c-setting']),
          N('q-mem-2', 'Go on.')], prov=man('set-memguard')))
add(Q('q-mem-2', 'When are the settings lost?', 'The memory is kept alive by a capacitor while unplugged. How long it lasts tells us its health.', [
    A('Within minutes or an hour of unplugging', 'o-c21', 'quick', raises=['c-c21']),
    A('Only after many days unplugged', 'o-c21-slow', 'slow'),
    A('Even while it stays plugged in', 'q-mem-3', 'plugged', raises=['c-standby']),
    N('o-c21', 'Test it: change one setting, unplug for an hour, plug in and check.')],
    prov=ext(0, 'owner’s settings lost within about 15 minutes of losing power; cured by replacing C21')))
add(Q('q-mem-3', 'Has the amplifier recently been serviced, and might DIAG have been left with menu 8 set to RESERVED?',
      'Leaving DIAG with menu 8 on RESERVED erases every setting at the next switch-on, on purpose.', [
          A('Yes, possibly', 'o-mem-preset', 'yes', raises=['c-setting']),
          A('No', 'o-mem-standby', 'no', raises=['c-standby', 'c-c21']),
          N('o-mem-preset', 'Check menu 8 now; it costs nothing.')], prov=man('menu8', 'diag-caution')))

# ================================================================== controls / remote
add(Q('q-ctrl-1', 'What does not respond?', 'The front keys and the remote reach the computer by different routes, but through the same cable.', [
    A('Front buttons only (the remote works)', 'q-ctrl-keys', 'keys', raises=['c-keys']),
    A('The remote only (front buttons work)', 'q-ctrl-remote', 'remote', raises=['c-remote']),
    A('Both buttons and remote', 'q-ctrl-both', 'both', raises=['c-ribbon', 'c-cpu']),
    A('A knob (volume or input) misbehaves', 'q-noise-1', 'knob', raises=['c-controls']),
    N('q-ctrl-keys', 'Try the front buttons first.')]))
add(Q('q-ctrl-keys', 'In DIAG menu 9 page 1, press each key behind the door. Does the KEY value change to the number in the guide?',
      'Each key gives the computer a different voltage. A wrong number means the key or its resistor chain is faulty.', [
          A('One key gives the wrong number or none', 'o-key-one', 'one', raises=['c-keys']),
          A('Several keys are wrong, or KEY is not 100 with no key pressed', 'o-key-ladder', 'many', raises=['c-keys', 'c-ribbon']),
          A('All numbers are right', 'q-ctrl-both', 'ok', lowers=['c-keys']),
          N('o-key-ladder', 'The keys guide explains how to read the numbers.')],
      diag={'menu': 9, 'subMenu': 'REC KEY THM'}, prov=man('menu9', 'menu9-reckey')))
add(Q('q-ctrl-remote', 'With fresh batteries, point the remote at a phone camera and press a key. Do you see a flashing light on the phone screen?',
      'Phone cameras can see the remote’s invisible infrared light. No flash means the remote itself is faulty.', [
          A('No flash', 'o-remote-handset', 'no', raises=['c-remote']),
          A('Yes, it flashes', 'o-remote-rx', 'yes', raises=['c-remote', 'c-ribbon']),
          N('o-remote-rx', 'Try another remote that controls Yamaha amplifiers if you have one.')],
      prov=gen('Infrared remote check with a digital camera.', 'high')))
add(Q('q-ctrl-both', 'Does POWER on the front still switch the amplifier on and off, and does the display change when you press keys?',
      'If nothing on the front responds, the cable that carries keys, remote and display to the computer is the first suspect.', [
          A('POWER works, but keys and remote change nothing', 'o-ctrl-ribbon', 'power-ok', raises=['c-ribbon', 'c-setting']),
          A('Nothing works, not even POWER', 'q-dead-1', 'nothing', raises=['c-cpu']),
          N('o-ctrl-ribbon', 'Check MEMORY GUARD first, then go to the guide.')],
      prov=der('CB901/CB4 carries KEY, REM, PSW, SCK/SDT/CEL1/CEL2 and /FLR (pdfPage 58 extraction: "A loose or oxidised cable here gives a blank display, dead keys, no remote - or all three")', 'high', 'sch-dsp3-cpuif')))

# ================================================================== noise on controls
add(Q('q-noise-1', 'Which control makes the noise?', 'Each control has its own cleaning method.', [
    A('The volume knob', 'o-clean-controls', 'volume', raises=['c-controls']),
    A('Tone, balance or bass extension', 'o-clean-controls', 'tone', raises=['c-controls']),
    A('The input selector or REC OUT selector', 'o-clean-controls', 'selector', raises=['c-controls']),
    A('None: it crackles when cables move, or on its own', 'q-noise-other', 'other', raises=['c-jacks', 'c-relay-contacts']),
    N('o-clean-controls', 'The cleaning guide covers all of them.')],
    prov=der('Controls from the parts lists: VR101 motorised master volume (FUNCTION, pdfPage 65), VR801/VR802 tone, VR803 balance, SW801 bass extension, SW301 input encoder, SW803 REC OUT selector (TONE CONTROL, pdfPage 78)', 'high', 'pcb-function-vr101', 'pcb-tonecon1')))
add(Q('q-noise-other', 'Does it crackle when you wiggle a cable at the back, or does it crackle and drop out on its own?',
      'Cable-related noise is the socket; noise on its own is usually a relay contact.', [
          A('When I move a cable', 'o-noise-jacks', 'cable', raises=['c-jacks']),
          A('On its own, sometimes with a channel dropping out', 'o-ns-relays', 'own', raises=['c-relay-contacts']),
          N('o-ns-relays', 'Relay contacts are the most common cause.')], prov=gen('Contact faults.', 'high')))

# ================================================================== digital
add(Q('q-dig-1', 'Which digital problem?', 'Digital sound passes through several chips; the symptom picks the chip.', [
    A('No sound from any digital input (analog works)', 'q-dig-basic', 'any', raises=['c-dir', 'c-source']),
    A('Only one digital socket is dead', 'o-dig-oneinput', 'one', raises=['c-jacks', 'c-dir']),
    A('Only Dolby Digital, DTS or AC-3 RF', 'q-dig-format', 'format'),
    A('Pro Logic doesn’t work', 'q-pl-1', 'pl', raises=['c-ac3', 'c-setting', 'c-source']),
    N('q-dig-basic', 'Start with the basic checks.')], prov=man('tc-digital')))
add(Q('q-dig-basic', 'Have you tried another cable, the other kind of digital socket (coaxial vs optical), and checked the player is set to send digital audio?',
      'Many “dead digital inputs” are a player setting or a cable.', [
          A('Yes, still nothing', 'q-dig-indicator', 'yes', lowers=['c-source']),
          A('One of those fixed it', 'o-fixed-user', 'fixed', raises=['c-source']),
          N('q-dig-indicator', 'Go on.')], prov=gen('Source-side checks for S/PDIF.', 'high')))
add(Q('q-dig-indicator', 'When the digital source plays, does the DIGITAL SOURCE indicator light on the display?',
      'The manual uses this indicator: if it stays off, the digital receiver is not locking onto the signal.', [
          A('No, it stays off', 'q-dig-status1', 'off', raises=['c-dir']),
          A('Yes, it lights, but there is no sound', 'o-dig-path', 'on', raises=['c-dac', 'c-ac3', 'c-subcpu'], lowers=['c-dir']),
          N('q-dig-status1', 'Read the status in DIAG instead.')], prov=man('menu10-check')))
add(Q('q-dig-status1', 'In DIAG menu 10 STATUS (1), is bit 0 of the second byte a 1? (The second pair of characters ends in an odd character: 1, 3, 5, 7, 9, B, D or F.)',
      'Bit 0 = 1 means the digital receiver has not locked: either the receiver chip or the digital input selector before it.', [
          A('Yes, it is 1 (odd)', 'o-dig-dir', 'one', raises=['c-dir']),
          A('No, it is 0 (even)', 'o-dig-path', 'zero', raises=['c-dac', 'c-subcpu']),
          N('o-dig-dir', 'The digital-input guide explains how to read the byte.')],
      diag={'menu': 10, 'subMenu': 'STATUS (1)'}, prov=man('menu10', 'menu10-check')))
add(Q('q-dig-format', 'Which format fails?', 'Each format has its own decoder.', [
    A('Dolby Digital (AC-3) through coaxial or optical', 'q-dig-ac3', 'ac3', raises=['c-ac3', 'c-source']),
    A('DTS', 'o-dts-board', 'dts', raises=['c-dts', 'c-source']),
    A('AC-3 RF from a LaserDisc player', 'o-rf-dem', 'rf', raises=['c-rf']),
    N('q-dig-ac3', 'Start with Dolby Digital.')], prov=man('tc-ac3', 'tc-dts', 'tc-rf')))
add(Q('q-dig-ac3', 'Is the player set to send Dolby Digital as “bitstream” (not converted to PCM), and does another Dolby Digital disc fail too?',
      'A player set to PCM output never sends Dolby Digital, so the amplifier cannot decode it.', [
          A('Yes, bitstream, and every disc fails', 'o-ac3-dec', 'yes', raises=['c-ac3'], lowers=['c-source']),
          A('Changing the player setting fixed it', 'o-fixed-user', 'fixed', raises=['c-source']),
          N('o-ac3-dec', 'The guide uses DIAG to tell whether the source is the problem.')],
      prov=man('tc-ac3src', basis='The source is usable for AC-3 only with the right status bits (pdfPage 13)')))

add(Q('q-pl-1', 'Are you playing a source recorded in Dolby Surround, with a PRO LOGIC program chosen and SET MENU 1A CENTER SP set to match your speakers?',
      'Pro Logic only finds centre and surround sound in a matrix-encoded (Dolby Surround) recording. Plain stereo music gives little surround, and with CENTER SP on NONE the centre goes to the main speakers on purpose.', [
          A('One of those was wrong; after correcting it Pro Logic works', 'o-fixed-user', 'fixed', raises=['c-setting', 'c-source']),
          A('All correct, and it still does not work', 'q-pl-diag4', 'correct', lowers=['c-setting', 'c-source']),
          N('q-pl-diag4', 'DIAG menu 4 tests the decoder without a Dolby Surround source.')],
      prov=man('tc-prologic', 'set-center', basis='Pro Logic decodes a two-channel matrix source (menu 4 text, pdfPage 18); SET MENU 1A CENTER SP')))
add(Q('q-pl-diag4', 'At low volume, run DIAG menu 4 PRO LOGIC (CENTER LARGE) with the same signal fed to left and right, such as a mono source. Where does the sound come from?',
      'Sound that is identical in left and right must be steered almost entirely to the centre. That tests the decoder on its own.', [
          A('Almost only from the centre', 'o-pl-ok', 'centre', lowers=['c-ac3'], raises=['c-source', 'c-setting']),
          A('The centre is silent; the others play', 'q-ns-center', 'centre-silent', raises=['c-output-stage', 'c-preamp'], lowers=['c-ac3']),
          A('Not steered: still from left and right, or from everywhere', 'o-pl', 'not-steered', raises=['c-ac3']),
          N('o-technician', 'If you cannot run DIAG, the case summary lets a technician run menu 4.')],
      do=DIAG_HOW + ' Press PROGRAM + until 4. PRO LOGIC; the first sub-menu is CENTER LARGE. Keep the volume low.',
      diag={'menu': 4, 'subMenu': 'CENTER LARGE'}, prov=man('menu4')))

# ================================================================== effects
add(Q('q-fx-1', 'What is wrong with the effects?', 'Silence, a wrong sound and a single program have different causes.', [
    A('Front effect speakers silent in every program', 'q-ns-effects', 'silent'),
    A('Rear speakers silent in every program', 'q-ns-rear', 'rear-silent'),
    A('Effects sound echoey, garbled or noisy', 'q-fx-garbled', 'garbled', raises=['c-sram', 'c-dac']),
    A('Only one program sounds wrong', 'o-fx-params', 'one-program', raises=['c-setting']),
    N('q-ns-effects', 'Check the settings first.')], prov=man('tc-sram', 'tc-evol')))
add(Q('q-fx-garbled', 'At low volume, in DIAG menu 2, is the sound bad in AC3→CDSP→SRAM but good in AC3PLav→CDSP?',
      'The first route uses the effect memory (SRAM); the second skips it. Comparing them points at the memory.', [
          A('Yes, bad only with SRAM', 'o-fx-sram', 'sram', raises=['c-sram']),
          A('Bad in both', 'o-fx', 'both', raises=['c-dac', 'c-ac3']),
          N('o-fx', 'The effects guide walks through menu 2.')],
      help='Keep the volume low and use an analog or ordinary PCM source. Do not choose CDSP DIRECT with a Dolby Digital or DTS source (it plays as loud noise), and do not use E. VOL FULL with speakers connected: it raises the centre, rear and front-effect outputs by up to about +21 dB.',
      diag={'menu': 2, 'subMenu': 'AC3→CDSP→SRAM vs AC3PLav→CDSP'}, prov=man('menu2', 'menu2-p16', 'tc-sram')))

# ================================================================== video / OSD
add(Q('q-vid-1', 'What is wrong with the picture?', 'The amplifier switches video and writes its menus over the picture; these are separate circuits.', [
    A('No picture through the amplifier at all', 'q-vid-none', 'none', raises=['c-video-path']),
    A('Picture fine, but no on-screen menus', 'q-vid-osd', 'osd', raises=['c-osd']),
    A('Picture rolls or flickers when menus appear', 'o-vid-sync', 'sync', raises=['c-osd']),
    A('Only one video input fails', 'o-vid-input', 'one', raises=['c-jacks', 'c-video-path']),
    N('q-vid-osd', 'Starting DIAG puts a menu on the TV, which tests the on-screen display.')], prov=man('blk-osd')))
add(Q('q-vid-none', 'Are the source and the TV both connected the same way (both S-video, or both composite yellow)?',
      'The amplifier switches S-video and composite separately and does not convert one to the other.', [
          A('No, they were mixed', 'o-fixed-user', 'mixed', raises=['c-setting']),
          A('Yes, same type, still no picture', 'o-vid-path', 'same', raises=['c-video-path']),
          N('o-vid-path', 'Try a source with both outputs.')],
      prov=der('Block diagram pdfPage 41: separate S-VIDEO and composite selector chains with their own MONITOR OUT', 'high', 'sch-video-selector')))
add(Q('q-vid-osd', 'Start DIAG. Does the DIAGNOSTIC MENU appear on the TV?',
      'The manual says DIAG puts its menu list on the monitor. If it does not appear, the on-screen-display circuit is at fault.', [
          A('No, nothing on the TV', 'o-vid-osd', 'no', raises=['c-osd']),
          A('Yes, the menu appears', 'o-vid-osd-ok', 'yes', lowers=['c-osd']),
          N('o-vid-osd', 'Check the TV is on the amplifier’s MONITOR OUT input.')],
      diag={'menu': 'opening message', 'what': 'DIAGNOSTIC MENU on the video monitor'}, prov=man('diag-opening')))

# ================================================================== after refurbishment
add(Q('q-refurb-1', 'What did you work on?', 'Each job has its own checks before the amplifier goes back in service.', [
    A('Power amplifiers, power supply or big capacitors', 'o-refurb-power', 'power'),
    A('FUNCTION, DSP or display boards', 'o-refurb', 'logic'),
    A('Now it has a new fault', 'q-triage', 'new-fault'),
    N('o-refurb', 'The full checklist covers everything.')], prov=gen('Post-repair verification.', 'high')))

# ================================================================== outcomes
J = lambda id, title, plain, journey, prov, **kw: O(id, 'journey', title, plain, prov, journey=journey, **kw)

add(O('o-stop-smoke', 'stop', 'Stop: unsafe. Unplug it now.',
      'Switch it off and pull the mains plug straight away, if you can reach it safely. If there are flames, or the plug or socket is hot or damaged, switch off at the wall or at the circuit breaker instead and keep away; call the fire service if anything is burning. Do not switch it on again to “see what happens”, and do not open it: the large capacitors inside can stay charged, and burning or smoke needs a repairer with the right equipment. Keep it unplugged, let it cool where it is, and take it and the case summary to a technician.',
      gen('Mains equipment safety; the manual warns of mains-connected parts and safety-critical components (pdfPage 3).', 'high'),
      stop='Unsafe: unplug, stay safe, get a technician', confidence='high', ifNotFixed='o-technician'))
add(O('o-technician', 'technician', 'Take it to a technician',
      'The checks you can do safely without tools have run out. Print the case summary: it lists every answer you gave, so a technician starts where you stopped.',
      gen('Escalation point of the wizard.', 'high'), confidence='high'))
add(O('o-fixed-user', 'info', 'A setting or a connection was the cause',
      'The fault went away after that change, so a setting or a connection was the cause, not a failed part. Note what you changed. Use the amplifier normally and watch: if the fault comes back, start again here. If the setting keeps changing back by itself, the memory capacitor may be failing: see “It forgets my settings”.',
      man('set-table'), confidence='high', ifNotFixed='q-mem-1'))
add(O('o-intermittent', 'info', 'It works for now: keep a note',
      'The fault has not come back. Note exactly what you were doing when it happened. The amplifier keeps the reason for its last shutdown, so if it happens again, read it straight away with DIAG before unplugging. Loose connectors and relay contacts often cause faults that come and go.',
      man('prot-history'), journeys=['j-diag-mode', 'j-speaker-relays'], confidence='low'))
add(J('o-wont-turn-on', 'Find out why it will not turn on', 'Work from the mains inwards: fuse, standby supply, computer, power relay.', 'j-wont-turn-on',
      der('Power-on chain read from schematics pdfPage 57 and 60 (schematic-p57.json, schematic-p60.json standby-supply)', 'medium', 'sch-video6-subps', 'sch-func-backup'),
      journeys=['j-fuses', 'j-first-power-up'], ifNotFixed='o-technician'))
add(J('o-first-power', 'Wake it up safely first', 'Before diagnosing anything, check a long-stored amplifier for leaks and damage with the plug out, then have it brought up through a current limiter (a dim-bulb tester, not a plain variac) with no speakers connected.', 'j-first-power-up',
      gen('Standard practice for stored vintage amplifiers.', 'high'), journeys=['j-opening-unit', 'j-settings-forgotten', 'j-idling-current'], confidence='high'))
add(O('o-speaker-wiring', 'info', 'The speaker wiring is shorting',
      'One cable or speaker is causing the trip. Switch off and pull the mains plug before you touch the wiring. Strip the cable ends back to clean copper, twist the strands tightly, make sure no strand touches the next terminal or the case, check the speaker meets the minimum impedance printed on the rear panel, and check the speaker on another amplifier. Reconnect with the power off, then test at low volume. If the amplifier showed I PROTECTION, that is exactly what this message is for.',
      man('prot-I', 'prot-history'), confidence='high', ifNotFixed='q-off-history'))
add(J('o-ip-internal', 'I PROTECTION: over-current inside', 'One of the seven power amplifiers is drawing far too much current. Stop switching it on: every attempt risks more damage.', 'j-protect-i',
      man('prot-I'), stop='Do not keep re-powering it', confidence='medium', journeys=['j-first-power-up', 'j-idling-current'], ifNotFixed='o-technician'))
add(J('o-ps', 'PS PRT: a supply voltage is wrong', 'An internal fuse, rectifier, regulator or connector has failed. The guide checks fuses and connectors first, then measures each rail.', 'j-protect-ps',
      man('prot-PS', 'tc-protect'), journeys=['j-fuses'], ifNotFixed='o-technician'))
add(J('o-ps-connectors', 'PS PRT after the unit was opened: check the connectors first', 'Reseat every cable that was unplugged, especially the flat cables #1, #3 and #4, before suspecting a failed part.', 'j-protect-ps',
      man('tc-protect', 'prot-other'), confidence='high', ifNotFixed='o-ps'))
add(J('o-dc', 'DC PRT: a power amplifier is putting DC on a speaker output', 'This almost always means a failed power-amplifier channel. Keep the speakers disconnected and do not keep switching it on.', 'j-protect-dc',
      man('prot-DC'), stop='Disconnect the speakers; do not keep re-powering it', journeys=['j-first-power-up', 'j-idling-current'], ifNotFixed='o-technician'))
add(O('o-tmp-vent', 'info', 'Give it room to breathe',
      'Switch it off and let it cool completely. Then give it ' + VENT + '. Use it normally only once it has that space. If it trips again even with that space, switch off, let it cool, and do not keep using it: take it and the case summary to a technician.',
      OM('Owner’s manual CAUTIONS ventilation clearance; TMP PRT over-temperature shutdown (service manual pdfPage 11)'), confidence='high', ifNotFixed='o-technician'))
add(J('o-tmp-sensor', 'TMP PRT when cold: check the temperature sensor and its lead', 'A broken or unplugged sensor lead makes the amplifier think it is overheating. The guide shows the two-wire lead #61 and the sensor TH601.', 'j-protect-tmp',
      der('THM < 5 % trips TMP PRT (pdfPage 21); TH601 on VIDEO (9) via #61 to FUNCTION CB13 (pdfPage 60, 57). An open sensor or lead pulls THM toward 0 V by the drawn circuit (my reading, medium confidence)', 'medium', 'menu9-thm', 'sch-video9-th601'),
      technician='Doubt: by the drawn circuit (PTC TH601 from +5 V into THM, 100 kΩ to ground) an open sensor or lead reads near 0 and trips TMP PRT, while a shorted one reads high. The DIAG text says a reading above 40 % means the detection system is suspect. Check continuity of TH601 and #61 in either case.',
      ifNotFixed='o-tmp-bias'))
add(J('o-tmp-fan', 'TMP PRT: the fan may not be running', 'Check that the fan turns and that its drive voltage arrives. Measure the drive only, with the set running; never feed the fan from an outside supply while it is plugged into MAIN (3). The motor itself is tested only with the set off, unplugged, discharged and CB108 disconnected.', 'j-fan', der('FAN CONTROL on MAIN (3), pdfPage 61', 'medium', 'sch-main-fan'), ifNotFixed='o-tmp-bias'))
add(J('o-tmp-bias', 'TMP PRT with good cooling: a channel may be running too hot', 'A qualified person measures the idling current of all seven channels, power on, in the safe order. One far above 6 mV, or climbing, is overheating its heat sink: switch off at once and repair it, do not trim it.', 'j-protect-tmp',
      man('idle-table', 'prot-TMP'), technician=BIAS_ORDER, journeys=['j-idling-current'], ifNotFixed='o-technician'))
add(O('o-off-nohistory', 'measure', 'It switches off but stores no reason',
      'No stored reason does not prove that no protection circuit tripped: the history is lost whenever the backed-up memory is lost, for example with a failing memory capacitor or after a long time unplugged. The cause may be a protection trip, the standby supply that keeps the computer running, or the power relay. Do not keep switching it on to watch. If you noticed how quickly it switched off (instantly, after 2 s, after 3 s, or when hot), note it in the case summary: it points to the circuit. A qualified technician should diagnose it.',
      der('No protection history stored; standby +MB, power-down detect PDT (IC1 pin 18) and PRY (pin 69) on FUNCTION (pdfPage 57); RY101 and driver on VIDEO (6) (pdfPage 60). Lost backup memory (C21) also erases history (pdfPage 11)', 'medium', 'sch-func-pdd', 'sch-video6-subps', 'prot-history'),
      technician='Measure +MB at FUNCTION CB9 pin 2 (11.3 V printed), +5BU at IC1 pins 8/47 (4.8 V), PDT IC1 pin 18 (4.7 V printed) and PRY (pin 69) at the moment of drop-out; then RY101 coil voltage (11.3 V printed) and Q101/Q102 on VIDEO (6).',
      measure={'what': 'Standby supply and power-relay drive', 'where': 'FUNCTION CB9 (+MB), IC1 pins 8, 18, 69; VIDEO (6) RY101 coil', 'expect': '+MB about 11.3 V, +5BU about 4.8 V, PDT about 4.7 V (printed values)', 'tool': 'multimeter', 'safety': 'live mains work'},
      journey='j-wont-turn-on', ifNotFixed='o-technician'))
add(J('o-ns-relays', 'The speakers are not being connected', 'Either the speaker relays have bad contacts, or the amplifier is keeping them open because it senses a fault in a power-amplifier channel.', 'j-speaker-relays',
      der('Speaker relay drive SRY and DC-detect PRD on the MAIN board (pdfPage 61, schematic-p61.json speaker-relay-drive and protection.PRD; FUNCTION CB1 pins 18, 20 on pdfPage 57)', 'medium', 'sch-main-relay', 'sch-func-cb1'),
      journeys=['j-one-channel-silent'], ifNotFixed='o-poweramp-channel'))
add(J('o-ns-preamp', 'The fault is in the preamplifier', 'The power amplifier works from MAIN IN, so the fault lies before it: on the FUNCTION board (switches, volume, level controls) or in the muting.', 'j-one-channel-silent',
      man('tc-footnote', basis='check before the volume (FUNCTION #7) and after it (FUNCTION #1), pre-out'), ifNotFixed='o-technician'))
add(J('o-ns-input', 'The fault is in the input section', 'Even the plain analog route is silent, so the source selector or the first stages are at fault.', 'j-one-channel-silent',
      der('MAIN BYPASS route (pdfPage 14) runs from the DSP (5) input selector through FUNCTION IC3 bypass input', 'medium', 'menu1', 'sch-dsp5-sel'), ifNotFixed='o-technician'))
add(J('o-ns-digital-only', 'Only the digital route is failing', 'The analog route works, so the fault is in the digital section on the DSP board. The digital guide uses DIAG menus 1, 2, 3 and 10 to find the chip.', 'j-no-digital',
      man('menu1', 'tc-digital'), ifNotFixed='o-technician'))
add(J('o-ic5', 'Suspect, not proven: FUNCTION · IC5 (LC78213)', 'These signs match the fault filmed in the repair video (main left and right silent, MAIN IN working, MUTE not working on them, bottom display line blank or settings lost), where replacing IC5 cured it. That makes IC5 a suspect, not a proven fault: the same signs can come from the coupler bars, the flat cable, the select line, a supply or another chip. First look at that corner of the FUNCTION board with the plug out and the capacitors checked discharged (corrosion, leaked fluid, C21). A technician then confirms it with measurements, power on, before IC5 is removed or replaced. Never remove IC5 to test the idea.', 'j-main-lr-silent',
      ext(735, 'the three clues and the IC5 diagnosis on the FUNCTION board'), journeys=['j-opening-unit', 'j-settings-forgotten', 'j-display-second-line'], confidence='low', ifNotFixed='o-ns-preamp'))
add(J('o-ns-lr-power', 'Both main channels fail even from MAIN IN', 'Something shared by main left and right after MAIN IN: their speaker relay, or both power amplifiers. Check the relay first.', 'j-speaker-relays',
      der('RY301 carries both MAIN L and MAIN R speaker contacts: block diagram relay column (pdfPage 41) and the MAIN sheet relays[] (schematic-p61.json, coil assignment medium confidence)', 'medium', 'blk-speaker-relay', 'sch-main-relay-contacts'), journeys=['j-one-channel-silent'], ifNotFixed='o-technician'))
add(O('o-speaker-fault', 'info', 'The speaker or its cable is faulty',
      'The amplifier channel is fine. Check the speaker cable for a break, the speaker’s own terminals, and try the speaker on another amplifier.',
      gen('Substitution test result.', 'high'), confidence='high'))
add(J('o-poweramp-channel', 'A power-amplifier channel has failed', 'A qualified person measures its idling current first, power on, in the safe order (a reading of 0 mV shows the output stage is not conducting: switch off at once), then follows the channel repair guide.', 'j-one-channel-silent',
      man('idle-table', 'idle-fig'), technician=BIAS_ORDER, journeys=['j-idling-current', 'j-protect-dc'], ifNotFixed='o-technician'))
add(J('o-ns-sub', 'The subwoofer output stage is silent', 'The subwoofer signal is made on the FUNCTION board (low-pass filters and level control). Check the rear sockets, then follow the preamp guide.', 'j-one-channel-silent',
      der('Bass-mix low-pass filters IC23-IC26 and subwoofer level LC7535 IC6/IC7 on FUNCTION (block diagram pdfPage 40-41, schematic pdfPage 57)', 'medium', 'sch-func-levels'), ifNotFixed='o-technician'))
add(J('o-fx', 'The effects are made wrongly', 'Use DIAG menu 2 to test the effect memory and the decoder route, then the level-control chips.', 'j-effects-wrong', man('tc-sram', 'tc-evol', 'menu2'), ifNotFixed='o-technician'))
add(J('o-fx-sram', 'Most likely: the effect memory (SRAM)', 'The sound is bad only on the route that uses the delay memory.', 'j-effects-wrong', man('tc-sram', 'menu2'), confidence='high', ifNotFixed='o-fx'))
add(O('o-fx-params', 'info', 'Reset that program’s parameters',
      'Each sound-field program keeps its own adjustable parameters. SET MENU 8 PARAMETER INITIALIZE returns a chosen program (1–12) to factory values.',
      man('set-table', basis='SET MENU 8 PARAMETER INITIALIZE, range PROGRAM 1-12'), confidence='high', ifNotFixed='q-fx-garbled'))
add(O('o-hum-groundloop', 'info', 'The hum comes in with a source',
      'Reconnect the sources one at a time to find the one that brings the hum. Cable-TV and satellite boxes are the usual culprits; a ground-loop isolator on the aerial cable usually cures it. The amplifier is fine.',
      gen('Ground-loop practice.', 'high'), confidence='high'))
add(O('o-hum-rear-ground', 'info', 'Reconnect the rear-panel ground',
      'The manual warns that when the rear panel is removed, the ground wire of the sockets comes loose. Reconnect it to the chassis (or with a lead wire while testing) and the hum should go.',
      man('dis-rear-ground-note'), confidence='high', journey='j-hum', ifNotFixed='q-hum-volume'))
add(J('o-hum', 'Track down the hum', 'The guide splits the sound path at the volume control and at MAIN IN, then checks the power-supply capacitors.', 'j-hum', gen('Hum fault-finding.', 'high'), ifNotFixed='o-technician'))
add(J('o-dist-bias', 'Check the idling current of that channel', 'Too little standing current gives a gritty edge on quiet sounds; none at all means the output stage is not working. A qualified person measures it, power on, in the safe order.', 'j-idling-current', man('idle-table'), technician=BIAS_ORDER, ifNotFixed='o-ns-relays'))
add(O('o-dist-all', 'measure', 'Measure the supply voltages',
      'Distortion on every channel and every route points to a supply that sags. A technician should measure the rails.',
      der('Rails printed on MAIN (3): about ±47.6 V (main/centre/rear amps) and ±27.2 V (front amps) (pdfPage 61, schematic-p61.json supply-b1/supply-b2). Low-level rails ±15 V, ±5 V, +5D1, +5D2 per PS PRT detail (pdfPage 11)', 'medium', 'sch-main-ps', 'prot-PS'),
      measure={'what': 'Supply rails', 'where': 'MAIN (3) +B1/-B1, +B2/-B2; VIDEO (3) regulators', 'expect': 'about +47.7 / -47.6 V and +27.2 / -27.3 V printed; low-level rails per PS PRT list', 'tool': 'multimeter', 'safety': 'live mains work'},
      journey='j-protect-ps', ifNotFixed='o-technician'))
add(J('o-disp-joints', 'Re-solder the display’s pins', 'This is the well-known DSP-A1 flicker: cracked solder on the display tube’s 138 pins on the DSP (3) board. No parts needed, just solder.', 'j-display-flicker',
      ext(365, 'cracked joints and re-soldering'), confidence='medium', journeys=['j-display-second-line'], ifNotFixed='q-disp-partial'))
add(J('o-disp-line2', 'The bottom display line is not being driven', 'Check the lower-line driver chip IC901, the flat cable to the FUNCTION board and the chips that share its select wire, including FUNCTION · IC5.', 'j-display-second-line',
      man('sch-dsp3-drvB', 'sch-dsp3-cpuif'), journeys=['j-main-lr-silent'], ifNotFixed='o-technician'))
add(J('o-disp-line1', 'The top line or symbols are not being driven', 'The top line and every symbol are lit by IC902 and grid 16GA. Check the joints first, then IC902 and its select wire CEL1.', 'j-display-second-line',
      der('IC902 drives upper row and symbols (grid 16GA, tube pin 112) (pdfPage 58; display data pdfPage 23-24)', 'high', 'sch-dsp3-drvA'), journeys=['j-display-flicker'], ifNotFixed='o-technician'))
add(J('o-disp-segments', 'Some dots or symbols never light', 'A missing column is one grid pin; the same dot missing in every character is one anode line. Both are usually a solder joint at the tube.', 'j-display-flicker',
      der('display fault guide: one grid per character position, anode lines shared by a row (pdfPage 23-24 extraction)', 'high', 'menu6'), journeys=['j-display-dark-dim'], ifNotFixed='o-disp-line2'))
add(J('o-disp-dark', 'The display has no power', 'The amplifier plays, so the display’s own supplies (heater and negative grid supply) or its cable are missing.', 'j-display-dark-dim',
      man('sch-dsp3-fil', 'sch-dsp3-drvA'), journeys=['j-buttons-remote'], ifNotFixed='o-technician'))
add(J('o-disp-dim', 'The display is dim', 'Either the tube has worn out, or its heater voltage is low. Measure before buying a new tube.', 'j-display-dark-dim', man('sch-dsp3-fil'), ifNotFixed='o-technician'))
add(J('o-c21', 'Replace the memory capacitor C21', 'The 0.047 F (47,000 µF) 5.5 V capacitor on the FUNCTION board keeps the settings while unplugged. When it fails they vanish within minutes. Check the chip next to it (IC5) for corrosion at the same time.', 'j-settings-forgotten',
      ext(572, 'C21 replacement'), confidence='high', journeys=['j-main-lr-silent'], ifNotFixed='o-mem-standby'))
add(O('o-c21-slow', 'info', 'Probably normal, but C21 is ageing',
      'A memory that survives a day or more unplugged is still working. How long it should last is in the owner’s manual, which the research task is still checking. If the time keeps getting shorter, plan to replace C21.',
      gen('Super-capacitor back-up time falls as the part ages; the specified retention is not in the service manual.', 'medium'), journey='j-settings-forgotten', confidence='low'))
add(O('o-mem-preset', 'diag', 'Set DIAG menu 8 to INHIBIT',
      'Start DIAG, go to menu 8 PRESET and make sure it shows INHIBIT, then leave DIAG. RESERVED erases all settings at the next switch-on, on purpose.',
      man('menu8', 'diag-caution'), diag={'menu': 8, 'subMenu': 'INHIBIT'}, confidence='high', ifNotFixed='o-mem-standby'))
add(O('o-mem-standby', 'measure', 'Check the standby 5 V supply',
      'If settings vanish even while plugged in, the always-on supply to the computer is dropping out. A technician should measure it.',
      der('+MB from VIDEO (6) via CB9 to IC2 AN78N05, OUT 5.5 V, then D9 to +5BU held by C21 (pdfPage 57)', 'medium', 'sch-func-backup'),
      technician='+MB at CB9 pin 2 (11.3 V printed); IC2 OUT 5.5 V, COM 0.6 V (raised by D8); +5BU at IC1 pins 8/47 about 4.8 V; check D9, C21, and T101/D101/C101 on VIDEO (6).',
      measure={'what': '+MB and +5BU', 'where': 'FUNCTION CB9, IC2, IC1 pin 8', 'expect': '11.3 V, 5.5 V, 4.8 V (printed)', 'tool': 'multimeter', 'safety': 'live mains work'},
      journey='j-settings-forgotten', ifNotFixed='o-technician'))
add(J('o-key-one', 'One front key is faulty', 'Usually a worn tact switch (SKHVAA) or a cracked solder joint under it.', 'j-buttons-remote', man('menu9-reckey'), confidence='high'))
add(J('o-key-ladder', 'The key resistor chain or its cable is faulty', 'Several keys read wrongly, so check the resistor chain and the flat cable before the switches.', 'j-buttons-remote', man('menu9-reckey'), ifNotFixed='o-ctrl-ribbon'))
add(O('o-remote-handset', 'info', 'The remote handset is faulty',
      'Clean the battery contacts (white or green crust is battery leakage), try again, and if there is still no flash the handset needs repair or a replacement. The amplifier itself is fine.',
      gen('IR camera test result.', 'high'), confidence='high'))
add(J('o-remote-rx', 'The remote sensor in the amplifier', 'The remote sends, so check the infrared sensor U901 behind the display window and its wire to the computer.', 'j-buttons-remote', der('U901 SPS-424-1 (pdfPage 58, parts pdfPage 74)', 'medium', 'sch-dsp3-remote'), ifNotFixed='o-ctrl-ribbon'))
add(J('o-ctrl-ribbon', 'Reseat the front flat cable', 'Keys, remote and display all travel through one flat cable between the FUNCTION and DSP (3) boards. Also check MEMORY GUARD is OFF.', 'j-buttons-remote', man('sch-dsp3-cpuif', 'set-memguard'), ifNotFixed='o-technician'))
add(J('o-clean-controls', 'Clean the controls', 'Contact cleaner and patience fix most crackling controls. The guide shows each one and how to check the selectors with DIAG afterwards.', 'j-clean-controls', man('menu9-reckey'), confidence='high'))
add(J('o-noise-jacks', 'Clean the sockets and coupler bars', 'Clean the RCA sockets, plugs and the MAIN/CENTER coupler bars.', 'j-clean-controls', gen('Contact cleaning.', 'high'), confidence='high'))
add(J('o-dig-oneinput', 'One digital socket is dead', 'Clean and test the socket and cable; then the guide checks the input buffer for that socket.', 'j-no-digital',
      der('Each coaxial/optical input has its own buffer (IC20, IC21, IC28) before the digital input selector (block diagram pdfPage 40)', 'medium', 'blk-digital-in')))
add(J('o-dig-dir', 'The digital receiver is not locking', 'Per the manual: either the digital receiver chip (DIR, YM3436) or the digital input selector.', 'j-no-digital', man('menu10-check', 'tc-dir'), ifNotFixed='o-technician'))
add(J('o-dig-path', 'The digital signal arrives but is lost later', 'Use DIAG menu 2 to route around each chip and menu 11 to check the two computers agree.', 'j-no-digital', man('tc-path', 'tc-subcpu', 'tc-dac'), ifNotFixed='o-technician'))
add(J('o-ac3-dec', 'Dolby Digital decoding fails', 'DIAG menus 3 and 10 tell whether the stream is usable and whether the decoder (DSP · IC5 YSS249) reports errors.', 'j-no-digital', man('tc-ac3', 'menu3'), ifNotFixed='o-technician'))
add(J('o-dts-board', 'DTS decoding fails', 'Check the player’s DTS output setting, then the plug-in DTS board DSP (2) and its 20-wire cable. The DTS decoder is controlled, reset and clocked by the sub CPU on DSP (1) (IC1 HD6473257P, via CB7/CB301), not by the main CPU on the FUNCTION board, so DIAG menu 11 (sub CPU version) is worth a look too.', 'j-no-digital', man('tc-dts', 'sch-dsp2-cb'), ifNotFixed='o-technician'))
add(J('o-rf-dem', 'AC-3 RF input fails', 'With an AC-3 RF signal playing, DIAG menu 10 STATUS (1) bit 7 of the second byte (DEM MUTO) should read 0. A 1 means the RF signal is not being demodulated. First prove the source: the LaserDisc player set to AC-3 RF output, its RF lead in the AC-3 RF input, and a disc that has an AC-3 track. Only if the source is good is the RF input or its demodulator (PM4007) suspect.', 'j-no-digital', man('tc-rf', 'menu10'), ifNotFixed='o-technician'))
add(J('o-pl', 'Pro Logic decoder suspect', 'DIAG menu 4 did not steer a mono signal to the centre, so the Pro Logic decoder inside the YSS249 (DSP · IC5) or its route is suspect. This is a technician’s repair; DIAG menu 2 (with and without AC3PLav) helps separate the decoder from the routes after it.', 'j-pro-logic', man('tc-prologic', 'menu4'), journeys=['j-no-digital'], ifNotFixed='o-technician'))
add(J('o-pl-ok', 'The Pro Logic decoder works', 'DIAG menu 4 steered a mono signal to the centre, so the decoder is working. Go back to the source (a Dolby Surround recording, through an analog input or as ordinary PCM) and the settings (a PRO LOGIC program, CENTER SP, the rear level).', 'j-pro-logic', man('menu4'), confidence='medium', ifNotFixed='o-technician'))
add(J('o-vid-path', 'Video is not passing through', 'The video selector chips or the video amplifier on the VIDEO (1) board are at fault.', 'j-video-osd', man('sch-video-selector'), ifNotFixed='o-technician'))
add(J('o-vid-osd', 'The on-screen display is not working', 'The chip that writes text over the picture (VIDEO · IC12, M35013) or its control line is at fault.', 'j-video-osd', man('blk-osd'), ifNotFixed='o-technician'))
add(O('o-vid-osd-ok', 'info', 'The on-screen display works',
      'DIAG can draw on the TV, so the display chip and its connection work. Check the owner’s on-screen settings and that the source has a stable picture.',
      man('diag-opening'), confidence='medium', journey='j-video-osd'))
add(J('o-vid-sync', 'Picture rolls when menus appear', 'The on-screen display locks to the incoming picture. A PAL/NTSC mismatch or a sync-detector fault makes it roll.', 'j-video-osd',
      der('E/I (IC1 pin 77) internal/external sync, VSY (pin 80), SYNC SIGNAL DETECTOR Q12-15/IC14, PAL/NTSC SW301 on MAIN (R, T) (pdfPage 57, 41, 61)', 'medium', 'blk-osd')))
add(J('o-vid-input', 'One video input fails', 'Clean the socket and plug; then check that input’s path on the selector.', 'j-video-osd', gen('Contact cleaning first.', 'high')))
add(J('o-refurb', 'Run the after-repair checklist', 'Reseat everything, read DIAG, check each channel with test noise, and make sure menu 8 is right before you finish.', 'j-after-refurb', gen('Post-repair verification.', 'high'), confidence='high'))
add(J('o-refurb-power', 'First power-up after power-amp or supply work', 'A qualified person brings it up once through ' + LIMITER + ', with no speakers connected. Then, at normal mains voltage, the idling current of all seven channels is checked in the safe order and DC at the outputs is measured.', 'j-first-power-up',
      man('idle-table'), technician=BIAS_ORDER, journeys=['j-idling-current', 'j-after-refurb'], confidence='high'))

ENTRY_POINTS = [
    dict(id='ep-wont-turn-on', label='It won’t turn on', node='q-dead-1', group='power'),
    dict(id='ep-shuts-off', label='It turns on, then switches itself off', node='q-off-1', group='power'),
    dict(id='ep-i-protection', label='The display showed I PROTECTION', node='q-ip-1', group='power', display='I PROTECTION'),
    dict(id='ep-ps-prt', label='The display showed PS PRT', node='q-ps-1', group='power', display='PS PRT'),
    dict(id='ep-dc-prt', label='The display showed DC PRT', node='q-dc-1', group='power', display='DC PRT'),
    dict(id='ep-tmp-prt', label='The display showed TMP PRT', node='q-tmp-1', group='power', display='TMP PRT'),
    dict(id='ep-no-sound', label='No sound from some or all speakers', node='q-ns-scope', group='sound'),
    dict(id='ep-main-lr', label='Main left and right are silent or weak', node='q-ns-lr', group='sound'),
    dict(id='ep-one-channel', label='One speaker or one pair is silent', node='q-ns-pair', group='sound'),
    dict(id='ep-distortion-hum', label='One channel distorted, or hum', node='q-dist-kind', group='sound'),
    dict(id='ep-display', label='Display flickers, blank line, dim or garbled', node='q-disp-kind', group='front'),
    dict(id='ep-forgets-settings', label='It forgets my settings', node='q-mem-1', group='front'),
    dict(id='ep-controls', label='Buttons or remote not responding', node='q-ctrl-1', group='front'),
    dict(id='ep-digital', label='Digital input, Dolby Digital, DTS or AC-3 RF problems', node='q-dig-1', group='sound'),
    dict(id='ep-dsp-effects', label='Surround effects wrong or missing', node='q-fx-1', group='sound'),
    dict(id='ep-video', label='Picture or on-screen display problems', node='q-vid-1', group='other'),
    dict(id='ep-noise-controls', label='Noise or crackle on volume or switches', node='q-noise-1', group='sound'),
    dict(id='ep-smoke', label='It smells or smokes', node='o-stop-smoke', group='power', urgent=True),
    dict(id='ep-after-refurb', label='After refurbishment: what to check', node='q-refurb-1', group='other'),
    dict(id='ep-stored', label='It has been stored for years', node='o-first-power', group='other'),
    dict(id='ep-not-sure', label='Something else / not sure', node='q-triage', group='other'),
]
