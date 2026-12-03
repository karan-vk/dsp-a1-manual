import { useEffect, useMemo, useState, type ReactNode } from 'react';
import { useSearchParams } from 'react-router';
import { Search, ShoppingCart, X } from 'lucide-react';
import { useBomCount } from '../../lib/bom.ts';
import { NEW_ISSUE_CHOOSER_URL } from '../../lib/links.github.ts';
import type { ModernItem, ModernStatus } from '../../lib/types.ts';
import { cx, useDebounced, useMediaQuery } from '../../lib/utils.ts';
import { Badge, Button, DataTable, Drawer, EmptyState, Page, PageHeader, Skeleton, type Column } from '../../ui/index.ts';
import { BuyPanel, ExtLink } from './BuyPanel.tsx';
import { norm, queryTokens, useCatalogue, type Catalogue } from './model.ts';
import {
  bestLink, bestOption, familyLabel, familyOf, FAMILIES, optionName, priceText, seenDate, STATUS_INFO, STATUS_ORDER, statusInfo, useModern,
  type FamilyId,
} from './modern.ts';
import s from './Parts.module.css';
import m from './Modern.module.css';

interface Row {
  item: ModernItem;
  family: FamilyId;
  boards: string[];
  positions: number;
  hay: string;
  best: string;
  price: string;
  context: string;
}

/** Boards and position counts per item, from the full parts catalogue (the data file only carries a sample of refs). */
function usage(item: ModernItem, cat: Catalogue | undefined): { boards: string[]; positions: number } {
  if (cat) {
    const boards = new Set<string>();
    let positions = 0;
    for (const pn of item.partNos) {
      for (const r of cat.byPartNo.get(norm(pn)) ?? []) {
        if (r.ref) {
          boards.add(r.bk);
          positions++;
        }
      }
    }
    if (positions > 0) return { boards: [...boards].sort(), positions };
  }
  const boards = new Set((item.refs ?? []).map((r) => r.split(':')[0]!).filter(Boolean));
  return { boards: [...boards].sort(), positions: item.refsTotal ?? item.count ?? 0 };
}

function toRows(items: ModernItem[], cat: Catalogue | undefined): Row[] {
  return items.map((item) => {
    const { boards, positions } = usage(item, cat);
    const opt = bestOption(item);
    const link = bestLink(opt);
    const best = opt ? optionName(opt) : '';
    const firstRef = item.refs?.[0]?.replace(':', ' ');
    return {
      item,
      family: familyOf(item.type),
      boards,
      positions,
      best,
      price: link ? (priceText(link) ?? '') : '',
      context: `${firstRef ?? item.partNos[0] ?? ''} ${item.desc}`.trim(),
      hay: norm([item.plain, item.desc, item.type, item.partNos.join(' '), item.refs?.join(' '), best, item.notes, opt?.series, opt?.specs].filter(Boolean).join(' ')),
    };
  });
}

export function Component() {
  const { index, loading, missing } = useModern();
  const { cat } = useCatalogue();
  const [params, setParams] = useSearchParams();
  const wide = useMediaQuery('(min-width: 900px)');
  const bomCount = useBomCount();

  const set = (patch: Record<string, string | null>) =>
    setParams((p) => {
      const n = new URLSearchParams(p);
      for (const [k, v] of Object.entries(patch)) {
        if (v == null || v === '') n.delete(k);
        else n.set(k, v);
      }
      return n;
    }, { replace: true });

  const qParam = params.get('q') ?? '';
  const [q, setQ] = useState(qParam);
  const dq = useDebounced(q, 160);
  useEffect(() => setQ(qParam), [qParam]);
  useEffect(() => {
    if (dq !== qParam) set({ q: dq || null });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [dq]);
  const status = (STATUS_ORDER as string[]).includes(params.get('status') ?? '') ? (params.get('status') as ModernStatus) : '';
  const family = params.get('family') ?? '';
  const board = params.get('board') ?? '';
  const safety = params.get('safety') === '1';
  const selId = params.get('sel') ?? '';

  const all = useMemo(() => (index ? toRows(index.items, cat) : []), [index, cat]);
  const boards = useMemo(() => [...new Set(all.flatMap((r) => r.boards))].sort(), [all]);
  const familyCounts = useMemo(() => {
    const c = new Map<FamilyId, number>();
    for (const r of all) c.set(r.family, (c.get(r.family) ?? 0) + 1);
    return c;
  }, [all]);

  const rows = useMemo(() => {
    const tokens = queryTokens(qParam);
    return all.filter((r) => {
      if (status && r.item.status !== status) return false;
      if (family && r.family !== family) return false;
      if (board && !r.boards.includes(board)) return false;
      if (safety && !r.item.safety) return false;
      return tokens.every((t) => r.hay.includes(t));
    });
  }, [all, qParam, status, family, board, safety]);

  const selected = useMemo(() => all.find((r) => r.item.specId === selId), [all, selId]);
  const anyFilter = Boolean(qParam || status || family || board || safety);
  const clearAll = () => {
    setQ('');
    set({ q: null, status: null, family: null, board: null, safety: null });
  };

  const columns = useMemo<Column<Row>[]>(
    () => [
      {
        key: 'status', header: 'Status', width: 136, value: (r) => STATUS_ORDER.indexOf(r.item.status),
        render: (r) => {
          const st = statusInfo(r.item.status);
          return <Badge tone={st.tone} solid={r.item.status === 'verified'}>{st.short}</Badge>;
        },
      },
      {
        key: 'safety', header: '', headerText: 'Safety', width: 36, value: (r) => (r.item.safety ? 'safety' : ''),
        render: (r) => (r.item.safety ? <span className={s.mSafety} title="Safety-critical: replace only with the same type">△<span className="visually-hidden"> safety-critical</span></span> : null),
      },
      { key: 'plain', header: 'What it is', width: 'minmax(220px, 2.2fr)', value: (r) => r.item.plain, render: (r) => <span title={r.item.plain}>{r.item.plain}</span> },
      { key: 'pn', header: 'Yamaha part no.', width: 132, mono: true, hideBelow: 700, value: (r) => r.item.partNos[0] ?? '', render: (r) => r.item.partNos.join(' · ') },
      { key: 'boards', header: 'Used on', width: 150, hideBelow: 1000, value: (r) => r.positions, render: (r) => <span className={m.used}>{r.positions} × {r.boards.join(', ')}</span> },
      { key: 'best', header: 'Best option', width: 'minmax(160px, 1.4fr)', mono: true, hideBelow: 560, value: (r) => r.best, render: (r) => r.best || <span className={s.dim}>none</span> },
      { key: 'price', header: 'Price seen', width: 96, mono: true, hideBelow: 1100, value: (r) => r.price },
    ],
    [],
  );

  const counts = index?.file.counts;

  return (
    <Page width="wide">
      <PageHeader
        crumbs={[{ label: 'Reference' }, { label: 'Parts', to: '/parts' }, { label: 'Modern replacements' }]}
        title="Modern replacements"
        lede="For every kind of part in the amplifier: what to buy today, where it was seen for sale, and when the part is better left alone. Find a part, open it, and follow the links."
        actions={<Button to="/parts/bom" variant="secondary" icon={<ShoppingCart />}>BOM{bomCount ? ` (${bomCount})` : ''}</Button>}
      />

      {loading ? (
        <Skeleton lines={10} label="Loading the modern replacements" />
      ) : !index ? (
        <EmptyState title="The modern-replacement data is not available" missing={missing ? ['data/research/modern-parts.json'] : undefined}>
          Run the data pipeline (bun run data) to build it.
        </EmptyState>
      ) : (
        <>
          <ul className={m.strip} aria-label="Summary by status">
            {STATUS_ORDER.map((st) => {
              const info = STATUS_INFO[st];
              const n = counts?.[st] ?? all.filter((r) => r.item.status === st).length;
              const on = status === st;
              return (
                <li key={st}>
                  <button type="button" aria-pressed={on} className={cx(m.stat, on && m.statOn)} onClick={() => set({ status: on ? null : st })}>
                    <span className={m.statN}>{n}</span>
                    <span className={m.statL}>{info.label}</span>
                  </button>
                </li>
              );
            })}
            <li className={m.statNote}>
              <span className="mono">{counts?.linksVerified ?? 0}</span> of <span className="mono">{counts?.links ?? 0}</span> shop links were opened and checked. Prices seen {seenDate(index.file.accessed) ?? 'on one day'}.
            </li>
          </ul>

          <Explainer />

          <div className={s.tab}>
            <div role="group" aria-label="Filters" className={s.filters} data-print="hide">
              <label className={s.search}>
                <Search aria-hidden="true" />
                <span className="visually-hidden">Search modern replacements</span>
                <input type="search" value={q} onChange={(e) => setQ(e.target.value)} placeholder="Value, Yamaha number or maker (e.g. 47µF, Vi845900, Nichicon)" />
              </label>
              <Select label="Status" value={status} onChange={(v) => set({ status: v || null })}>
                <option value="">All statuses</option>
                {STATUS_ORDER.map((st) => <option key={st} value={st}>{STATUS_INFO[st].label}</option>)}
              </Select>
              <Select label="Kind" value={family} onChange={(v) => set({ family: v || null })}>
                <option value="">All kinds</option>
                {[...FAMILIES.map((f) => f.id), 'other' as const].filter((id) => familyCounts.get(id)).map((id) => (
                  <option key={id} value={id}>{familyLabel(id)} ({familyCounts.get(id)})</option>
                ))}
              </Select>
              <Select label="Board" value={board} onChange={(v) => set({ board: v || null })}>
                <option value="">All boards</option>
                {boards.map((b) => <option key={b} value={b}>{b}</option>)}
              </Select>
              <button type="button" aria-pressed={safety} className={cx(s.toggle, safety && s.applied)} onClick={() => set({ safety: safety ? null : '1' })}>△ Safety-critical</button>
              {anyFilter && <Button variant="ghost" icon={<X />} onClick={clearAll}>Clear</Button>}
            </div>
            <p className={m.count} aria-live="polite">{rows.length === all.length ? `${all.length} kinds of part` : `${rows.length} of ${all.length} kinds of part`}. Select a row to see what to buy.</p>
            <DataTable
              rows={rows}
              columns={columns}
              rowKey={(r) => r.item.specId}
              label="Modern replacements"
              onRowClick={(r) => set({ sel: r.item.specId })}
              activeKey={selected?.item.specId ?? null}
              rowHeight={44}
              filterable={false}
              exportName="dsp-a1-modern-replacements"
              height={wide ? 'min(72vh, 760px)' : 'min(70vh, 640px)'}
              empty={<span>No part matches. {anyFilter && <button type="button" className={s.inlineBtn} onClick={clearAll}>Clear the filters</button>}</span>}
            />
          </div>

          <Drawer
            open={Boolean(selected)}
            onClose={() => set({ sel: null })}
            side={wide ? 'right' : 'bottom'}
            width="min(520px, 100vw)"
            title={<span className="mono">{selected?.item.partNos[0] ?? ''}</span>}
          >
            {selected && <BuyPanel items={[selected.item]} context={selected.context} />}
          </Drawer>
        </>
      )}
    </Page>
  );
}

function Select({ label, value, onChange, children }: { label: string; value: string; onChange: (v: string) => void; children: ReactNode }) {
  return (
    <label className={cx(s.select, value && s.applied)}>
      <span className={s.selectLabel}>{label}</span>
      <select value={value} onChange={(e) => onChange(e.target.value)}>{children}</select>
    </label>
  );
}

function Explainer() {
  const wide = useMediaQuery('(min-width: 900px)');
  const [pick, setPick] = useState<boolean | null>(null);
  const open = pick ?? wide;
  return (
    <details id="how-to-read" className={m.how} open={open} onToggle={(e) => setPick((e.currentTarget as HTMLDetailsElement).open)}>
      <summary className={m.howSummary}>How to read this page: what “equivalent” means, voltage, safety parts, prices</summary>
      <div className={m.explain}>
        <div className={m.ex}>
          <h3>What “equivalent” means</h3>
          <p>
            A replacement is equivalent when it does the same job in this circuit: the same value (for example 47 µF), a rating that is
            at least as demanding, the same kind of part, and a body that fits the holes or pads on the board. A part with the same
            name but a different size, pin order or temperature rating is not equivalent.
          </p>
        </div>
        <div className={m.ex}>
          <h3>Why voltage can go up but not down</h3>
          <p>
            A voltage rating is the most a part can take before it is damaged. A 50 V capacitor in a spot that only sees 25 V is
            fine. A 16 V one in the same spot will fail. Going higher can mean a larger part, so check that it fits. The capacitance
            itself should stay the same.
          </p>
        </div>
        <div className={m.ex}>
          <h3>Why safety parts are different</h3>
          <p>
            Parts marked △ in the manual (fuses, flame-proof resistors, mains capacitors and similar) are what stop a fault from
            becoming a fire or a shock. Their approvals and failure behaviour matter more than their value. Use the exact Yamaha part
            or a part that states the same safety approval. These parts never link to marketplaces here.
          </p>
        </div>
        <div className={m.ex}>
          <h3>Why prices drift</h3>
          <p>
            Prices and stock were seen on one day and change with the shop, the country, the quantity and the week. Treat them as a
            rough guide. Every link shows its date and whether the page was opened to confirm it names the exact part.
          </p>
        </div>
      </div>
      <p className={m.report}>
        Found a mistake? Each part's panel ends with a link to report a wrong part or a dead link, or{' '}
        <ExtLink href={NEW_ISSUE_CHOOSER_URL}>open an issue on GitHub</ExtLink>.
      </p>
    </details>
  );
}
