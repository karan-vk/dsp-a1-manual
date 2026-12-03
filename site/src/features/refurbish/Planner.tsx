import { Fragment, useState } from 'react';
import { Link } from 'react-router';
import { Check as CheckIcon, Download, FolderPlus, Printer, ShoppingCart } from 'lucide-react';
import { addToBom, useBom, useBomCount } from '../../lib/bom.ts';
import { addLog, pin } from '../../lib/case.ts';
import { links } from '../../lib/links.ts';
import { downloadText, toCsv } from '../../lib/utils.ts';
import { Badge, Button, Callout, EmptyState, Explain } from '../../ui/index.ts';
import { Check, Chip, Cost, SkillPill } from './shared.tsx';
import {
  activeTier,
  clean,
  hoursRange,
  planSummary,
  totalsFor,
  usdRange,
  type PartLine,
  type PlanModel,
  type PlanTask,
} from './model.ts';
import type { RefurbData, TierId } from './types.ts';
import s from './Refurbish.module.css';

const TOOL_SHORT: Record<string, string> = {
  multimeter: 'multimeter',
  dimbulb: 'dim-bulb tester',
  hand: 'hand tools',
  iron: 'soldering iron',
  braid: 'braid',
  pump: 'desoldering pump',
  esr: 'ESR meter',
  variac: 'variac',
  solderstation: 'desoldering station',
  scope: 'scope and dummy loads',
};

const TIER_LABEL: Record<TierId, string> = { essential: 'Essential', recommended: 'Recommended', full: 'Full' };

function taskCost(t: PlanTask) {
  let low = 0;
  let high = 0;
  let any = false;
  for (const l of t.lines) {
    if (l.cost) {
      low += l.cost.low;
      high += l.cost.high;
      any = true;
    }
  }
  return any ? { low, high } : null;
}

/** Add the lines' parts to the shared BOM without doubling quantities when pressed twice. */
function syncBom(lines: PartLine[]) {
  let added = 0;
  let updated = 0;
  let kept = 0;
  for (const l of lines) {
    for (const b of l.bom) {
      const ex = useBom.getState().items.find((i) => i.key === b.key);
      if (!ex) {
        addToBom(b);
        added += 1;
      } else if (ex.source?.startsWith('refurbish')) {
        useBom.getState().update(b.key, { qty: b.qty ?? 1, note: b.note, source: b.source });
        updated += 1;
      } else {
        kept += 1;
      }
    }
  }
  return { added, updated, kept };
}

export function Planner({
  data,
  model,
  selected,
  setSelected,
  owned,
  toggleOwned,
}: {
  data: RefurbData;
  model: PlanModel;
  selected: string[];
  setSelected: (ids: string[]) => void;
  owned: Record<string, boolean>;
  toggleOwned: (id: string) => void;
}) {
  const totals = totalsFor(model, selected, owned);
  const tier = activeTier(model, selected);
  const bomCount = useBomCount();
  const [bomMsg, setBomMsg] = useState('');
  const [caseMsg, setCaseMsg] = useState('');
  const set = new Set(selected);
  const toggle = (id: string) => setSelected(model.tasks.filter((t) => (t.id === id ? !set.has(id) : set.has(t.id))).map((t) => t.id));
  const label = tier === 'custom' ? 'custom selection' : `${TIER_LABEL[tier]} tier`;
  const bomLines = totals.lines.filter((l) => l.bom.length > 0);

  const addAll = () => {
    const r = syncBom(bomLines);
    setBomMsg(
      r.added + r.updated + r.kept === 0
        ? 'Nothing to add: the ticked tasks have no parts to buy.'
        : `Parts list: ${r.added} added${r.updated ? `, ${r.updated} quantities refreshed` : ''}${r.kept ? `, ${r.kept} already there from elsewhere (left alone)` : ''}.`,
    );
  };
  const saveCase = () => {
    const text = planSummary(model, selected, owned, data.searchedOn, label);
    addLog(text);
    pin({ kind: 'page', key: 'refurbish:plan', label: 'Refurbish plan', url: links.refurbish(), note: text.split('\n')[0] });
    setCaseMsg('Saved to the case file log, with a pinned link back to this page.');
  };
  const exportCsv = () => {
    const rows: (string | number)[][] = [];
    for (const l of totals.lines) {
      const src = l.priceIds.map((id) => model.prices.get(id)).filter((p) => p != null);
      rows.push([
        l.label,
        l.qty,
        l.cost ? l.cost.low.toFixed(2) : '',
        l.cost ? l.cost.high.toFixed(2) : '',
        src.map((p) => p.retailer ?? '').join(' | '),
        src.map((p) => p.accessed ?? '').join(' | '),
        src.map((p) => p.url ?? '').join(' | '),
        l.caveat ?? l.derivedBasis ?? '',
      ]);
    }
    for (const r of totals.toolRows) {
      if (r.owned) continue;
      rows.push([`Tool: ${r.tool.name}${r.tool.optional ? ' (optional)' : ''}`, 1, r.cost ? r.cost.low.toFixed(2) : '', r.cost ? r.cost.high.toFixed(2) : '', '', '', '', r.tool.note ?? '']);
    }
    rows.push([`Prices are USD snapshots (${data.searchedOn ?? 'date not recorded'}), US retailers, shipping excluded. They change.`, '', '', '', '', '', '', '']);
    downloadText('dsp-a1-refurbish-plan.csv', toCsv(['Item', 'Qty', 'Low USD', 'High USD', 'Retailer', 'Accessed', 'URL', 'Note'], rows));
  };

  return (
    <div className={s.planner}>
      <section className={s.tasks} aria-labelledby="planner-h">
        <div className={s.rowBetween}>
          <h3 id="planner-h" className={s.h3}>
            Tick what you will do
          </h3>
          <span className={`mono ${s.dim}`} aria-live="polite">
            {totals.tasks.length} of {model.tasks.length} ticked
            {tier === 'custom' ? ' · custom' : ` · ${TIER_LABEL[tier]}`}
          </span>
        </div>
        <p className={s.small}>Ordered cheapest and most likely to help first. The idling-current re-set is last because it must follow any work near the power amplifiers.</p>
        <ol className={s.taskList}>
          {model.tasks.map((t, i) => {
            const on = set.has(t.id);
            const cost = taskCost(t);
            return (
              <li key={t.id} id={`task-${t.id}`} className={`${s.task} ${on ? s.taskOn : ''}`}>
                <label className={s.tick}>
                  <input type="checkbox" checked={on} onChange={() => toggle(t.id)} aria-label={t.title} />
                  <span className={s.tickBox} aria-hidden="true">
                    {on && <CheckIcon size={14} strokeWidth={3} />}
                  </span>
                </label>
                <div className={s.taskBody}>
                  <div className={s.taskHead}>
                    <strong className={s.taskTitle}>
                      <span className="mono">{i + 1} · </span>
                      {t.title}
                    </strong>
                    {t.best && (
                      <Badge tone="accent" solid>
                        best value
                      </Badge>
                    )}
                    {t.conditional && <Badge tone="neutral">only if needed</Badge>}
                    <Badge tone="neutral" mono>
                      {TIER_LABEL[t.tier]}
                    </Badge>
                  </div>
                  <Explain beginner={t.plain} technician={t.tech} reading={false} />
                  {t.caution && <Check>{t.caution}</Check>}
                  {t.mains && (
                    <p className={s.small}>
                      Mains or stored charge is involved: read <Link to={links.safety()}>Safety first</Link> before this step.
                    </p>
                  )}
                  <div className={s.meta}>
                    <span className={s.metaPill}>impact: {t.impact}</span>
                    <SkillPill difficulty={t.difficulty} />
                    <span className={s.metaPill} title={t.hoursNote}>
                      time: {hoursRange(t.hours)}
                    </span>
                    <span className={s.metaPill}>cost: {cost ? usdRange(cost) : t.lines.length ? 'part not priced' : 'no parts'}</span>
                    {t.tools.length > 0 && <span className={s.metaPill}>needs: {t.tools.map((x) => TOOL_SHORT[x] ?? x).join(', ')}</span>}
                    {t.chips.map((c, k) => (
                      <Chip key={k} spec={c} />
                    ))}
                    {t.more?.map((m) =>
                      m.to.startsWith('#') ? (
                        <a key={m.label} className={s.moreLink} href={m.to}>
                          {m.label} →
                        </a>
                      ) : (
                        <Link key={m.label} className={s.moreLink} to={m.to}>
                          {m.label} →
                        </Link>
                      ),
                    )}
                  </div>
                </div>
              </li>
            );
          })}
        </ol>
      </section>

      <aside className={s.shop} aria-label="Shopping list and tools">
        <div className={s.rowBetween}>
          <h3 className={s.h3}>Shopping list</h3>
          <span className={s.sub}>for the {label}</span>
        </div>
        {totals.lines.length === 0 ? (
          <EmptyState compact title="No parts to buy yet">
            Tick a task that needs a part, such as the back-up capacitor.
          </EmptyState>
        ) : (
          <div className={s.tableBox}>
            <table className={s.shopTable}>
              <caption className="visually-hidden">Parts for the ticked tasks</caption>
              <thead>
                <tr>
                  <th scope="col">Item</th>
                  <th scope="col" className={s.num}>
                    Qty
                  </th>
                  <th scope="col" className={s.num}>
                    Price
                  </th>
                </tr>
              </thead>
              <tbody>
                {totals.lines.map((l) => (
                  <Fragment key={l.key}>
                    <tr className={s.lineMain}>
                      <td>{l.label}</td>
                      <td className={`${s.num} mono`}>{l.qty}</td>
                      <td className={`${s.num} ${s.costNum}`}>{l.cost ? usdRange(l.cost) : <span className={s.dim}>not priced</span>}</td>
                    </tr>
                    <tr className={s.lineSub}>
                      <td colSpan={3}>
                        {l.detail && <span className={s.cellNote}>{l.detail}</span>}
                        <div className={s.lineMeta}>
                          <Cost bare range={l.cost} priceIds={l.priceIds} prices={model.prices} derivedBasis={l.derivedBasis} />
                        </div>
                        {l.caveat && <Check>{clean(l.caveat)}</Check>}
                      </td>
                    </tr>
                  </Fragment>
                ))}
              </tbody>
              <tfoot>
                <tr>
                  <th scope="row" colSpan={2}>
                    Estimated parts total
                  </th>
                  <td className={`${s.num} ${s.total}`}>
                    <span className="mono">{usdRange(totals.parts)}</span>
                  </td>
                </tr>
              </tfoot>
            </table>
          </div>
        )}
        {totals.unpriced.length > 0 && <p className={s.small}>Not priced in the research, so not in the total: {totals.unpriced.map((l) => l.label).join('; ')}.</p>}
        <Callout tone="info" title="Prices change.">
          Every price is a snapshot from US retailers, accessed {data.searchedOn ?? 'on a date the data does not record'}, in US dollars, one-off quantities, shipping excluded (it can be a large share of an order this small). Check the chip beside each figure, and re-check before you order.
        </Callout>
        <p className={s.small}>Capacitor counts come from the amplifier’s own parts list; prices for them are class estimates anchored on the retailer pages shown.</p>

        <div className={s.btnRow} data-print="hide">
          <Button variant="primary" icon={<ShoppingCart />} onClick={addAll} disabled={bomLines.length === 0}>
            Add to my parts list
          </Button>
          <Button icon={<FolderPlus />} onClick={saveCase} disabled={totals.tasks.length === 0}>
            Save plan to my case file
          </Button>
          <Button icon={<Download />} onClick={exportCsv} disabled={totals.lines.length === 0}>
            Export list
          </Button>
          <Button icon={<Printer />} onClick={() => window.print()}>
            Print checklist
          </Button>
        </div>
        <div aria-live="polite" className={s.status} data-print="hide">
          {bomMsg && (
            <p>
              {bomMsg} <Link to="/parts/bom">Open the parts list ({bomCount})</Link>
            </p>
          )}
          {caseMsg && (
            <p>
              {caseMsg} <Link to={links.caseFile()}>Open the case file</Link>
            </p>
          )}
        </div>

        <div className={s.sumGrid}>
          <div>
            <span className="label">Time</span>
            <strong className="mono">{hoursRange(totals.hours)}</strong>
          </div>
          <div>
            <span className="label">Parts</span>
            <strong className="mono">{usdRange(totals.parts)}</strong>
          </div>
          <div>
            <span className="label">Tools to buy</span>
            <strong className="mono">{totals.toolRows.some((r) => !r.owned && r.cost && !r.tool.optional) ? usdRange(totals.toolsCost) : '$0'}</strong>
          </div>
        </div>
        <p className={s.small}>
          Time adds the per-task figures, which are general estimates of low confidence
          {totals.noHours.length > 0 ? `; ${totals.noHours.length} ticked task${totals.noHours.length === 1 ? ' has' : 's have'} no estimate and ${totals.noHours.length === 1 ? 'is' : 'are'} left out` : ''}. The tier cards quote the researcher’s whole-job range, so the two can differ.
        </p>

        <div className={s.tools}>
          <h3 className={s.h3}>Tools for this plan</h3>
          {totals.toolRows.length === 0 ? (
            <p className={s.small}>No tools needed for the ticked tasks.</p>
          ) : (
            <ul className={s.toolList}>
              {totals.toolRows.map((r) => (
                <li key={r.tool.id} className={s.toolRow}>
                  <label className={s.ownLabel}>
                    <input type="checkbox" checked={r.owned} onChange={() => toggleOwned(r.tool.id)} />
                    <span>I own this</span>
                  </label>
                  <div className={s.toolInfo}>
                    <strong>
                      {r.tool.name}
                      {r.tool.optional && <span className={s.dim}> (optional)</span>}
                    </strong>
                    <span className={s.sub}>{r.tool.why}</span>
                    {r.tool.note && <span className={s.sub}>{r.tool.note}</span>}
                    {!r.owned && <Cost range={r.cost} priceIds={r.tool.priceIds} prices={model.prices} max={3} />}
                  </div>
                </li>
              ))}
            </ul>
          )}
          {totals.toolRows.length > 0 && (
            <p className={s.small}>
              If not owned: {usdRange(totals.toolsCost)} required
              {totals.optionalToolsCost.high > 0 ? `, up to ${usdRange(totals.optionalToolsCost)} more for optional tools` : ''}
              {totals.unpricedTools.length > 0 ? `; ${totals.unpricedTools.map((r) => r.tool.name.split(' (')[0]).join(', ')} not priced` : ''}.
            </p>
          )}
        </div>
      </aside>
    </div>
  );
}
