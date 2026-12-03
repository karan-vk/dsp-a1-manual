import { useMemo, useState, type ReactNode } from 'react';
import { Link } from 'react-router';
import { ArrowRight, Cpu, Gauge, Power, Stethoscope } from 'lucide-react';
import { useData } from '../../lib/data.ts';
import { links, slug } from '../../lib/links.ts';
import { cx } from '../../lib/utils.ts';
import { Badge, Button, Callout, EmptyState, Explain, FLDisplay, Kbd, Page, PageHeader, Section, Skeleton, SourceChip, Steps } from '../../ui/index.ts';
import { adVolts, judgeAd, prov, useDiag, useMainCpu } from '../diag/model.ts';
import type { Ad9Field, Ad9Page, CpuInput, CpuPin, DiagData, ProtDisplay, Prov, SrcKind } from '../diag/types.ts';
import { EXTRA, type Cause, type Where } from './content.ts';
import s from './Protection.module.css';

// ---------------------------------------------------------------- page

export function Component() {
  const { data: diag, loading, missing } = useDiag();
  const cpu = useMainCpu();
  const journeys = useGuides();
  return (
    <Page width="wide">
      <PageHeader
        crumbs={[{ label: 'Diagnose' }, { label: 'Protection messages' }]}
        title="Protection messages"
        lede="When the amplifier senses trouble it switches itself off and remembers why. Find your message, see how fast it shut off, what it means in plain words, and what to check first. Technician detail is one tap away."
        actions={<SourceChip src={{ pdfPage: 11 }} what="protection section">manual p.9</SourceChip>}
      />
      {loading && <Skeleton lines={6} label="Loading protection data" />}
      {missing && <EmptyState title="Protection data is not available yet" missing={['data/manual/diag.json']} />}
      {diag && <Loaded diag={diag} pins={cpu.pins} journeys={journeys} />}
    </Page>
  );
}

function Loaded({ diag, pins, journeys }: { diag: DiagData; pins: Map<number, CpuPin>; journeys: Guide[] }) {
  const displays = diag.protection?.displays ?? [];
  const history = diag.protection?.history;
  return (
    <>
      <MyAmpShutsOff diag={diag} displays={displays} />
      {displays.length === 0 ? (
        <EmptyState title="No protection messages in the data yet" missing={['data/manual/diag.json › protection › displays']} />
      ) : (
        <Section id="messages" title="The four messages" aside={<SourceChip of={diag.protection} what="protection messages" />}>
          <div className={s.cards}>
            {displays.map((d) => (
              <MessageCard key={d.id} diag={diag} d={d} pins={pins} journeys={journeys} />
            ))}
          </div>
        </Section>
      )}

      <Section id="history" title="How the amplifier remembers a trip" aside={<SourceChip of={history} what="protection history" />}>
        <div className={s.twoCol}>
          <div>
            <Explain beginner={history?.plain} technician={history?.text} text={history?.text} source={history ? { ...history, kind: 'manual' } : undefined} />
            {diag.protection?.otherCauses && (
              <Callout tone="info" title="A message does not always mean the monitored part has failed">
                {diag.protection.otherCauses.plain} <SourceChip of={diag.protection.otherCauses} />
              </Callout>
            )}
          </div>
          <div className={s.readHistory}>
            <h3>See the stored message</h3>
            <p>Start DIAG. For the first two seconds the display shows the stored protection message, or “DIAGNOSTIC MODE” when none is stored.</p>
            <Button to={links.diagMenu()} icon={<Stethoscope />} variant="secondary">How to start DIAG</Button>
            <p className={s.dim}>Leaving DIAG with menu 8 on RESERVED clears the history <em>and</em> the owner’s settings. Read it first, then choose INHIBIT.</p>
          </div>
        </div>
      </Section>

      <Circuits diag={diag} pins={pins} />
    </>
  );
}

// ---------------------------------------------------------------- journeys (guides)

interface Guide { id: string; title?: string; hay: string }

/**
 * data/synth/journeys.json is produced by another agent and its shape is not fixed yet. Read it defensively:
 * any array of objects with a string `id` (top level, or under journeys / guides / items) counts.
 * A guide is offered on a protection card when its text mentions that message.
 */
function useGuides(): Guide[] {
  const q = useData<unknown>('synth/journeys');
  return useMemo(() => {
    const d = q.data as unknown;
    const arr: unknown[] = Array.isArray(d) ? d : d && typeof d === 'object' ? ((d as Record<string, unknown>).journeys as unknown[] | undefined) ?? ((d as Record<string, unknown>).guides as unknown[] | undefined) ?? ((d as Record<string, unknown>).items as unknown[] | undefined) ?? [] : [];
    return arr.flatMap((j): Guide[] => {
      if (!j || typeof j !== 'object') return [];
      const o = j as Record<string, unknown>;
      if (typeof o.id !== 'string') return [];
      return [{ id: o.id, title: typeof o.title === 'string' ? o.title : undefined, hay: JSON.stringify(o).toLowerCase().slice(0, 4000) }];
    });
  }, [q.data]);
}
const guidesFor = (guides: Guide[], id: string) => {
  const a = id.toLowerCase();
  const b = slug(id);
  return guides.filter((g) => g.hay.includes(a) || g.hay.includes(b)).slice(0, 3);
};

// ---------------------------------------------------------------- entry point

const TIMING: { label: string; hint: string; to: string }[] = [
  { label: 'Instantly', hint: 'as soon as I switch on, or with a click', to: 'I PROTECTION' },
  { label: 'After about 2 seconds', hint: 'powers up, then drops out', to: 'PS PRT' },
  { label: 'After about 3 seconds', hint: 'a bit longer than that', to: 'DC PRT' },
  { label: 'After it has been running, or it feels hot', hint: 'no fixed delay is stated', to: 'TMP PRT' },
];

function MyAmpShutsOff({ diag, displays }: { diag: DiagData; displays: ProtDisplay[] }) {
  const has = (id: string) => displays.some((d) => d.id === id);
  const t = (id: string) => displays.find((d) => d.id === id)?.powerOff;
  return (
    <section className={s.hero} aria-labelledby="shuts-off-h">
      <div className={s.heroMain}>
        <span className="label">Start here</span>
        <h2 id="shuts-off-h" className={s.heroTitle}>My amp shuts off</h2>
        <p className={s.heroLede}>
          Switch it off and unplug it first. Then tell us what you saw, and we will take you to the matching message. Not sure? The guided troubleshooter asks plain questions and narrows it down.
        </p>
        <div className={s.heroActions}>
          <Button to={links.symptom('shuts-off')} variant="primary" size="lg" iconRight={<ArrowRight />}>
            Walk me through it
          </Button>
          <Button to={links.diagMenu()} variant="secondary" size="lg" icon={<Stethoscope />}>
            Read the stored message
          </Button>
        </div>
        <Callout tone="warn" title="Safety first.">
          Unplug it from the mains before you touch anything inside. Disconnect all speaker cables before trying it again.{' '}
          <Link to={links.safety()}>Read the safety page →</Link>
        </Callout>
      </div>
      <div className={s.heroAsk}>
        <h3>How fast did it switch off?</h3>
        <ul className={s.ask}>
          {TIMING.filter((x) => has(x.to)).map((x) => (
            <li key={x.to}>
              <a href={`#${slug(x.to)}`} className={s.askLink}>
                <span>
                  <strong>{x.label}</strong>
                  <span className={s.dim}>{x.hint}</span>
                </span>
                <span className={s.askTo}>
                  <span className="mono">{x.to}</span>
                  <ArrowRight size={16} aria-hidden="true" />
                </span>
              </a>
            </li>
          ))}
          <li>
            <a href="#history" className={cx(s.askLink, s.askQuiet)}>
              <span>
                <strong>It shows nothing at all</strong>
                <span className={s.dim}>The display can stay dark if its own supply failed (PS PRT).</span>
              </span>
              <span className={s.askTo}><ArrowRight size={16} aria-hidden="true" /></span>
            </a>
          </li>
        </ul>
        <p className={s.dim}>
          Timings are the manual’s: {displays.map((d) => `${d.id} ${t(d.id) ?? 'n/a'}`).join(' · ')}. <SourceChip src={diag.protection?.src} what="shut-off timings" />
        </p>
      </div>
    </section>
  );
}

// ---------------------------------------------------------------- cards

function provOfWhere(diag: DiagData, d: ProtDisplay, where: Where, kind: SrcKind, basis: string): Prov {
  const trouble = diag.troubleCauses?.find((t) => /protection function works/i.test(t.symptom))?.causes?.[0];
  const src =
    where === 'display' ? d.src
    : where === 'history' ? diag.protection?.history?.src
    : where === 'other' ? diag.protection?.otherCauses?.src
    : where === 'trouble' ? trouble?.src
    : undefined;
  return { kind: src ? kind : kind === 'manual' ? 'derived' : kind, src, basis, confidence: kind === 'general' ? 'medium' : undefined };
}

const SHUT: Record<string, { tag: string; tone: 'danger' | 'warn' | 'accent' }> = {
  'I PROTECTION': { tag: 'Switches off instantly', tone: 'danger' },
  'PS PRT': { tag: 'Switches off after 2 s', tone: 'warn' },
  'DC PRT': { tag: 'Switches off after about 3 s', tone: 'warn' },
  'TMP PRT': { tag: 'Switches off when over-temperature is sensed', tone: 'accent' },
};

function MessageCard({ diag, d, pins, journeys }: { diag: DiagData; d: ProtDisplay; pins: Map<number, CpuPin>; journeys: Guide[] }) {
  const extra = EXTRA[d.id];
  const input: CpuInput | undefined = diag.protection?.cpuInputs?.find((c) => c.message === d.id);
  const pin = input?.pin ? pins.get(input.pin) : undefined;
  const guides = guidesFor(journeys, d.id);
  const shut = SHUT[d.id];
  const safe = (extra?.checks ?? []).filter((c) => !c.tech);
  const tech = (extra?.checks ?? []).filter((c) => c.tech);
  const mk = (c: (typeof safe)[number]) => ({
    id: c.id,
    title: c.title,
    aside: c.where || c.kind ? <SourceChip of={provOfWhere(diag, d, c.where ?? 'none', c.kind ?? 'general', c.basis ?? '')} /> : undefined,
    body: <p>{c.body}</p>,
  });
  const sym = links.symptom('shuts-off');
  return (
    <article id={slug(d.id)} className={s.card} aria-labelledby={`${slug(d.id)}-h`}>
      <header className={s.cardHead}>
        <div className={s.cardTitle}>
          <span className="label">Protection message</span>
          <h3 id={`${slug(d.id)}-h`} className="mono">{d.id}</h3>
          <div className={s.badges}>
            {shut && <Badge tone={shut.tone} solid>{shut.tag}</Badge>}
            {d.showsPercent && <Badge tone="signal" mono>ends with a %</Badge>}
            {d.signal && <Badge mono>{d.signal}</Badge>}
          </div>
        </div>
        <div className={s.cardFl}>
          {d.flLines && <FLDisplay lines={d.flLines} label={`${d.flLines.map((l) => l.trim()).join(' / ')}`} />}
          <SourceChip of={d} what={`${d.id} display`} />
        </div>
      </header>

      <div className={s.facts}>
        <section aria-label="What the display shows">
          <h4>What the display shows</h4>
          <p>
            {d.showsPercent
              ? <>Line 2 ends with a number and a % sign{d.exampleValue ? <> (the manual’s example shows <code className={s.code}>{d.exampleValue}</code>)</> : null}. That is the reading the amplifier took at the moment it tripped, in percent of 5 V.</>
              : <>Only the message. No number follows it: this trip is a plain over-current signal, not a measured value. {d.behaviour && <span className={s.dim}>The manual notes the display is only there to show the history.</span>}</>}
          </p>
          {d.flLines && <p className={s.dim}>Line 1 stays <code className={s.code}>DSP-A1 SUM:FD80</code> in the manual’s drawing: the model and the main CPU’s checksum.</p>}
        </section>
        <section aria-label="How fast it shuts off">
          <h4>How fast it shuts off</h4>
          <p><strong>{d.powerOff ? cap(d.powerOff) : 'No timing stated'}.</strong> {d.behaviour && <span className={s.dim}>{d.behaviour}</span>}</p>
          <SourceChip of={d} what={`${d.id} shut-off`} />
        </section>
      </div>

      <section aria-label="What it means" className={s.block}>
        <h4>What it means</h4>
        <Explain beginner={d.beginner} technician={d.technician} text={d.cause ?? d.meaning} source={prov(d, d.technicianKind ?? 'derived')} />
        {d.causeNote && <p className={s.checkNote}><Badge tone="warn">check</Badge> {d.causeNote}</p>}
        {d.detail && d.detail.length > 0 && (
          <details className={s.details}>
            <summary>What the circuit watches</summary>
            <ul className={s.plainList}>
              {d.detail.map((x) => (
                <li key={x.group}>
                  <strong>{x.group}:</strong> <span className="mono">{x.items}</span> <SourceChip of={x} />
                  {x.explain && <span className={s.dim}> {x.explain}</span>}
                </li>
              ))}
            </ul>
          </details>
        )}
      </section>

      {d.showsPercent && <PercentCheck diag={diag} id={d.id} />}

      {extra && (
        <section aria-label="Likely causes, most likely first" className={s.block}>
          <h4>Likely causes, in the order to suspect them</h4>
          <ol className={s.causes}>
            {extra.causes.map((c: Cause, i) => (
              <li key={i}>
                <span className={s.rank}>{i + 1}</span>
                <span>{c.text} <SourceChip of={provOfWhere(diag, d, c.where, c.kind, c.basis)} /></span>
              </li>
            ))}
          </ol>
          <p className={s.dim}>The manual does not rank its causes. The order is by how cheaply each can be checked and how common it is in general amplifier practice.</p>
        </section>
      )}

      {extra && (
        <section aria-label="Safe first checks" className={s.block}>
          <h4>Safe first checks</h4>
          <Steps id={`prot-${slug(d.id)}-safe`} steps={safe.map(mk)} toolbar={false} />
          {tech.length > 0 && (
            <>
              <Callout tone="danger" title="Technician steps: mains and the power-amplifier rails.">
                Everything below needs the cover off. The supply rails and large capacitors stay dangerous after unplugging. Only a trained person should do these; discharge the capacitors first and read the{' '}
                <Link to={links.safety()}>safety page</Link>.
              </Callout>
              <Steps id={`prot-${slug(d.id)}-tech`} steps={tech.map(mk)} toolbar={false} start={safe.length + 1} />
            </>
          )}
        </section>
      )}

      <footer className={s.links} aria-label={`Where to go next for ${d.id}`}>
        <Button to={sym} variant="primary" size="sm" iconRight={<ArrowRight />}>Troubleshooting wizard</Button>
        {guides.map((g) => <Button key={g.id} to={links.guide(g.id)} variant="secondary" size="sm">{g.title ?? g.id}</Button>)}
        <Button to={links.diagMenu(9, extra?.diagSub)} variant="secondary" size="sm" icon={<Gauge />}>DIAG menu 9</Button>
        {input?.pin && <Button to={links.ic('function-ic1', input.pin)} variant="secondary" size="sm" icon={<Cpu />}>CPU pin {input.pin}</Button>}
        <Button to={links.schematic(57, { ref: 'IC1', board: 'FUNCTION' })} variant="ghost" size="sm">FUNCTION schematic</Button>
        {pin?.schematic?.dcV && <span className={s.dim}>{pin.schematic.label ?? input?.signal} reads {pin.schematic.dcV} V on the schematic{pin.schematic.uncertain ? ' (faint print)' : ''}.</span>}
      </footer>
    </article>
  );
}

const cap = (t: string) => t.charAt(0).toUpperCase() + t.slice(1);

/** "What does the number mean?" for the three messages that print a percentage. */
function PercentCheck({ diag, id }: { diag: DiagData; id: string }) {
  const name = id === 'PS PRT' ? 'PRV' : id === 'DC PRT' ? 'PRD' : 'THM';
  const pages = (diag.menus?.find((m) => m.no === 9)?.pages as Ad9Page[] | undefined)?.filter((p): p is Ad9Page => typeof p === 'object') ?? [];
  const fld: Ad9Field | undefined = pages.flatMap((p) => p.fields ?? []).find((f) => f.name === name);
  const [v, setV] = useState('');
  const n = /^\d{1,3}$/.test(v) && Number(v) <= 100 ? Number(v) : null;
  const verdict = n != null && (name === 'THM' || name === 'PRD' || name === 'PRV') ? judgeAd(name, n, fld) : null;
  if (!fld) return null;
  const inputId = `pct-${slug(id)}`;
  return (
    <section className={cx(s.block, s.pct)} aria-label={`Decode the number after ${id}`}>
      <h4>What the number after {id} means</h4>
      <div className={s.pctRow}>
        <label htmlFor={inputId} className={s.pctLabel}>
          <span className="label">Number shown (%)</span>
        </label>
        <input id={inputId} inputMode="numeric" autoComplete="off" maxLength={3} value={v} placeholder="000" onChange={(e) => setV(e.target.value.replace(/[^\d]/g, ''))} className={s.pctInput} />
        <span className={s.dim}>
          {name} normal range {fld.normal ?? `${fld.normalMin}–${fld.normalMax}`} on menu 9. {n != null && <>That is {adVolts(n)} at the CPU pin.</>} <SourceChip of={fld} />
        </span>
      </div>
      {verdict && (
        <p className={cx(s.verdict, verdict.tone === 'ok' ? s.vOk : verdict.tone === 'warn' ? s.vWarn : s.vBad)} aria-live="polite">
          <strong>{verdict.head}.</strong> {verdict.body}
        </p>
      )}
      {!verdict && v !== '' && <p className={s.dim}>Type a whole number from 0 to 100.</p>}
    </section>
  );
}

// ---------------------------------------------------------------- detection circuits

function Circuits({ diag, pins }: { diag: DiagData; pins: Map<number, CpuPin> }) {
  const inputs = diag.protection?.cpuInputs ?? [];
  if (inputs.length === 0) return null;
  const displays = diag.protection?.displays ?? [];
  return (
    <Section
      id="circuits"
      title="How the detection circuits work"
      description="For technicians. Four lines reach the main CPU (IC1, HD64F3337YF16, FUNCTION board). Three are read as voltages, one is a plain logic level."
      aside={<SourceChip of={diag.protection?.cpuInputsNote} what="CPU cross-reference" />}
    >
      <ol className={s.lanes} aria-label="From the watched circuit to the shutdown">
        {inputs.map((c) => {
          const p = c.pin ? pins.get(c.pin) : undefined;
          const d = displays.find((x) => x.id === c.message);
          const pr = p?.protection;
          const analog = !!pr?.normalPercent;
          return (
            <li key={c.signal} className={s.lane}>
              <div className={s.laneWatch}>
                <span className="label">Watches</span>
                <strong>{c.function ?? d?.cause}</strong>
                {d?.detail?.length ? <span className={s.dim}>{d.detail.map((x) => `${x.group}: ${x.items}`).join('; ')}</span> : null}
                {d?.id === 'I PROTECTION' && <span className={s.dim}>Current is sensed on each channel’s output transistors; the channels share one line.</span>}
              </div>
              <span className={s.laneArrow} aria-hidden="true">→</span>
              <div className={s.lanePin}>
                <span className="label">CPU input</span>
                <strong className="mono">{c.signal} · pin {c.pin}</strong>
                <span className="mono">{c.terminal}{c.type ? ` · ${c.type}` : ''}</span>
                <span className={s.dim}>
                  {analog
                    ? <>Normal {pr?.normalPercent?.[0]}–{pr?.normalPercent?.[1]} % of 5 V ({pr?.normalVolts})</>
                    : <>Logic level; {c.schematicVoltage ?? '0'} V printed in the normal state</>}
                </span>
                {p?.schematic?.dcV && analog && <span className={s.dim}>Schematic shows {p.schematic.dcV} V{p.schematic.uncertain ? <> <Badge tone="warn">check</Badge></> : null}</span>}
                <span className={s.laneLinks}>
                  <SourceChip of={c} />
                  {c.pin && <Link to={links.ic('function-ic1', c.pin)} className={s.inlineLink}>pin table →</Link>}
                </span>
              </div>
              <span className={s.laneArrow} aria-hidden="true">→</span>
              <div className={s.laneOut}>
                <span className="label">Then</span>
                <strong className="mono">{c.message}</strong>
                <span>{d?.powerOff ? cap(d.powerOff) : 'n/a'}</span>
                <a href={`#${slug(c.message ?? '')}`} className={s.inlineLink}>card ↑</a>
              </div>
            </li>
          );
        })}
      </ol>

      <h3 className={s.subhead}>Normal ranges on the A/D scale (percent of 5 V)</h3>
      <div className={s.bars}>
        {inputs.filter((c) => c.signal !== 'PRI').map((c) => {
          const p = c.pin ? pins.get(c.pin) : undefined;
          const r = p?.protection?.normalPercent;
          if (!r) return null;
          return <RangeBar key={c.signal} name={c.signal} range={r} trip={c.signal === 'THM' ? 5 : undefined} high={c.signal === 'THM' ? 40 : undefined} volts={p?.protection?.normalVolts} src={p?.protection?.srcAd} />;
        })}
      </div>

      <div className={s.tableBox}>
        <table className={s.table}>
          <thead>
            <tr>
              <th scope="col">Signal</th><th scope="col" className={s.num}>Pin</th><th scope="col">Port</th><th scope="col">Function</th>
              <th scope="col">Normal reading</th><th scope="col">Schematic (V)</th><th scope="col">Behaviour</th>
            </tr>
          </thead>
          <tbody>
            {inputs.map((c) => {
              const p = c.pin ? pins.get(c.pin) : undefined;
              const pr = p?.protection;
              return (
                <tr key={c.signal}>
                  <th scope="row" className="mono">{c.signal}</th>
                  <td className={s.num}>{c.pin}</td>
                  <td className="mono">{p?.port ?? c.terminal}</td>
                  <td>{c.function}</td>
                  <td className="mono">{pr?.normalPercent ? `${pr.normalPercent[0]}–${pr.normalPercent[1]} % · ${pr.normalVolts}` : 'n/a'}</td>
                  <td className="mono">{p?.schematic?.dcV ?? c.schematicVoltage ?? 'n/a'}{p?.schematic?.uncertain && <> <Badge tone="warn">check</Badge></>}</td>
                  <td>{pr?.action ?? 'n/a'} <SourceChip src={pr?.srcAd ?? c.src} what={`${c.signal} normal range`} /></td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
      {pins.get(34)?.schematic?.note && <p className={s.checkNote}><Badge tone="warn">check</Badge> THM: {pins.get(34)?.schematic?.note}</p>}
      <p className={s.dim}>
        Percent to volts: 100 % = 5 V. Which circuit feeds which input is a reading of the CPU pin table and the schematics, not printed in the DIAG section. {diag.protection?.cpuInputsNote?.text}
      </p>
      <div className={s.cta}>
        <Button to={links.schematic(57, { ref: 'IC1', board: 'FUNCTION' })} variant="secondary" icon={<Cpu />}>FUNCTION schematic with IC1</Button>
        <Button to={links.schematic(61, { board: 'MAIN' })} variant="secondary" icon={<Power />}>MAIN schematic (power amplifier, -VP regulator)</Button>
        <Button to={links.ic('function-ic1')} variant="secondary">Main CPU pinout</Button>
        <Button to={links.diagMenu(9)} variant="secondary" icon={<Gauge />}>Read these live in DIAG menu 9</Button>
      </div>
      <p className={s.dim}>
        You can read the four measured inputs without opening the unit: <Kbd>PROGRAM +</Kbd> to menu 9, then <Kbd>SET MENU +</Kbd> twice for page 2.
      </p>
    </Section>
  );
}

function RangeBar({ name, range, trip, high, volts, src }: { name: string; range: [number, number]; trip?: number; high?: number; volts?: string; src?: Prov['src'] }): ReactNode {
  const pct = (n: number) => `${Math.max(0, Math.min(100, n))}%`;
  return (
    <figure className={s.bar}>
      <figcaption>
        <span className="mono"><strong>{name}</strong> normal {range[0]}–{range[1]} %</span>
        <span className={s.dim}>{volts}</span>
        <SourceChip src={src} what={`${name} normal range`} />
      </figcaption>
      <div className={s.track} role="img" aria-label={`${name} scale 0 to 100 percent. Normal ${range[0]} to ${range[1]}.${trip ? ` Below ${trip} the amplifier switches off.` : ''}${high ? ` Above ${high} suspect the sensing circuit.` : ''}`}>
        {trip != null && <span className={s.segTrip} style={{ left: 0, width: pct(trip) }} />}
        {high != null && <span className={s.segHigh} style={{ left: pct(high), width: pct(100 - high) }} />}
        <span className={s.segOk} style={{ left: pct(range[0]), width: pct(range[1] - range[0]) }} />
        {[0, 20, 40, 60, 80, 100].map((t) => <span key={t} className={s.tick} style={{ left: pct(t) }}>{t}</span>)}
      </div>
      <p className={s.dim}>
        {trip != null ? `Falls as the heat sink gets hotter. Below ${trip} (red): switches off, TMP PRT. Above ${high ?? range[1]} (amber): sensing circuit suspect.` : 'Outside the band the manual says the protection works and the power goes off.'}
      </p>
    </figure>
  );
}
