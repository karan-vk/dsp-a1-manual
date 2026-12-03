import { useMemo, useState } from 'react';
import { Link } from 'react-router';
import { Download, ShoppingCart } from 'lucide-react';
import { addToBom } from '../../lib/bom.ts';
import { MARKETS, marketName } from '../../lib/markets.ts';
import { useMarket } from '../../lib/settings.ts';
import type { Market } from '../../lib/types.ts';
import { cx, downloadText, toCsv } from '../../lib/utils.ts';
import { Button, Callout, SourceChip } from '../../ui/index.ts';
import { BuyButton } from './BuyPanel.tsx';
import { electrolyticGroups, hazardFor, isElectrolytic, type Catalogue, type CapGroup } from './model.ts';
import s from './Bom.module.css';

const capKey = (board: string, g: CapGroup, market: Market | null) => `caps:${board}:${g.value}:${g.rating}${market ? `:${market}` : ''}`;

export function CapLists({ cat }: { cat: Catalogue }) {
  const mine = useMarket();
  const [market, setMarket] = useState<Market | ''>(mine ?? '');
  const boards = useMemo(() => cat.boards.filter((b) => cat.rows.some((r) => r.bk === b && isElectrolytic(r))), [cat]);
  const [board, setBoard] = useState<string>(boards[0] ?? '');
  const m = market || null;

  const perBoard = useMemo(
    () => boards.map((b) => ({ board: b, groups: electrolyticGroups(cat.rows, b, m) })).map((x) => ({ ...x, count: x.groups.reduce((n, g) => n + g.rows.length, 0) })),
    [cat, boards, m],
  );
  const cur = perBoard.find((x) => x.board === board) ?? perBoard[0];
  const restricted = cur ? cur.groups.some((g) => g.rows.some((r) => r.markets?.length)) : false;

  const addGroup = (b: string, g: CapGroup) =>
    addToBom({
      key: capKey(b, g, m), board: b, partNo: g.partNos.join(' / '), qty: g.rows.length,
      ref: g.rows.map((r) => r.ref).join(' '), desc: `C.EL ${g.value} ${g.rating} electrolytic ×${g.rows.length}`, source: 'parts:caps',
    });
  const addBoard = () => cur?.groups.forEach((g) => addGroup(cur.board, g));

  const exportCsv = () => {
    if (!cur) return;
    downloadText(
      `dsp-a1-electrolytics-${cur.board.toLowerCase().replace(/\s+/g, '-')}${m ? `-${m}` : ''}.csv`,
      toCsv(['Board', 'Value', 'Voltage', 'Count', 'Yamaha part no.', 'References'], cur.groups.map((g) => [cur.board, g.value, g.rating, g.rows.length, g.partNos.join(' / '), g.rows.map((r) => r.ref).join(' ')])),
    );
  };

  return (
    <div className={s.caps}>
      <div className={s.capControls}>
        <label className={s.marketSel}>
          <span className="label">Market</span>
          <select value={market} onChange={(e) => setMarket(e.target.value as Market | '')}>
            <option value="">All markets (every variant row)</option>
            {MARKETS.map((x) => <option key={x.code} value={x.code}>{x.code} · {x.short}{x.code === mine ? ' (my unit)' : ''}</option>)}
          </select>
        </label>
        <p className={s.summary}>
          {perBoard.map((x) => (
            <span key={x.board}>{x.board} <strong className="mono">{x.count}</strong></span>
          ))}
          <span>total <strong className="mono">{perBoard.reduce((n, x) => n + x.count, 0)}</strong></span>
        </p>
      </div>
      {!m && <p className={s.p}>Some positions take a different capacitor per market. Choose your unit's market for exact counts.</p>}

      <div role="group" aria-label="Board" className={s.boardPick}>
        {perBoard.map((x) => (
          <button key={x.board} type="button" aria-pressed={x.board === cur?.board} className={cx(s.boardBtn, x.board === cur?.board && s.boardOn)} onClick={() => setBoard(x.board)}>
            {x.board} <span className="mono">{x.count}</span>
          </button>
        ))}
      </div>

      {cur && (
        <div className={s.capBoard}>
          <div className={s.capHead}>
            <h3 className={s.h3}>{cur.board}: {cur.count} electrolytic capacitors in {cur.groups.length} sizes{m ? ` (${marketName(m)} model)` : ''}</h3>
            <div className={s.headActions} data-print="hide">
              <Button size="sm" variant="primary" icon={<ShoppingCart />} onClick={addBoard} disabled={!cur.count}>Add all {cur.count} to BOM</Button>
              <Button size="sm" variant="ghost" icon={<Download />} onClick={exportCsv}>CSV</Button>
            </div>
          </div>
          <div className={s.tableBox}>
            <table className={s.table}>
              <thead>
                <tr>
                  <th scope="col">Value</th>
                  <th scope="col" className={s.num}>Voltage</th>
                  <th scope="col" className={s.num}>Count</th>
                  <th scope="col">Yamaha part no.</th>
                  <th scope="col">References</th>
                  <th scope="col"><span className="visually-hidden">Add</span></th>
                </tr>
              </thead>
              <tbody>
                {cur.groups.map((g) => {
                  const hz = g.rows.map(hazardFor).find(Boolean);
                  return (
                    <tr key={`${g.value}|${g.rating}`}>
                      <td className={cx('mono', s.cVal)} data-label="Value">{g.value}</td>
                      <td className={cx('mono', s.num)} data-label="Voltage">{g.rating}</td>
                      <td className={cx('mono', s.num)} data-label="Count"><strong>{g.rows.length}</strong></td>
                      <td className="mono" data-label="Part no.">{g.partNos.join(' / ')}</td>
                      <td className={s.cRefs}>
                        <span className={s.refs}>
                          {g.rows.map((r) => (
                            <Link key={r.id} to={`/parts?board=${encodeURIComponent(r.bk)}&ref=${encodeURIComponent(r.ref ?? '')}`} className={s.refLink}
                              title={r.markets?.length ? `${r.markets.join('')} only` : undefined}>
                              {r.ref}{r.markets?.length ? `(${r.markets.join('')})` : ''}{r.new ? '★' : ''}
                            </Link>
                          ))}
                        </span>
                        {hz && <span className={s.hz}>{hz.title}: discharge before handling</span>}
                        {g.rows.filter((r) => r.note && !r.refAlsoOn && !r.markets?.length).map((r) => (
                          <span key={r.id} className={s.capNote}>{r.ref}: {r.note}</span>
                        ))}
                      </td>
                      <td className={s.cAdd}>
                        <BuyButton partNos={g.partNos} context={`${cur.board} electrolytic ${g.value} ${g.rating}`} />
                        <Button size="sm" variant="ghost" iconOnly icon={<ShoppingCart />} onClick={() => addGroup(cur.board, g)}>
                          {`Add ${g.rows.length} × ${g.value} ${g.rating} to BOM`}
                        </Button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
          {restricted && !m && <p className={s.p}>Rows marked with market letters, e.g. C102(RT), are fitted only on those models.</p>}
        </div>
      )}

      <Callout tone="info" title="Choosing replacements">
        Keep the same capacitance. The voltage may be the same or higher, never lower. Prefer 105 °C, long-life types, and check
        the diameter and lead spacing fit the board. Fit each one the same way round as the old one (the stripe marks −).{' '}
        <SourceChip kind="general" confidence="high" basis="General electronics practice for replacing aluminium electrolytic capacitors; not printed in the manual." />
      </Callout>
    </div>
  );
}
