import { useEffect, useMemo, useState } from 'react';
import { useSearchParams } from 'react-router';
import { Check, Search, ShoppingCart } from 'lucide-react';
import { addToBom, useBom } from '../../lib/bom.ts';
import { appliesToMarket } from '../../lib/markets.ts';
import { boxAround } from '../../lib/provenance.ts';
import { useMarket } from '../../lib/settings.ts';
import { useDebounced, useMediaQuery } from '../../lib/utils.ts';
import { Button, Callout, DataTable, Drawer, EmptyState, Figure, MarketTag, SourceChip, type Column } from '../../ui/index.ts';
import { BuyButton, BuySummary } from './BuyPanel.tsx';
import { norm, queryTokens, type Catalogue, type MechRow } from './model.ts';
import { marketNames } from './PartDetail.tsx';
import s from './Parts.module.css';
import d from './PartDetail.module.css';

const FINISH: Record<string, string> = { BL: 'Black', TI: 'Titanium', GD: 'Gold' };

export function MechanicalTab({ cat }: { cat: Catalogue }) {
  const mech = cat.mechanical;
  const mine = useMarket();
  const narrow = useMediaQuery('(max-width: 720px)');
  const [params] = useSearchParams();
  const qParam = params.get('q') ?? '';
  const [q, setQ] = useState(qParam);
  useEffect(() => setQ(qParam), [qParam]);
  const dq = useDebounced(q, 150);
  const [sel, setSel] = useState<MechRow | null>(null);

  const hayed = useMemo(
    () => (mech?.rows ?? []).map((r) => ({ r, hay: norm([r.ref, r.refPrinted, r.partNo, r.desc, r.spec, r.remarks, r.markets].filter(Boolean).join(' ')) })),
    [mech],
  );
  const rows = useMemo(() => {
    const t = queryTokens(dq);
    return hayed.filter((h) => t.every((x) => h.hay.includes(x))).map((h) => h.r);
  }, [hayed, dq]);

  const columns = useMemo<Column<MechRow>[]>(
    () => [
      {
        key: 'marks', header: '', headerText: 'Marks', width: 60, sortable: false,
        value: (r) => [r.safety && 'safety', r.new && 'new', r.notInAssy && 'not-in-assy'].filter(Boolean).join(' '),
        render: (r) => (
          <span className={s.marks}>
            {r.safety && <span className={s.mSafety} title="Safety-critical">△</span>}
            {r.new && <span className={s.mNew} title="New part">★</span>}
            {r.notInAssy && <span className={s.mNa} title="Not in assembly">#</span>}
            {r.uncertain && <span className={s.mCheck} title={r.note ?? 'Uncertain'}>check</span>}
          </span>
        ),
      },
      { key: 'ref', header: 'Ref', width: 76, mono: true, value: (r) => r.refPrinted ?? r.ref ?? '' },
      { key: 'partNo', header: 'Part no.', width: 108, mono: true, value: (r) => r.partNo ?? '' },
      { key: 'desc', header: 'Description', width: 'minmax(180px, 2fr)', value: (r) => r.desc ?? '' },
      { key: 'spec', header: 'Spec', width: 'minmax(120px, 1fr)', mono: true, hideBelow: 900, value: (r) => r.spec ?? '' },
      {
        key: 'variant', header: 'Market / finish', width: 140, hideBelow: 560,
        value: (r) => [r.markets, ...(r.finishCodes ?? [])].filter(Boolean).join(' '),
        render: (r) => (
          <span className={s.marks}>
            {r.marketsParsed?.length ? <MarketTag codes={r.marketsParsed} /> : null}
            {(r.finishCodes ?? []).map((f) => <span key={f} title={FINISH[f]}>{f}</span>)}
          </span>
        ),
      },
      { key: 'buy', header: '', headerText: 'Buy', width: 56, sortable: false, value: () => '', render: (r) => <BuyButton partNos={[r.partNo]} context={`${r.refPrinted ?? r.ref ?? ''} ${r.partNo ?? ''} ${r.desc ?? ''}`} /> },
    ],
    [],
  );

  if (!mech || mech.rows.length === 0) {
    return (
      <div className={s.tab}>
        <EmptyState title="The mechanical parts list has not been extracted yet" missing={['data/manual/mechanical.json (task T20)']}>
          Cabinet, panel, knob, screw and transformer part numbers are on manual pages 92–98. They will appear here once the
          extraction lands.
        </EmptyState>
      </div>
    );
  }

  return (
    <div className={s.tab}>
      <p className={s.p}>
        Cabinet, panels, knobs, screws, the transformer and other parts drawn in the exploded views. The reference is the
        balloon number in the drawing. Finishes: BL black, TI titanium, GD gold.
      </p>
      <div className={s.filters}>
        <label className={s.search}>
          <Search aria-hidden="true" />
          <span className="visually-hidden">Search mechanical parts</span>
          <input type="search" value={q} onChange={(e) => setQ(e.target.value)} placeholder="Ref, part number or description (e.g. knob, VZ622000)" />
        </label>
      </div>
      <DataTable rows={rows} columns={columns} rowKey={(r) => r.id} label="Mechanical parts" onRowClick={setSel} activeKey={sel?.id ?? null}
        rowTone={(r) => (appliesToMarket(r.marketsParsed, mine) ? undefined : 'dim')} filterable={false} exportName="dsp-a1-mechanical-parts" rowHeight={40} />
      <Drawer open={Boolean(sel)} onClose={() => setSel(null)} side={narrow ? 'bottom' : 'right'} width="min(480px, 100vw)"
        title={<span className="mono">{sel ? `Mechanical · ${sel.refPrinted ?? sel.ref ?? sel.partNo ?? ''}` : ''}</span>}>
        {sel && <MechDetail row={sel} cat={cat} />}
      </Drawer>
    </div>
  );
}

function MechDetail({ row, cat }: { row: MechRow; cat: Catalogue }) {
  const where = cat.mechanical?.where[row.id] ?? [];
  const key = `mech:${row.partNo ?? row.id}`;
  const inList = useBom((st) => st.items.find((x) => x.key === key)?.qty ?? 0);
  return (
    <div className={d.detail}>
      <p className={d.lede}>
        {row.desc ?? 'Mechanical part'}{row.spec ? <> · <span className="mono">{row.spec}</span></> : null}{' '}
        {row.src && <SourceChip src={row.src} what="mechanical parts row" />}
      </p>
      {row.safety && (
        <Callout tone="warn" title="Safety-critical part (△)">
          Replace only with the same type: the exact Yamaha part or one with identical specifications.
        </Callout>
      )}
      {row.uncertain && row.note && <Callout tone="info" title="Check before ordering">{row.note}</Callout>}
      <dl className={d.dl}>
        <dt>Yamaha part no.</dt>
        <dd className="mono">{row.partNo ?? 'n/a'}</dd>
        <dt>Reference</dt>
        <dd className="mono">{row.refPrinted ?? row.ref ?? 'n/a'}</dd>
        {row.partNo && (
          <>
            <dt>Buy</dt>
            <dd><BuySummary partNos={[row.partNo]} context={`${row.refPrinted ?? row.ref ?? ''} ${row.partNo} ${row.desc ?? ''}`} /></dd>
          </>
        )}
        {row.remarks && (
          <>
            <dt>Remarks</dt>
            <dd className="mono">{row.remarks}</dd>
          </>
        )}
        <dt>Markets</dt>
        <dd>{row.marketsParsed?.length ? <><MarketTag codes={row.marketsParsed} /> <span className={d.hint}>{marketNames(row.marketsParsed)} only</span></> : <span className={d.hint}>all markets</span>}</dd>
        {row.finishCodes?.length ? (
          <>
            <dt>Finish</dt>
            <dd>{row.finishCodes.map((f) => FINISH[f] ?? f).join(', ')}</dd>
          </>
        ) : null}
        {row.notInAssy && (
          <>
            <dt>Note</dt>
            <dd># not included in the board assembly</dd>
          </>
        )}
      </dl>
      {where.length > 0 && (
        <div className={d.block}>
          <h3 className={d.h3}>In the exploded view</h3>
          {where.slice(0, 2).map((w, i) =>
            w.pdfPage && w.at ? (
              <Figure key={i} page={w.pdfPage} bbox={boxAround(w.at, 700)} alt={`Balloon ${row.ref ?? ''} in the exploded view`} maxHeight={220}
                hotspots={[{ id: 'b', at: w.at, tone: 'accent', label: row.ref ?? '' }]} />
            ) : null,
          )}
          {where.length > 2 && <p className={d.muted}>Drawn {where.length} times in the exploded views.</p>}
        </div>
      )}
      <div className={d.actions}>
        <Button variant={inList ? 'secondary' : 'primary'} icon={inList ? <Check /> : <ShoppingCart />}
          onClick={() => addToBom({ key, partNo: row.partNo, desc: [row.desc, row.spec].filter(Boolean).join(' '), ref: row.ref ? `mech ${row.ref}` : undefined, source: 'parts:mechanical' })}>
          {inList ? `In BOM (${inList}) · add one more` : 'Add to BOM'}
        </Button>
      </div>
    </div>
  );
}
