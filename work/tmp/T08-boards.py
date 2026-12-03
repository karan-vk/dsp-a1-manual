# Plain-language and technician board summaries. Built against the view ids in T08-pNN.py.
DESCRIPTIONS = {
    'DSP (1)': ('DSP', 44, 56,
        'The main digital audio board receives sound through the rear digital jacks and prepares it for playback.',
        'Digital input receiver, AC-3 RF demodulator, surround processing, A/D and D/A conversion with analog output buffers.',
        'Upright along the right-hand side of the chassis, running forward from the rear panel.'),
    'DSP (2)': ('DSP', 43, 55,
        'This small board decodes DTS surround sound and passes the separate channels to the main digital board.',
        'DTS decoder daughterboard with IC301, program ROM, SRAM and a 20-pin interface to DSP (1).',
        'At the DSP (1) assembly, as shown in the internal view on PDF page 8.'),
    'DSP (3)': ('DSP', 42, 58,
        'This board lights the front display and receives commands from the remote and front buttons.',
        'V901 fluorescent display, IC901/IC902 display drivers, remote receiver U901 and front-panel key interface.',
        'Behind the front display window.'),
    'DSP (4)': ('DSP', 42, 58,
        'This strip carries seven front-panel buttons for input mode, effects, programs and settings.',
        'SW901–SW907 and resistor ladder return key state to DSP (3) over W902.',
        'Behind the front-panel key row.'),
    'DSP (5)': ('DSP', 43, 54,
        'This board carries the rear analog audio sockets and routes the chosen sound source onward.',
        'Analog input and selector PCB with rear RCA jack blocks PJ401–PJ404, phono amplifier and analog switches.',
        'Immediately inside the analog audio jack bank at the rear.'),
    'DSP (6)': ('DSP', 42, 58,
        'This small board carries the speaker impedance selector fitted to the Canadian model.',
        'SW701 selects the power-transformer wiring for the impedance setting. See the MAIN (3) circuit on PDF page 61.',
        'At the rear-panel impedance-selector opening.'),
    'FUNCTION': ('FUNCTION', 45, 57,
        'This board coordinates the controls and routes sound through the volume and preamplifier circuits.',
        'System microcontroller, analog switching and volume circuitry. Interfaces to DSP, VIDEO, MAIN and TONE CON boards.',
        'Upright, right of centre, between the right-hand heat sink and the DSP boards. Its front end reaches the front panel.'),
    'TONE CON (1)': ('TONE CON', 47, 59,
        'This board changes bass and treble and drives the headphone jack.',
        'IC801/IC803 tone stages, IC802 buffer and IC804 headphone amplifier with muting transistors.',
        'Behind the front-panel tone controls.'),
    'TONE CON (2)': ('TONE CON', 47, 59,
        'This board carries the bass, treble, balance and bass extension controls.',
        'VR801–VR803, SW801 and the passive tone network. CB803 links it to TONE CON (1).',
        'Behind the tone control knobs and bass extension switch.'),
    'TONE CON (3)': ('TONE CON', 47, 59,
        'The REC OUT knob chooses which source goes to the recording outputs.',
        'SW803 presents the recording-source selector state through links J881–J884 into TONE CON (2).',
        'Behind the REC OUT knob, in the cutout in TONE CON (2).'),
    'TONE CON (4)': ('TONE CON', 47, 59,
        'This board reads the input selector knob and drives the motor that turns the volume control.',
        'SW301 rotary encoder and IC302 volume motor driver connect via CB301 and CB302.',
        'Behind the INPUT SELECTOR knob.'),
    'TONE CON (5)': ('TONE CON', 47, 59,
        'This board passes sound from video sources between the analog audio and video boards.',
        'Passive connector and jumper board for the TV/DBS, LD and VCR audio paths.',
        'In the audio and video board harness. The layout gives no chassis callout for this board.'),
    'TONE CON (6)': ('TONE CON', 47, 59,
        'These front VIDEO AUX sockets accept picture and sound from an external device.',
        'PJ801 and JK801 route auxiliary composite video, stereo audio and S-video over W801–W803.',
        'At the VIDEO AUX socket bank on the front panel.'),
    'TONE CON (7)': ('TONE CON', 47, 59,
        'This board holds the front headphone socket.',
        'JK802 and CB805 connect to the headphone amplifier on TONE CON (1).',
        'Directly behind the front-panel PHONES jack.'),
}

def make_boards(pages, context):
    result = []
    grouped = {}
    for page in pages:
        for view in page['views']:
            grouped.setdefault(view['board'], []).append(view)
    for name, (family, layout, schematic, beginner, technician, where) in DESCRIPTIONS.items():
        views = grouped[name]
        connections = []
        for view in views:
            for link in view['connections']:
                connections.append({
                    'board': link['otherBoard'],
                    'via': link['connectorRef'],
                    'direction': link['direction'],
                    **({'carries': link['carries']} if link.get('carries') else {}),
                    'src': link['src'],
                })
        if name in {'TONE CON (2)', 'TONE CON (3)'}:
            connections.append({
                'board': 'TONE CON (3)' if name.endswith('(2)') else 'TONE CON (2)',
                'via': 'J881–J884', 'kind': 'derived',
                'basis': 'Four links drawn between TONE CON (2) and (3).',
                'confidence': 'high', 'src': context(47).src(),
            })
        models = list(dict.fromkeys(v['models'] for v in views))
        result.append({
            'name': name, 'family': family,
            'function': {'beginner': beginner, 'technician': technician},
            'whereInUnit': where, 'views': [v['id'] for v in views],
            'connectsTo': connections, 'variants': ' / '.join(models),
            'kind': 'derived', 'confidence': 'high',
            'basis': f'PCB layout on PDF page {layout}, schematic section on PDF page {schematic}, and internal view on PDF page 8 where applicable.',
            'src': views[0]['src'],
        })
    return result
