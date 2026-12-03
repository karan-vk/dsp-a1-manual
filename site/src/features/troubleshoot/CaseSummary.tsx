/* Printable case summary: unit, symptom, every answer, the result, likely causes and readings logged here. */
import { useState } from 'react';
import { useCase } from '../../lib/case.ts';
import type { JourneyProgress } from '../../lib/journey.ts';
import { MARKETS } from '../../lib/markets.ts';
import { usePrinting } from '../../lib/utils.ts';
import type { Tree } from '../guides/shared/model.ts';
import type { TreeNode } from '../guides/shared/types.ts';
import { rankCauses } from './Rail.tsx';
import s from './Troubleshoot.module.css';

const fmt = (iso: string) => {
  try {
    return new Date(iso).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' });
  } catch {
    return iso;
  }
};

export function CaseSummary({ tree, run, outcome, open }: { tree: Tree; run: JourneyProgress; outcome: TreeNode; open?: boolean }) {
  const c = useCase();
  const printing = usePrinting();
  const [isOpen, setOpen] = useState(Boolean(open));
  const { more } = rankCauses(tree, run);
  const readings = (c?.measurements ?? []).filter((m) => m.node.startsWith('wizard:') && m.at >= run.started);
  const market = c?.unit.market ? MARKETS.find((m) => m.code === c.unit.market)?.name : undefined;
  const body = (
    <div className={s.summaryBody}>
      <dl className={s.summaryFacts}>
        <div>
          <dt>Unit</dt>
          <dd>
            Yamaha DSP-A1{market ? ` · ${market}` : ''}
            {c?.unit.serial ? ` · serial ${c.unit.serial}` : ''}
          </dd>
        </div>
        <div>
          <dt>Case</dt>
          <dd>{c?.title ?? 'n/a'}</dd>
        </div>
        <div>
          <dt>Symptom</dt>
          <dd>{run.notes?.label ?? 'n/a'}</dd>
        </div>
        <div>
          <dt>Started</dt>
          <dd>{fmt(run.started)}</dd>
        </div>
      </dl>
      <h3 className={s.summaryH}>Answers given</h3>
      {run.answers.length === 0 ? (
        <p className={s.panelHint}>No questions were needed to reach this result.</p>
      ) : (
        <ol className={s.summaryList}>
          {run.answers.map((a, i) => (
            <li key={i}>
              <span className={s.summaryQ}>{a.question ?? tree.nodes.get(a.node)?.question ?? a.node}</span>
              <span className={s.summaryA}>{a.label ?? a.value}</span>
            </li>
          ))}
        </ol>
      )}
      <h3 className={s.summaryH}>Result</h3>
      <p className={s.summaryResult}>
        <strong>{outcome.title}</strong> {outcome.plain}
      </p>
      {outcome.technician && <p className={s.summaryResult}>Technician note: {outcome.technician}</p>}
      {more.length > 0 && (
        <>
          <h3 className={s.summaryH}>Most likely causes from these answers</h3>
          <ol className={s.summaryList}>
            {more.slice(0, 5).map((x) => (
              <li key={x.id}>{x.label}</li>
            ))}
          </ol>
        </>
      )}
      {readings.length > 0 && (
        <>
          <h3 className={s.summaryH}>Readings logged</h3>
          <ul className={s.summaryList}>
            {readings.map((m) => (
              <li key={m.id}>
                {m.label}: {m.value ?? m.valueText} {m.unit} ({m.status}){m.expected?.text ? `, expected ${m.expected.text}` : ''}
              </li>
            ))}
          </ul>
        </>
      )}
      {(c?.repairHistory || c?.purchaseHistory) && (
        <>
          <h3 className={s.summaryH}>History</h3>
          {c?.purchaseHistory && <p className={s.summaryResult}>{c.purchaseHistory}</p>}
          {c?.repairHistory && <p className={s.summaryResult}>{c.repairHistory}</p>}
        </>
      )}
      <p className={s.summaryFoot}>From the DSP-A1 community service manual. Every answer above is also saved in the case file on this device.</p>
    </div>
  );
  return (
    <details className={s.summary} open={isOpen || printing} onToggle={(e) => setOpen((e.currentTarget as HTMLDetailsElement).open)}>
      <summary className={s.summaryTitle}>Case summary: print or hand to a technician</summary>
      {body}
    </details>
  );
}
