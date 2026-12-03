from pathlib import Path

path = Path(__file__).with_name("T12-build-d.py")
s = path.read_text()

a = s.index('G.append(R("audio-mute"')
b = s.index('G.append(R("center-output-amp"', a)
s = s[:a] + '''G.append(R("audio-mute", "Main L/R and centre fold-down mute", [5500, 1190, 1120, 670], "muting",
  "Two transistor switches silence the main stereo signals. Two more silence the centre sound that can be sent to the main speakers. All four get the same mute command.",
  "IC5 pin 21 (5.1 V) switches to pin 20 (5.0 V printed), then R246 1 kΩ feeds the common mute line and CB8 AMT (position 15). "
  "R262 100 kΩ and C242 1 µF/50 V tie that line to the negative rail. R279/R280 and R289/R290 (10 kΩ each) feed the four bases. "
  "Q105/Q106 shunt the separate centre fold-down branches through R277/R282 (330 Ω). Those branches originate after C231, split through R276/R283 (10 kΩ), "
  "and continue via C240/C241 and R286/R293 (4.7 kΩ) to IC5 pins 5/26. Q107/Q108 shunt the main L/R feeds through R288/R291 (91 Ω) "
  "after series R287/R292 (1.8 kΩ), ahead of C252/C253 and IC22. All four bases are annotated −13.8 V and the grounded terminals 0 V.",
  printedLabel="AUDIO MUTE",
  keyComponents=[KC("Q105", "D1915F(S/T)", "Left centre fold-down shunt", [6260, 1530]), KC("Q106", "D1915F(S/T)", "Right centre fold-down shunt", [6260, 1607]),
                 KC("Q107", "D1915F(S/T)", "Main L shunt", [6492, 1530]), KC("Q108", "D1915F(S/T)", "Main R shunt", [6492, 1607]),
                 KC("IC5", "LC78213", "AUDIO MUTE CONTROL section (pins 21, 20)", [5554, 1230]), KC("R246", "1K", "Series resistor of the mute command", [5694, 1230])],
  signalsIn=[{"name": "Main L, R", "from": "hpf-main"}, {"name": "Centre fold-down feed", "from": "center-output-amp"}, {"name": "Mute command", "from": "IC5 pins 21/20"}],
  signalsOut=[{"name": "Main L, R and the centre mix feeds", "to": "main-output-amp"}, {"name": "AMT", "to": "CB8"}],
  supplies=["5.1 V mute feed", "−15 V mute bias"],
  voltages=[V("Q105 base", "-13.8", [6180, 1550]), V("Q106 base", "-13.8", [6180, 1575]),
            V("Q107 base", "-13.8", [6410, 1550]), V("Q108 base", "-13.8", [6410, 1575]),
            V("IC5 pin 21", "5.1", [5487, 1208]), V("IC5 pin 20", "5.0", [5612, 1208])],
  failureModes=[
    FM("Both main channels silent or heavily attenuated while other channels play", ["IC5", "R246", "Q107", "Q108", "C242"],
       "A shared mute control fault can hold both main shunts on. A shorted or leaky shunt can affect one channel.",
       "Compare the audio at IC21 pins 1 and 7, the Q107/Q108 shunt nodes and IC22 pins 1 and 7. Watch the shared mute line and base voltages while toggling MUTE. Compare with the printed −13.8 V baseline and check the IC5 bus if the line stays fixed.", "high")]))

G.append(R("main-output-amp", "Main L/R output amplifiers with FRONT MIX / CENTER NONE summing", [6630, 1310, 370, 710], "preamp",
  "The last amplifier stage sends the main left and right signals to the power-amplifier board. It can add the sound meant for front effect speakers or the centre speaker to the main pair.",
  "IC22 µPC4570G2 inverting summers. Main L passes C252 and R298 (1.5 kΩ) to pin 2, with R297 (3.3 kΩ) and C260 in feedback. "
  "Main R passes C253 and R299 (1.5 kΩ) to pin 6, with R300 (3.3 kΩ) and C261 in feedback. "
  "FRONT MIX feeds from IC27 pin 1 through R296 to IC5 pin 4 and from IC27 pin 7 through R301 to IC5 pin 27 (both 3.3 kΩ). "
  "CENTER NONE injects the centre output through R286/R293 into IC5 pins 5/26. R312/R313 (100 kΩ) reference those centre branches to ground. "
  "IC5 commons 6 and 25 feed IC22 inputs 2 and 6 respectively. IC22 pins 1 and 7 feed CB1 L and R.",
  printedLabel="FRONT MIX / CENTER NONE",
  keyComponents=[KC("IC22", "µPC4570G2", "Main L output (pins 2, 3, 1)", [6845, 1458]), KC("IC22", "µPC4570G2", "Main R output (pins 6, 5, 7)", [6845, 1678]),
                 KC("IC5", "LC78213", "Mix switch, L (pins 4, 5, 6)", [6705, 1388]), KC("IC5", "LC78213", "Mix switch, R (pins 27, 26, 25)", [6705, 1748])],
  signalsIn=[{"name": "Main L/R and centre fold-down", "from": "audio-mute"}, {"name": "Front-effect mix taps", "from": "front-output-buffer"}],
  signalsOut=[{"name": "L, R", "to": "CB1"}], supplies=["+15", "-15"],
  voltages=[V("IC22 pin 8", "14.1", [6845, 1410]), V("IC22 pin 4", "-14.0", [6845, 1722])],
  failureModes=[FM("One main channel dead at the pre-out or power-amp input", ["IC22", "R298", "R299"],
       "An open summing path or failed op-amp half can lose one channel before CB1.",
       "Check 0 V DC at IC22 pins 1 and 7 and compare audio at IC21 and IC22 outputs.", "medium")]))

''' + s[b:]
a = s.index('G.append(R("center-mute"')
b = s.index('G.append(R("post-volume-amp-front"', a)
s = s[:a] + '''G.append(R("center-mute", "Centre feed switch for bass mixing", [3860, 2680, 180, 340], "muting",
  "This switch controls whether the centre channel feeds the bass-mix network, which collects low sounds for the subwoofer outputs.",
  "Q109 2SD1915F (S/T) is in series between the IC15 centre output after C134 and the C input to the bass-mix resistor network. "
  "Its base node is wired directly to IC4 common pin 22 and also biased through R204 22 kΩ. IC4 pins 23 and 24 both terminate at −14.0 V.",
  keyComponents=[KC("Q109", "D1915F(S/T)", "Series switch in centre bass feed", [3932, 2762]), KC("R204", "22K", "Base bias resistor", [3980, 2850]),
                 KC("IC4", "LC78213", "Pin 22 switches base to pins 23/24", [3972, 2940])],
  signalsIn=[{"name": "Centre branch after C134", "from": "post-volume-amp-center-lfe"}, {"name": "Switch bias", "from": "IC4"}],
  signalsOut=[{"name": "Centre bass feed", "to": "bass-mix-resistor-network"}],
  voltages=[V("Q109 base", "-13.9", [3900, 2800]), V("Q109 collector", "0.1", [3865, 2726]), V("Q109 emitter", "0", [3980, 2726]),
            V("IC4 pins 23, 24", "-14.0", [3920, 2990])]))

''' + s[b:]
changes = [
    ('Q109", "Shunt', 'Q109", "Series'),
    ('"Which of pins 9 / 10 is the EXT input for rear R was not traced (pin 22 is confirmed as the DSP input for rear L by the grey REAR (L ch) path band)."', '"Right EXT (C117) is pin 10 and DSP (CB7 RR) is pin 9."'),
    ('"centre", "to": "center-mute, hpf-center"', '"centre", "to": "tone-control-insert and the centre bass-feed switch Q109"'),
    ('"centre", "from": "centre chain"', '"centre", "from": "post-volume-amp-center-lfe"'),
    ('"centre (after tone)", "to": "center-output-amp"', '"centre (after tone)", "to": "hpf-center"'),
    ('  uncertain=True, note="That the centre channel passes the tone board at this point is derived from the TIC / TOC pin names; the exact position of the tone insert in the centre chain was not traced.",\n', ''),
    ('"post-volume-amp-center-lfe", "level-control-center-swm", "LARGE/ SMALL H.P.F."', '"tone-control-insert", "level-control-center-swm", "LARGE/ SMALL H.P.F."'),
    ('"voltage", "Bus', '"voltage", "Bus'),
    ('and then through IC27 to the MAIN board', 'then directly to the MAIN board, with a separate IC27 mix tap'),
    ('"Shunt mute transistors", "refs": ["Q105", "Q107"]', '"Main L shunt Q107 via R288, then C252/R298 into IC22", "refs": ["Q107", "R288", "C252", "R298"]'),
    ('grey MAIN (L ch) path band on the sheet plus wire tracing; the order tone insert -> HPF -> mute -> IC22 follows the left-to-right layout and was not traced wire by wire', 'Grey MAIN (L ch) path band and connector, filter, shunt and summing-node traces'),
    ('volume knob, make-up amplifier, mute, bass-cut filter for a SMALL centre speaker, its own electronic level trim, "\n              "the tone controls, and an output amplifier.', 'volume knob, make-up amplifier, tone controls, bass-cut filter for a SMALL centre speaker, electronic level trim and an output amplifier. A separate branch feeds the bass mix.'),
    ('{"region": "center-mute", "what": "Shunt mute Q109", "refs": ["Q109"]}', '{"region": "tone-control-insert", "what": "From C134 to CB11/CB12 and CB8 TIC; returns on TOC and continues to C159", "refs": ["CB11", "CB12", "CB8", "C134", "C159"]}'),
    ('    {"region": "tone-control-insert", "what": "TIC out, TOC back (tone board)", "refs": ["CB11", "CB12", "CB8"]},\n', ''),
    ('"confidence": "low", "basis": "stage positions and captions on the sheet; the order of the middle stages (mute, HPF, level control, tone insert) was not traced wire by wire"', '"confidence": "high", "basis": "Traced centre from C134 through TIC/TOC and C159 to IC19, IC6 and the final output stage"'),
    ('the electronic level trim and an output buffer.', 'the electronic level trim and then to MAIN. A separate buffer feeds the optional front mix.'),
    ('{"region": "front-output-buffer", "what": "IC27 (pins 2 -> 1)", "refs": ["IC27"]},\n    {"region": "output-connector-main", "what": "CB1 pin FL (or mixed into main L by IC5 when FRONT MIX is on)", "refs": ["CB1", "IC5"]}', '{"region": "output-connector-main", "what": "IC30 pin 7 feeds CB1 FL directly", "refs": ["IC30", "CB1"]},\n    {"region": "front-output-buffer", "what": "Separate FL tap via C238 and IC27 pin 1 to IC5 pin 4 for FRONT MIX", "refs": ["IC27", "IC5"]}'),
    ('"R39-R41"', '"R39–R44"'),
]
for old, new in changes:
    s = s.replace(old, new)
path.write_text(s)
