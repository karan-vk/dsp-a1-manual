import type { ReactNode } from 'react';
import { Link } from 'react-router';
import { Eye } from 'lucide-react';
import { Button, Callout, Explain, Section, SourceChip, Steps, type StepDef } from '../../ui/index.ts';
import { links } from '../../lib/links.ts';
import { cx } from '../../lib/utils.ts';
import { Derived, KeyLink, Part } from './bits.tsx';
import { MatrixHelper } from './MatrixHelper.tsx';
import type { FailureMode, RemoteData } from './model.ts';
import { useRemote, type RemotePulseKind, type UrlPatch } from './useRemote.tsx';
import s from './TroubleTab.module.css';

/** Inline "Show me" button that opens the 3D remote in the matching view and state. */
function ShowMe({ label, patch }: { label: string; patch: UrlPatch & { pulse?: RemotePulseKind } }) {
  const { showIn3D } = useRemote();
  return (
    <Button size="sm" variant="secondary" icon={<Eye size={14} />} onClick={() => showIn3D(patch)}>
      {label}
    </Button>
  );
}

interface SymptomDef {
  id: string;
  title: string;
  hint: string;
  /** Picks the matching entry of schematic.failureModes. */
  failure?: (f: FailureMode) => boolean;
  lede: string;
  steps: (d: RemoteData) => StepDef[];
}

type ExplainSource = Parameters<typeof Explain>[0]['source'];
const Two = ({ b, t, src }: { b: ReactNode; t: ReactNode; src?: ExplainSource }) => <Explain reading={false} beginner={b} technician={t} source={src} />;
const fmOf = (d: RemoteData, re: RegExp) => d.schematic?.failureModes?.find((f) => re.test(f.symptom));

export const SYMPTOMS: SymptomDef[] = [
  {
    id: 'dead',
    title: 'The remote does nothing at all',
    hint: 'No key works. No lamps.',
    failure: (f) => /no response from any key/i.test(f.symptom),
    lede: 'Start with the cheap checks. Power, reset and the clock are shared by every key, so a single fault there silences the whole remote.',
    steps: (d) => [
      {
        id: 'batteries',
        title: 'Fit two fresh AA alkaline cells',
        aside: <SourceChip src={d.model?.batteries?.src} what="batteries" />,
        body: (
          <>
            <Two
              b="Put in two new AA alkaline cells, matching the + and − marks. Make sure the battery cover pushes both cells firmly onto their contacts, and look for white or green crust from a leaked cell."
              t="2 × LR6 (1.5 V). Check polarity, contact spring tension and corrosion. The cover must hold the cells on their contacts."
              src={{ kind: 'general', basis: 'Standard first check for any battery-powered handset; cell type from the schematic, PDF p.85.', confidence: 'high' }}
            />
            <div className={s.links}>
              <ShowMe label="Show me the battery bay" patch={{ view: 'battery', pulse: 'battery' }} />
            </div>
          </>
        ),
      },
      {
        id: 'light-key',
        title: 'Press the LIGHT key on the side',
        aside: <Derived page={85} basis="The key lamps are driven by the same controller (IC1) that scans the keys, through IC3/IC4 and Q2 (schematic p.85)." />,
        body: (
          <>
            <Two
              b="If the key lamps come on, the batteries, the chip and its clock are alive; the fault is further along (the invisible infrared lamp, or the amplifier). If nothing lights, the remote itself is not starting up."
              t="LIGHT (K62) is scanned like any key and lights Z1–Z19 (lid open) or Z1–Z16 (closed) through IC3/IC4. Lamps lit ⇒ IC1 is running (VDD, reset and clock good) and the fault is the IR path (Q1/D1)."
            />
            <div className={s.links}>
              <ShowMe label="Show me LIGHT key (62)" patch={{ view: 'side', key: 62, pulse: 'light' }} />
            </div>
          </>
        ),
      },
      {
        id: 'known-command',
        title: 'Try a command that never needs teaching',
        aside: <SourceChip of={d.keyActions} what="action table" />,
        body: (
          <p className={s.p}>
            Close the lid, set the macro slider (SW 3) to <b>Off</b> and press <KeyLink no={23}>MUTE</KeyLink> or <KeyLink no={21}>VOLUME +</KeyLink> from about a metre away with a clear view of the amplifier’s front panel. These keys always send their built-in code (action <span className="mono">A</span>), so a result tells you the transmit path works.
          </p>
        ),
      },
      {
        id: 'camera',
        title: 'Look at the infrared lamp with a phone camera',
        aside: <SourceChip kind="general" basis="Many phone cameras show near-infrared light as a faint purple flash; some filter it out." confidence="medium" what="camera test" />,
        body: (
          <>
            <p className={s.p}>
              Point the camera at the remote’s front end and press a key. A flash on screen means the lamp <Part r="D1" /> is firing. Some cameras filter infrared, so no flash is not proof, and a flash does not prove the command is correct.
            </p>
            <div className={s.links}>
              <ShowMe label="Show me the IR emitter flash" patch={{ view: 'ir', cover: 'closed', sw3: 'OFF', key: 23, pulse: 'ir' }} />
            </div>
          </>
        ),
      },
      {
        id: 'battery-load',
        title: 'Meter: battery voltage while a key is pressed',
        aside: <SourceChip of={d.schematic?.regions?.find((r) => r.id === 'power-supply')} what="power supply" />,
        body: (
          <Two
            b="Two cells in series should read about 3 V. Watch the meter while you press a key: if it collapses, the cells are tired or a contact is poor."
            t="BAT ≈ 3 V nominal. Check sag during transmit (C1 47 µF reservoir). Then VDD after R1 47 Ω / C3 220 µF."
          />
        ),
      },
      {
        id: 'reset-clock',
        title: 'Meter / scope: reset released and 4 MHz clock running',
        aside: <SourceChip of={fmOf(d, /no response from any key/i)} what="failure mode" />,
        body: (
          <p className={s.p}>
            IC2 (a 2.1 V detector) holds the controller in reset while the supply is low; at <Part r="T4" /> the RESET line must be released (high). Then check the 4 MHz resonator <Part r="X1" /> at <Part r="T3" /> with a high-impedance probe: an ordinary probe can stop it oscillating.
          </p>
        ),
      },
    ],
  },
  {
    id: 'some-keys',
    title: 'Some keys do nothing',
    hint: 'One key, a few keys, or a whole row.',
    failure: (f) => /one key or a group/i.test(f.symptom),
    lede: 'The keys share wires in a grid. One bad contact silences one key; a bad shared wire silences several. Mark the dead keys to see which it looks like.',
    steps: (d) => [
      {
        id: 'bank',
        title: 'Rule out the lid, the bank and the macro slider first',
        aside: <SourceChip of={d.keyActions} what="key action table" />,
        body: (
          <>
            <Two
              b="Many “dead” keys are not dead. Keys under the lid do nothing while it is closed. With the lid open, keys in banks B and C may send only what you have taught them; an untaught key sends nothing. Set the bank slider (SW 2) to A and try again."
              t="Actions G/GS (learned only) transmit nothing with an empty slot: TV POWER, VCR POWER, and keys 28–58 in banks B/C where printed GS. Lid closed ⇒ keys 24–60 and 64 produce nothing (a dash in the table)."
              src={{ kind: 'derived', src: { pdfPage: 87 }, basis: 'Action legend and rows on PDF p.87.', confidence: 'high' }}
            />
            <div className={s.links}>
              <ShowMe label="Show me keys under the lid" patch={{ view: 'front', cover: 'closed', key: 28, pulse: 'lid' }} />
              <ShowMe label="Show me bank slider SW 2" patch={{ view: 'side', cover: 'open', sw2: 'A', pulse: 'bank' }} />
            </div>
          </>
        ),
      },
      {
        id: 'matrix',
        title: 'Mark the failing keys in the matrix',
        body: <MatrixHelper />,
      },
      {
        id: 'contact',
        title: 'Remove the batteries and inspect the contacts',
        aside: <SourceChip of={fmOf(d, /one key or a group/i)} what="failure mode" />,
        body: (
          <Two
            b="Take the cells out and open the case. Look at the pad of each failing key and the copper track under it for wear, dirt or a crack. Compare it with a neighbouring key that still works."
            t="Compare other keys in the same SCN row and SEN column. With batteries out, inspect the contact (K-n) and its traces; check IC1 joints and T1 (SCN0, pin 45) / T2 (SEN0, pin 3)."
          />
        ),
      },
      {
        id: 'sliders',
        title: 'If the sliders misbehave too, suspect a shared sense line',
        aside: <Derived page={85} basis="Slide switches reach IC1 through D4/D5 onto the SEN lines, scanned by PA7 (switch wiring, p.85)." />,
        body: (
          <p className={s.p}>
            The four slide switches (lid, bank, macro, set-menu/parameter) are read through the same sense lines as the keys, via diodes <Part r="D4(1/2)">D4</Part> and <Part r="D5(1/2)">D5</Part> and controller pin 33 (PA7). If a whole sense column is dead, the matching slider position can also go undetected, for example the remote ignoring that the lid is open.
          </p>
        ),
      },
    ],
  },
  {
    id: 'learning',
    title: 'Learning does not work, or learned commands vanish',
    hint: 'It will not copy a command, or forgets it after new batteries.',
    failure: (f) => /learning fails/i.test(f.symptom),
    lede: 'Only some keys can learn, and only in some banks. Check that first; then the light sensor that reads the other remote; then the small reserve supply that keeps the memory alive.',
    steps: (d) => [
      {
        id: 'which-keys',
        title: 'Is this key allowed to learn, in this bank?',
        aside: <SourceChip of={d.learningMacro} what="learning table" />,
        body: (
          <Two
            b={
              <>
                Only <KeyLink no={15}>TV POWER</KeyLink> and <KeyLink no={16}>VCR POWER</KeyLink> (any bank) and the keys under the lid from 28 to 58 (banks <b>B and C only</b>) can learn. Bank A never learns, and the source keys, volume, ring and the other power keys cannot learn at all.
              </>
            }
            t="Learn ○ (one slot): keys 15, 16. Learn ● (two slots, SW 2 = B, C): keys 28–58. × elsewhere. The printed legend says SW3 for A/B/C; SW 2 is meant."
            src={{ kind: 'derived', src: { pdfPage: 87 }, basis: 'Learning legend and rows on PDF p.87 (legend wording discrepancy noted).', confidence: 'high' }}
          />
        ),
      },
      {
        id: 'procedure',
        title: 'Use the owner’s teaching procedure',
        body: (
          <p className={s.p}>
            The service manual shows the <KeyLink no={60}>LEARN</KeyLink> and <KeyLink no={64}>CLEAR</KeyLink> keys but gives no button-by-button teaching procedure, so none is given here. Follow the owner’s manual for the sequence.
          </p>
        ),
      },
      {
        id: 'donor',
        title: 'Try a known-good donor remote',
        aside: <SourceChip of={fmOf(d, /learning fails/i)} what="failure mode" />,
        body: (
          <Two
            b="Use a different remote that you know works, and a key that is allowed to learn. If it still fails, the light sensor in this remote is the suspect."
            t="Donor remote + permitted key. If it still fails, look for the received pulses at D2 and at RMIN (IC1 pin 16, through C9 100 pF). Suspects D2, R8, C9, IC1."
          />
        ),
      },
      {
        id: 'eye',
        title: 'Meter / scope: the learning sensor',
        aside: <SourceChip of={d.schematic?.regions?.find((r) => r.id === 'ir-receiver')} what="learning receiver" />,
        body: (
          <p className={s.p}>
            <Part r="D2" /> (a photodiode) is biased from VDD with <Part r="R8" /> as its load; <Part r="C9" /> couples the pulses to <Part r="IC1" /> RMIN. <Part r="D8" />, <Part r="R7" /> and <Part r="R6" /> limit the swing. With a donor remote pointed at it you should see pulse bursts at the signal node.
          </p>
        ),
      },
      {
        id: 'memory',
        title: 'Learned commands disappear after a battery change',
        aside: <SourceChip of={d.schematic?.rails?.find((r) => r.name === 'VDDR')} what="VDDR" />,
        body: (
          <>
            <Two
              b="A small capacitor keeps the memory alive for a short while when the cells are out. If learned commands vanish whenever you change the batteries, that reserve is not working."
              t="VDDR (IC1 pin 41) is fed through D6 and held up by C2 100 µF. Check D6, C2 and the joints. The manual gives no memory type and no backup duration."
            />
            <Callout tone="info" title="The RESET point.">
              The drawing in the battery compartment marks a RESET point, but the manual does not say how it is connected or whether it erases learned commands. Do not press it expecting to keep your codes.{' '}
              <SourceChip of={d.schematic?.figures?.find((f) => f.id === 'reset-drawing')} what="reset drawing" />
            </Callout>
          </>
        ),
      },
    ],
  },
  {
    id: 'amp',
    title: 'The amplifier ignores a remote that works',
    hint: 'The remote flashes, but the DSP-A1 does nothing.',
    lede: 'First prove the remote is good. Then follow the signal into the amplifier: the infrared receiver on the front board, the cable, and the main controller.',
    steps: () => [
      {
        id: 'prove',
        title: 'Prove the remote is good',
        body: (
          <p className={s.p}>
            Use the camera test and the MUTE / VOLUME check from <Link to="?tab=fix&symptom=dead" className={s.a}>“The remote does nothing at all”</Link>, or try the remote on another receiver. Check from about a metre away, aimed at the front panel, with fresh batteries. If the front-panel keys work but the remote does not, the receiver path below is the place to look.
          </p>
        ),
      },
      {
        id: 'safety',
        title: 'Open the amplifier safely',
        hazard: true,
        body: (
          <Callout tone="warn" title="Mains and standby supply.">
            The amplifier’s standby supply is live whenever it is plugged in, and the case holds mains-voltage parts. Unplug it before taking covers off, and read{' '}
            <Link to={links.safety()} className={s.a}>Safety first</Link> before any measurement with the unit powered.
          </Callout>
        ),
      },
      {
        id: 'u901',
        title: 'The infrared receiver U901 on the front board',
        aside: <SourceChip src={{ pdfPage: 58, bbox: [1150, 4100, 110, 170] }} what="U901 on DSP (3)" />,
        body: (
          <>
            <Two
              b="A small three-pin infrared receiver behind the front window turns the invisible flashes into pulses. It needs its 5 V supply, and its output should sit high and drop in bursts when you press a key on the remote."
              t="U901 SPS-424-1 on DSP (3): VC = +5M (standby 5 V, CB901 pin 4, with C910 10/16 to G), G = DG, VO → REM → CB901 pin 7. Output rests high and pulses low with the code. Check 5 V on VC and pulses on VO."
              src={{ kind: 'derived', src: { pdfPage: 58 }, basis: 'U901 and CB901 on the DSP (3) schematic, PDF p.58.', confidence: 'high' }}
            />
            <div className={s.links}>
              <Link to={links.schematic(58, { focus: [1150, 4100, 110, 170] })} className={s.linkBtn}>U901 on the DSP (3) schematic</Link>
              <Link to={links.part('DSP', 'CB901')} className={s.linkBtn}>CB901 in parts</Link>
            </div>
          </>
        ),
      },
      {
        id: 'cable',
        title: 'The cable to the main board',
        aside: <SourceChip src={{ pdfPage: 58 }} what="CB901" />,
        body: (
          <>
            <p className={s.p}>
              REM travels on <b className="mono">CB901 pin 7</b> to <b className="mono">CB4</b> on FUNCTION (1). The same 13-pin cable also carries +5M (pin 4), ground (pin 3), PSW (pin 8) and KEY (pin 5), so if the power button or front keys are also odd, suspect this cable or its connectors first.
            </p>
            <div className={s.links}>
              <Link to={links.schematic(57, { ref: 'CB4', board: 'FUNCTION' })} className={s.linkBtn}>CB4 on the FUNCTION schematic</Link>
            </div>
          </>
        ),
      },
      {
        id: 'cpu',
        title: 'The main controller input, IC1 pin 19',
        aside: <SourceChip src={{ pdfPage: 25 }} what="IC1 pin table" />,
        body: (
          <>
            <Two
              b="The amplifier’s main chip listens for the remote on one pin. It should rest high and flicker when you press a key on the remote. If the chip itself is not running (no display, no response to the front keys either), look at its supply, reset and clock instead."
              t="FUNCTION IC1 HD64F3337YF16 pin 19 = IRQ1 / REM, input, 4.9 V printed; 470 Ω series resistor R19. Check +5BU, /RES and the 8 MHz clock if the front keys are dead too."
              src={{ kind: 'derived', src: { pdfPage: 57 }, basis: 'REM net on FUNCTION and IC1 pin table, PDF pp.25 and 57.', confidence: 'high' }}
            />
            <div className={s.links}>
              <Link to={links.ic('function-ic1', 19)} className={s.linkBtn}>IC1 pin 19 (REM)</Link>
              <Link to={links.symptom('other')} className={s.linkBtn}>Amplifier dead or odd: guided troubleshooter</Link>
            </div>
          </>
        ),
      },
      {
        id: 'diag-keys',
        title: 'Which remote keys operate the DIAG menus?',
        aside: <SourceChip src={{ pdfPage: 12 }} what="DIAG key table" />,
        body: (
          <p className={s.p}>
            The manual lists which cursor and program keys on the remote step through the amplifier’s DIAG menus. See the{' '}
            <Link to={links.diagMenu()} className={s.a}>DIAG simulator</Link> for the menus themselves.
          </p>
        ),
      },
    ],
  },
  {
    id: 'weak',
    title: 'The remote has short range, or sends weakly',
    hint: 'The visible lamp flashes but the amplifier hardly reacts.',
    failure: (f) => /visible indicator works/i.test(f.symptom),
    lede: 'The visible TRANSMIT lamp and the invisible infrared lamp have separate drive paths, so the first can work while the second is weak or gone.',
    steps: (d) => [
      {
        id: 'fresh',
        title: 'Fresh cells and clean contacts',
        body: (
          <p className={s.p}>
            Tired batteries cut the infrared range long before the remote stops working, because the infrared lamp takes short, heavy pulses of current. Fit new cells and clean the battery contacts.{' '}
            <SourceChip kind="general" basis="C1 (47 µF) supplies the short, heavy current pulses of the IR LED (schematic p.85)." confidence="medium" />
          </p>
        ),
      },
      {
        id: 'camera',
        title: 'Look at the lamp with a phone camera',
        body: (
          <>
            <p className={s.p}>
              Compare its brightness with a known-good remote. No flash at all points at the infrared lamp <Part r="D1" /> or its driver; a dim flash points at the supply.
            </p>
            <div className={s.links}>
              <ShowMe label="Show me the IR emitter flash" patch={{ view: 'ir', cover: 'closed', sw3: 'OFF', key: 23, pulse: 'ir' }} />
            </div>
          </>
        ),
      },
      {
        id: 'drive',
        title: 'Meter / scope: sag and drive',
        aside: <SourceChip of={fmOf(d, /visible indicator works/i)} what="failure mode" />,
        body: (
          <Two
            b="Watch the battery voltage while you press a key, then compare the pulses leaving the chip with the pulses at the driver transistor. If the chip pulses but the lamp is dim or dark, the transistor, its resistor or the lamp is at fault."
            t="Check sag during transmit. Compare pulses at RMOUT (IC1 pin 44) and Q1 base via R4 220 Ω; D1 current through R2 2.0 Ω; C1 47 µF. Check D1 and its joints."
          />
        ),
      },
    ],
  },
  {
    id: 'lamps',
    title: 'Commands work, but the key lamps stay dark',
    hint: 'The amplifier answers; the keys do not light.',
    failure: (f) => /key lamps all dark/i.test(f.symptom),
    lede: 'The lamps are driven by their own pair of chips, switched through one shared transistor, so this fault does not touch the infrared side.',
    steps: (d) => [
      {
        id: 'both',
        title: 'Try the LIGHT key with the lid open and closed',
        aside: <SourceChip of={d.allKeyLighting} what="all-key lighting" />,
        body: (
          <>
            <p className={s.p}>
              Lid open lights Z1–Z19; lid closed lights Z1–Z16 (Z17–Z19 sit under the lid). Some ring lamps only light after the matching key has learned a command, so a dark lamp may be correct.
            </p>
            <div className={s.links}>
              <ShowMe label="Show me key lamps (LIGHT)" patch={{ view: 'front', cover: 'open', key: 62, pulse: 'light' }} />
            </div>
          </>
        ),
      },
      {
        id: 'drive',
        title: 'Meter: the shared switch and the two drivers',
        aside: <SourceChip of={fmOf(d, /key lamps all dark/i)} what="failure mode" />,
        body: (
          <Two
            b="All sixteen key lamps share one switching transistor. If every lamp is dark, check that transistor and the two lamp-driver chips."
            t="PA6 (pin 32) enables Q2 through R5 510 Ω; then check serial data, clock and reset at IC3/IC4 (74HC164). Suspects K62, Q2, R5, IC3, IC4."
          />
        ),
      },
      {
        id: 'zones',
        title: 'Open the lid: are the three zone lamps lit?',
        body: (
          <p className={s.p}>
            With the lid open the TAPE, CD and TUNER zone lamps (<Part r="LZ17" />, <Part r="LZ18" />, <Part r="LZ19" />) come from separate controller outputs (PA1–PA3). If they light while the key lamps do not, the fault is in the shared path (Q2, IC3, IC4), not in the controller.{' '}
            <Derived page={85} basis="Zone lamps are driven straight from PA1–PA3; key lamps share Q2/IC3/IC4 (schematic p.85)." />
          </p>
        ),
      },
    ],
  },
];

export function TroubleTab() {
  const { data, symptom, update, href } = useRemote();
  const cur = SYMPTOMS.find((x) => x.id === symptom) ?? null;
  return (
    <div className={s.root}>
      <Section title="What is the remote doing?" description="Pick the closest. Each path starts with checks that need no tools, then meter or scope checks. Ticks are saved on this device.">
        <div className={s.picker} role="group" aria-label="Symptom">
          {SYMPTOMS.map((x) => (
            <button key={x.id} type="button" className={cx(s.answer, cur?.id === x.id && s.answerOn)} aria-pressed={cur?.id === x.id} onClick={() => update({ symptom: x.id })}>
              <span className={s.aTitle}>{x.title}</span>
              <span className={s.aHint}>{x.hint}</span>
            </button>
          ))}
        </div>
      </Section>

      {cur ? (
        <Section title={cur.title} id={`fix-${cur.id}`} actions={<Link className={s.a} to={href({ symptom: null, dead: null })}>All symptoms</Link>}>
          <p className={s.lede}>{cur.lede}</p>
          <Steps id={`remote-fix-${cur.id}`} steps={cur.steps(data)} />
          <Suspects cur={cur} />
        </Section>
      ) : (
        <p className={s.small}>Not sure? Start with “The remote does nothing at all”: its first three steps need no tools.</p>
      )}

      <TestPoints />
    </div>
  );
}

function Suspects({ cur }: { cur: SymptomDef }) {
  const { data } = useRemote();
  const fm = cur.failure ? data.schematic?.failureModes?.find(cur.failure) : undefined;
  if (!fm) return null;
  return (
    <div className={s.suspects}>
      <h3 className="label">Parts the schematic points to</h3>
      <div className={s.suspectRow}>{fm.suspects?.map((r) => <Part key={r} r={r} />)}</div>
      {fm.why && (
        <p className={s.small}>
          {fm.why} <SourceChip of={fm} what="failure mode" />
        </p>
      )}
    </div>
  );
}

function TestPoints() {
  const { data } = useRemote();
  const tps = data.schematic?.testPoints ?? [];
  if (!tps.length) return null;
  return (
    <Section title="Test points on the remote board" actions={<SourceChip src={{ pdfPage: 85 }} what="test points" />}>
      <div className={s.tpBox}>
        <table className={s.tp}>
          <thead>
            <tr>
              <th scope="col">Point</th>
              <th scope="col">Measure</th>
              <th scope="col">Source</th>
            </tr>
          </thead>
          <tbody>
            {tps.map((t) => (
              <tr key={t.ref}>
                <th scope="row"><Part r={t.ref} /></th>
                <td>{t.on}</td>
                <td>{t.at && <SourceChip src={{ pdfPage: 85, at: t.at }} what={t.ref} />}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className={s.small}>Use a high-impedance probe on T3 (clock). <Derived page={85} basis="Test-point labels and the clock note on the schematic, PDF p.85." /></p>
    </Section>
  );
}
