import { useEffect, useState } from 'react';
import { Link } from 'react-router';
import { OctagonAlert, Pause, Play, RotateCcw } from 'lucide-react';
import { logMeasurement, judge, useMeasurement } from '../../lib/case.ts';
import { useData } from '../../lib/data.ts';
import { links, slug } from '../../lib/links.ts';
import { boxAround } from '../../lib/provenance.ts';
import { useDesignator } from '../../lib/refs.ts';
import type { Src } from '../../lib/types.ts';
import { cx } from '../../lib/utils.ts';
import { Badge, Button, Callout, EmptyState, Explain, Figure, Page, PageHeader, PrintedInManual, Ref, Section, Skeleton, SourceChip } from '../../ui/index.ts';
import {
  CheckMark, GuideSteps, NeedList, OnThisPage, ProcNav, RailCard, Split, SummaryStrip, useHashScroll, type GuideStep,
} from '../safety/kit/Kit.tsx';
import type { AdjustmentsFull, IdleRow, TestPointLabel } from '../safety/kit/types.ts';
import s from './Adjustments.module.css';

const SCH_MAIN: Src = { pdfPage: 61, manualPage: 73 };
const PARTS_P69: Src = { pdfPage: 69, manualPage: 81 };
/** Board page used when a VIDEO (5) part has no indexed position yet (data/notes/T02.md: PCB pages 48 and 51 carry the idling silk labels). */
const VIDEO5_BOARD_PAGE = 51;
const R_EMITTER = 0.22;

/** Fallback titles for older data without `title`; the procedure is keyed by step `id`. */
const STEP_TITLES: Record<string, string> = {
  access: 'Unplug and take off the top cover',
  discharge: 'Check the big capacitors are discharged',
  meter: 'Set up the meter',
  clip: 'Clip on to the first channel: power off',
  power: 'Volume down, switch on, watch the meter',
  stop: 'Stop at once if a channel misbehaves',
  warm: 'Wait 10 minutes with no signal',
  adjust: 'Read, and turn the trimmer only if outside the limits',
  next: 'Next channel, then a second round',
};

const DIRECTION_BASIS =
  'The manual prints only the limits. The schematic marks a MIN end beside each trimmer but not which way to turn it. Clockwise-to-raise is a common convention for bias trimmers, not confirmed for this unit: always watch the meter and reverse if the reading moves the wrong way.';

interface Channel {
  row: IdleRow;
  key: string;
  testRef: string;
  altRefs: string[];
  misprint?: { printed: string; ref: string };
  board: string;      // MAIN | VIDEO
  boardName: string;  // MAIN (1) | VIDEO (5)
  trimmer: string;
  node: string;
  min: number;
  max: number;
  threeLeg: boolean;
}

function toChannel(row: IdleRow): Channel {
  const corrected = row.testRefsCorrected?.[0];
  const printed = row.testRefsPrinted?.[0] ?? row.testRefs?.[0] ?? '';
  const testRef = corrected ?? row.testRefs?.[0] ?? printed;
  const board = (row.adjustBoard ?? '').toUpperCase().startsWith('VIDEO') ? 'VIDEO' : 'MAIN';
  const boardName = row.boardInInternalView?.replace(/^P\.C\.B\.\s*/, '') ?? board;
  return {
    row,
    key: slug(row.item),
    testRef,
    altRefs: (row.testRefs ?? []).filter((r) => r !== testRef),
    misprint: corrected && corrected !== printed ? { printed, ref: corrected } : undefined,
    board,
    boardName,
    trimmer: row.adjust ?? '',
    node: `${board}:${testRef}`,
    min: row.ratingMin_mV ?? 2.5,
    max: row.ratingMax_mV ?? 6,
    threeLeg: row.measureAcross === 'center and one end',
  };
}

const fmt = (n: number) => (Math.round(n * 100) / 100).toString();

export function Component() {
  const adj = useData<AdjustmentsFull>('manual/adjustments');
  useHashScroll(!adj.loading);
  const ic = adj.data?.idlingCurrent;
  const fig = adj.data?.testPointFigure;
  const channels = (ic?.rows ?? []).map(toChannel);
  const [sel, setSel] = useState<string | null>(null);
  const current = channels.find((c) => c.key === sel) ?? channels[0];
  const ma = ic?.rows?.[0]?.idleCurrent_mA;

  if (adj.loading) {
    return (
      <Page width="wide">
        <PageHeader crumbs={[{ label: 'Procedures', to: links.safety() }, { label: 'Adjustments' }]} title="Setting the idling current" />
        <Skeleton height={320} />
      </Page>
    );
  }
  if (!ic || !channels.length) {
    return (
      <Page width="wide">
        <PageHeader crumbs={[{ label: 'Procedures', to: links.safety() }, { label: 'Adjustments' }]} title="Setting the idling current" />
        <ProcNav />
        <EmptyState title="The adjustment table is not available yet" missing={['data/manual/adjustments.json']} />
      </Page>
    );
  }

  const procedure = ic.procedure ?? [];
  const stopN = procedure.find((p) => p.id === 'stop')?.n;
  const stopStep = stopN ? `step ${stopN}` : 'the stop step';
  const steps: GuideStep[] = procedure.map((p) => {
    const chip = <SourceChip kind={p.kind} basis={p.addedBenchGuidance ? 'Added bench guidance: not in the manual, which only lists the warm-up and the limits.' : p.basis} confidence="high" />;
    const stepTitle = p.title ?? STEP_TITLES[p.id ?? ''] ?? `Step ${p.n}`;
    const base: GuideStep = { id: p.id ? `s-${p.id}` : `s${p.n}`, title: p.id === 'stop' ? <><Badge tone="danger" solid icon={<OctagonAlert />}>Stop step</Badge> {stepTitle}</> : stepTitle, summary: (p.plain.split('. ')[0] ?? p.plain).replace(/\.$/, '') + '.', body: <p>{p.plain}</p>, source: chip };
    switch (p.id) {
      case 'access':
        return { ...base, hazard: <Callout tone="danger" title="Unplug first." actions={<Link to={links.safety()}>Safety guide</Link>}>Mains plug out of the wall before the cover comes off.</Callout>, body: <p>{p.plain} <Link to={links.disassembly(1)}>Open procedure 1</Link>.</p> };
      case 'discharge':
        return { ...base, hazard: <Callout tone="danger" title="Stored charge.">The reservoir capacitors can hold a dangerous charge after the plug is out. Measure before you touch anything, and again before every clip move.</Callout> };
      case 'clip':
        return {
          ...base,
          hazard: <Callout tone="warn" title="Power off while you clip on.">A probe that slips between a resistor leg and the heat sink can destroy the output stage instantly.</Callout>,
          body: (
            <>
              <p>{p.plain}</p>
              {fig?.inset && <InsetFigure inset={fig.inset} page={fig.pdfPage} />}
            </>
          ),
          stuck: [
            { id: 'where', title: 'I cannot find the resistor', body: <>Use the <a href="#readings">test-point drawing</a> beside the readings: pick the channel and its parts are ringed in amber. The rear of the amplifier is at the top of the drawing.</> },
            { id: 'legs', title: 'Which legs?', body: <>The four MAIN L / R resistors (R333, R394, R334, R393) have two legs: measure across both. The other five have three legs: centre leg and either end leg. Never across the two outer legs: that reads about double.</> },
          ],
        };
      case 'power':
        return {
          ...base,
          hazard: <Callout tone="danger" title="Live from here on." actions={<Link to={`${links.safety()}#rails`}>About the rails</Link>}>Mains and supplies of about ±48 V are exposed. Keep one hand away from the chassis. Watch the meter from the moment you switch on.</Callout>,
        };
      case 'stop':
        return {
          ...base,
          hazard: <Callout tone="danger" title="Do not warm up or trim a channel that reads wrong at switch-on.">0 mV, a fast rise, or a reading far above 6 mV means a fault or a misplaced clip. Switch off and unplug.</Callout>,
          body: <p>{p.plain} <Link to={links.symptom()}>Start the troubleshooter</Link>.</p>,
          stuck: [
            { id: 'nothing', title: 'The meter shows 0.0 or nothing useful', body: <>Switch off first. Check the meter is on its lowest DC voltage range and shows tenths of a millivolt, and that the clips are on the right resistor. If it still reads 0 mV, that channel has no idling current: repair it before going on.</> },
            { id: 'minus', title: 'It shows a minus sign', body: <>Ignore the sign. A minus only means the probes are the other way round.</> },
          ],
        };
      case 'warm':
        return {
          ...base,
          body: (
            <>
              <p>{p.plain}</p>
              {ic.preconditionWhy && <p className={s.small}>Why wait: {ic.preconditionWhy} <SourceChip kind={ic.preconditionWhyKind} confidence={ic.preconditionWhyConfidence} /></p>}
              <WarmupTimer />
              {ic.precondition && <PrintedInManual text={ic.precondition} src={ic.preconditionSrc} />}
            </>
          ),
        };
      case 'adjust':
        return {
          ...base,
          body: (
            <>
              <p>{p.plain} Type it into <a href="#readings">your readings</a> below: the page tells you whether it is in range.</p>
              <p className={s.small}>Which way: clockwise usually raises the current on trimmers like these, but the manual does not say. Turn a few degrees, wait a few seconds, read again, and reverse if it moved the wrong way. <SourceChip kind="derived" confidence="low" basis={DIRECTION_BASIS} /></p>
            </>
          ),
          stuck: [
            { id: 'drift', title: 'The reading keeps changing', body: <>A slow drift in the first minutes is the amplifier warming up. If it keeps climbing steadily, switch off ({stopStep}).</> },
            { id: 'wrong', title: 'Turning the trimmer does nothing', body: <>Check you are on the right trimmer: there are two VR301 and two VR302: one pair on MAIN (1) for REAR L / R and one on the smaller VIDEO (5) board for FRONT L / R.</> },
            { id: 'range', title: 'It will not come into range', body: <>Do not keep turning. Switch off: that channel has a fault to repair first ({stopStep}).</> },
          ],
        };
      default:
        return base;
    }
  });

  return (
    <Page width="wide">
      <PageHeader
        crumbs={[{ label: 'Procedures', to: links.safety() }, { label: 'Adjustments' }]}
        title="Setting the idling current"
        lede="The only adjustment in the manual: a small standing current in each of the seven power amplifiers. Type in what your meter reads and the page tells you, channel by channel, whether it is right and which trimmer to turn."
        actions={<SourceChip src={ic.titleSrc ?? ic.tableSrc} what="Idling current adjustment" />}
      />
      <ProcNav />
      <SummaryStrip
        label="Adjustment at a glance"
        items={[
          { label: 'Channels', value: channels.length, mono: true },
          { label: 'Target (DC)', value: '2.5 – 6 mV', mono: true, tone: 'accent', chip: <SourceChip src={ic.tableSrc} what="Rating (DC)" /> },
          { label: 'Warm-up', value: '10 min, only after a steady switch-on', chip: <SourceChip src={ic.preconditionSrc} what="Precondition" /> },
          ...(ma ? [{ label: 'Current', value: `≈ ${Math.round(ma.min)}–${Math.round(ma.max)} mA`, mono: true, chip: <SourceChip kind={ma.kind} basis={ma.basis} confidence={ma.confidence} /> }] : []),
          { label: 'Access', value: <Link to={links.disassembly(1)}>Top cover only</Link> },
          { label: 'Risk', value: 'Live, ±48 V', tone: 'danger' },
        ]}
      />
      <Callout tone="danger" title="This is live work." actions={<Button to={links.safety()} variant="secondary" size="sm">Safety guide</Button>}>
        {ic.safety?.[0]?.plain ?? 'The cover is off and the amplifier is on.'} {ic.safety?.[0] && <SourceChip of={ic.safety[0]} />}
      </Callout>

      <Split
        main={
          <>
            <Section id="why" title="Why idling current matters">
              <Explain
                beginner={
                  <div className={s.paras}>
                    <p>
                      Each speaker channel ends in a pair of big transistors: one pushes current into the speaker, the other pulls it
                      back. A small steady current (the <strong>idling current</strong>) keeps both of them slightly on all the
                      time, so the hand-over between them is seamless.
                    </p>
                    <p>
                      <strong>Too little</strong> and quiet sounds pick up a gritty, harsh edge. <strong>Too much</strong> and the
                      transistors and heat sinks run hot while doing nothing, age faster, and at worst the current runs away until
                      parts fail or the amplifier shuts itself down.
                    </p>
                    <p>
                      You cannot easily put a current meter inside, so the manual measures the tiny voltage across a 0.22 Ω resistor
                      that is already in the circuit: 2.5 to 6 mV means roughly 11 to 27 mA.
                    </p>
                  </div>
                }
                technician={ic.technician}
                source={{ kind: ic.beginnerKind ?? 'general', basis: ic.beginnerBasis, confidence: 'high' }}
              />
              <p className={s.small}>
                <strong>When to do it:</strong> not as routine maintenance. Check it after replacing output or driver transistors, a
                trimmer or the bias parts of a channel, or when one channel runs noticeably hotter than the others.{' '}
                <SourceChip kind="general" confidence="high" />
              </p>
              {ic.beginner && (
                <details className={s.more}>
                  <summary>The long explanation</summary>
                  <div className={s.longText}>
                    {ic.beginner.split('\n\n').map((para, i) => <p key={i}>{para}</p>)}
                  </div>
                </details>
              )}
            </Section>

            <Section id="procedure" title="Step by step">
              <GuideSteps id="adjustments-idle" steps={steps} label="Idling current adjustment" />
            </Section>
          </>
        }
        rail={
          <>
            <RailCard title="Warm-up timer" id="timer">
              <p className={s.small}>Start it only after the switch-on check shows a steady, plausible reading.</p>
              <WarmupTimer compact />
            </RailCard>
            <RailCard title="You will need" id="need">
              <NeedList
                id="adjustments-need"
                items={[
                  { id: 'meter', label: 'A multimeter that reads tenths of a millivolt DC' },
                  { id: 'clips', label: 'Insulated clip probes' },
                  { id: 'driver', label: 'A small insulated screwdriver' },
                  { id: 'cover', label: <>Top cover off (<Link to={links.disassembly(1)}>procedure 1</Link>)</> },
                  { id: 'time', label: 'About 10 minutes per warm-up, plus a second round' },
                ]}
              />
              <SourceChip className={s.start} kind="general" confidence="high" />
            </RailCard>
            <RailCard title="Your case file" id="case">
              <CaseSummary channels={channels} onPick={(k) => { setSel(k); document.getElementById(`ch-${k}`)?.scrollIntoView({ block: 'center' }); }} />
            </RailCard>
            <RailCard title="On this page" id="toc">
              <OnThisPage
                items={[
                  { id: 'why', label: 'Why idling current matters' },
                  { id: 'procedure', label: 'Step by step' },
                  { id: 'readings', label: 'Your readings, channel by channel' },
                  { id: 'misprints', label: 'Two misprints in the table' },
                  { id: 'table', label: 'The table as printed' },
                ]}
              />
            </RailCard>
          </>
        }
      />

      <Section id="readings" title="Your readings, channel by channel" description="Type the millivolts you measure. Each reading is judged against 2.5–6 mV and can be saved to your case file.">
        <div className={s.readings}>
          <ol className={s.cards}>
            {channels.map((c) => (
              <ChannelCard key={c.key} c={c} selected={current?.key === c.key} onSelect={() => { setSel(c.key); if (window.matchMedia('(max-width: 1000px)').matches) document.getElementById('testpoints')?.scrollIntoView({ block: 'start' }); }} />
            ))}
          </ol>
          {fig && current && (
            <div className={s.figCol} id="testpoints">
              <Figure
                page={fig.pdfPage}
                bbox={fig.bbox}
                maxHeight={640}
                alt={`Test point drawing. ${current.row.item}: ${current.testRef} and ${current.trimmer} highlighted.`}
                caption={<>Test points, rear of the unit at the top. Amber: <strong>{current.row.item}</strong>.</>}
                hotspots={[
                  ...(fig.videoBoardOutline ? [{ id: 'video5', bbox: fig.videoBoardOutline.bbox, label: 'VIDEO (5) board outline', tone: 'signal' as const }] : []),
                  ...(fig.labels ?? []).map((l, i) => {
                    const ch = channels.find((x) => x.row.item === l.channel);
                    return {
                      id: `l${i}`,
                      at: l.symbolAt ?? l.at,
                      label: `${l.text} (${l.channel ?? ''}, ${l.type ?? ''})`,
                      tone: l.channel === current.row.item ? ('accent' as const) : ('signal' as const),
                      onClick: ch ? () => setSel(ch.key) : undefined,
                    };
                  }),
                ]}
              />
              <LocationText c={current} labels={(fig.labels ?? []).filter((l) => l.channel === current.row.item)} />
            </div>
          )}
        </div>
      </Section>

      <Section id="misprints" title="Two misprints in the table" description="The printed table names the wrong resistor for two channels. The drawing on the same page, the schematic and the parts list all agree on the right one.">
        <div className={s.misGrid}>
          {(ic.discrepancies ?? []).map((m) => {
            const label = fig?.labels?.find((l) => l.text === m.shouldBe);
            return (
              <article key={m.where} className={s.mis}>
                <span className="label">{m.where}</span>
                <p className={s.misLine}>
                  <span className={s.struck}>{m.printed}</span>
                  <span aria-hidden="true">→</span>
                  <strong className="mono">{m.shouldBe}</strong>
                  <CheckMark reason={`Manual misprint: the table prints ${m.printed}; use ${m.shouldBe}.`}>misprint</CheckMark>
                </p>
                <ul className={s.evidence}>
                  <li>Table prints <span className="mono">{m.printed}</span> <SourceChip src={m.src} what={`Table row (${m.where})`}>table · manual p.8</SourceChip></li>
                  {label && fig && (
                    <li>Test-point drawing prints <span className="mono">{m.shouldBe}</span> <SourceChip src={{ pdfPage: fig.pdfPage, manualPage: 8, bbox: boxAround(label.at, 180) }} what={`${m.shouldBe} on the test-point drawing`}>drawing · manual p.8</SourceChip></li>
                  )}
                  <li>Schematic shows <span className="mono">{m.shouldBe}</span> as the 0.22 Ω + 0.22 Ω emitter resistor <SourceChip src={SCH_MAIN} what="Power-amp schematic">schematic p.73</SourceChip></li>
                  <li>Parts list has <span className="mono">{m.shouldBe}</span> = VJ787600 0.22 Ω + 0.22 Ω 5 W <SourceChip src={PARTS_P69} what="Parts list">parts p.81</SourceChip></li>
                </ul>
                <p className={s.small}>{m.evidence} <SourceChip kind={m.kind} confidence={m.confidence} basis="Cross-check of the table against the drawing, the schematic and the parts list (data/notes/T02.md)." /></p>
              </article>
            );
          })}
        </div>
      </Section>

      <Section id="table" title="The table as printed" aside={<SourceChip src={ic.tableSrc} what="Idling current table" />}>
        <div className={s.tableBox}>
          <table className={s.table}>
            <thead>
              <tr>{(ic.tableColumns ?? ['Item', 'Test Point', 'Adjustment point', 'Rating (DC)']).map((h) => <th key={h} scope="col">{h}</th>)}<th scope="col"><span className="visually-hidden">Source</span></th></tr>
            </thead>
            <tbody>
              {channels.map((c) => (
                <tr key={c.key}>
                  <th scope="row" className="mono">{c.row.item}</th>
                  <td>
                    {c.row.testPoint}{' '}
                    {c.misprint && <CheckMark reason={`Misprint: ${c.misprint.printed} should be ${c.misprint.ref}.`}>{c.misprint.ref}</CheckMark>}
                  </td>
                  <td className="mono">{c.row.adjustPrinted}</td>
                  <td className="mono">{c.row.rating}</td>
                  <td><SourceChip src={c.row.src} what={`${c.row.item} row`} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Section>
    </Page>
  );
}

// ------------------------------------------------------------------ one channel

type Verdict = 'ok' | 'low' | 'high' | 'zero' | 'none';

function ChannelCard({ c, selected, onSelect }: { c: Channel; selected: boolean; onSelect: () => void }) {
  const saved = useMeasurement(c.node);
  const [text, setText] = useState(saved?.value != null ? String(saved.value) : '');
  const [justSaved, setJustSaved] = useState(false);
  const raw = parseFloat(text.replace(',', '.'));
  const v = Number.isFinite(raw) ? Math.abs(raw) : null;
  const status = v == null ? 'unknown' : judge(v, { min: c.min, max: c.max, unit: 'mV' });
  const verdict: Verdict = v == null ? 'none' : v === 0 ? 'zero' : (status as Verdict);
  const r = c.row;
  const id = `ch-${c.key}`;

  const save = () => {
    if (v == null) return;
    logMeasurement({
      node: c.node,
      label: `Idling current ${r.item}`,
      value: v,
      unit: 'mV',
      expected: { min: c.min, max: c.max, unit: 'mV' },
      note: `Across ${c.testRef}${c.threeLeg ? ' (centre leg to one end)' : ''}; trimmer ${c.trimmer} on ${c.boardName}.`,
      src: r.src,
      url: `${links.adjustments()}#${id}`,
    });
    setJustSaved(true);
  };
  useEffect(() => setJustSaved(false), [text]);

  return (
    <li id={id} className={cx(s.card, selected && s.cardSel, s[`v_${verdict}`])}>
      <div className={s.cardHead}>
        <button type="button" className={s.chName} aria-pressed={selected} onClick={onSelect} title="Show on the drawing">
          {r.item}
        </button>
        <span className={s.chMeaning}>{r.itemMeaning}</span>
        <SourceChip src={r.src} what={`${r.item} row`} />
      </div>
      <dl className={s.facts}>
        <div>
          <dt className="label">Measure across</dt>
          <dd>
            <Ref designator={c.testRef} board={c.board} showBoard={false} />
            {c.altRefs.length > 0 && <> or {c.altRefs.map((a) => <Ref key={a} designator={a} board={c.board} showBoard={false} />)}</>}
            <span className={s.how}> · {c.threeLeg ? 'centre leg and one end' : 'both ends'}</span>
            {c.misprint && (
              <> <CheckMark reason={`The table prints ${c.misprint.printed}. The drawing, schematic and parts list say ${c.misprint.ref}.`}>table says {c.misprint.printed}</CheckMark></>
            )}
          </dd>
        </div>
        <div>
          <dt className="label">Turn</dt>
          <dd>
            <Ref designator={c.trimmer} board={c.board} showBoard={false} /> <span className={s.how}>on {c.boardName}</span>
          </dd>
        </div>
      </dl>
      <BoardLinks c={c} />
      <div className={s.entry}>
        <label htmlFor={`${id}-in`} className="label">Your reading</label>
        <div className={s.entryRow}>
          <span className={s.inputWrap}>
            <input
              id={`${id}-in`}
              className={s.input}
              inputMode="decimal"
              autoComplete="off"
              placeholder="e.g. 4.1"
              value={text}
              onChange={(e) => setText(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && save()}
              aria-describedby={`${id}-verdict`}
            />
            <span className={s.unit}>mV</span>
          </span>
          <Button variant="secondary" onClick={save} disabled={v == null}>
            Save to case file
          </Button>
        </div>
      </div>
      <div id={`${id}-verdict`} className={s.verdict} aria-live="polite">
        <VerdictView c={c} v={v} verdict={verdict} />
      </div>
      {(justSaved || saved) && (
        <p className={s.saved}>
          {justSaved ? 'Saved. ' : 'Last saved: '}
          {saved && <span className="mono">{fmt(saved.value ?? 0)} mV · {saved.status === 'ok' ? 'in range' : saved.status} · {new Date(saved.at).toLocaleString()}</span>}{' '}
          <Link to={links.caseFile()}>Case file</Link>
        </p>
      )}
    </li>
  );
}

function VerdictView({ c, v, verdict }: { c: Channel; v: number | null; verdict: Verdict }) {
  if (verdict === 'none' || v == null) return <p className={s.hint}>Watch from switch-on: 0 mV or a fast rise means stop. Only if it is steady, warm up for 10 minutes with no signal; the target is then {c.min}–{c.max} mV.</p>;
  const mA = `≈ ${(v / R_EMITTER).toFixed(1)} mA`;
  const dir = <SourceChip kind="derived" confidence="low" basis={DIRECTION_BASIS} />;
  switch (verdict) {
    case 'ok':
      return (
        <>
          <p className={s.vLine}><Badge tone="ok" solid>In range</Badge> <span className="mono">{fmt(v)} mV {mA}</span></p>
          <p className={s.advice}>Leave <strong className="mono">{c.trimmer}</strong> alone.{(v < 3 || v > 5.5) && <> It is near the edge: about 4 mV is a comfortable middle if you want to move it.</>}</p>
        </>
      );
    case 'low':
      return (
        <>
          <p className={s.vLine}><Badge tone="warn" solid>Low</Badge> <span className="mono">{fmt(v)} mV {mA}</span></p>
          <p className={s.advice}>Turn <strong className="mono">{c.trimmer}</strong> a few degrees <strong>clockwise</strong> to raise it, wait, read again. If the reading falls, go the other way. {dir}</p>
        </>
      );
    case 'high':
      return (
        <>
          <p className={s.vLine}><Badge tone="danger" solid>High</Badge> <span className="mono">{fmt(v)} mV {mA}</span></p>
          <p className={s.advice}>{v > c.max * 2
            ? <>Far above the limit. Switch off and unplug now; do not warm up or trim this channel. It has a fault, or the clips are on the wrong part. <Link to={links.symptom()}>Troubleshooter</Link></>
            : <>Turn <strong className="mono">{c.trimmer}</strong> a few degrees <strong>anticlockwise</strong> to lower it, wait, read again. If it keeps climbing on its own, switch off: that is a fault. {dir}</>}</p>
        </>
      );
    case 'zero':
      return (
        <>
          <p className={s.vLine}><Badge tone="danger" solid>No current</Badge> <span className="mono">0 mV</span></p>
          <p className={s.advice}>Zero, at switch-on or after the warm-up, is a fault, not an adjustment. Switch off and unplug; do not warm up or trim this channel. Check the clips, then repair the channel first. <Link to={links.symptom()}>Troubleshooter</Link></p>
        </>
      );
  }
}

function BoardLinks({ c }: { c: Channel }) {
  const t = useDesignator(c.testRef, c.board);
  const vr = useDesignator(c.trimmer, c.board);
  const pcb = t.entry?.pcb?.[0] ?? vr.entry?.pcb?.[0];
  const page = pcb?.pdfPage ?? (c.board === 'VIDEO' ? VIDEO5_BOARD_PAGE : undefined);
  const sch = c.row.schematic;
  return (
    <div className={s.links}>
      {page && (
        <Link className={s.chipLink} to={links.board(page, { ref: pcb ? c.testRef : c.trimmer, board: c.board })}>
          On the board{!pcb && ' (page)'}
        </Link>
      )}
      {sch && (
        <Link className={s.chipLink} to={links.schematic(sch.pdfPage, { ref: c.trimmer, board: c.board, focus: sch.bbox })}>
          On the schematic
        </Link>
      )}
    </div>
  );
}

function LocationText({ c, labels }: { c: Channel; labels: TestPointLabel[] }) {
  return (
    <div className={s.loc}>
      <span className="label">Where {c.row.item} is</span>
      <p>{c.row.location}</p>
      <ul className={s.locList}>
        {labels.map((l) => (
          <li key={l.text + l.at.join()}>
            <span className="mono">{l.text}</span>: {l.type === 'trimmer' ? 'trimmer' : c.threeLeg ? 'three-legged resistor' : 'resistor'}, {l.board?.replace(/^P\.C\.B\.\s*/, '')}
            {l.uncertain && l.note && <> <CheckMark reason={l.note} /></>}
          </li>
        ))}
      </ul>
    </div>
  );
}

function InsetFigure({ inset, page }: { inset: NonNullable<NonNullable<AdjustmentsFull['testPointFigure']>['inset']>; page: number }) {
  return (
    <div className={s.inset}>
      <Figure
        page={page}
        bbox={inset.bbox}
        maxHeight={240}
        alt="The 'A or B' inset: a three-legged resistor; measure from the centre leg to either end leg."
        caption="“A or B”: centre leg to either end leg."
        hotspots={(inset.pins ?? []).map((p, i) => ({ id: `pin${i}`, at: p.at, label: p.role, tone: p.role.startsWith('centre') ? ('accent' as const) : ('signal' as const) }))}
      />
      <p className={s.small}>
        {inset.description} <SourceChip kind="derived" basis={inset.basis} confidence={inset.confidence} />
      </p>
    </div>
  );
}

// ------------------------------------------------------------------ rail widgets

function CaseSummary({ channels, onPick }: { channels: Channel[]; onPick: (k: string) => void }) {
  return (
    <>
      <ul className={s.caseList}>
        {channels.map((c) => <CaseRow key={c.key} c={c} onPick={onPick} />)}
      </ul>
      <Link to={links.caseFile()} className={s.caseLink}>Open the case file</Link>
    </>
  );
}

function CaseRow({ c, onPick }: { c: Channel; onPick: (k: string) => void }) {
  const m = useMeasurement(c.node);
  const tone = !m ? 'neutral' : m.status === 'ok' ? 'ok' : m.status === 'unknown' ? 'neutral' : m.status === 'low' ? 'warn' : 'danger';
  return (
    <li>
      <button type="button" className={s.caseRow} onClick={() => onPick(c.key)}>
        <span className="mono">{c.row.item}</span>
        {m ? <Badge tone={tone} mono>{fmt(m.value ?? 0)} mV</Badge> : <span className={s.notYet}>not measured</span>}
      </button>
    </li>
  );
}

function WarmupTimer({ compact }: { compact?: boolean }) {
  const TOTAL = 600;
  const [start, setStart] = useState<number | null>(null);
  const [paused, setPaused] = useState<number | null>(null);
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    if (start == null || paused != null) return;
    const t = window.setInterval(() => setNow(Date.now()), 1000);
    return () => window.clearInterval(t);
  }, [start, paused]);
  const elapsed = start == null ? 0 : Math.min(TOTAL, Math.floor(((paused ?? now) - start) / 1000));
  const left = TOTAL - elapsed;
  const done = start != null && left <= 0;
  const mm = `${Math.floor(left / 60)}:${String(left % 60).padStart(2, '0')}`;
  return (
    <div className={cx(s.timer, compact && s.timerCompact)} data-print="hide">
      <span className={cx(s.timerVal, done && s.timerDone)} role="timer" aria-live={done ? 'polite' : 'off'}>
        {done ? 'Time is up: check the meter' : mm}
      </span>
      <div className={s.timerBtns}>
        {start == null || done ? (
          <Button size="sm" variant="secondary" icon={<Play />} onClick={() => { setStart(Date.now()); setNow(Date.now()); setPaused(null); }}>
            {done ? 'Again' : 'Start 10 min'}
          </Button>
        ) : paused != null ? (
          <Button size="sm" variant="secondary" icon={<Play />} onClick={() => { setStart(start + (Date.now() - paused)); setPaused(null); setNow(Date.now()); }}>
            Resume
          </Button>
        ) : (
          <Button size="sm" variant="secondary" icon={<Pause />} onClick={() => setPaused(Date.now())}>
            Pause
          </Button>
        )}
        {start != null && (
          <Button size="sm" variant="ghost" iconOnly icon={<RotateCcw />} onClick={() => { setStart(null); setPaused(null); }}>
            Reset timer
          </Button>
        )}
      </div>
    </div>
  );
}
