import { useMemo, useState } from 'react';
import { Link } from 'react-router';
import { Download, ShoppingCart, Check as CheckIcon } from 'lucide-react';
import { useBom, addToBom } from '../../lib/bom.ts';
import { links } from '../../lib/links.ts';
import { appliesToMarket } from '../../lib/markets.ts';
import { boardKey } from '../../lib/refs.ts';
import { useMarket } from '../../lib/settings.ts';
import type { PartRow } from '../../lib/types.ts';
import { cx, downloadText, toCsv } from '../../lib/utils.ts';
import { Button, EmptyState, SourceChip } from '../../ui/index.ts';
import { microfarads, type BoardsModel, type Comp, type FamilyParts } from './model.ts';
import s from './Panels.module.css';

interface Group {
  key: string;
  value: string;
  rating: string;
  uf: number;
  rows: PartRow[];
}

/** Electrolytic capacitor map: every C.EL of the board families on this page, grouped for a recap order. */
export function CapPanel({
  families,
  fam,
  partsMissing,
  comps,
  model,
  onSelect,
  activeId,
}: {
  families: string[];
  fam: Map<string, FamilyParts>;
  partsMissing: boolean;
  comps: Comp[];
  model: BoardsModel;
  onSelect: (c: Comp) => void;
  activeId?: string | null;
}) {
  const market = useMarket();
  const bom = useBom((st) => st.items);
  const [added, setAdded] = useState<string | null>(null);

  const located = useMemo(() => {
    const m = new Map<string, Comp>();
    for (const c of comps) if (c.ref && c.cat === 'electrolytic') m.set(`${boardKey(c.board)}:${c.ref}`, c);
    return m;
  }, [comps]);

  if (partsMissing) return <EmptyState compact title="The parts list is not available yet" missing={['data/derived/parts.json']} />;

  return (
    <section className={s.panel} aria-labelledby="cap-title">
      <h2 id="cap-title" className={s.h2}>Electrolytic capacitor map</h2>
      <p className={s.small}>
        Electrolytic capacitors dry out with age and heat, which is why they are the usual first job in a refurbishment.
        Located ones are marked on the board; the full list comes from the parts list. <SourceChip kind="general" basis="General electronics practice: wet electrolytic capacitors lose capacitance and gain resistance as they age." confidence="high" />
      </p>
      {families.map((f) => {
        const fp = fam.get(f);
        const rows = (fp?.electrolytics ?? []).filter((r) => r.ref);
        if (!rows.length) return <p key={f} className={s.quiet}>No electrolytic capacitors found in the {f} parts list yet.</p>;
        const groups = new Map<string, Group>();
        for (const r of rows) {
          const value = r.value ?? r.desc ?? '?';
          const rating = r.rating ?? '';
          const key = `${value}|${rating}`;
          let g = groups.get(key);
          if (!g) groups.set(key, (g = { key, value, rating, uf: microfarads(value), rows: [] }));
          g.rows.push(r);
        }
        const list = [...groups.values()].sort((a, b) => b.uf - a.uf || a.rating.localeCompare(b.rating));
        const uniqueRefs = new Set(rows.map((r) => r.ref!));
        const mine = rows.filter((r) => appliesToMarket(r.markets as string[] | undefined, market));
        const locatedHere = [...uniqueRefs].filter((ref) => located.has(`${f}:${ref}`)).length;
        const addAll = () => {
          const have = new Set(bom.map((b) => b.key));
          const seen = new Set<string>();
          for (const r of mine) {
            const key = `${f}:${r.ref}`;
            if (have.has(key) || seen.has(key)) continue;
            seen.add(key);
            addToBom({ key, partNo: r.partNo, ref: r.ref!, board: f, desc: `${r.type ?? 'C.EL'} ${r.desc ?? ''}`.trim(), source: 'boards:electrolytics' });
          }
          setAdded(f);
        };
        const exportCsv = () => {
          const csv = toCsv(
            ['board', 'ref', 'value', 'rating', 'partNo', 'markets', 'located on pdf page'],
            rows.map((r) => [f, r.ref, r.value ?? r.desc, r.rating, r.partNo, (r.markets ?? []).join(' '), model.refs?.refs[`${f}:${r.ref}`]?.pcb?.[0]?.pdfPage ?? '']),
          );
          downloadText(`dsp-a1-electrolytics-${f.toLowerCase().replace(/\s+/g, '-')}.csv`, csv);
        };
        return (
          <div key={f} className={s.block}>
            <h3 className={s.h3}>
              {f} <span className={s.dim}>· {uniqueRefs.size} electrolytics · {locatedHere} marked on this page</span>
            </h3>
            <p className={s.small}>The parts list groups all {f} boards together, so this covers every {f} board, not only the drawing in view.</p>
            <div className={s.tableBox}>
              <table className={s.table}>
                <caption className="visually-hidden">Electrolytic capacitors on the {f} boards, largest first</caption>
                <thead>
                  <tr>
                    <th scope="col">Value</th>
                    <th scope="col">Volts</th>
                    <th scope="col" className={s.num}>Qty</th>
                    <th scope="col">Refs</th>
                  </tr>
                </thead>
                <tbody>
                  {list.map((g) => {
                    const refs = [...new Set(g.rows.map((r) => r.ref!))];
                    return (
                      <tr key={g.key}>
                        <td className="mono">{g.value}</td>
                        <td className="mono">{g.rating}</td>
                        <td className={cx('mono', s.num)}>{refs.length}</td>
                        <td>
                          <span className={s.refList}>
                            {refs.map((ref) => {
                              const c = located.get(`${f}:${ref}`);
                              const row = g.rows.find((r) => r.ref === ref);
                              const off = row && !appliesToMarket(row.markets as string[] | undefined, market);
                              return c ? (
                                <button key={ref} type="button" className={cx(s.refBtn, c.id === activeId && s.refBtnOn)} aria-pressed={c.id === activeId} onClick={() => onSelect(c)} title={`Show ${ref} on the board`}>
                                  {ref}
                                </button>
                              ) : (
                                <Link key={ref} className={cx(s.refPlain, off && s.off)} to={links.part(f, ref)} title={off ? `${ref}: not fitted on your market` : `${ref}: position not mapped yet; open in parts`}>
                                  {ref}
                                </Link>
                              );
                            })}
                          </span>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
            <div className={s.actionsRow}>
              <Button size="sm" variant="secondary" icon={added === f ? <CheckIcon /> : <ShoppingCart />} onClick={addAll}>
                {added === f ? 'Added to shopping list' : `Add ${new Set(mine.map((r) => r.ref)).size} to shopping list`}
              </Button>
              <Button size="sm" variant="ghost" icon={<Download />} onClick={exportCsv}>CSV</Button>
              <Button size="sm" variant="ghost" to={links.refurbish()}>Refurbish plan</Button>
            </div>
          </div>
        );
      })}
      <p className={s.legend}>
        <span className={s.refBtnSample}>C512</span> marked on this drawing · <span className={s.refPlainSample}>C513</span> position not mapped yet (opens the parts list)
        {market && <> · dimmed: not fitted on your market</>}
      </p>
    </section>
  );
}
