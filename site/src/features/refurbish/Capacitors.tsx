import { useEffect, useState } from 'react';
import { Link } from 'react-router';
import { links } from '../../lib/links.ts';
import { useMarket } from '../../lib/settings.ts';
import { loadRefs, lookupRef } from '../../lib/refs.ts';
import type { RefsFile } from '../../lib/types.ts';
import { Badge, SourceChip, Tabs } from '../../ui/index.ts';
import { Check, PriceChip } from './shared.tsx';
import { fitted, usdRange, type CapGroup, type CapPlan, type PlanModel } from './model.ts';
import type { RefurbData } from './types.ts';
import s from './Refurbish.module.css';

const PLAN_LABEL: Record<CapPlan, { text: string; tone: 'accent' | 'signal' | 'neutral' | 'warn'; title: string }> = {
  backup: { text: 'Essential', tone: 'accent', title: 'In the Essential plan: the memory back-up capacitor' },
  recommended: { text: 'Recommended', tone: 'signal', title: 'In the Recommended plan and above' },
  rest: { text: 'Full only', tone: 'neutral', title: 'Only in the Full plan' },
  reservoir: { text: 'On evidence', tone: 'warn', title: 'In the Full plan, but only worth doing if it bulges, leaks, runs warm or measures low' },
};

/** A designator that links to its place on the board drawing when the index knows it. */
function RefLink({ board, refName, refs }: { board: string; refName: string; refs: RefsFile | null }) {
  const entry = lookupRef(refs, refName, board);
  const page = entry?.pcb?.[0]?.pdfPage;
  const to = page ? links.board(page, { ref: refName, board }) : links.part(board, refName);
  return (
    <Link to={to} className={s.refLink} title={page ? `Show ${board} · ${refName} on the board drawing` : `Look up ${board} · ${refName} in the parts list`}>
      {refName}
    </Link>
  );
}

function GroupRow({ g, refs, rt }: { g: CapGroup; refs: RefsFile | null; rt: boolean }) {
  const plan = PLAN_LABEL[g.plan];
  const n = fitted(g, rt);
  const onlyRt = g.marketOnlyRefs.length > 0;
  const dim = onlyRt && !rt && g.marketOnlyRefs.length === g.count;
  return (
    <tr className={dim ? s.rowDim : undefined}>
      <th scope="row" className={s.valueCell}>
        <span className="mono">{g.value}</span> <span className="mono">{g.rating}</span>
      </th>
      <td className={`${s.num} mono`}>{dim ? <span title="Fitted on R and T units only">0 (+{g.count})</span> : n}</td>
      <td>
        <ul className={s.refList} aria-label={`${g.board} references for ${g.value} ${g.rating}`}>
          {g.refs.map((r) => (
            <li key={r}>
              <RefLink board={g.board} refName={r} refs={refs} />
              {g.marketOnlyRefs.includes(r) && <sup className={s.rt}>R/T</sup>}
            </li>
          ))}
        </ul>
      </td>
      <td className="mono">{(g.partNos ?? []).join(' / ') || 'n/a'}</td>
      <td>
        <Badge tone={plan.tone} title={plan.title}>
          {plan.text}
        </Badge>
      </td>
      <td className={`${s.num} mono`}>{usdRange(g.unit)}</td>
      <td className={s.flagCell}>
        {g.flags.length === 0 ? (
          <span className={s.dim}>none</span>
        ) : (
          g.flags.map((f, i) => (
            <Check key={i} tone={f.kind === 'market' ? 'info' : 'warn'}>
              {f.text}
            </Check>
          ))
        )}
      </td>
    </tr>
  );
}

export function CapacitorTables({ data, model }: { data: RefurbData; model: PlanModel }) {
  const [refs, setRefs] = useState<RefsFile | null>(null);
  const market = useMarket();
  const rt = model.rt;
  useEffect(() => {
    let live = true;
    void loadRefs().then((r) => live && setRefs(r));
    return () => {
      live = false;
    };
  }, []);
  const boards = data.bomCensus.byBoard;
  const only = data.bomCensus.marketOnly ?? [];
  const tabs = boards.map((b) => {
    const groups = model.groups.filter((g) => g.board === b.board);
    const total = groups.reduce((n, g) => n + g.count, 0);
    return {
      id: b.board,
      label: b.board,
      count: b.total,
      content: (
        <div className={s.capPanel}>
          <p className={s.small}>
            {b.total} electrolytic capacitors on the <strong>{b.board}</strong> board in {groups.length} value and voltage groups
            {total !== b.total ? ' (check: the groups add up to a different number)' : ''}. Counted from the factory parts list.
          </p>
          <div className={s.tableBox} tabIndex={0} role="region" aria-label={`${b.board} electrolytic capacitors`}>
            <table className={s.capTable}>
              <thead>
                <tr>
                  <th scope="col">Value and voltage</th>
                  <th scope="col" className={s.num}>
                    Qty
                  </th>
                  <th scope="col">References (open on the board)</th>
                  <th scope="col">Yamaha part no.</th>
                  <th scope="col">Plan</th>
                  <th scope="col" className={s.num}>
                    Est. each
                  </th>
                  <th scope="col">Check before you buy</th>
                </tr>
              </thead>
              <tbody>
                {groups.map((g) => (
                  <GroupRow key={`${g.value}-${g.rating}`} g={g} refs={refs} rt={rt} />
                ))}
              </tbody>
            </table>
          </div>
        </div>
      ),
    };
  });
  const classes = Object.entries(data.priceClasses);
  return (
    <div className={s.stack}>
      <p className={s.lede}>
        <strong className="mono">{data.bomCensus.totalElectrolytics}</strong> electrolytic capacitors in all, counted from the parts lists (
        {boards.map((b) => `${b.board} ${b.total}`).join(' · ')}).{' '}
        {data.bomCensus.fittedInAllMarkets} are fitted in every market
        {only.length > 0 ? `; R and T units add ${only.map((o) => `${o.board} ${o.ref}`).join(' and ')}` : ''}.{' '}
        <SourceChip kind="derived" confidence="high" basis={data.bomCensus.basis ?? 'Counted from the electrical parts lists'} />
      </p>
      {market && !rt && only.length > 0 && <p className={s.small}>“My unit” is market {market}, so the R/T-only parts are dimmed and left out of counts.</p>}
      <Tabs label="Capacitors by board" tabs={tabs} />
      <p className={s.small}>
        Film, ceramic and mica capacitors (more than 500) are left out: they have no liquid to dry out.{' '}
        <SourceChip kind="derived" basis={data.bomCensus.notElectrolytic ?? 'Parts-list types other than C.EL.'} confidence="high" />
      </p>
      <details className={s.details}>
        <summary>How the per-part prices were estimated</summary>
        <div className={s.detailsBody}>
          <p className={s.small}>
            Each group is priced from a size class, not from its own listing, and the classes are anchored on retailer pages that were read on the date shown. These are single-piece US prices without shipping. They are estimates, they change, and a 1990s part may need a different can size.
          </p>
          <ul className={s.classList}>
            {classes.map(([id, c]) => (
              <li key={id}>
                <div>
                  <strong>{c.what}</strong> <span className="mono">${c.low.toFixed(2)}–{c.high.toFixed(2)} each</span>
                </div>
                {c.basis && <p className={s.small}>{c.basis}</p>}
                <div className={s.chips}>
                  {(c.anchor ?? []).map((a) => {
                    const p = model.prices.get(a);
                    return p ? <PriceChip key={a} p={p} /> : null;
                  })}
                </div>
              </li>
            ))}
          </ul>
        </div>
      </details>
    </div>
  );
}
