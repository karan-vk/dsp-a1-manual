import { useMemo } from 'react';
import { Link } from 'react-router';
import { useData } from '../../lib/data.ts';
import { links } from '../../lib/links.ts';
import type { PartsFile, RefsFile, Src } from '../../lib/types.ts';
import { Callout, EmptyState, Explain, Figure, Page, PageHeader, Ref, Section, Skeleton, SourceChip } from '../../ui/index.ts';
import {
  CheckMark, GuideSteps, NeedList, OnThisPage, ProcNav, RailCard, SafetyFirst, Split, SummaryStrip, useHashScroll, type GuideStep,
} from './kit/Kit.tsx';
import type { AdjustmentsFull, InternalView, OverviewSafety } from './kit/types.ts';
import {
  AC_OUTLETS, BIAS_ORDER, CURRENT_LIMITER, DC_SENSE, FAN_TEST, LIMITER_TRANSITION, RAIL_NAMES, RAIL_NAMES_NOTE, RESISTOR_CLASSES, SW701,
  VIDEO_SAFETY_TRANSISTORS,
} from '../../lib/safety-facts.ts';
import s from './Safety.module.css';

/** Printed rail voltages (schematic sheets; values read by the adjustments extraction). */
const RAIL_SRC_MAIN: Src = { pdfPage: 61, manualPage: 73 };
const RAIL_SRC_FRONT: Src = { pdfPage: 60, manualPage: 72 };
/** Parts-list WARNING printed at the head of the electrical parts list (verbatim in parts-a/parts-b.json). */
const CRITICAL_TEXT = 'Components having special characteristics are marked ⚠ and must be replaced with parts having specifications equal to those originally installed.';
const CRITICAL_SRC: Src = { pdfPage: 62, manualPage: 74, bbox: [1054, 307, 1205, 123] };

const BIG_CAPS = ['C111', 'C112', 'C113', 'C114'];

const TYPE_NAMES: Record<string, string> = {
  'R.CAR.FP': 'Fire-proof carbon-film resistors (not fusible)',
  TR: 'Transistors (power-amp drivers and outputs)',
  'R.FUS': 'Fusible resistors (designed to open)',
  'R.MTL.OXD': 'Metal-oxide resistors',
  FUSE: 'Fuses',
  'DIODE.BRG': 'Bridge rectifiers',
  IC: 'Integrated circuits',
  'R.MTL.PLAT': 'Metal-plate emitter resistors',
  'R.WW': 'Wire-wound emitter resistors',
  'R.MTL.FLM': 'Metal-film resistors (safety parts, not fuses)',
  'TRANS.PWR': 'Power transformers',
  TRANS: 'Transformers',
  RELAY: 'Relays',
  'SW.SLIDE': 'Slide switches',
  'C.CE': 'Ceramic capacitors',
  'CN.OUTLET': 'AC outlets',
};

/** Hazard map on the INTERNAL VIEW: callout number → what is dangerous there. */
const HAZARDS: { n: number; tone: 'danger' | 'accent' | 'signal'; what: string; why: string; anchor: string }[] = [
  { n: 1, tone: 'danger', what: 'Mains', why: 'The power cord lands here. Full mains voltage whenever the plug is in, even in standby.', anchor: 'mains' },
  { n: 7, tone: 'danger', what: 'Stored charge', why: 'The power-amp supply: fuses, rectifiers and the four big reservoir capacitors. Can stay charged after unplugging.', anchor: 'capacitors' },
  { n: 11, tone: 'accent', what: 'About ±48 V rails', why: 'Main, centre and rear power amplifiers between the heat sinks. Live during the idling-current adjustment.', anchor: 'rails' },
  { n: 9, tone: 'accent', what: 'About ±27 V rails', why: 'Front-effect power amplifier, lying over MAIN (1).', anchor: 'rails' },
  { n: 10, tone: 'accent', what: 'Supply capacitors', why: 'Low-voltage regulated supply. Smaller capacitors, still check them.', anchor: 'capacitors' },
  { n: 5, tone: 'signal', what: 'Static-sensitive', why: 'The main digital board. Chips here can be killed by a spark you cannot feel.', anchor: 'esd' },
  { n: 6, tone: 'signal', what: 'Static-sensitive', why: 'DTS decoder board, plugged onto DSP (1).', anchor: 'esd' },
];

const TOC = [
  { id: 'rules', label: 'The five rules' },
  { id: 'where', label: 'Where the danger is' },
  { id: 'mains', label: 'Mains' },
  { id: 'capacitors', label: 'Big capacitors' },
  { id: 'discharge', label: 'Discharging, step by step' },
  { id: 'rails', label: 'Power-amp rails' },
  { id: 'esd', label: 'Static (ESD)' },
  { id: 'first-power-up', label: 'First power-up after a repair' },
  { id: 'leakage', label: 'Leakage test' },
  { id: 'critical-parts', label: 'Safety-critical parts' },
  { id: 'lead', label: 'Lead solder' },
  { id: 'notices', label: 'The manual’s own notices' },
];

export function Component() {
  const ov = useData<OverviewSafety>('manual/overview');
  const iv = useData<InternalView>('manual/internal-view');
  const adj = useData<AdjustmentsFull>('manual/adjustments');
  const refs = useData<RefsFile>('refs');
  const parts = useData<PartsFile>('derived/parts');
  useHashScroll(!ov.loading);

  const notices = ov.data?.importantNotice ?? [];
  const esd = notices.find((n) => n.n === 5);
  const offNotice = notices.find((n) => n.n === 6);
  const warnNotice = notices.find((n) => n.n === 2);
  const critical = ov.data?.toServicePersonnel?.find((t) => t.n === 1);
  const leak = ov.data?.leakageTest;
  const chem = ov.data?.chemicalNotice;
  const railFact = adj.data?.idlingCurrent?.safety?.[0];

  const caps = BIG_CAPS.map((r) => ({ ref: r, e: refs.data?.refs[`MAIN:${r}`] }));
  const crit = useMemo(() => {
    const rows = (parts.data?.rows ?? []).filter((r) => r.safety);
    const byType = new Map<string, number>();
    const byBoard = new Map<string, number>();
    for (const r of rows) {
      byType.set(r.type ?? '?', (byType.get(r.type ?? '?') ?? 0) + 1);
      byBoard.set(r.board, (byBoard.get(r.board) ?? 0) + 1);
    }
    return { total: rows.length, byType: [...byType].sort((a, b) => b[1] - a[1]), byBoard: [...byBoard].sort((a, b) => b[1] - a[1]) };
  }, [parts.data]);

  const callouts = iv.data?.callouts ?? [];
  const fig = iv.data?.figure;

  const dischargeSteps: GuideStep[] = [
    {
      id: 'unplug',
      title: 'Switch off and pull the plug out of the wall',
      summary: 'Standby is not off. Unplug every other cable too.',
      body: (
        <p>
          The front button is marked <strong>STANDBY/ON</strong>: in standby, parts of the amplifier are still powered.
          Pull the mains plug from the wall socket, then unplug the speaker and signal cables so nothing else can feed it.
        </p>
      ),
      source: offNotice?.safetyNoteSrc && <SourceChip kind={offNotice.safetyNoteSrc.kind} basis={offNotice.safetyNoteSrc.basis} confidence={offNotice.safetyNoteSrc.confidence} />,
    },
    {
      id: 'wait',
      title: 'Wait, then open the top cover only',
      summary: 'Give the capacitors a few minutes to drain on their own.',
      body: (
        <p>
          In a healthy amplifier the circuits drain the big capacitors within minutes. A fault can stop that, so waiting is
          not proof; the meter in the next step is. Remove the top cover (<Link to={links.disassembly(1)}>Disassembly 1</Link>) and keep your hands out.
        </p>
      ),
      source: <SourceChip kind="general" confidence="high" />,
    },
    {
      id: 'measure',
      title: 'Measure the voltage on each big capacitor',
      summary: 'Meter on DC volts, range 100 V or more. One hand.',
      body: (
        <>
          <p>
            Set the meter to DC volts on a range of at least 100 V. Clip the black lead to the chassis, then touch the red
            probe to each terminal of the four reservoir capacitors on <strong>MAIN (3)</strong>:{' '}
            {caps.map((c, i) => (
              <span key={c.ref}>
                <Ref designator={c.ref} board="MAIN" showBoard={false} />
                {i < caps.length - 1 ? ', ' : ''}
              </span>
            ))}
            . Keep your other hand away from the chassis.
          </p>
          <p>Anything above about 5 V: go to the next step. Below that on every terminal: the supply is safe to touch.</p>
        </>
      ),
      source: <SourceChip kind="general" confidence="high" basis="Clip-lead, one-hand measuring is standard bench practice. The 5 V threshold is a conservative working figure, not a manual value." />,
    },
    {
      id: 'bleed',
      title: 'Drain any charge through a resistor, never a screwdriver',
      summary: 'About 220 Ω, 5 W or bigger, on insulated clip leads.',
      hazard: (
        <Callout tone="danger" title="No screwdrivers.">
          Shorting a 27 000 µF capacitor makes a bang and a spark, pits the tool, and can damage the capacitor and the
          circuit board tracks.
        </Callout>
      ),
      body: (
        <>
          <p>
            Clip a power resistor of about 220 Ω, rated 5 W or more, across the capacitor with insulated clip leads. Leave
            it there for at least 30 seconds, then take it off and measure again.
          </p>
          <p className={s.small}>
            Why 30 seconds: 220 Ω × 27 000 µF gives a time constant of about 6 s, and five time constants bring the voltage
            under 1 % of where it started.
          </p>
        </>
      ),
      source: <SourceChip kind="derived" confidence="medium" basis="RC time constant τ = R × C with C = 27 000 µF from the parts list (C111/C112, manual p.77). The resistor value is a common choice for a bleed resistor, not a manual value." />,
    },
    {
      id: 'recheck',
      title: 'Measure again, then touch',
      summary: 'Every terminal under about 5 V before your fingers go in.',
      body: <p>Repeat the measurement on all four capacitors. Re-check after any long pause: a large capacitor can recover a few volts on its own.</p>,
      source: <SourceChip kind="general" confidence="high" basis="Dielectric absorption: electrolytic capacitors can recover some voltage after being discharged." />,
    },
  ];

  const firstPowerSteps: GuideStep[] = [
    {
      id: 'check',
      title: 'Re-check all your work with the power off',
      summary: 'The manual’s own rule: recheck before you apply power.',
      body: offNotice ? <Explain text={offNotice.text} plain={offNotice.plain} /> : <p>Check every joint, connector and screw.</p>,
      source: offNotice?.src && <SourceChip src={offNotice.src} what="IMPORTANT notice" />,
    },
    {
      id: 'min',
      title: 'If you replaced output-stage parts, turn that channel’s trimmer to minimum',
      summary: 'Start from the lowest idling current, then set it properly later.',
      body: (
        <p>
          The schematic marks a <strong>MIN</strong> end beside each idling-current trimmer. Starting at minimum stops a
          new output stage from running hot on its first switch-on. Set the real value afterwards on the{' '}
          <Link to={links.adjustments()}>Adjustments</Link> page.
        </p>
      ),
      source: (
        <>
          <SourceChip src={RAIL_SRC_MAIN} what="MIN marks beside the trimmers" />
          <SourceChip kind="general" confidence="high" basis="Bringing up a repaired output stage at minimum bias is common practice; the manual does not print it." />
        </>
      ),
    },
    {
      id: 'limit',
      title: 'Power it through a current limiter (dim-bulb tester)',
      summary: 'A lamp in series with the mains limits the current if something is still wrong. A plain variac does not.',
      hazard: (
        <Callout tone="danger" title="Mains wiring.">
          Build or use a limiter only if you can wire mains equipment safely. A ready-made dim-bulb tester, or a variac with
          its own current limit, is the safer choice.
        </Callout>
      ),
      body: (
        <>
          <p>
            A dim-bulb limiter is an ordinary incandescent lamp (typically 60–100 W) wired in series with the amplifier’s
            mains supply. If there is a short, the lamp lights up and takes the voltage instead of the amplifier’s parts.
          </p>
          <p>{CURRENT_LIMITER.text}</p>
        </>
      ),
      source: <SourceChip kind="general" confidence="medium" basis={`${CURRENT_LIMITER.basis} Lamp size depends on the amplifier and the mains voltage.`} />,
    },
    {
      id: 'watch',
      title: 'Switch on and watch the lamp',
      summary: 'Bright flash, then a dim glow: normal. Stays bright: switch off.',
      body: (
        <>
          <p>
            The lamp flashes brightly while the capacitors charge, then settles to a dim glow. If it stays bright, switch off
            at once: something still draws too much current.
          </p>
          <p>
            On a lamp or a current-limited variac the amplifier may refuse to start or show a protection message. On its own
            that is not a fault: switch off and go on to the normal-voltage checks.
          </p>
        </>
      ),
      source: <SourceChip kind="general" confidence="medium" />,
    },
    {
      id: 'normal',
      title: 'Then on full mains: check the rails, then set the idling current',
      summary: 'Only after the lamp test passes.',
      body: (
        <>
          <p>{LIMITER_TRANSITION.text}</p>
          <p>
            {BIAS_ORDER.text} The adjustment itself is on the <Link to={links.adjustments()}>Adjustments</Link> page. Finish
            with the <a href="#leakage">leakage test</a> (120 V models).
          </p>
        </>
      ),
      source: (
        <>
          <SourceChip kind="general" confidence="high" basis={LIMITER_TRANSITION.basis} />
          {BIAS_ORDER.src && <SourceChip src={BIAS_ORDER.src} what="Idling-current table" />}
        </>
      ),
    },
  ];

  return (
    <Page width="wide">
      <PageHeader
        crumbs={[{ label: 'Procedures' }, { label: 'Safety first' }]}
        title="Safety first"
        lede="Read this before the cover comes off. It says what inside this amplifier can hurt you or wreck it, and how to make it safe. Every other guide on this site points back here."
      />
      <ProcNav />
      <SummaryStrip
        label="Hazards at a glance"
        items={[
          { label: 'Mains', value: 'Live when plugged in', tone: 'danger' },
          { label: 'Stored charge', value: '2 × 27 000 µF, 2 × 4 700 µF', mono: true, tone: 'danger', chip: <SourceChip src={{ pdfPage: 65, manualPage: 77 }} what="Reservoir capacitors C111–C114" /> },
          { label: 'Power-amp rails', value: 'about ±48 V', mono: true, tone: 'accent', chip: <SourceChip src={RAIL_SRC_MAIN} what="Printed rail voltages" /> },
          { label: 'Static', value: 'Digital boards' },
          { label: 'Weight', value: '23–25 kg', mono: true, chip: <SourceChip src={{ pdfPage: 5, manualPage: 3 }} what="Specifications: weight" /> },
        ]}
      />
      {warnNotice && (
        <Callout tone="danger" title="The manual’s warning.">
          {warnNotice.plain} <SourceChip src={warnNotice.src} what="WARNING on the cover" />
        </Callout>
      )}

      <Split
        main={
          <>
            <Section id="rules" title="The five rules">
              <ol className={s.rules}>
                <li><span><strong>Unplug from the wall.</strong> The front button is only standby.</span></li>
                <li><span><strong>Measure before you touch.</strong> Big capacitors keep their charge after the plug is out.</span></li>
                <li><span><strong>Clip on with the power off.</strong> Attach and move meter probes only while it is unplugged. A slipping probe can destroy an output stage in an instant.</span></li>
                <li><span><strong>One hand.</strong> When it is live, keep the other hand off the chassis so current cannot cross your chest.</span></li>
                <li><span><strong>Recheck before power.</strong> Look over every joint, connector and screw, then bring it up gently the first time.</span></li>
              </ol>
              <SourceChip className={s.start} kind="general" confidence="high" basis="Standard safe-working practice for mains equipment, summarised. Rules 3 and 5 also appear in this site’s adjustment data and in the manual’s IMPORTANT notice (cover page)." />
            </Section>

            <Section id="where" title="Where the danger is" description="The manual’s top view of the chassis with the cover off: rear panel at the top, knobs at the bottom. The marked boards are the ones to respect.">
              {iv.loading ? (
                <Skeleton height={360} />
              ) : fig ? (
                <div className={s.mapWrap}>
                  <Figure
                    page={fig.pdfPage}
                    bbox={fig.bbox}
                    maxHeight={560}
                    alt="Internal view of the chassis from above with the hazardous boards marked"
                    caption="INTERNAL VIEW. Red: mains and stored charge. Amber: live power-amp rails. Cyan: static-sensitive."
                    hotspots={HAZARDS.flatMap((h) => {
                      const c = callouts.find((x) => x.n === h.n);
                      const at = c?.target ?? c?.at;
                      return at ? [{ id: `hz-${h.n}`, at, label: `${c!.label}: ${h.what}`, tone: h.tone }] : [];
                    })}
                  />
                  <ul className={s.hazList}>
                    {HAZARDS.map((h) => {
                      const c = callouts.find((x) => x.n === h.n);
                      return (
                        <li key={h.n} className={s.hazItem}>
                          <span className={`${s.dot} ${s[`dot_${h.tone}`]}`} aria-hidden="true" />
                          <div>
                            <a href={`#${h.anchor}`} className={s.hazWhat}>{h.what}</a>
                            <span className={s.hazBoard}> · {c?.label.replace('P.C.B. ', '') ?? `callout ${h.n}`}</span>
                            <p className={s.small}>{h.why}</p>
                          </div>
                        </li>
                      );
                    })}
                  </ul>
                </div>
              ) : (
                <EmptyState compact title="The internal view drawing is not available yet" missing={['data/manual/internal-view.json']} />
              )}
              <SourceChip className={s.start} kind="derived" confidence="high" basis="Board roles from the internal-view extraction (callout key on manual p.6, board functions read from the circuit-board pages)." />
            </Section>

            <Section id="mains" title="Mains">
              <Callout tone="danger" title="Mains can kill.">
                The power cord enters on the rear-left board and goes to the power transformer. With the plug in, those parts carry
                full mains voltage, in standby too.
              </Callout>
              <Explain
                beginner="Mains is what comes out of the wall socket. It is the only thing in this amplifier that is likely to kill you outright. The only safe state is unplugged at the wall. If you must work on it live (the idling-current adjustment needs that), keep to the low-voltage side of the boards, keep one hand in your pocket and never reach past the transformer."
                technician="Primary side: VIDEO (6) AC inlet board → power transformer (rear left). Treat everything left-rear as primary. Fuses on MAIN (3) (F101/F102) are on the secondary rail side; see the parts list for market ratings."
                source={{ kind: 'derived', confidence: 'medium', basis: 'Board roles from the internal view (manual p.6) and the circuit-board pages; working advice is general practice.' }}
              />
              <Callout tone="warn" title={AC_OUTLETS.title}>
                {AC_OUTLETS.text} Unplug anything fed from the rear outlets before you open the amplifier.{' '}
                <SourceChip src={AC_OUTLETS.src} what="AC outlets TE101 and C104 on the VIDEO sheet" />
              </Callout>
            </Section>

            <Section id="capacitors" title="The big filter capacitors">
              <p className={s.p}>
                Four large capacitors on the power supply board <strong>MAIN (3)</strong> smooth the power-amp supply. They are
                the main stored-charge hazard: they can stay charged for a long time if a fault stops them draining.
              </p>
              <div className={s.tableBox}>
                <table className={s.table}>
                  <caption className="label">Reservoir capacitors, MAIN (3)</caption>
                  <thead>
                    <tr><th scope="col">Ref</th><th scope="col">Value</th><th scope="col">Part no.</th><th scope="col">Source</th></tr>
                  </thead>
                  <tbody>
                    {caps.map(({ ref, e }) => {
                      const p = e?.parts?.[0];
                      return (
                        <tr key={ref}>
                          <th scope="row"><Ref designator={ref} board="MAIN" /></th>
                          <td className="mono">{p?.desc ?? (refs.loading ? '…' : 'n/a')}</td>
                          <td className="mono">{p?.partNo ?? ''}</td>
                          <td>{p?.src && <SourceChip src={p.src} what={`Parts list: ${ref}`} />}</td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
              <Explain
                beginner="How much energy is that? One 27 000 µF capacitor at about 48 V holds roughly 30 joules. That will not usually stop your heart through dry skin, but shorted by a tool it makes a loud spark, melts metal and can throw your hand into something worse. Treat it with respect and drain it properly."
                technician="E = ½CV² ≈ ½ × 0.027 F × (47.7 V)² ≈ 31 J per main reservoir capacitor (C111/C112), using the printed collector voltage on the output stages; actual rail voltage at the capacitors may be a little higher. C113/C114 (4 700 µF, 45 V rating) hold far less."
                source={{ kind: 'derived', confidence: 'medium', basis: 'Capacitance from the parts list (manual p.77) and the about-47.7 V rail printed on the power-amp schematic (manual p.73). The highest rail voltage has not been confirmed from the power-supply schematic.' }}
              />
              <p className={s.small}>
                <CheckMark reason="An earlier project estimate of ±60–70 V rails has been withdrawn; the schematic prints about +47.7/−47.6 V at the main, centre and rear output stages (+27.2/−27.3 V front effect), and the reservoir capacitors are rated 71 V. These are printed operating points; the highest rail under all conditions has not been confirmed." />{' '}
                The exact highest rail voltage is not yet confirmed. Assume more, not less.
              </p>
            </Section>

            <Section id="discharge" title="Discharging, step by step" description="Do this every time before your hands go near the power supply boards.">
              <GuideSteps id="safety-discharge" steps={dischargeSteps} label="Discharging the power supply" />
            </Section>

            <Section id="rails" title="The ±48 V power-amp rails">
              <Callout tone="warn" title="Live during the bias adjustment.">
                The idling-current adjustment is done with the cover off and the amplifier on. The output transistors sit on
                supplies of about +48 V and −48 V (nearly 100 V between them).
              </Callout>
              <Explain
                beginner="Each of the seven power amplifiers runs from a positive and a negative supply. For the main, centre and rear channels these are about 48 V either side of ground; for the two front-effect channels about 27 V. That is not usually a shock risk through dry skin, but a probe or a screwdriver that bridges two legs, or a leg and the heat sink, makes a short that can destroy the output transistors instantly. So clip the meter on with the power off, and use an insulated screwdriver."
                technician="Printed idle voltages: ≈ +47.7 V / −47.6 V on the MAIN/CENTER/REAR output collectors (schematic p.73), ≈ +27.2 V / −27.3 V on the FRONT outputs (p.72). Reservoir caps C111/C112 rated 71 V. Do not probe live between adjacent TO-3P legs; use clip leads attached cold."
                source={railFact ?? { kind: 'derived', confidence: 'high' }}
              />
              <div className={s.chips}>
                <SourceChip src={RAIL_SRC_MAIN} what="Main/centre/rear power amplifier voltages">schematic p.73</SourceChip>
                <SourceChip src={RAIL_SRC_FRONT} what="Front power amplifier voltages">schematic p.72</SourceChip>
                <Link to={links.schematic(61)} className={s.inline}>Open the power-amp schematic</Link>
              </div>
              <Callout tone="danger" title={DC_SENSE.title}>
                {DC_SENSE.text} <SourceChip src={DC_SENSE.src} what="DC-detect network on the MAIN sheet" />
              </Callout>
              <Callout tone="warn" title={FAN_TEST.title}>
                {FAN_TEST.text} <SourceChip src={FAN_TEST.src} what="Fan drive on the MAIN sheet" />
              </Callout>
              <div className={s.tableBox}>
                <table className={s.table}>
                  <caption className="label">Low-voltage rails: the names to measure by</caption>
                  <thead><tr><th scope="col">Rail</th><th scope="col">From</th><th scope="col">Printed</th></tr></thead>
                  <tbody>
                    {RAIL_NAMES.map((r) => (
                      <tr key={r.name}><th scope="row" className="mono">{r.name}</th><td className="mono">{r.from}</td><td className="mono">{r.value}</td></tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <p className={s.small}>
                {RAIL_NAMES_NOTE} <SourceChip src={RAIL_SRC_FRONT} what="Regulators on the VIDEO sheet">schematic p.72</SourceChip>
              </p>
            </Section>

            <Section id="esd" title="Static electricity (ESD)">
              {esd ? (
                <>
                  <Callout tone="warn" title="The manual’s warning.">
                    {esd.plain} <SourceChip src={esd.src} what="WARNING: static discharges" />
                  </Callout>
                  <Explain beginner={esd.beginner} technician="Ground yourself to the chassis ground bus (heavy black wires) or wear a wrist strap to chassis; handle DSP (1)/(2)/(3) boards by their edges; store on antistatic material." text={esd.text} source={{ kind: esd.beginnerSrc?.kind ?? 'general', confidence: esd.beginnerSrc?.confidence }} />
                  {esd.sic && <p className={s.small}><CheckMark reason={esd.sic}>sic</CheckMark> The manual writes “buss”.</p>}
                </>
              ) : (
                <EmptyState compact title="The static warning is not available yet" missing={['data/manual/overview.json']} />
              )}
            </Section>

            <Section id="first-power-up" title="First power-up after a repair" description="General bench practice, not printed in the manual. It protects the parts you just fitted.">
              <GuideSteps id="safety-first-power" steps={firstPowerSteps} label="First power-up after a repair" />
            </Section>

            <Section id="leakage" title="The leakage test (from the manual)" aside={leak?.appliesTo}>
              {leak ? (
                <>
                  <Explain beginner={leak.beginner} technician={leak.technician} text={leak.text} source={{ kind: 'general', confidence: 'high' }} />
                  {leak.safetyNote && <Callout tone="warn" title="Live test.">{leak.safetyNote}</Callout>}
                  <div className={s.leakGrid}>
                    <div className={s.tableBox}>
                      <table className={s.table}>
                        <caption className="label">Limits as printed</caption>
                        <tbody>
                          {(leak.limits ?? []).map((l) => (
                            <tr key={l.what}>
                              <th scope="row">{l.what}</th>
                              <td className="mono">{l.plainValue ?? l.value}</td>
                              <td>{l.src && <SourceChip src={l.src} what={l.what} />}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                    {leak.figure && (
                      <Figure page={3} bbox={leak.figure.bbox} maxHeight={260} alt={leak.figure.description ?? 'Leakage test set-up'} caption="Wall outlet → equipment under test on an insulating table → AC leakage tester to earth." />
                    )}
                  </div>
                  <ol className={s.numbered}>
                    {(leak.steps ?? []).map((st) => (
                      <li key={st.n}>
                        {st.plain}{' '}
                        {st.kind === 'manual' ? <SourceChip src={leak.src} what="Leakage current measurement" /> : <SourceChip kind={st.kind} basis={st.basis} confidence={st.confidence} url={st.url} />}
                      </li>
                    ))}
                  </ol>
                </>
              ) : (
                <EmptyState compact title="The leakage test is not available yet" missing={['data/manual/overview.json']} />
              )}
            </Section>

            <Section id="critical-parts" title="Safety-critical parts (⚠ in the parts list)">
              <Callout tone="warn" title="Like-for-like only.">
                {CRITICAL_TEXT} <SourceChip src={CRITICAL_SRC} what="Parts list WARNING" />
              </Callout>
              {critical && <Explain beginner={critical.beginner} text={critical.text} plain={critical.plain} source={{ kind: 'general', confidence: 'high', basis: critical.beginnerSrc?.basis }} />}
              {parts.loading ? (
                <Skeleton lines={4} />
              ) : crit.total > 0 ? (
                <>
                  <p className={s.p}>
                    <strong className="mono">{crit.total}</strong> rows of the electrical parts list carry the mark
                    {crit.byBoard.length > 0 && <> ({crit.byBoard.map(([b, n]) => `${b} ${n}`).join(', ')})</>}. What they are:{' '}
                    <SourceChip kind="derived" confidence="high" basis="Counted from the parts-list rows flagged with the warning mark (manual pp.74–91). A part listed once per market variant counts once per row." />
                  </p>
                  <div className={s.tableBox}>
                    <table className={s.table}>
                      <thead><tr><th scope="col">Kind of part</th><th scope="col">Code</th><th scope="col" className={s.num}>Rows</th></tr></thead>
                      <tbody>
                        {crit.byType.map(([t, n]) => (
                          <tr key={t}>
                            <th scope="row">{TYPE_NAMES[t] ?? t}</th>
                            <td className="mono">{t}</td>
                            <td className={`mono ${s.num}`}>{n}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                  <p className={s.small}>
                    That includes the emitter resistors you measure across in the{' '}
                    <Link to={links.adjustments()}>idling-current adjustment</Link>, the fuses and the output transistors.{' '}
                    <Link to={links.partsQuery('')}>Open the parts list</Link>.
                  </p>
                  <h3 className={s.h3}>Three resistor classes that are easy to confuse</h3>
                  <div className={s.tableBox}>
                    <table className={s.table}>
                      <thead><tr><th scope="col">Code</th><th scope="col">What it is</th><th scope="col">Where</th><th scope="col">Source</th></tr></thead>
                      <tbody>
                        {RESISTOR_CLASSES.map((c) => (
                          <tr key={c.code}>
                            <th scope="row" className="mono">{c.code}</th>
                            <td><strong>{c.name}.</strong> {c.plain}</td>
                            <td className="mono">{c.examples}</td>
                            <td><SourceChip src={c.src} what={`${c.name} on the schematic`} /></td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                  <Callout tone="warn" title={VIDEO_SAFETY_TRANSISTORS.title}>
                    {VIDEO_SAFETY_TRANSISTORS.text}{' '}
                    {VIDEO_SAFETY_TRANSISTORS.refs![0]!.refs.map((r, i) => (
                      <span key={r}><Ref designator={r} board="VIDEO" showBoard={false} />{i < VIDEO_SAFETY_TRANSISTORS.refs![0]!.refs.length - 1 ? ', ' : ''}</span>
                    ))}{' '}
                    <SourceChip src={VIDEO_SAFETY_TRANSISTORS.src} what="VIDEO parts list, safety-marked rows" />
                  </Callout>
                  <Callout tone="warn" title={SW701.title}>
                    {SW701.text} <SourceChip src={SW701.src} what="SW701 on the DSP (6) sheet" />
                  </Callout>
                </>
              ) : (
                <EmptyState compact title="The parts list is not available yet, so the marked parts cannot be counted" missing={['derived/parts.json']} />
              )}
            </Section>

            <Section id="lead" title="Lead solder">
              {chem ? (
                <>
                  <Explain beginner={chem.beginner} text={chem.text} plain={chem.plain} source={{ kind: 'general', confidence: 'high' }} />
                  <SourceChip className={s.start} src={chem.src} what="Chemical content notice" />
                </>
              ) : (
                <EmptyState compact title="The chemical notice is not available yet" missing={['data/manual/overview.json']} />
              )}
            </Section>

            <Section id="notices" title="The manual’s own notices" description="Everything on the cover’s IMPORTANT NOTICE, in plain words. Tap “Original wording” for the printed text.">
              {notices.length ? (
                <ol className={s.notices}>
                  {notices.map((n) => (
                    <li key={n.n} className={s.notice}>
                      <div className={s.noticeHead}>
                        <span className="label">{n.heading ?? 'Notice'}</span>
                        <SourceChip src={n.src} what={n.heading ?? 'Important notice'} />
                      </div>
                      <Explain text={n.text} plain={n.plain} />
                      {n.safetyNote && <p className={s.small}><strong>Our note:</strong> {n.safetyNote}</p>}
                    </li>
                  ))}
                </ol>
              ) : ov.loading ? (
                <Skeleton lines={5} />
              ) : (
                <EmptyState compact title="The notices are not available yet" missing={['data/manual/overview.json']} />
              )}
            </Section>
          </>
        }
        rail={
          <>
            <SafetyFirst />
            <RailCard title="For safe work you will need" id="need">
              <NeedList
                id="safety-need"
                items={[
                  { id: 'meter', label: 'A multimeter with a DC range of 100 V or more' },
                  { id: 'clips', label: 'Insulated clip leads for the meter' },
                  { id: 'bleed', label: 'A bleed resistor, about 220 Ω, 5 W, on clip leads' },
                  { id: 'strap', label: 'An antistatic wrist strap' },
                  { id: 'driver', label: 'A small insulated screwdriver (for the trimmers)' },
                  { id: 'limiter', label: 'A current limiter: dim-bulb tester, or a variac with its own current limit (first power-up)' },
                ]}
              />
              <SourceChip className={s.start} kind="general" confidence="high" />
            </RailCard>
            <RailCard title="On this page" id="toc">
              <OnThisPage items={TOC} />
            </RailCard>
            <RailCard title="Guides that start here" id="next">
              <ul className={s.next}>
                <li><Link to={links.disassembly()}>Open the amplifier (disassembly)</Link></li>
                <li><Link to={links.adjustments()}>Set the idling current</Link></li>
                <li><Link to={links.refurbish()}>Refurbish</Link></li>
                <li><Link to={links.guide()}>All repair guides</Link></li>
              </ul>
            </RailCard>
          </>
        }
      />
    </Page>
  );
}
