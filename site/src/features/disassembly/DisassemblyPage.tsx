import { useMemo, useState, type ReactNode } from 'react';
import { Link, useLocation } from 'react-router';
import { useData } from '../../lib/data.ts';
import { links } from '../../lib/links.ts';
import type { Src } from '../../lib/types.ts';
import { Button, Callout, EmptyState, Explain, Figure, Page, PageHeader, Section, Segmented, Skeleton, SourceChip } from '../../ui/index.ts';
import { prefersReducedMotion } from '../../lib/three3d/index.ts';
import type { Finish } from '../../lib/three3d/unit/measurements.ts';
import {
  GuideSteps, NeedList, OnThisPage, ProcNav, RailCard, SafetyFirst, Split, SummaryStrip, TipList, VideoChip, fmtT, useHashScroll,
  type GuideStep, type StuckDef, type TipDef,
} from '../safety/kit/Kit.tsx';
import type { DisassemblyFile, DisFigure, DisProcedure, VideoFile } from '../safety/kit/types.ts';
import s from './Disassembly.module.css';
import { Exploded3D } from './Exploded3D.tsx';
import { Walkthrough3D, stepForProc } from './Walkthrough3D.tsx';

/** Plain titles in the owner's words. The printed title is kept beside it. */
const PLAIN_TITLE: Record<number, string> = {
  1: 'Take off the top cover',
  2: 'Take off the bottom cover',
  3: 'Take off the front panel',
  4: 'Uncover the digital boards DSP (1) and DSP (2)',
  5: 'Uncover the power supply board MAIN (3)',
  6: 'Uncover the low-voltage supply board VIDEO (3)',
};

/** What actually comes off in each procedure (route chips). */
const REMOVES: Record<number, string> = {
  1: 'Top cover',
  2: 'Bottom cover',
  3: 'Knobs and front panel',
  4: 'Right upper frame',
  5: 'Left side frame',
  6: 'Sub chassis',
};

/** Where the user wants to get to. `proc` = the manual procedure that ends there. */
interface Target {
  id: string;
  label: string;
  why: string;
  proc?: number;
  /** Not in the manual: route through manual procedures, then the video's steps. */
  after?: number[];
  extraTips?: number[];
  extraNote?: string;
}
const TARGETS: Target[] = [
  { id: 'top', label: 'Top cover off', why: 'Idling-current adjustment, a first look inside', proc: 1 },
  { id: 'bottom', label: 'Bottom cover off', why: 'Solder side of the flat boards', proc: 2 },
  { id: 'front', label: 'Front panel off', why: 'Front controls, the display board behind them', proc: 3 },
  { id: 'dsp12', label: 'DSP (1) & (2)', why: 'Digital inputs, decoders, DSP, DTS', proc: 4 },
  { id: 'main3', label: 'MAIN (3)', why: 'Power-amp supply: fuses, rectifiers, big capacitors', proc: 5 },
  { id: 'video3', label: 'VIDEO (3)', why: 'Low-voltage regulated supply', proc: 6 },
  {
    id: 'dsp3', label: 'DSP (3) display board', why: 'Flickering or blank display', after: [1, 2, 3], extraTips: [290, 300, 340],
    extraNote: 'The manual has no procedure for this board. The route below follows the repair video: the board sits behind the front panel.',
  },
  {
    id: 'function', label: 'FUNCTION board', why: 'Input selector, volume, analog routing', after: [1, 2, 3], extraTips: [580, 595],
    extraNote: 'The manual has no procedure for this board. In the repair video the front panel was already off when the FUNCTION board came out, so the route below assumes procedures 1–3 first.',
  },
];

/** Repair-video tips attached to each procedure (timestamps in data/research/video-bughunter.json). */
const PROC_TIPS: Record<number, number[]> = { 1: [190], 2: [45], 3: [110, 240, 280, 290, 300] };

const RECHECK_SRC: Src = { pdfPage: 2, manualPage: 'cover', bbox: [819, 2292, 1442, 72] };
const EXPLODED_PDF = 79;

function screwTotal(p: DisProcedure) {
  return p.steps.reduce((a, st) => a + (st.screws ?? []).reduce((b, sc) => b + sc.count, 0), 0);
}

function closure(procs: DisProcedure[], n: number, mode: 'manual' | 'minimum'): number[] {
  const byN = new Map(procs.map((p) => [p.n, p]));
  const out = new Set<number>();
  const walk = (k: number) => {
    if (out.has(k)) return;
    out.add(k);
    const p = byN.get(k);
    // Minimum mode falls back to the manual's order where no shorter route has been established (status "unknown", procedures null).
    const pre = mode === 'manual' ? p?.prerequisites ?? [] : p?.minimumPrerequisites?.procedures ?? p?.prerequisites ?? [];
    pre.forEach(walk);
  };
  walk(n);
  return [...out].sort((a, b) => a - b);
}

export function Component() {
  const dis = useData<DisassemblyFile>('manual/disassembly');
  const vid = useData<VideoFile>('research/video-bughunter');
  const { hash } = useLocation();
  useHashScroll(!dis.loading);
  const [targetId, setTargetId] = useState('top');
  const [mode, setMode] = useState<'manual' | 'minimum'>('manual');
  const [showAll, setShowAll] = useState(true);
  // 3D: the walkthrough step and the finish are shared by the procedure cards and both 3D views
  const [step3d, setStep3d] = useState(0);
  // the owner's unit has the wooden side panels (Titanium / Gold)
  const [finish, setFinish] = useState<Finish>('gold');
  const show3d = (n: number) => {
    setStep3d(stepForProc(n));
    document.getElementById('walkthrough')?.scrollIntoView({ behavior: prefersReducedMotion() ? 'auto' : 'smooth', block: 'start' });
  };

  const d = dis.data;
  const procs = d?.procedures ?? [];
  const figures = d?.figures ?? [];
  const tips = vid.data?.disassemblyTips ?? [];
  const tipAt = (t: number) => tips.find((x) => x.t === t);
  const total = procs.reduce((a, p) => a + screwTotal(p), 0);
  const holds = (mark: string) => d?.screwIndex?.find((x) => x.mark === mark)?.holds;

  const target = TARGETS.find((t) => t.id === targetId) ?? TARGETS[0]!;
  const path = useMemo(() => {
    if (!procs.length) return [];
    if (target.proc) return closure(procs, target.proc, mode);
    const all = new Set<number>();
    for (const n of target.after ?? []) closure(procs, n, mode).forEach((k) => all.add(k));
    return [...all].sort((a, b) => a - b);
  }, [procs, target, mode]);
  const pathScrews = path.reduce((a, n) => a + screwTotal(procs.find((p) => p.n === n)!), 0);
  const minConf = target.proc ? procs.find((p) => p.n === target.proc)?.minimumPrerequisites : undefined;
  const minUnknown = path.filter((n) => procs.find((p) => p.n === n)?.minimumPrerequisites?.status === 'unknown');

  const hashProc = /^#procedure-(\d)$/.exec(hash)?.[1];
  const visible = showAll ? procs : procs.filter((p) => path.includes(p.n));

  const tipDefs = (ts: number[]): TipDef[] => ts.flatMap((t) => (tipAt(t) ? [{ id: `v${t}`, text: tipAt(t)!.tip, t }] : []));

  const stuckFor = (p: DisProcedure): StuckDef[] => {
    const marks = p.steps.flatMap((st) => st.screws ?? []);
    const count = (
      <>
        This procedure takes out <strong className="mono">{screwTotal(p)}</strong> screws:{' '}
        {marks.map((m, i) => (
          <span key={m.mark} className="mono">{m.count} × {m.mark}{i < marks.length - 1 ? ', ' : ''}</span>
        ))}
        . Count what is in your tray.
      </>
    );
    const base: StuckDef = { id: 'count', title: 'It will not come free', body: count };
    switch (p.n) {
      case 1:
        return [base, { id: 'rear', title: 'Two screws are on the back', body: <>The two ③ screws go into the rear edge of the cover from the back of the amplifier, not from the side. On titanium and gold models the side panels come off with the ① screws.</> }];
      case 2:
        return [base, { id: 'fig', title: 'The figure shows only four screws', body: <>Fig. 1 draws four of the twelve ④ screws, along one edge. The others are around the rest of the plate.</> }];
      case 3:
        return [
          base,
          { id: 'video', title: 'Screws the manual does not list', body: <TipList label="From the repair video" tips={tipDefs([45, 240, 280, 290])} /> },
          { id: 'cables', title: 'It comes forward but is held by cables', body: <TipList label="From the repair video" tips={tipDefs([300])} /> },
        ];
      case 4:
        return [base, { id: 'all', title: 'The frame is still held somewhere', body: <>Fig. 2 draws five of the fourteen ⑥ screws: on the top edge, on the side face and at both ends. Look all round the plate.</> }];
      case 5:
        return [base, { id: 'eight', title: 'Which one is ⑧?', body: <>The single different screw, drawn going down from above near the front end of the rail. Fig. 3 also draws the front panel already off: if the frame will not clear, do procedures 2 and 3 first, as the manual’s order says.</> }];
      case 6:
        return [base, { id: 'swing', title: 'The sub chassis does not lift out', body: <>The curved arrow in Fig. 4 suggests it swings upwards and back once all nine screws are out (our reading of the arrow). Do not let it hang on its cables.</> }];
      default:
        return [base];
    }
  };

  const hazardFor = (p: DisProcedure): ReactNode => {
    if (p.n === 1)
      return <SafetyFirst title="Unplug first." >Pull the mains plug and unplug every cable. Even unplugged, the big capacitors can hold a charge: do not touch the boards yet.</SafetyFirst>;
    if (p.n === 5)
      return (
        <Callout tone="danger" title="The biggest capacitors are on this board." actions={<Link to={`${links.safety()}#discharge`}>How to discharge</Link>}>
          MAIN (3) carries the two 27 000 µF reservoir capacitors. Measure them with a meter before your hands go near.
        </Callout>
      );
    if (p.n === 6) return <Callout tone="warn" title="Capacitors here too.">Check the capacitors on VIDEO (3) are discharged before you touch the board.</Callout>;
    if (p.n === 4)
      return <Callout tone="warn" title="Static-sensitive boards." actions={<Link to={`${links.safety()}#esd`}>About static</Link>}>Touch the bare chassis first and hold boards by their edges.</Callout>;
    return null;
  };

  const figFor = (n: number) => figures.filter((f) => f.usedBy?.includes(n));

  const procSteps: GuideStep[] = visible.map((p) => {
    const marks = new Set(p.steps.flatMap((st) => (st.screws ?? []).map((sc) => sc.mark)));
    const pre = mode === 'manual' ? p.prerequisites ?? [] : p.minimumPrerequisites?.procedures ?? p.prerequisites ?? [];
    return {
      id: `p${p.n}`,
      anchor: `procedure-${p.n}`,
      title: (
        <span className={s.procTitle}>
          <span>{PLAIN_TITLE[p.n] ?? p.title}</span>
          <span className={s.printed}>Manual {p.n}: {p.title}</span>
        </span>
      ),
      summary: (
        <>
          <span className="mono">{screwTotal(p)} screws</span>
          {p.steps.some((st) => st.knobs) && <> · {p.steps.reduce((a, st) => a + (st.knobs ?? 0), 0)} knobs</>}
          {pre.length > 0 && <> · after {pre.join(', ')}</>}
        </>
      ),
      hazard: hazardFor(p),
      body: (
        <>
          {pre.length > 0 && (
            <p className={s.pre}>
              Before this: {pre.map((k, i) => (
                <span key={k}>
                  <a href={`#procedure-${k}`}>{PLAIN_TITLE[k]?.toLowerCase() ?? `procedure ${k}`}</a>
                  {i < pre.length - 1 ? ', ' : ''}
                </span>
              ))}
              .
            </p>
          )}
          <ol className={s.actions}>
            {p.steps.map((st) => (
              <li key={st.id}>
                <Explain text={st.text} plain={st.plain} source={{ src: st.src }} />
                {st.screws && st.screws.length > 0 && (
                  <ul className={s.screws} aria-label="Screws in this step">
                    {st.screws.map((sc) => (
                      <li key={sc.mark} className={s.screw}>
                        <span className={s.screwCount}>{sc.count} ×</span>
                        <span className={s.mark}>{sc.mark}</span>
                        {holds(sc.mark) && <span className={s.holds}>{holds(sc.mark)}</span>}
                      </li>
                    ))}
                  </ul>
                )}
              </li>
            ))}
          </ol>
          <div className={s.show3d}>
            <Button size="sm" variant="secondary" onClick={() => show3d(p.n)} aria-describedby={`show3d-${p.n}`}>Show in 3D</Button>
            <span id={`show3d-${p.n}`} className={s.small}>Plays this procedure on the 3D model above.</span>
          </div>
          {p.modelDifferences && <Callout tone="info" title="Your model matters.">{p.modelDifferences}</Callout>}
          <div className={s.figs}>
            {figFor(p.n).map((f) => (
              <ProcFigure key={f.id} f={f} marks={marks} />
            ))}
          </div>
          {p.beginner && (
            <details className={s.more}>
              <summary>More detail on this procedure</summary>
              <Explain beginner={p.beginner} source={{ kind: p.beginnerKind ?? 'derived', basis: p.beginnerBasis, confidence: p.confidence }} />
            </details>
          )}
        </>
      ),
      tips: tipDefs(PROC_TIPS[p.n] ?? []),
      stuck: stuckFor(p),
      source: <SourceChip src={p.src} what={`Disassembly procedure ${p.n}`} />,
    };
  });

  const reassembly: GuideStep[] = [
    {
      id: 'reverse',
      title: 'Put it back in reverse order',
      summary: 'Last thing off is the first thing back on.',
      body: <p>Work backwards through the procedures you did{path.length ? <> (for your target, procedures <span className="mono">{[...path].reverse().join(' → ')}</span>)</> : null}. Refit each board’s connectors before the frame that covers it.</p>,
      source: d?.introSrc && <SourceChip kind="derived" src={d.introSrc} basis="The manual says to remove parts in numbered order; refitting is that order reversed." confidence="high" />,
    },
    {
      id: 'screws',
      title: 'Each kind of screw back in its own holes',
      summary: 'Ten different screws, ① to ⑩.',
      body: <p>The circled numbers are different screws. A longer screw in the wrong hole can crack a board or short a track underneath. Use the <a href="#screws">screw table</a> and your labelled trays.</p>,
      source: <SourceChip kind="general" confidence="medium" />,
    },
    {
      id: 'cables',
      title: 'Reconnect every cable fully, and replace the cable ties you cut',
      summary: 'Ribbon cables square in their sockets, ties renewed.',
      body: <p>Check your photos. Ribbon cables must go in straight and all the way. Fit new cable ties where you cut the old ones, so no wire can touch a heat sink or a moving part.</p>,
      tips: tipDefs([300, 595]),
      source: <SourceChip kind="general" confidence="high" />,
    },
    ...(d?.notes ?? []).map((n, i) => ({
      id: `note${i}`,
      title: 'If the rear panel was off: restore the socket ground',
      summary: 'The manual’s note about the pin-jack ground wire.',
      body: <Explain text={n.text} plain={n.plain} technician={n.why} source={{ kind: n.whyKind, basis: n.whyBasis, confidence: n.confidence }} />,
      source: <SourceChip src={n.src} what="Note on the rear-panel ground wire" />,
    })),
    {
      id: 'loose',
      title: 'Nothing left inside',
      summary: 'No loose screw, offcut or tool in the chassis.',
      body: <p>Look under the boards and along the heat sinks. A dropped screw across a supply can do real damage at switch-on.</p>,
      source: <SourceChip kind="general" confidence="high" />,
    },
    {
      id: 'recheck',
      title: 'Recheck everything, then power up gently',
      summary: 'The manual: recheck all work before you apply power.',
      body: (
        <p>
          Go over your work once more, then follow the <Link to={`${links.safety()}#first-power-up`}>safe first power-up</Link>. On 120 V
          models finish with the <Link to={`${links.safety()}#leakage`}>leakage test</Link>.
        </p>
      ),
      source: <SourceChip src={RECHECK_SRC} what="IMPORTANT: recheck all work" />,
    },
  ];

  return (
    <Page width="wide">
      <PageHeader
        crumbs={[{ label: 'Procedures', to: links.safety() }, { label: 'Disassembly' }]}
        title="Opening the amplifier"
        lede="The manual’s six removal procedures, one step at a time: which screws, where they are on the original drawings, what has to come off first, and the awkward bits the manual leaves out."
      />
      <ProcNav />
      {dis.loading ? (
        <Skeleton height={80} />
      ) : !d ? (
        <EmptyState title="The disassembly procedures are not available yet" missing={['data/manual/disassembly.json']} />
      ) : (
        <SummaryStrip
          label="Disassembly at a glance"
          items={[
            { label: 'Procedures', value: procs.length, mono: true, chip: d.titleSrc ? <SourceChip src={d.titleSrc} what="Disassembly procedures" /> : undefined },
            { label: 'Screws in total', value: total, mono: true },
            { label: 'Kinds of screw', value: `${d.screwIndex?.length ?? 0} (① – ⑩)`, mono: true },
            { label: 'Weight', value: '23–25 kg', mono: true, chip: <SourceChip src={{ pdfPage: 5, manualPage: 3 }} what="Specifications: weight" /> },
            { label: 'Main tool', value: 'Cross-head screwdriver' },
          ]}
        />
      )}
      <SafetyFirst />

      {d && (
        <Split
          main={
            <>
              <Section id="target" title="Where do you need to get to?" description="Pick a destination. The page works out what has to come off first.">
                <div className={s.targets} role="group" aria-label="Destination">
                  {TARGETS.map((t) => (
                    <button key={t.id} type="button" className={s.target} aria-pressed={t.id === targetId} onClick={() => setTargetId(t.id)}>
                      <span className={s.targetLabel}>{t.label}</span>
                      <span className={s.targetWhy}>{t.why}</span>
                      {!t.proc && <span className={s.notManual}>not in the manual</span>}
                    </button>
                  ))}
                </div>
                <div className={s.route} aria-live="polite">
                  <div className={s.routeHead}>
                    <p className={s.routeLead}>
                      To reach <strong>{target.label.replace(' off', '')}</strong>{' '}
                      {path.length > 1 || !target.proc ? 'you must first remove:' : 'there is nothing to remove first.'}
                    </p>
                    <Segmented
                      label="Which prerequisites"
                      size="sm"
                      value={mode}
                      onChange={setMode}
                      options={[
                        { value: 'manual', label: 'Manual order', title: 'Every earlier procedure, as the manual says' },
                        { value: 'minimum', label: 'Shortest', title: 'Our reading of the figures, lower confidence' },
                      ]}
                    />
                  </div>
                  <ol className={s.chain}>
                    {path.filter((n) => n !== target.proc).map((n) => (
                      <li key={n}><a href={`#procedure-${n}`} className={s.link}><span className={s.chainN}>{n}</span>{REMOVES[n] ?? `Procedure ${n}`}</a></li>
                    ))}
                    {target.proc ? (
                      <li className={s.chainEnd}><a href={`#procedure-${target.proc}`} className={s.link}><span className={s.chainN}>{target.proc}</span>{PLAIN_TITLE[target.proc]}</a></li>
                    ) : (
                      <li className={s.chainEnd}><span className={s.link}><span className={s.chainN}>+</span>the steps from the video, below</span></li>
                    )}
                  </ol>
                  <p className={s.routeMeta}>
                    <span className="mono">{pathScrews}</span> screws on this route{path.some((n) => procs.find((p) => p.n === n)?.steps.some((st) => st.knobs)) ? ', plus 2 knobs' : ''}.{' '}
                    {mode === 'manual' ? (
                      <>The manual says to remove parts in the order numbered. <SourceChip src={d.introSrc} what="Remove parts in the order as numbered" /></>
                    ) : (
                      <>
                        Shortest route, read from the figures.{' '}
                        {minUnknown.length > 0 && <>No shorter route has been established for procedure{minUnknown.length > 1 ? 's' : ''} {minUnknown.join(', ')}, so {minUnknown.length > 1 ? 'they follow' : 'it follows'} the manual’s numbered order. </>}
                        <SourceChip kind="derived" basis={minConf?.basis ?? 'Our estimate of what really has to come off first, read from the figures. The manual itself says to work in numbered order.'} confidence={minConf?.confidence ?? 'low'} />
                      </>
                    )}
                  </p>
                  {!target.proc && (
                    <>
                      <p className={s.small}>{target.extraNote}</p>
                      <TipList label="Then, from the repair video" tips={tipDefs(target.extraTips ?? [])} />
                    </>
                  )}
                </div>
                <div className={s.filter} data-print="hide">
                  <Segmented
                    label="Procedures to show"
                    size="sm"
                    value={showAll ? 'all' : 'route'}
                    onChange={(v) => setShowAll(v === 'all')}
                    options={[{ value: 'all', label: 'All 6 procedures' }, { value: 'route', label: 'Only my route' }]}
                  />
                </div>
              </Section>

              <Section id="walkthrough" title="Step by step in 3D" description="The same procedures on a model of the amplifier: each step rings its screws, backs them out and lifts the part off. Turn it with a drag or the arrow keys.">
                <Walkthrough3D dis={d} step={step3d} setStep={setStep3d} finish={finish} setFinish={setFinish} />
              </Section>

              <Section id="procedures" title="The procedures" description={d.introPlain}>
                <GuideSteps id="disassembly" steps={procSteps} label="Disassembly procedures" openId={hashProc ? `p${hashProc}` : null} />
                {d.coverage && (
                  <p className={s.small}>
                    {d.coverage.text} <SourceChip kind={d.coverage.kind} basis={d.coverage.basis} confidence={d.coverage.confidence} />
                  </p>
                )}
              </Section>

              <Section id="screws" title="Every screw" aside={`${total} in total`} description="Each circled number is a different kind of screw. The manual gives no sizes on these pages; the exploded views and mechanical parts list are the place to look.">
                <div className={s.tableBox}>
                  <table className={s.table}>
                    <thead>
                      <tr><th scope="col">Mark</th><th scope="col" className={s.num}>Count</th><th scope="col">Holds</th><th scope="col">Procedure</th><th scope="col">Figure</th></tr>
                    </thead>
                    <tbody>
                      {(d.screwIndex ?? []).map((x) => (
                        <tr key={x.mark}>
                          <th scope="row" className={s.markCell}>{x.mark}</th>
                          <td className={`mono ${s.num}`}>{x.count}</td>
                          <td>{x.holds}</td>
                          <td><a href={`#procedure-${x.procedure}`} className="mono">{x.procedure}</a></td>
                          <td className={`mono ${s.nowrap}`}>{x.figure}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                <p className={s.small}>
                  Screw sizes: see the exploded views, <Link to={links.original(EXPLODED_PDF)}>original page {EXPLODED_PDF}</Link> onward.
                </p>
              </Section>

              <Section id="exploded" title="The chassis, exploded" description="The manual's exploded view as a model you can pull apart. The numbered balloons are the drawing's reference numbers: select one for its part number.">
                <Exploded3D finish={finish} setFinish={setFinish} />
              </Section>

              <Section id="reassembly" title="Putting it back together">
                <GuideSteps id="disassembly-reassembly" steps={reassembly} label="Reassembly reminders" />
              </Section>
            </>
          }
          rail={
            <>
              <RailCard title="You will need" id="need">
                <NeedList
                  id="disassembly-need"
                  items={[
                    { id: 'driver', label: 'Cross-head screwdriver' },
                    { id: 'trays', label: 'Ten small labelled trays, one per screw mark ① – ⑩' },
                    { id: 'cloth', label: 'A firm table and a soft cloth' },
                    { id: 'helper', label: 'A helper to lift it (23–25 kg)' },
                    { id: 'phone', label: 'A phone to photograph every connector' },
                    { id: 'strap', label: 'Antistatic wrist strap (DSP boards)' },
                    { id: 'ties', label: 'A few small cable ties', chip: <VideoChip t={300} /> },
                    { id: 'meter', label: 'A multimeter, to check the capacitors' },
                  ]}
                />
                <SourceChip className={s.start} kind="general" confidence="high" basis="Usual workshop kit; the weight is from the specifications (manual p.3)." />
              </RailCard>
              {d.safety && d.safety.length > 0 && (
                <RailCard title="Before you start" id="before">
                  <ul className={s.before}>
                    {d.safety.map((f, i) => (
                      <li key={i}>{f.plain} <SourceChip kind={f.kind} basis={f.basis} confidence={f.confidence} /></li>
                    ))}
                  </ul>
                </RailCard>
              )}
              <RailCard title="Seen it done" id="video">
                <p className={s.small}>
                  An owner filmed a DSP-A1 repair that takes the front panel, the display board and the FUNCTION board out.
                  The tips marked <em>video</em> come from it, with the time to jump to.
                </p>
                {vid.data?.source && (
                  <a className={s.videoLink} href={vid.data.source.url} target="_blank" rel="noreferrer noopener">
                    {vid.data.source.title ?? 'Repair video'} ↗
                  </a>
                )}
                {tips.length > 0 && <p className={s.small}>{tips.length} tips, from {fmtT(tips[0]!.t)} to {fmtT(tips[tips.length - 1]!.t)}.</p>}
              </RailCard>
              <RailCard title="On this page" id="toc">
                <OnThisPage
                  items={[
                    { id: 'target', label: 'Where do you need to get to?' },
                    { id: 'walkthrough', label: 'Step by step in 3D' },
                    ...procs.map((p) => ({ id: `procedure-${p.n}`, label: `${p.n}. ${PLAIN_TITLE[p.n] ?? p.title}` })),
                    { id: 'screws', label: 'Every screw' },
                    { id: 'exploded', label: 'The chassis, exploded' },
                    { id: 'reassembly', label: 'Putting it back together' },
                  ]}
                />
              </RailCard>
            </>
          }
        />
      )}
    </Page>
  );
}

/** A figure crop with this procedure's screws ringed in amber and the part names in cyan, plus a text equivalent. */
function ProcFigure({ f, marks }: { f: DisFigure; marks: Set<string> }) {
  const labels = f.labels ?? [];
  const screws = labels.filter((l) => l.type === 'screw' && marks.has(l.text));
  const parts = labels.filter((l) => l.type === 'part');
  return (
    <div className={s.fig}>
      <Figure
        page={f.pdfPage}
        bbox={f.bbox}
        maxHeight={420}
        alt={f.description ?? f.id}
        caption={<>{f.id}{f.models && f.models !== f.caption && !f.id.includes(f.models) ? ` (${f.models})` : ''}. Amber rings: the screws for this step.</>}
        hotspots={[
          ...screws.map((l, i) => ({ id: `s${i}`, at: l.screwAt ?? l.at, label: `Screw ${l.text}${l.note ? `: ${l.note}` : ''}`, tone: 'accent' as const })),
        ]}
      />
      {(screws.length > 0 || parts.length > 0) && (
        <details className={s.figText}>
          <summary>What the drawing shows</summary>
          <ul>
            {screws.map((l, i) => (
              <li key={`s${i}`}><span className={s.markInline}>{l.text}</span> {l.note ?? 'screw'}</li>
            ))}
            {parts.map((l, i) => (
              <li key={`p${i}`}>{l.text}{l.note ? `: ${l.note}` : ''}</li>
            ))}
          </ul>
          {f.markersNote && <p>{f.markersNote}</p>}
        </details>
      )}
    </div>
  );
}
