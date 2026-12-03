import { useEffect, useMemo, useState, type ReactNode } from 'react';
import { Link, useSearchParams } from 'react-router';
import { Search, ShoppingCart, X } from 'lucide-react';
import { useBomCount } from '../../lib/bom.ts';
import { openInspector } from '../../lib/inspector.ts';
import { links } from '../../lib/links.ts';
import { MARKETS, marketName } from '../../lib/markets.ts';
import { boardKey, normRef, refKind, REF_KIND_NAMES } from '../../lib/refs.ts';
import { useMarket } from '../../lib/settings.ts';
import { cx, useDebounced, useMediaQuery } from '../../lib/utils.ts';
import type { Market } from '../../lib/types.ts';
import {
  Button, Callout, DataTable, Drawer, EmptyState, MarketTag, Page, PageHeader, Skeleton, SourceChip, Tabs, type Column,
} from '../../ui/index.ts';
import {
  appliesTo, CATEGORIES, checkReasons, matches, queryTokens, useCatalogue, type Catalogue, type CatRow,
} from './model.ts';
import { BuyButton } from './BuyPanel.tsx';
import { rowContext } from './modern.ts';
import { PartDetail } from './PartDetail.tsx';
import { MechanicalTab } from './MechanicalTab.tsx';
import { ResistorTables } from './ResistorTables.tsx';
import s from './Parts.module.css';

const TABS = ['electrical', 'mechanical', 'resistors'] as const;
type TabId = (typeof TABS)[number];

export function Component() {
  const { cat, loading, missing, error } = useCatalogue();
  const [params, setParams] = useSearchParams();
  const tab = (TABS as readonly string[]).includes(params.get('tab') ?? '') ? (params.get('tab') as TabId) : 'electrical';
  const bomCount = useBomCount();

  const setTab = (t: string) =>
    setParams((p) => {
      const n = new URLSearchParams(p);
      if (t === 'electrical') n.delete('tab');
      else n.set('tab', t);
      return n;
    }, { replace: true });

  return (
    <Page width="wide">
      <PageHeader
        crumbs={[{ label: 'Reference' }, { label: 'Parts' }]}
        title="Parts"
        lede="Every part in the manual's parts lists: what it is in plain words, its Yamaha number, which market it belongs to and where it sits. Add anything to your BOM (shopping list)."
        actions={
          <div className={s.headActions}>
            {cat && <span className={s.total}>{cat.rows.length.toLocaleString()} electrical rows · {cat.boards.length} boards</span>}
            <SourceChip src={{ pdfPage: 62 }} what="parts list legend and abbreviations" />
            <Button to="/parts/bom" variant="secondary" icon={<ShoppingCart />}>BOM{bomCount ? ` (${bomCount})` : ''}</Button>
          </div>
        }
      />
      {loading ? (
        <Skeleton lines={10} label="Loading the parts lists" />
      ) : !cat ? (
        <EmptyState title="The parts lists are not available" missing={missing ? ['data/derived/parts-catalogue.json', 'data/manual/parts-a.json … parts-d.json'] : undefined}>
          {error && !missing ? error.message : 'Run the data pipeline (npm run data) to build the parts catalogue.'}
        </EmptyState>
      ) : (
        <Tabs
          label="Parts lists"
          value={tab}
          onChange={setTab}
          tabs={[
            { id: 'electrical', label: 'Electrical', count: cat.rows.length, content: <ElectricalTab cat={cat} /> },
            { id: 'mechanical', label: 'Mechanical', count: cat.mechanical?.rows.length, content: <MechanicalTab cat={cat} /> },
            { id: 'resistors', label: 'Resistor tables', count: (cat.resistors?.carbon?.rows?.length ?? 0) + (cat.resistors?.chip?.rows?.length ?? 0) || undefined, content: <ResistorTables cat={cat} /> },
          ]}
        />
      )}
    </Page>
  );
}

// ---------------------------------------------------------------------------------------------

function useParamSetter() {
  const [, setParams] = useSearchParams();
  return (patch: Record<string, string | null>) =>
    setParams((p) => {
      const n = new URLSearchParams(p);
      for (const [k, v] of Object.entries(patch)) {
        if (v == null || v === '') n.delete(k);
        else n.set(k, v);
      }
      return n;
    }, { replace: true });
}

function Marks({ row }: { row: CatRow }) {
  const check = checkReasons(row);
  return (
    <span className={s.marks}>
      {row.safety && <span className={s.mSafety} title="Safety-critical: replace only with the same type">△<span className="visually-hidden"> safety-critical</span></span>}
      {row.new && <span className={s.mNew} title="New part (marked * in the manual)">★<span className="visually-hidden"> new part</span></span>}
      {row.notInAssy && <span className={s.mNa} title="# not included in the board assembly">#<span className="visually-hidden"> not in board assembly</span></span>}
      {check.length > 0 && <span className={s.mCheck} title={`Check: ${check.map((c) => c.label).join('; ')}`}>!<span className="visually-hidden"> check: {check.map((c) => c.label).join('; ')}</span></span>}
    </span>
  );
}

function ElectricalTab({ cat }: { cat: Catalogue }) {
  const [params] = useSearchParams();
  const set = useParamSetter();
  const mine = useMarket();
  const wide = useMediaQuery('(min-width: 1280px)');

  const qParam = params.get('q') ?? '';
  const [q, setQ] = useState(qParam);
  const dq = useDebounced(q, 160);
  useEffect(() => setQ(qParam), [qParam]);
  useEffect(() => {
    if (dq !== qParam) set({ q: dq || null });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [dq]);

  const board = params.get('board') ? boardKey(params.get('board')) : '';
  const type = params.get('type') ?? '';
  const market = (params.get('market') ?? '') as Market | '';
  const safety = params.get('safety') === '1';
  const nw = params.get('new') === '1';
  const check = params.get('check') === '1';
  const refParam = params.get('ref') ? normRef(params.get('ref')!) : '';
  const selParam = params.get('sel') ?? '';

  const filtered = useMemo(() => {
    const tokens = queryTokens(qParam);
    return cat.rows.filter((r) => {
      if (board && r.bk !== board) return false;
      if (type) {
        if (type.startsWith('cat:') ? r.cat !== type.slice(4) : r.type !== type.slice(5)) return false;
      }
      if (market && !appliesTo(r, market)) return false;
      if (safety && !r.safety) return false;
      if (nw && !r.new) return false;
      if (check && checkReasons(r).length === 0) return false;
      return tokens.length === 0 || matches(r, tokens);
    });
  }, [cat, qParam, board, type, market, safety, nw, check]);

  const refRows = useMemo(
    () => (refParam ? cat.rows.filter((r) => r.ref && normRef(r.ref) === refParam && (!board || r.bk === board)) : []),
    [cat, refParam, board],
  );
  const selected = useMemo(() => {
    if (selParam) return cat.rows.find((r) => r.id === selParam);
    if (refParam) return refRows.find((r) => appliesTo(r, mine)) ?? refRows[0];
    return undefined;
  }, [cat, selParam, refParam, refRows, mine]);

  const select = (r: CatRow | undefined) => set({ sel: r?.id ?? null, ref: null });

  const typeCounts = useMemo(() => {
    const m = new Map<string, number>();
    for (const r of cat.rows) if (r.type) m.set(r.type, (m.get(r.type) ?? 0) + 1);
    return [...m.entries()].sort((a, b) => a[0].localeCompare(b[0]));
  }, [cat]);
  const boardCounts = useMemo(() => cat.boards.map((b) => [b, cat.rows.filter((r) => r.bk === b).length] as const), [cat]);

  const anyFilter = Boolean(qParam || board || type || market || safety || nw || check);
  const clearAll = () => {
    setQ('');
    set({ q: null, board: null, type: null, market: null, safety: null, new: null, check: null, ref: null, sel: null });
  };

  const columns = useMemo<Column<CatRow>[]>(
    () => [
      {
        key: 'marks', header: '', headerText: 'Marks', width: 64, sortable: false,
        value: (r) => [r.safety && 'safety', r.new && 'new', r.notInAssy && 'not-in-assy', checkReasons(r).length > 0 && 'check'].filter(Boolean).join(' '),
        render: (r) => <Marks row={r} />,
      },
      { key: 'ref', header: 'Ref', width: 76, mono: true, value: (r) => r.ref ?? '', render: (r) => (r.ref ? r.ref : <span className={s.dim}>none</span>) },
      { key: 'bk', header: 'Board', width: 100, hideBelow: 760, value: (r) => r.bk, render: (r) => <span className={s.dim}>{r.bk}</span> },
      { key: 'partNo', header: 'Part no.', width: 112, mono: true },
      { key: 'type', header: 'Type', width: 104, mono: true, hideBelow: 900, value: (r) => r.type ?? '', render: (r) => <span title={r.type ? cat.types[r.type]?.meaning : undefined}>{r.type}</span> },
      { key: 'desc', header: 'Description', width: 'minmax(132px, 1fr)', mono: true, value: (r) => r.desc ?? '' },
      { key: 'markets', header: 'Markets', width: 128, hideBelow: 520, value: (r) => r.markets?.join('') ?? '', render: (r) => <MarketTag codes={r.markets} showAll /> },
      { key: 'buy', header: '', headerText: 'Buy', width: 56, sortable: false, value: () => '', render: (r) => <BuyButton partNos={[r.partNo]} context={rowContext(r)} /> },
    ],
    [cat],
  );

  const detail = selected && <PartDetail row={selected} cat={cat} onSelect={select} compactHead={!wide} />;
  const refLabel = refParam ? `${board ? `${board} · ` : ''}${refParam}` : '';

  return (
    <div className={s.tab}>
      <div role="group" aria-label="Filters" className={s.filters} data-print="hide">
        <label className={s.search}>
          <Search aria-hidden="true" />
          <span className="visually-hidden">Search by reference, part number or value</span>
          <input type="search" value={q} onChange={(e) => setQ(e.target.value)} placeholder="Ref, part number or value (e.g. C380, Vi845900, 47µ 50V)" />
        </label>
        <FilterSelect label="Board" value={board} onChange={(v) => set({ board: v || null, sel: null })}>
          <option value="">All boards</option>
          {boardCounts.map(([b, n]) => <option key={b} value={b}>{b} ({n})</option>)}
        </FilterSelect>
        <FilterSelect label="Type" value={type} onChange={(v) => set({ type: v || null })}>
          <option value="">All types</option>
          <optgroup label="Kinds of part">
            {CATEGORIES.map((c) => <option key={c.id} value={`cat:${c.id}`}>{c.label}</option>)}
          </optgroup>
          <optgroup label="Manual's type code">
            {typeCounts.map(([t, n]) => <option key={t} value={`type:${t}`}>{t} ({n})</option>)}
          </optgroup>
        </FilterSelect>
        <FilterSelect label="Market" value={market} onChange={(v) => set({ market: v || null })}>
          <option value="">All markets</option>
          {MARKETS.map((m) => <option key={m.code} value={m.code}>{m.code} · {m.short}{m.code === mine ? ' (my unit)' : ''}</option>)}
        </FilterSelect>
        <Toggle pressed={safety} onClick={() => set({ safety: safety ? null : '1' })}>△ Safety-critical</Toggle>
        <Toggle pressed={nw} onClick={() => set({ new: nw ? null : '1' })}>★ New part</Toggle>
        <Toggle pressed={check} onClick={() => set({ check: check ? null : '1' })}>Check flags</Toggle>
        {anyFilter && <Button variant="ghost" icon={<X />} onClick={clearAll}>Clear</Button>}
      </div>

      {type.startsWith('cat:') && (
        <p className={s.catNote}>
          {CATEGORIES.find((c) => c.id === type.slice(4))?.plain}
          {type === 'cat:cap-el' && <> <Link to="/parts/bom#caps" className={s.link}>Capacitor replacement lists per board →</Link></>}
        </p>
      )}

      {refParam && refRows.length === 0 && <RefNotListed refName={refParam} board={board} label={refLabel} />}
      {(type === 'cat:resistor' || /^R\d/i.test(qParam.trim())) && <ResistorHint />}

      <div className={cx(s.layout, wide && s.layoutWide)}>
        <div className={s.tableCol}>
          <DataTable
            rows={filtered}
            columns={columns}
            rowKey={(r) => r.id}
            label="Electrical parts"
            onRowClick={select}
            activeKey={selected?.id ?? null}
            scrollToKey={selected?.id ?? null}
            rowTone={(r) => (appliesTo(r, mine) ? undefined : 'dim')}
            rowHeight={40}
            filterable={false}
            exportName={`dsp-a1-parts${board ? `-${board.toLowerCase().replace(/\s+/g, '-')}` : ''}`}
            height={wide ? 'min(72vh, 760px)' : 'min(70vh, 640px)'}
            empty={
              <span>
                No row matches.{' '}
                {anyFilter && <button type="button" className={s.inlineBtn} onClick={clearAll}>Clear the filters</button>}
              </span>
            }
          />
          <Legend mine={mine} />
        </div>
        {wide && (
          <aside className={s.aside} aria-label="Selected part">
            {selected ? (
              <div className={s.card}>
                <div className={s.cardClose}>
                  <Button variant="ghost" iconOnly icon={<X />} onClick={() => select(undefined)}>Close details</Button>
                </div>
                {detail}
              </div>
            ) : (
              <Guide cat={cat} />
            )}
          </aside>
        )}
      </div>

      {!wide && (
        <Drawer open={Boolean(selected)} onClose={() => select(undefined)} title={<span className="mono">{selected ? (selected.ref ? `${selected.bk} · ${selected.ref}` : selected.partNo) : ''}</span>} side="bottom">
          {detail}
        </Drawer>
      )}
    </div>
  );
}

function FilterSelect({ label, value, onChange, children }: { label: string; value: string; onChange: (v: string) => void; children: ReactNode }) {
  return (
    <label className={cx(s.select, value && s.applied)}>
      <span className={s.selectLabel}>{label}</span>
      <select value={value} onChange={(e) => onChange(e.target.value)}>{children}</select>
    </label>
  );
}

function Toggle({ pressed, onClick, children }: { pressed: boolean; onClick: () => void; children: ReactNode }) {
  return (
    <button type="button" aria-pressed={pressed} className={cx(s.toggle, pressed && s.applied)} onClick={onClick}>
      {children}
    </button>
  );
}

function Legend({ mine }: { mine: Market | null }) {
  return (
    <p className={s.legend}>
      <span><span className={s.mSafety}>△</span> safety-critical: replace only with the same type</span>
      <span><span className={s.mNew}>★</span> new part (“*” in the manual)</span>
      <span><span className={s.mNa}>#</span> not in the board assembly</span>
      <span><span className={s.mCheck}>!</span> reading or print to double-check (details in the row)</span>
      <span>{mine ? `Rows for other markets than your unit (${marketName(mine)}) are dimmed.` : 'Set “My unit” in the top bar to dim other markets’ rows.'}</span>
    </p>
  );
}

function ResistorHint() {
  return (
    <Callout tone="info" title="Most resistors are not in these lists">
      Only special resistors (fire-proof, fusible, wire-wound, metal) have rows here. Ordinary carbon and chip resistors are
      ordered by value from two tables.{' '}
      <Link className={s.link} to="/parts?tab=resistors">Open the resistor tables</Link> <SourceChip src={{ pdfPage: 62, bbox: [1054, 450, 1209, 135] }} what="note on carbon and chip resistors" />
    </Callout>
  );
}

function RefNotListed({ refName, board, label }: { refName: string; board: string; label: string }) {
  const kind = refKind(refName);
  return (
    <Callout tone="info" title={`${label} has no row in the parts lists`}
      actions={
        <>
          {kind === 'R' && <Button size="sm" variant="primary" to="/parts?tab=resistors">Resistor tables</Button>}
          <Button size="sm" variant="secondary" onClick={() => openInspector(refName, board || null)}>Open in inspector</Button>
          <Button size="sm" variant="ghost" to={links.original(undefined, undefined, refName)}>Search the original scan</Button>
        </>
      }>
      {kind === 'R'
        ? 'That is normal for an ordinary resistor: carbon (1/4 W, 1/6 W) and chip resistors are not listed board by board. Read its value from the schematic and look it up in the resistor tables.'
        : `No ${REF_KIND_NAMES[kind]?.toLowerCase() ?? 'part'} with this reference is printed${board ? ` for the ${board} board` : ''}. Check the board name, or search the original pages.`}
    </Callout>
  );
}

function Guide({ cat }: { cat: Catalogue }) {
  const safety = cat.legend.find((l) => l.field === 'safety');
  return (
    <div className={s.card}>
      <span className="label">How to use this list</span>
      <p className={s.guideLede}>Pick a row to see what the part is, what its numbers mean, where it sits and what to order.</p>
      <ul className={s.guideList}>
        <li><strong>Search</strong> by reference (C380), Yamaha number (Vi845900 or VI845900) or value (47µ 50V).</li>
        <li><strong>References repeat on different boards.</strong> C107 on FUNCTION is not C107 on MAIN, so always check the board column.</li>
        <li><strong>Type codes</strong> such as <span className="mono">C.EL</span> or <span className="mono">R.CAR.FP</span> are explained in each part's details.</li>
      </ul>
      <Callout tone="warn" title="△ Safety-critical parts">
        {safety?.plain ?? 'Parts marked with the warning triangle must be replaced with parts of identical specification.'}{' '}
        {safety?.src && <SourceChip src={safety.src} what="safety warning" />}
      </Callout>
      <Link to="/parts/bom#caps" className={s.link}>Electrolytic capacitor lists per board →</Link>
    </div>
  );
}
