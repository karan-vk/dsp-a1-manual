/* The explorer's side panel: inspector for a part, block panel, signal panel, and the text-equivalent lists. */
import { Fragment, useMemo, useState, type ReactNode } from 'react';
import { Link } from 'react-router';
import { ArrowRight, CircuitBoard, ExternalLink, Package, Pin, Route, ScanSearch } from 'lucide-react';
import { pin } from '../../lib/case.ts';
import { openInspector } from '../../lib/inspector.ts';
import { links } from '../../lib/links.ts';
import { boxAround } from '../../lib/provenance.ts';
import { boardKey, DESIGNATOR_RE, normRef } from '../../lib/refs.ts';
import type { Bbox } from '../../lib/types.ts';
import { cx } from '../../lib/utils.ts';
import { Badge, Button, EmptyState, Explain, Ref, SourceChip } from '../../ui/index.ts';
import { FlagMark, LogButton, VoltTile } from './bits.tsx';
import { HINT_BASIS, hintFor } from './catalog.ts';
import { useExplorer } from './context.ts';
import { gridBox, KIND_LABEL, normNet, posOf, type CompKind, type FlagHit, type SchFlag, type SchComponent, type SchRegion, type SchVoltage } from './model.ts';
import { mateOn, targetSheet } from './sheets.ts';
import s from './Panels.module.css';

const CATEGORY: Record<string, string> = {
  'power-amp': 'power amplifier', preamp: 'preamplifier', 'input-select': 'input selector', tone: 'tone control', volume: 'volume',
  dac: 'digital-to-analog', adc: 'analog-to-digital', dsp: 'sound processor', decoder: 'decoder', mcu: 'microcomputer', memory: 'memory',
  clock: 'clock', 'digital-io': 'digital in/out', video: 'video', osd: 'on-screen display', display: 'display', 'power-supply': 'power supply',
  regulator: 'regulator', protection: 'protection', muting: 'muting', relay: 'relay', fan: 'fan', standby: 'standby', headphone: 'headphones',
  'connector-field': 'connectors', other: 'other',
};
export const catLabel = (c?: string) => (c ? CATEGORY[c] ?? c.replace(/-/g, ' ') : '');

// ---------------------------------------------------------------- refs inside text

/** A designator as a button that selects it on this sheet (or the shared hover card if it is not drawn here). */
export function RefChip({ designator: r, board }: { designator: string; board?: string }) {
  const x = useExplorer();
  const n = normRef(r);
  const c = x.compByRef.get(n);
  if (!c) return <Ref designator={n} board={board ?? x.model.boards[0]} />;
  return (
    <button type="button" className={s.refChip} onClick={() => x.selectComp(c, true)} title={`Show ${n} on the sheet`}>
      {n}
    </button>
  );
}

/** Text with every designator drawn on this sheet turned into a RefChip. */
export function Linkify({ text }: { text: string | undefined }) {
  const x = useExplorer();
  if (!text) return null;
  const re = new RegExp(DESIGNATOR_RE.source, 'g');
  const out: ReactNode[] = [];
  let last = 0;
  for (const m of text.matchAll(re)) {
    const i = m.index ?? 0;
    if (!x.compByRef.has(normRef(m[0]))) continue;
    if (i > last) out.push(text.slice(last, i));
    out.push(<RefChip key={i} designator={m[0]} />);
    last = i + m[0].length;
  }
  if (last < text.length) out.push(text.slice(last));
  return <>{out}</>;
}

function NetChip({ name }: { name: string }) {
  const x = useExplorer();
  const n = normNet(name);
  if (!x.netNames.has(n)) return <span className="mono">{name}</span>;
  return (
    <button type="button" className={cx(s.netChip, x.activeNet === n && s.netOn)} aria-pressed={x.activeNet === n} onClick={() => x.selectNet(x.activeNet === n ? null : n, true)} title={`Highlight every ${n} on the sheet`}>
      {name}
    </button>
  );
}

/** Free-text signal name with any known net names turned into NetChips. */
function SignalText({ text }: { text: string }) {
  const x = useExplorer();
  const parts = text.split(/(\s*[,/]\s*|\s+)/);
  return (
    <>
      {parts.map((p, i) => (x.netNames.has(normNet(p)) ? <NetChip key={i} name={p} /> : <Fragment key={i}>{p}</Fragment>))}
    </>
  );
}

function Head({ label, title, mono, flags, children }: { label: string; title: ReactNode; mono?: boolean; flags?: SchFlag[]; children?: ReactNode }) {
  return (
    <div className={s.head}>
      <span className="label">{label}</span>
      <h2 className={cx(s.title, mono && s.monoTitle)}>
        {title} <FlagMark flags={flags} />
      </h2>
      {children}
    </div>
  );
}

// ---------------------------------------------------------------- part inspector

export function CompInspector({ c }: { c: SchComponent }) {
  const x = useExplorer();
  const region = c.region ? x.regionById.get(c.region) : undefined;
  const bk = boardKey(c.board);
  const entry = x.refs?.refs[`${bk}:${c.ref}`];
  const part = entry?.parts?.[0];
  const pcb = entry?.pcb?.[0];
  const url = x.link({ ref: c.ref, board: bk });
  const label = `${c.board} · ${c.ref}`;

  const positioned = x.model.voltages.filter((v) => v.ref === c.ref && !/ pin /.test(v.where));
  const failures = useMemo(() => {
    const out: (SchRegion['failureModes'][number] & { region: SchRegion })[] = [];
    for (const r of x.model.regions) {
      for (const f of r.failureModes) {
        if (f.suspects.some((sus) => new RegExp(`\\b${c.ref}\\b`).test(sus.toUpperCase()))) out.push({ ...f, region: r });
      }
    }
    return out;
  }, [x.model.regions, c.ref]);

  const kindName = KIND_LABEL[c.kind];
  const facts: [string, ReactNode][] = [];
  if (c.type) facts.push(['Marked', <span className="mono">{c.type}{c.fullType && c.fullType !== c.type ? ` = ${c.fullType}` : ''}</span>]);
  else if (c.fullType) facts.push(['Type', <span className="mono">{c.fullType}</span>]);
  facts.push(['Kind', `${kindName}${c.polarity ? ` (${c.polarity})` : ''}`]);
  if (c.value) facts.push(['Value', <span className="mono">{c.value}</span>]);
  if (c.package) facts.push(['Package', c.package]);
  if (part) facts.push(['Part no.', <span className="mono">{part.partNo}{part.desc ? ` · ${part.type ?? ''} ${part.desc}` : ''}</span>]);
  if (c.label) facts.push(['Printed label', <span className="mono">{c.label}</span>]);
  for (const [k, v] of c.facts) if (!(k === 'Printed label' && c.label)) facts.push([k, <span className="mono">{v}</span>]);

  return (
    <div className={s.stack}>
      <Head label={`${c.board} · ${region?.name ?? kindName}`} title={c.ref} mono flags={c.flags}>
        {c.role ? <p className={s.lede}><Linkify text={c.role} /></p> : <p className={s.dimText}>{kindName}. The transcription gives no description of its job.</p>}
        {region && (
          <p className={s.rel}>
            Part of{' '}
            <button type="button" className={s.linkBtn} onClick={() => x.selectRegion(region.id, true)}>{region.name}</button>
            {c.thin && <>. Known from the block's part list only.</>}
          </p>
        )}
      </Head>

      <dl className={s.dl}>
        {facts.map(([k, v], i) => (
          <Fragment key={i}>
            <dt>{k}</dt>
            <dd>{v}</dd>
          </Fragment>
        ))}
      </dl>

      {c.conn && <ConnectorFollow c={c} />}

      {(c.terminals.length > 0 || positioned.length > 0) && (
        <section className={s.sub}>
          <div className={s.subHead}>
            <h3>Voltages printed beside it</h3>
            <SourceChip src={c.src} what={`${label} on the schematic`}>manual · sheet {x.model.short}</SourceChip>
          </div>
          <div className={s.tiles}>
            {c.terminals.map((t) => (
              <VoltTile key={t.name} name={TERMINAL[t.name] ?? t.name} value={t.value} node={`${bk}:${c.ref}:${t.name}`} label={`${label} ${TERMINAL[t.name] ?? t.name}`} src={c.src} url={url} />
            ))}
            {positioned.slice(0, 9).map((v) => (
              <VoltTile key={v.id} name={v.where.replace(c.ref, '').trim() || 'here'} value={v.value} unit={v.unit} node={x.voltNode(v)} label={v.where} src={v.at ? { pdfPage: x.pdf, bbox: boxAround(v.at, 220) } : c.src} url={url} uncertain={v.uncertain} />
            ))}
          </div>
          {c.terminals.length > 0 && <p className={s.dimText}>Terminal names (emitter, base, collector) are the transcriber's reading of the drawing.</p>}
        </section>
      )}

      {c.pins.length > 0 && <PinTable c={c} url={url} />}

      {failures.length > 0 && (
        <section className={s.sub}>
          <h3>When this part is the problem</h3>
          <ul className={s.fails}>
            {failures.map((f, i) => (
              <li key={i}>
                <p className={s.symptom}>{f.symptom} <SourceChip kind="derived" basis={f.basis ?? `Repair reasoning about "${f.region.name}", from the schematic.`} confidence={f.confidence as 'high' | 'medium' | 'low' | undefined} /></p>
                {f.why && <p className={s.dimText}><Linkify text={f.why} /></p>}
                {f.check && <p className={s.check}><span className="label">Check</span> <Linkify text={f.check} /></p>}
              </li>
            ))}
          </ul>
        </section>
      )}

      {c.notes.length > 0 && (
        <section className={s.sub}>
          <h3>Notes from the transcription</h3>
          {c.notes.map((n, i) => <p key={i} className={s.dimText}><Linkify text={n} /></p>)}
        </section>
      )}

      <div className={s.sourceRow}>
        <SourceChip src={c.src} what={`${label} on the schematic`} />
        {!pcb && <span className={s.dimText}>Board position not located yet.</span>}
      </div>

      <div className={s.actions}>
        <Button variant="primary" icon={<CircuitBoard />} onClick={() => x.showBoard(c.ref)}>Show on board</Button>
        <Button icon={<Package />} to={links.part(bk, c.ref)}>Open in parts</Button>
        <Button icon={<Pin />} onClick={() => pin({ kind: 'part', key: `${bk}:${c.ref}`, label: `${bk} · ${c.ref}`, url })}>Add to case file</Button>
        <Button variant="ghost" icon={<ScanSearch />} onClick={() => openInspector(c.ref, bk)}>Full inspector</Button>
        {entry?.ic && <Button variant="ghost" to={links.ic(entry.ic)}>IC pinout</Button>}
      </div>
    </div>
  );
}

const TERMINAL: Record<string, string> = { E: 'emitter', B: 'base', C: 'collector', G: 'gate', D: 'drain', S: 'source', A: 'anode', K: 'cathode' };

function PinTable({ c, url }: { c: SchComponent; url: string }) {
  const x = useExplorer();
  const [all, setAll] = useState(c.pins.length <= 24);
  const pins = all ? c.pins : c.pins.slice(0, 24);
  const bk = boardKey(c.board);
  return (
    <section className={s.sub}>
      <div className={s.subHead}>
        <h3>{c.kind === 'connector' ? 'Pins and signals' : 'Pins'}</h3>
        <span className={s.dimText}>{c.pins.length} listed · only what the sheet shows</span>
      </div>
      <div className={s.tableBox}>
        <table className={s.table}>
          <thead>
            <tr>
              <th scope="col">Pin</th>
              <th scope="col">Name</th>
              <th scope="col">Connects to</th>
              <th scope="col" className={s.num}>V</th>
            </tr>
          </thead>
          <tbody>
            {pins.map((p, i) => (
              <tr key={`${p.pin}-${i}`}>
                <td className="mono">{p.pin}</td>
                <td>{p.label ? <NetChip name={p.label} /> : <span className={s.dimText}>none</span>} <FlagMark flags={p.flags} compact /></td>
                <td className={s.netCell}>
                  {p.net ? <Linkify text={p.net} /> : null}
                  {p.extra ? <span className={s.dimText}> {p.extra}</span> : null}
                </td>
                <td className={s.num}>
                  {p.voltage ? (
                    <span className={s.pinV}>
                      <span className="mono">{p.voltage}</span>
                      <LogButton value={p.voltage} node={`${bk}:${c.ref}:pin${p.pin}`} label={`${bk} · ${c.ref} pin ${p.pin}${p.label ? ` (${p.label})` : ''}`} src={c.src} url={url} />
                    </span>
                  ) : null}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {!all && <Button size="sm" variant="ghost" onClick={() => setAll(true)}>Show all {c.pins.length} pins</Button>}
      {x.activeNet && <p className={s.dimText}>Tap a pin name to highlight that signal everywhere on the sheet.</p>}
    </section>
  );
}

/** Where a cable goes, with a jump to the mating connector on the other sheet. */
function ConnectorFollow({ c }: { c: SchComponent }) {
  const x = useExplorer();
  const to = targetSheet(c.conn, x.manifest, x.refs, x.index);
  const target = to ? x.index?.find((sh) => sh.pdfPage === to) : undefined;
  const mate = mateOn(target, c.conn, c.board, c.ref, x.pdf);
  const box = !mate && target ? gridBox(target.gridRefs, c.conn?.grid) : undefined;
  const sameSheet = to === x.pdf;
  const href = to
    ? mate
      ? links.schematic(to, { ref: mate.ref, board: boardKey(mate.board) })
      : box
        ? links.schematic(to, { focus: box })
        : `/schematics/${to}`
    : undefined;
  return (
    <section className={cx(s.sub, s.follow)}>
      <h3>Follow this cable</h3>
      <p>
        Goes to <strong>{c.conn?.toBoard ?? 'an unnamed board'}</strong>
        {c.conn?.toRef && <> at <span className="mono">{c.conn.toRef}</span></>}
        {c.conn?.cable && <> on cable <span className="mono">{c.conn.cable}</span></>}
        {c.conn?.grid && <>, printed grid square <span className="mono">{c.conn.grid}</span></>}.
      </p>
      {href ? (
        target || sameSheet ? (
          <Button to={href} iconRight={<ArrowRight />} variant="secondary">
            {sameSheet ? `Show ${mate?.ref ?? c.conn?.toRef ?? 'the other end'}` : `Open ${target?.short ?? `sheet ${to}`}${mate ? ` at ${mate.ref}` : ''}`}
          </Button>
        ) : (
          <div className={s.pendingBox}>
            <span>The {hintFor(to!)?.name ?? `pdf ${to}`} sheet is being transcribed.</span>
            <Button size="sm" to={href} iconRight={<ArrowRight />}>Open the scan</Button>
            <Button size="sm" variant="ghost" to={links.original(to)} icon={<ExternalLink />}>Original page</Button>
          </div>
        )
      ) : (
        <p className={s.dimText}>The sheet does not say which page the other end is drawn on.</p>
      )}
    </section>
  );
}

// ---------------------------------------------------------------- region panel

export function RegionPanel({ r }: { r: SchRegion }) {
  const x = useExplorer();
  const volts = x.model.voltages.filter((v) => v.region === r.id);
  const [allV, setAllV] = useState(false);
  const url = x.link({ region: r.id });
  const paths = x.model.signalPaths.filter((p) => p.steps.some((st) => st.region === r.id));
  return (
    <div className={s.stack}>
      <Head label={`${r.board} · ${catLabel(r.category)}${r.channel ? ` · ${r.channel}` : ''}`} title={r.name} flags={r.flags}>
        {r.printedLabel && <span className={s.printed}>printed: {r.printedLabel}</span>}
      </Head>
      <Explain
        beginner={r.beginner}
        technician={r.technician ? <Linkify text={r.technician} /> : undefined}
        source={{ kind: (r.kind as 'derived' | undefined) ?? 'derived', basis: r.basis ?? 'Our reading of this block on the schematic: what it does, in plain words.', confidence: (r.confidence as 'high' | undefined) ?? 'high' }}
      />
      <div className={s.sourceRow}>
        <SourceChip src={r.src} what={r.name}>manual · sheet {x.model.short}</SourceChip>
      </div>

      {(r.signalsIn.length > 0 || r.signalsOut.length > 0) && (
        <section className={s.sub}>
          <h3>What goes in and out</h3>
          <ul className={s.io}>
            {r.signalsIn.map((sig, i) => (
              <li key={`i${i}`}><span className={s.ioDir}>in</span><span><SignalText text={sig.name} />{sig.from && <>, from <Endpoint id={sig.from} /></>}</span></li>
            ))}
            {r.signalsOut.map((sig, i) => (
              <li key={`o${i}`}><span className={s.ioDir}>out</span><span><SignalText text={sig.name} />{sig.to && <>, to <Endpoint id={sig.to} /></>}</span></li>
            ))}
          </ul>
        </section>
      )}

      {r.supplies.length > 0 && (
        <section className={s.sub}>
          <h3>Supplies</h3>
          <div className={s.chips}>{r.supplies.map((sp) => <NetChip key={sp} name={sp} />)}</div>
        </section>
      )}

      {r.keyComponents.length > 0 && (
        <section className={s.sub}>
          <h3>Key parts</h3>
          <ul className={s.keys}>
            {r.keyComponents.map((k, i) => (
              <li key={`${k.ref}-${i}`}>
                <RefChip designator={k.ref} board={r.board} />
                <span className={s.keyText}>{k.type && <span className="mono">{k.type}</span>} {k.role}</span>
              </li>
            ))}
          </ul>
        </section>
      )}

      {r.adjustments.length > 0 && (
        <section className={s.sub}>
          <h3>Adjustments</h3>
          <ul className={s.keys}>
            {r.adjustments.map((a) => (
              <li key={a.ref}><RefChip designator={a.ref} board={r.board} /><span className={s.keyText}>{a.purpose}</span></li>
            ))}
          </ul>
          <Link to={links.adjustments()} className={s.more}>Adjustment procedures</Link>
        </section>
      )}

      {volts.length > 0 && (
        <section className={s.sub}>
          <div className={s.subHead}>
            <h3>Printed voltages</h3>
            <span className={s.dimText}>{volts.length}</span>
          </div>
          <div className={s.tiles}>
            {(allV ? volts : volts.slice(0, 9)).map((v) => (
              <VoltTile key={v.id} name={v.where} value={v.value} unit={v.unit} node={x.voltNode(v)} label={v.where} src={v.at ? { pdfPage: x.pdf, bbox: boxAround(v.at, 220) } : r.src} url={url} uncertain={v.uncertain} />
            ))}
          </div>
          {volts.length > 9 && !allV && <Button size="sm" variant="ghost" onClick={() => setAllV(true)}>Show all {volts.length}</Button>}
        </section>
      )}

      {r.failureModes.length > 0 && (
        <section className={s.sub}>
          <h3>How this block fails</h3>
          <ul className={s.fails}>
            {r.failureModes.map((f, i) => (
              <li key={i}>
                <p className={s.symptom}>{f.symptom} <SourceChip kind="derived" basis={f.basis ?? 'Repair reasoning from the schematic.'} confidence={f.confidence as 'high' | 'medium' | 'low' | undefined} /></p>
                {f.suspects.length > 0 && <p className={s.suspects}><span className="label">Suspects</span> <Linkify text={f.suspects.join(', ')} /></p>}
                {f.why && <p className={s.dimText}><Linkify text={f.why} /></p>}
                {f.check && <p className={s.check}><span className="label">Check</span> <Linkify text={f.check} /></p>}
              </li>
            ))}
          </ul>
        </section>
      )}

      {paths.length > 0 && (
        <section className={s.sub}>
          <h3>Signal paths through this block</h3>
          <div className={s.chips}>
            {paths.map((p) => (
              <Button key={p.id} size="sm" variant="secondary" icon={<Route />} pressed={x.pathId === p.id} onClick={() => x.setPath(x.pathId === p.id ? null : p.id)}>{p.name}</Button>
            ))}
          </div>
        </section>
      )}

      {r.notes.length > 0 && (
        <section className={s.sub}>
          <h3>Notes</h3>
          {r.notes.map((n, i) => <p key={i} className={s.dimText}><Linkify text={n} /></p>)}
        </section>
      )}

      <div className={s.actions}>
        <Button variant="primary" icon={<CircuitBoard />} onClick={() => x.showBoard(r.keyComponents[0]?.ref)}>Show the board</Button>
        <Button icon={<Pin />} onClick={() => pin({ kind: 'region', key: `sch${x.pdf}:${r.id}`, label: `${r.name} (${x.model.short} sheet)`, url })}>Add to case file</Button>
      </div>
    </div>
  );
}

/** A region id or connector ref named as a signal's source / destination. */
function Endpoint({ id }: { id: string }) {
  const x = useExplorer();
  const r = x.regionById.get(id);
  if (r) return <button type="button" className={s.linkBtn} onClick={() => x.selectRegion(r.id, true)}>{r.name}</button>;
  return <Linkify text={id} />;
}

// ---------------------------------------------------------------- voltage / flag panels

export function VoltPanel({ v }: { v: SchVoltage }) {
  const x = useExplorer();
  const r = v.region ? x.regionById.get(v.region) : undefined;
  return (
    <div className={s.stack}>
      <Head label={`Printed voltage${r ? ` · ${r.name}` : ''}`} title={<span className="mono">{v.value} {v.unit}</span>} flags={v.uncertain ? [{ kind: 'uncertain', text: v.note ?? 'Uncertain reading.' }] : undefined}>
        <p className={s.lede}><Linkify text={v.where} /></p>
      </Head>
      <div className={s.tiles}>
        <VoltTile name="printed" value={v.value} unit={v.unit} node={x.voltNode(v)} label={v.where} src={v.at ? { pdfPage: x.pdf, bbox: boxAround(v.at, 220) } : undefined} url={x.link({})} uncertain={v.uncertain} />
      </div>
      {v.note && <p className={s.dimText}>{v.note}</p>}
      {x.model.notes.filter((n) => /volt/i.test(n.text)).map((n, i) => (
        <p key={i} className={s.dimText}>{n.plain ?? n.text} {n.src && <SourceChip src={n.src} what="printed note" />}</p>
      ))}
      <div className={s.sourceRow}>
        {v.at && <SourceChip src={{ pdfPage: x.pdf, bbox: boxAround(v.at, 260) }} what={`${v.value} ${v.unit} at ${v.where}`} />}
        {r && <button type="button" className={s.linkBtn} onClick={() => x.selectRegion(r.id)}>About this block</button>}
      </div>
    </div>
  );
}

// ---------------------------------------------------------------- signal panel

export function NetPanel({ name }: { name: string }) {
  const x = useExplorer();
  const net = x.model.nets.find((n) => n.name === name);
  if (!net) return <EmptyState compact title={`${name} is not a signal name on this sheet`} />;
  const others = (x.index ?? []).filter((sh) => sh.pdfPage !== x.pdf && sh.nets[name]);
  const placed = net.hits.filter((h) => h.at || h.bbox);
  return (
    <div className={s.stack}>
      <Head label={net.supply ? 'Supply rail' : 'Signal'} title={name} mono>
        {net.meaning && <p className={s.lede}>{net.meaning}</p>}
        <p className={s.dimText}>{placed.length} place{placed.length === 1 ? '' : 's'} highlighted on this sheet. Everything else is dimmed.</p>
      </Head>
      <ul className={s.hits}>
        {net.hits.map((h, i) => (
          <li key={i}>
            <button
              type="button"
              className={s.hitBtn}
              disabled={!h.at && !h.bbox}
              onClick={() => {
                if (h.kind === 'region' && h.region) x.selectRegion(h.region, true);
                else if (h.at) x.focusAt(boxAround(h.at, 420));
                else if (h.bbox) x.focusAt(h.bbox);
              }}
            >
              <span className={s.hitKind}>{HIT_KIND[h.kind]}</span>
              <span className={s.hitText}>{h.text}</span>
            </button>
          </li>
        ))}
      </ul>
      {net.exits.length > 0 && (
        <section className={s.sub}>
          <h3>Where it leaves this board</h3>
          <ul className={s.exits}>
            {net.exits.map((e, i) => <Exit key={i} name={name} e={e} />)}
          </ul>
        </section>
      )}
      {others.length > 0 && (
        <section className={s.sub}>
          <h3>Same name on other sheets</h3>
          <p className={s.dimText}>Usually the same wire after it crosses a cable; confirm at the connector.</p>
          <div className={s.chips}>
            {others.map((sh) => (
              <Button key={sh.pdfPage} size="sm" variant="secondary" to={`/schematics/${sh.pdfPage}?net=${encodeURIComponent(name)}`} iconRight={<ArrowRight />}>
                {sh.short} · {sh.nets[name]}
              </Button>
            ))}
          </div>
        </section>
      )}
      <div className={s.actions}>
        <Button variant="ghost" onClick={() => x.selectNet(null)}>Clear highlight</Button>
      </div>
    </div>
  );
}

const HIT_KIND: Record<string, string> = {
  'connector-pin': 'connector', 'cpu-pin': 'CPU pin', 'ic-pin': 'IC pin', label: 'label', region: 'block', voltage: 'voltage', line: 'line',
};

function Exit({ name, e }: { name: string; e: { ref: string; pin: string; board: string; conn: NonNullable<SchComponent['conn']> } }) {
  const x = useExplorer();
  const to = targetSheet(e.conn, x.manifest, x.refs, x.index);
  const target = to ? x.index?.find((sh) => sh.pdfPage === to) : undefined;
  const mate = mateOn(target, e.conn, e.board, e.ref, x.pdf);
  const hasNet = target?.nets[name];
  const href = to
    ? hasNet
      ? `/schematics/${to}?net=${encodeURIComponent(name)}${mate ? `&ref=${encodeURIComponent(mate.ref)}&board=${encodeURIComponent(boardKey(mate.board))}` : ''}`
      : mate
        ? links.schematic(to, { ref: mate.ref, board: boardKey(mate.board) })
        : `/schematics/${to}`
    : undefined;
  return (
    <li className={s.exit}>
      <span>
        <RefChip designator={e.ref} /> pin <span className="mono">{e.pin}</span> → <strong>{e.conn.toBoard ?? '?'}</strong>
        {(mate?.ref ?? e.conn.toRef) && <> · <span className="mono">{mate?.ref ?? e.conn.toRef}</span></>}
      </span>
      {href && to !== x.pdf && (
        target ? (
          <Button size="sm" variant="secondary" to={href} iconRight={<ArrowRight />}>Follow to {target.short}</Button>
        ) : (
          <span className={s.pendingInline}>
            <Button size="sm" variant="ghost" to={href}>{hintFor(to!)?.name ?? `pdf ${to}`} (being transcribed)</Button>
          </span>
        )
      )}
    </li>
  );
}

// ---------------------------------------------------------------- overview (nothing selected)

export function Overview({ missing }: { missing: boolean }) {
  const x = useExplorer();
  const m = x.model;
  const hint = hintFor(x.pdf);
  return (
    <div className={s.stack}>
      <Head label={`Sheet · ${m.boards.join(', ') || hint?.name || ''}`} title={m.short}>
        <span className={s.printed}>{m.title}</span>
      </Head>
      {missing ? (
        <EmptyState
          title="Sheet being transcribed"
          missing={[`data/manual/schematic-p${x.pdf}.json`]}
          actions={<><Button to={links.original(x.pdf)} icon={<ExternalLink />}>View the original page</Button><Button variant="ghost" to="/schematics">All sheets</Button></>}
        >
          The scan is here and zoomable; the blocks, parts, voltages and signals appear as soon as the transcription lands.
          {hint && <> Expected on this sheet: {hint.hint.toLowerCase()}. <SourceChip kind="derived" basis={HINT_BASIS} confidence="medium" /></>}
        </EmptyState>
      ) : (
        <>
          {(m.summary.beginner || m.summary.technician) && (
            <Explain beginner={m.summary.beginner} technician={m.summary.technician ? <Linkify text={m.summary.technician} /> : undefined} source={{ kind: 'derived', basis: 'Summary of the sheet written from the transcription.', confidence: 'high' }} />
          )}
          <ul className={s.tips}>
            <li><strong>Tap a part</strong> on the drawing to see what it does, its printed voltages and how it fails.</li>
            <li><strong>Blocks</strong> outlines each job on the sheet; tap a block for a plain-words explanation.</li>
            <li><strong>Signals</strong>: tap a signal name to light up every place it appears and follow it through the cables to other sheets.</li>
            <li><strong>Voltages</strong> marks every printed DC voltage. Log what you measure; it goes into your case file.</li>
          </ul>
        </>
      )}
      {m.sheetNotes.map((n, i) => (
        <p key={i} className={s.dimText}>{n.text} {n.kind && <SourceChip kind={n.kind as 'derived'} basis={n.basis} confidence={n.confidence as 'high' | undefined} />}</p>
      ))}
    </div>
  );
}

// ---------------------------------------------------------------- lists (text equivalents of the overlays)

export function BlocksList({ selected }: { selected: string | null }) {
  const x = useExplorer();
  const m = x.model;
  if (!m.regions.length) return <EmptyState compact title="No blocks transcribed for this sheet yet" missing={[`data/manual/schematic-p${x.pdf}.json`]} />;
  return (
    <div className={s.stack}>
      {m.signalPaths.length > 0 && (
        <section className={s.sub}>
          <h3>Signal paths</h3>
          <p className={s.dimText}>Pick one to number its stages on the drawing.</p>
          <ul className={s.list}>
            {m.signalPaths.map((p) => (
              <li key={p.id}>
                <button type="button" className={cx(s.row, x.pathId === p.id && s.rowOn)} aria-pressed={x.pathId === p.id} onClick={() => x.setPath(x.pathId === p.id ? null : p.id)}>
                  <Route size={16} aria-hidden="true" className={s.rowIcon} />
                  <span className={s.rowMain}>{p.name}</span>
                </button>
                {x.pathId === p.id && (
                  <ol className={s.steps}>
                    {p.beginner && <p className={s.dimText}>{p.beginner}</p>}
                    {p.steps.map((st, i) => {
                      const r = x.regionById.get(st.region);
                      return (
                        <li key={i}>
                          <span className={s.stepNo}>{i + 1}</span>
                          <span>
                            {r ? <button type="button" className={s.linkBtn} onClick={() => x.selectRegion(r.id, true)}>{r.name}</button> : <span className="mono">{st.region}</span>}
                            {st.what && <span className={s.dimText}>: <Linkify text={st.what} /></span>}
                          </span>
                        </li>
                      );
                    })}
                  </ol>
                )}
              </li>
            ))}
          </ul>
        </section>
      )}
      <section className={s.sub}>
        <h3>Blocks on this sheet</h3>
        <ul className={s.list}>
          {m.regions.map((r) => (
            <li key={r.id}>
              <button type="button" className={cx(s.row, selected === r.id && s.rowOn)} aria-pressed={selected === r.id} onClick={() => x.selectRegion(r.id, true)}>
                <span className={s.rowMain}>{r.name}</span>
                <span className={s.rowMeta}>{catLabel(r.category)}{m.boards.length > 1 ? ` · ${r.board}` : ''}</span>
                {r.flags.length > 0 && <span className={s.rowFlag}>check</span>}
              </button>
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}

const KIND_ORDER: CompKind[] = ['ic', 'transistor', 'connector', 'trimmer', 'relay', 'fuse', 'switch', 'crystal', 'display', 'jack', 'diode', 'inductor', 'jumper', 'transformer', 'passive', 'other'];

export function PartsList({ selected }: { selected: string | null }) {
  const x = useExplorer();
  const [q, setQ] = useState('');
  const groups = useMemo(() => {
    const nq = q.trim().toUpperCase();
    const list = x.comps.filter((c) => !nq || c.ref.includes(nq) || (c.type ?? '').toUpperCase().includes(nq) || (c.role ?? '').toUpperCase().includes(nq));
    return KIND_ORDER.map((k) => ({ k, items: list.filter((c) => c.kind === k).sort((a, b) => a.ref.localeCompare(b.ref, 'en', { numeric: true })) })).filter((g) => g.items.length);
  }, [x.comps, q]);
  if (!x.comps.length) return <EmptyState compact title="No parts located on this sheet yet" missing={[`data/manual/schematic-p${x.pdf}.json`]} />;
  return (
    <div className={s.stack}>
      <label className={s.filter}>
        <span className="visually-hidden">Filter parts</span>
        <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Filter by ref, type or job" className="mono" />
      </label>
      {groups.map((g) => (
        <section key={g.k} className={s.sub}>
          <div className={s.subHead}><h3>{KIND_LABEL[g.k]}</h3><span className={s.dimText}>{g.items.length}</span></div>
          <ul className={s.list}>
            {g.items.map((c) => (
              <li key={c.id}>
                <button type="button" className={cx(s.row, selected === c.id && s.rowOn)} aria-pressed={selected === c.id} onClick={() => x.selectComp(c, true)} disabled={!posOf(c)}>
                  <span className={s.rowRef}>{c.ref}</span>
                  <span className={s.rowMain}>{c.type && <span className="mono">{c.type} </span>}<span className={s.rowRole}>{c.role ?? ''}</span></span>
                  {c.flags.length > 0 && <span className={s.rowFlag}>check</span>}
                </button>
              </li>
            ))}
          </ul>
        </section>
      ))}
    </div>
  );
}

export function SignalsList() {
  const x = useExplorer();
  const [q, setQ] = useState('');
  const nq = q.trim().toUpperCase();
  const nets = x.model.nets.filter((n) => !nq || n.name.includes(nq) || (n.meaning ?? '').toUpperCase().includes(nq));
  const supplies = nets.filter((n) => n.supply);
  const offboard = nets.filter((n) => !n.supply && n.exits.length);
  const local = nets.filter((n) => !n.supply && !n.exits.length);
  if (!x.model.nets.length) return <EmptyState compact title="No signal names transcribed for this sheet yet" missing={[`data/manual/schematic-p${x.pdf}.json`]} />;
  const group = (title: string, list: typeof nets, note?: string) =>
    list.length > 0 && (
      <section className={s.sub}>
        <div className={s.subHead}><h3>{title}</h3><span className={s.dimText}>{list.length}</span></div>
        {note && <p className={s.dimText}>{note}</p>}
        <div className={s.chips}>{list.map((n) => <NetChip key={n.name} name={n.name} />)}</div>
      </section>
    );
  return (
    <div className={s.stack}>
      {x.activeNet && <NetPanel name={x.activeNet} />}
      <label className={s.filter}>
        <span className="visually-hidden">Filter signals</span>
        <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Filter signal names" className="mono" />
      </label>
      {group('Supply rails', supplies, 'Tap one to see which blocks it feeds.')}
      {group('Signals that leave this board', offboard, 'These go through a cable; follow them to the other sheet.')}
      {group('Signals on this board', local)}
    </div>
  );
}

export function VoltsList() {
  const x = useExplorer();
  const byRegion = useMemo(() => {
    const m = new Map<string, SchVoltage[]>();
    for (const v of x.model.voltages) {
      const k = v.region ?? '';
      m.set(k, [...(m.get(k) ?? []), v]);
    }
    return [...m.entries()];
  }, [x.model.voltages]);
  const [open, setOpen] = useState<string | null>(null);
  if (!x.model.voltages.length) return <EmptyState compact title="No printed voltages transcribed for this sheet yet" missing={[`data/manual/schematic-p${x.pdf}.json`]} />;
  return (
    <div className={s.stack}>
      <p className={s.dimText}>
        {x.model.voltages.length} printed DC voltages. Tap a block to see its readings; each one can be logged against your own measurement.
      </p>
      {byRegion.map(([rid, list]) => {
        const r = x.regionById.get(rid);
        const isOpen = open === rid;
        return (
          <section key={rid || 'none'} className={s.sub}>
            <button type="button" className={cx(s.row, isOpen && s.rowOn)} aria-expanded={isOpen} onClick={() => setOpen(isOpen ? null : rid)}>
              <span className={s.rowMain}>{r?.name ?? 'Outside the outlined blocks'}</span>
              <span className={s.rowMeta}>{list.length}</span>
            </button>
            {isOpen && (
              <div className={s.tiles}>
                {list.map((v) => (
                  <div key={v.id} className={s.voltWrap}>
                    <VoltTile name={v.where} value={v.value} unit={v.unit} node={x.voltNode(v)} label={v.where} src={v.at ? { pdfPage: x.pdf, bbox: boxAround(v.at, 220) } : undefined} url={x.link({})} uncertain={v.uncertain} />
                    {v.at && <button type="button" className={s.findBtn} onClick={() => x.selectVolt(v)} aria-label={`Show ${v.where} on the sheet`}>show</button>}
                  </div>
                ))}
              </div>
            )}
          </section>
        );
      })}
    </div>
  );
}

export function NotesList() {
  const x = useExplorer();
  const m = x.model;
  const empty = !m.notes.length && !m.symbols.length && !m.tables.length && !m.waveforms.length && !m.crossSheet.length && !m.flags.length;
  if (empty) return <EmptyState compact title="No notes, tables or waveforms transcribed for this sheet yet" missing={[`data/manual/schematic-p${x.pdf}.json`]} />;
  return (
    <div className={s.stack}>
      {m.flags.length > 0 && (
        <section className={s.sub}>
          <div className={s.subHead}><h3>Readings to check</h3><span className={s.dimText}>{m.flags.length}</span></div>
          <ul className={s.list}>
            {m.flags.map((f) => {
              const box: Bbox | undefined = f.bbox ?? (f.at ? boxAround(f.at, 400) : undefined);
              return (
                <li key={f.id} className={s.flagRow}>
                  <span className={s.rowFlag}>{f.kind === 'sic' ? 'sic' : f.kind === 'discrepancy' ? 'discrepancy' : 'check'}</span>
                  <span className={s.flagText}><span className="mono">{f.where}</span>: {f.text}</span>
                  {box && <button type="button" className={s.findBtn} onClick={() => x.focusAt(box)}>show</button>}
                </li>
              );
            })}
          </ul>
        </section>
      )}
      {m.notes.length > 0 && (
        <section className={s.sub}>
          <h3>Printed notes</h3>
          {m.notes.map((n, i) => (
            <div key={i} className={s.note}>
              <Explain text={n.text} plain={n.plain} />
              {n.src && <SourceChip src={n.src} what="printed note" />}
            </div>
          ))}
        </section>
      )}
      {m.symbols.length > 0 && (
        <section className={s.sub}>
          <h3>Symbols used on the sheet</h3>
          <dl className={s.dl}>
            {m.symbols.map((sy, i) => (
              <Fragment key={i}>
                <dt className="mono">{sy.symbol}</dt>
                <dd>{sy.meaning} {sy.kind && sy.kind !== 'manual' && <SourceChip kind={sy.kind as 'derived'} basis={sy.basis} confidence={sy.confidence as 'high' | undefined} />}</dd>
              </Fragment>
            ))}
          </dl>
        </section>
      )}
      {m.waveforms.length > 0 && (
        <section className={s.sub}>
          <h3>Oscilloscope waveforms</h3>
          <ul className={s.fails}>
            {m.waveforms.map((w) => (
              <li key={w.id}>
                <p className={s.symptom}>{w.id}{w.where && <span className={s.dimText}> · <Linkify text={w.where} /></span>} {w.src && <SourceChip src={w.src} what={`waveform ${w.id}`} />}</p>
                {w.settings.length > 0 && <p className="mono">{w.settings.map(([k, v]) => `${k} ${v}`).join(' · ')}</p>}
                {(w.beginner || w.description) && <Explain beginner={w.beginner} technician={w.description} reading={false} />}
                {w.at && <button type="button" className={s.findBtn} onClick={() => x.focusAt(boxAround(w.at!, 500))}>show the probe point</button>}
              </li>
            ))}
          </ul>
        </section>
      )}
      {m.tables.map((t) => (
        <section key={t.id} className={s.sub}>
          <div className={s.subHead}>
            <h3>{t.title} {t.uncertain && <FlagMark flags={[{ kind: 'uncertain', text: t.note ?? 'Printed very small; some digits may be misread.' }]} />}</h3>
            {t.bbox && <SourceChip src={{ pdfPage: x.pdf, bbox: t.bbox }} what={t.title} />}
          </div>
          {t.explains && <p className={s.dimText}>{t.explains}</p>}
          <div className={s.tableBox}>
            <table className={s.table}>
              {t.columns.length > 0 && (
                <thead><tr>{t.columns.map((c, i) => <th key={i} scope="col">{c}</th>)}</tr></thead>
              )}
              <tbody>
                {t.rows.map((row, i) => <tr key={i}>{row.map((c, j) => <td key={j} className="mono">{c}</td>)}</tr>)}
              </tbody>
            </table>
          </div>
          {t.legend && <p className={s.dimText}>{t.legend}</p>}
        </section>
      ))}
      {m.crossSheet.length > 0 && (
        <section className={s.sub}>
          <h3>Signals that cross to other sheets</h3>
          <ul className={s.fails}>
            {m.crossSheet.map((c, i) => (
              <li key={i}>
                <p><SignalText text={c.signal} />{c.leavesVia && <> via <Linkify text={c.leavesVia} /></>}</p>
                {c.goesTo && <p className={s.dimText}>{c.goesTo} {c.pdf && <Link to={`/schematics/${c.pdf}`} className={s.more}>open</Link>}</p>}
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}

export function FlagPanel({ f }: { f: FlagHit }) {
  const x = useExplorer();
  const c = f.ref ? x.compByRef.get(f.ref) : undefined;
  return (
    <div className={s.stack}>
      <Head label="Reading to check" title={f.where} />
      <p>{f.text}</p>
      <div className={s.sourceRow}>
        {(f.bbox || f.at) && <SourceChip src={{ pdfPage: x.pdf, bbox: f.bbox ?? boxAround(f.at!, 300) }} what={f.where} />}
        {c && <Button size="sm" onClick={() => x.selectComp(c)}>About {c.ref}</Button>}
      </div>
      <Badge tone="warn">{f.kind}</Badge>
    </div>
  );
}
