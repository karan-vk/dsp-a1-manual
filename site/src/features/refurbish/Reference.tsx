import { useState, type ReactNode } from 'react';
import { appliesToMarket, parseMarkets } from '../../lib/markets.ts';
import { useData } from '../../lib/data.ts';
import { useMarket } from '../../lib/settings.ts';
import type { Src } from '../../lib/types.ts';
import { Badge, Callout, Explain, Ref, SourceChip } from '../../ui/index.ts';
import { Check, Chip, Cost, PriceChip } from './shared.tsx';
import { chipFromSource, clean, isSnippet, type PlanModel } from './model.ts';
import type { RawNotWorth, RefurbData, WearRow } from './types.ts';
import s from './Refurbish.module.css';

/* ------------------------------------------------------------------ parts that wear */

interface WearItem {
  id: string;
  name: string;
  inUnit: ReactNode;
  todo: ReactNode;
  src?: Src;
  derived?: { basis: string; confidence: 'high' | 'medium' | 'low' };
}

const refsOf = (rows: WearRow[], board?: string) => [...new Set(rows.filter((r) => !board || r.board === board).map((r) => r.ref))];

function RefList({ refs, board }: { refs: string[]; board: string }) {
  return (
    <>
      {refs.map((r, i) => (
        <span key={r}>
          {i > 0 && ', '}
          <Ref designator={r} board={board} showBoard={false} />
        </span>
      ))}
    </>
  );
}

export function WearParts({ data }: { data: RefurbData }) {
  const mine = useMarket();
  const mech = useData<{ rows?: { id: string; src?: Src }[] }>('manual/mechanical');
  const w = data.wearParts;
  const fanSrc: Src | undefined = mech.data?.rows?.find((r) => r.id === 'mech-82-32')?.src ?? (w.fan?.src ? { pdfPage: w.fan.src.pdfPage } : undefined);
  const forMine = (rows: WearRow[]) => rows.filter((r) => appliesToMarket(parseMarkets(r.markets), mine));
  const relays = w.relays?.rows ?? [];
  const speaker = relays.filter((r) => /^RY30\d$/.test(r.ref));
  const power = forMine(relays.filter((r) => r.ref === 'RY101'));
  const fuses = forMine(w.fuses?.rows ?? []);
  const items: WearItem[] = [];

  if (speaker.length) {
    items.push({
      id: 'speaker-relays',
      name: 'Speaker relays',
      inUnit: (
        <>
          <RefList refs={refsOf(speaker)} board="MAIN" /> (MAIN). {speaker.filter((r) => /OT\/M$/.test(r.desc ?? '')).length} × DH24D2-OT/M, part {speaker.find((r) => /OT\/M$/.test(r.desc ?? ''))?.partNo}; RY303 is DH24D2-OT/M2, part {speaker.find((r) => r.ref === 'RY303')?.partNo}.
        </>
      ),
      todo: (
        <>
          Clean or exercise first; replace only if the contacts are pitted. Do not spray a sealed relay.
          <Check>{clean(w.relays?.note) || 'RY303 differs from the other three and the list does not say why.'} No data sheet or cross-reference for the original was found, so a substitute must be chosen from the physical relay and the board.</Check>
        </>
      ),
      src: speaker[0]?.src as Src | undefined,
    });
  }
  if (power.length) {
    items.push({
      id: 'power-relay',
      name: 'Power relay',
      inUnit: (
        <>
          <RefList refs={['RY101']} board="VIDEO" /> (VIDEO):{' '}
          {power.map((r) => `${r.desc ?? ''} (${r.partNo ?? ''}, markets ${r.markets ?? ''})`).join('; ')}. Safety-marked.
        </>
      ),
      todo: 'Not a routine wear item. Replace only like-for-like for your market. Not priced in the research.',
      src: power[0]?.src as Src | undefined,
    });
  }
  if (fuses.length) {
    const main = fuses.filter((r) => r.board === 'MAIN');
    const video = fuses.filter((r) => r.board === 'VIDEO');
    items.push({
      id: 'fuses',
      name: 'Fuses',
      inUnit: (
        <>
          MAIN <RefList refs={refsOf(main)} board="MAIN" />: {[...new Set(main.map((r) => r.desc))].join(', ') || 'see parts list'}. VIDEO <RefList refs={refsOf(video)} board="VIDEO" />: {video.map((r) => `${r.ref} ${r.desc} (${r.markets})`).join('; ') || 'see parts list'}. All safety-marked.
        </>
      ),
      todo: (
        <>
          Only the exact rating and type for your market; a blown fuse is a symptom, not a wear item. {clean(w.fuseHolders?.note)}
          <Check>MAIN F101/F102 for R/T/A/B/G: the parts list prints “4A 250V”, and the market table on the MAIN schematic marks it T4.0AL250, a time-delay, low-breaking-capacity fuse; its Yamaha code there (KB00079) differs from the list (VT943100), so confirm the part with Yamaha. U/C: 4 A 125 V (VU079100); the list’s “4A 125A” is a misprint for 125 V.</Check>
        </>
      ),
      src: main[0]?.src as Src | undefined,
    });
  }
  if (w.trimmers?.rows?.length) {
    items.push({
      id: 'trimmers',
      name: 'Idling-current trimmers',
      inUnit: (
        <>
          MAIN <RefList refs={refsOf(w.trimmers.rows, 'MAIN')} board="MAIN" /> and VIDEO <RefList refs={refsOf(w.trimmers.rows, 'VIDEO')} board="VIDEO" />.
        </>
      ),
      todo: clean(w.trimmers.note),
      src: w.trimmers.rows[0]?.src as Src | undefined,
    });
  }
  if (w.fan) {
    items.push({
      id: 'fan',
      name: 'Cooling fan',
      inUnit: (
        <>
          One DC fan, exploded-view ref 18, printed as V2063800 (may read VZ063800), type DC MMS-06D24DU-ROE.
          <Check>Size and voltage are inferred from the type code (60 mm, 24 V?) and are not confirmed: {w.fan.sizeInference?.text}</Check>
        </>
      ),
      todo: <>Check it spins freely and quietly; replace if noisy or slow. {clean(w.fan.note)}</>,
      src: fanSrc,
      derived: w.fan.sizeInference?.basis ? { basis: w.fan.sizeInference.basis, confidence: w.fan.sizeInference.confidence ?? 'low' } : undefined,
    });
  }
  if (w.display?.rows?.length) {
    items.push({
      id: 'display',
      name: 'Fluorescent display',
      inUnit: (
        <>
          <Ref designator="V901" board="DSP" showBoard /> (32-BT-04G).
        </>
      ),
      todo: clean(w.display.note),
      src: w.display.rows[0]?.src as Src | undefined,
    });
  }
  if (w.fusibleResistors?.rows?.length) {
    items.push({
      id: 'fusible',
      name: 'Fusible resistors',
      inUnit: <>{w.fusibleResistors.rows.length} in the parts list (31 on MAIN, 5 on VIDEO). Safety-marked on MAIN.</>,
      todo: clean(w.fusibleResistors.note),
      src: w.fusibleResistors.rows[0]?.src as Src | undefined,
    });
  }
  if (w.controls?.rows?.length) {
    items.push({
      id: 'controls',
      name: 'Pots and switches',
      inUnit: <>{clean(w.controls.count)}</>,
      todo: clean(w.controls.note),
      src: w.controls.rows[0]?.src as Src | undefined,
    });
  }
  if (w.speakerTerminals) items.push({ id: 'terminals', name: 'Speaker terminals', inUnit: <>{clean(w.speakerTerminals.count)}</>, todo: clean(w.speakerTerminals.note) });
  if (w.icSocket) items.push({ id: 'socket', name: 'IC socket', inUnit: <>{clean(w.icSocket.count)}</>, todo: clean(w.icSocket.note) });
  if (w.thermal?.rows?.length) {
    items.push({
      id: 'thermal',
      name: 'Thermal sensor',
      inUnit: <>{clean(w.thermal.count)}</>,
      todo: clean(w.thermal.note),
      src: w.thermal.rows[0]?.src as Src | undefined,
    });
  }

  return (
    <div className={s.stack}>
      <p className={s.small}>
        Everything below is read from the factory parts list, so references and part numbers are the originals.
        {mine ? ` Market-specific rows follow “My unit” (${mine}).` : ' Choose “My unit” in the top bar to show only the rows for your market.'}
      </p>
      <div className={s.tableBox} tabIndex={0} role="region" aria-label="Parts that wear">
        <table className={s.wearTable}>
          <thead>
            <tr>
              <th scope="col">Part</th>
              <th scope="col">What is in this amplifier</th>
              <th scope="col">What to do</th>
              <th scope="col">Source</th>
            </tr>
          </thead>
          <tbody>
            {items.map((it) => (
              <tr key={it.id}>
                <th scope="row">{it.name}</th>
                <td>{it.inUnit}</td>
                <td>{it.todo}</td>
                <td className={s.srcCell}>
                  {it.src && <SourceChip src={it.src} what={it.name} />}
                  {it.derived && <SourceChip kind="derived" basis={it.derived.basis} confidence={it.derived.confidence} />}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

/* ------------------------------------------------------------------ cleaning */

export function Cleaning({ data, model }: { data: RefurbData; model: PlanModel }) {
  const c = data.cleaning;
  const pots = data.practices?.find((p) => p.id === 'clean-pots-switches');
  const conn = data.practices?.find((p) => p.id === 'clean-connectors-relays');
  const leak = data.practices?.find((p) => p.id === 'board-cleaning-after-leak');
  const caigQuote = pots?.sources?.find((x) => /carbon/i.test(x.quote ?? ''));
  return (
    <div className={s.stack}>
      <Callout tone="warn" title="Carbon pots: not with D5.">
        The tone controls (TONE CONTROL VR801–VR803) are carbon-track pots. The cleaner maker CAIG cautions that its general-purpose D5 can lift carbon off equipment more than about five years old, and recommends the 100 % DeoxIT spray (D100S) for rotary pots, or FaderLube F5 when you only need lubrication. D5 is for metal contacts: switches, the encoder, rear jacks, speaker terminals, connector pins.
        {caigQuote && (
          <blockquote className={s.quote}>
            “{caigQuote.quote}” <Chip spec={chipFromSource(caigQuote, 'high')} />
          </blockquote>
        )}
      </Callout>
      {c && (
        <ul className={s.cleanList}>
          {c.what.map((w) => (
            <li key={w}>{clean(w)}</li>
          ))}
        </ul>
      )}
      <div className={s.twoCol}>
        {pots && (
          <div className={s.practice}>
            <h4 className={s.miniHead}>{pots.title}</h4>
            <Explain beginner={clean(pots.beginner)} technician={clean(pots.technician)} reading={false} />
            {pots.cautions && (
              <ul className={s.cautions}>
                {pots.cautions.map((x) => (
                  <li key={x}>{clean(x)}</li>
                ))}
              </ul>
            )}
            <div className={s.chips}>
              {(pots.sources ?? []).slice(0, 3).map((src, i) => (
                <Chip key={i} spec={chipFromSource(src, 'high')} />
              ))}
            </div>
          </div>
        )}
        {conn && (
          <div className={s.practice}>
            <h4 className={s.miniHead}>{conn.title}</h4>
            <Explain beginner={clean(conn.beginner)} technician={clean(conn.technician)} reading={false} />
            {conn.cautions && (
              <ul className={s.cautions}>
                {conn.cautions.map((x) => (
                  <li key={x}>{clean(x)}</li>
                ))}
              </ul>
            )}
            <div className={s.chips}>
              {(conn.sources ?? []).length === 0 && <SourceChip kind={conn.kind ?? 'external'} confidence="medium" basis="Bench practice and the Bughunter video's tips." />}
              {(conn.sources ?? []).slice(0, 2).map((src, i) => (
                <Chip key={i} spec={chipFromSource(src, 'medium')} />
              ))}
            </div>
          </div>
        )}
        {leak && (
          <div className={s.practice}>
            <h4 className={s.miniHead}>{leak.title}</h4>
            <Explain beginner={clean(leak.beginner)} technician={clean(leak.technician)} reading={false} />
            {leak.cautions && (
              <ul className={s.cautions}>
                {leak.cautions.map((x) => (
                  <li key={x}>{clean(x)}</li>
                ))}
              </ul>
            )}
            <div className={s.chips}>
              {(leak.sources ?? []).length === 0 && <SourceChip kind={leak.kind ?? 'external'} confidence="medium" basis="Bench practice; the repairer in the Bughunter video also cleans and inspects around C21 and IC5." />}
            </div>
          </div>
        )}
      </div>
      <div className={s.practice}>
        <h4 className={s.miniHead}>What to buy for cleaning</h4>
        <ul className={s.priceList}>
          {(c?.products ?? []).map((id) => {
            const p = model.prices.get(id);
            return p ? (
              <li key={id}>
                <span>
                  {p.item}
                  {p.partNo ? <span className="mono"> · {p.partNo}</span> : null}
                </span>
                <Cost range={{ low: p.priceUSD.low, high: p.priceUSD.high }} priceIds={[id]} prices={model.prices} />
                {p.note && <span className={s.sub}>{p.note}</span>}
              </li>
            ) : null;
          })}
        </ul>
        <p className={s.small}>
          Two retailers are shown for the cleaner, so the price is a range. Prices change.
        </p>
      </div>
    </div>
  );
}

/* ------------------------------------------------------------------ not worth doing */

function NotWorthItem({ n }: { n: RawNotWorth }) {
  const sources = n.sources ?? [];
  return (
    <li className={s.nwItem}>
      <strong>{n.item}</strong>
      <p>{clean(n.why)}</p>
      <div className={s.chips}>
        {sources.length === 0 ? (
          <SourceChip kind={n.kind ?? 'general'} confidence={n.confidence ?? 'medium'} basis="General bench practice." />
        ) : (
          sources.slice(0, 2).map((src, i) => <Chip key={i} spec={chipFromSource(src, n.confidence)} />)
        )}
      </div>
    </li>
  );
}

export function NotWorth({ data }: { data: RefurbData }) {
  const list = data.notWorthDoing ?? [];
  const debate = data.debates?.[0];
  return (
    <div className={s.stack}>
      {list.length === 0 ? (
        <p className={s.dim}>The “not worth doing” list is not in the data yet.</p>
      ) : (
        <ul className={s.nwList}>
          {list.map((n) => (
            <NotWorthItem key={n.item} n={n} />
          ))}
        </ul>
      )}
      {debate && (
        <details className={s.details}>
          <summary>The argument: {debate.question}</summary>
          <div className={s.detailsBody}>
            <div className={s.twoCol}>
              {(debate.positions ?? []).map((p) => (
                <div key={p.view} className={s.practice}>
                  <h4 className={s.miniHead}>{p.view}</h4>
                  <p>{p.argument}</p>
                  <div className={s.chips}>
                    {(p.sources ?? []).slice(0, 2).map((src, i) => (
                      <Chip key={i} spec={chipFromSource(src)} />
                    ))}
                  </div>
                </div>
              ))}
            </div>
            {debate.ourRecommendationInput && (
              <p>
                <span className="label">How this plan weighs it</span> {clean(debate.ourRecommendationInput)}{' '}
                <SourceChip kind="derived" confidence="medium" basis="The researcher’s reading of the two positions above." />
              </p>
            )}
          </div>
        </details>
      )}
    </div>
  );
}

/* ------------------------------------------------------------------ gaps */

export function Gaps({ data, model }: { data: RefurbData; model: PlanModel }) {
  const [open, setOpen] = useState(false);
  const used = new Set<string>();
  for (const t of model.tasks) {
    for (const l of t.lines) l.priceIds.forEach((i) => used.add(i));
    [...t.tools, ...(t.optionalTools ?? [])].forEach((id) => model.tools.get(id)?.priceIds.forEach((i) => used.add(i)));
  }
  const snippets = [...model.prices.values()].filter((p) => isSnippet(p) && used.has(p.id));
  return (
    <div className={s.stack}>
      <Callout tone="warn" title="Check before you order.">
        <ul className={s.cautions}>
          <li>Snap-in capacitors (the two 27,000 µF reservoirs and the two 4700 µF cans on MAIN): pin count, pitch and head-room were not checked against the board drawings. The 105 °C reservoir option is 107 mm tall.</li>
          <li>Speaker relays: no data sheet for DH24D2-OT/M was found. The relay shown is a price example, not a verified fit.</li>
          <li>Fan: size and voltage are inferred from the type code only. Measure the frame and read the label first.</li>
          <li>Fuses: MAIN F101/F102 (R/T/A/B/G) are marked T4.0AL250 on the schematic, but the parts list and schematic give different Yamaha codes (VT943100 vs KB00079). The U/C row does not state a time characteristic.</li>
          <li>All hours are general estimates of low confidence; no sourced times for comparable amplifiers were found.</li>
        </ul>
      </Callout>
      {snippets.length > 0 && (
        <div className={s.practice}>
          <h4 className={s.miniHead}>Prices seen only in a search result (indicative)</h4>
          <ul className={s.priceList}>
            {snippets.map((p) => (
              <li key={p.id}>
                <span>
                  {p.item} <Badge tone="warn">snippet only</Badge>
                </span>
                <Cost range={{ low: p.priceUSD.low, high: p.priceUSD.high }} />
                <PriceChip p={p} />
              </li>
            ))}
          </ul>
        </div>
      )}
      <button type="button" className={s.linkBtn} aria-expanded={open} onClick={() => setOpen(!open)}>
        {open ? 'Hide' : 'Show'} what the research could not find ({data.deadEnds?.length ?? 0})
      </button>
      {open && (
        <ul className={s.cautions}>
          {(data.deadEnds ?? []).filter((d) => !/T22a|T22c|earlier attempt/i.test(d)).map((d) => (
            <li key={d}>{clean(d)}</li>
          ))}
        </ul>
      )}
    </div>
  );
}
