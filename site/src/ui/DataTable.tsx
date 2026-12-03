import { useCallback, useEffect, useId, useMemo, useRef, useState, type KeyboardEvent, type ReactNode } from 'react';
import { ArrowDown, ArrowUp, ArrowUpDown, Download, X } from 'lucide-react';
import { cx, downloadText, toCsv } from '../lib/utils.ts';
import { Button } from './Button.tsx';
import s from './DataTable.module.css';

export interface Column<T> {
  key: string;
  header: ReactNode;
  /** Plain header text for CSV / aria when `header` is not a string. */
  headerText?: string;
  /** CSS grid track, e.g. 120, '1fr', 'minmax(160px, 2fr)'. Default 'minmax(120px, 1fr)'. */
  width?: number | string;
  /** Value for sorting, filtering and CSV. Default: row[key]. */
  value?: (row: T) => string | number | boolean | null | undefined;
  /** Cell renderer. Default: the value. */
  render?: (row: T) => ReactNode;
  sortable?: boolean;
  /** Column filter UI: free text (contains), a select of distinct values, or none. Default 'text'. */
  filter?: 'text' | 'select' | false;
  mono?: boolean;
  align?: 'left' | 'right' | 'center';
  /** Hide this column below this viewport width (px). */
  hideBelow?: number;
}

export interface DataTableProps<T> {
  rows: readonly T[];
  columns: Column<T>[];
  rowKey: (row: T, index: number) => string;
  /** Accessible name. */
  label: string;
  onRowClick?: (row: T) => void;
  /** Key of the selected row (highlighted). */
  activeKey?: string | null;
  /** Scroll this row into view when it changes (deep links). */
  scrollToKey?: string | null;
  /** Row tone, e.g. dim rows that do not apply to the user's market. */
  rowTone?: (row: T) => 'dim' | 'accent' | 'danger' | undefined;
  /** Px per row (fixed, required for virtualisation). Default 36. */
  rowHeight?: number;
  /** Height of the scroll area. Default 'min(70vh, 720px)'. */
  height?: number | string;
  filterable?: boolean;
  /** External quick filter applied across all columns. */
  query?: string;
  initialSort?: { key: string; dir: 'asc' | 'desc' };
  /** Enables the CSV button: file name without extension. */
  exportName?: string;
  /** Extra toolbar content (left). */
  toolbar?: ReactNode;
  empty?: ReactNode;
  className?: string;
}

const collator = new Intl.Collator(undefined, { numeric: true, sensitivity: 'base' });
const track = (w: number | string | undefined) => (w == null ? 'minmax(120px, 1fr)' : typeof w === 'number' ? `${w}px` : w);

/**
 * Virtualised data grid for thousands of rows: sortable, per-column filters, sticky header, row click,
 * keyboard navigation (↑ ↓ PgUp PgDn Home End, Enter = open), CSV export. Mono compact styling.
 */
export function DataTable<T>({
  rows,
  columns: allColumns,
  rowKey,
  label,
  onRowClick,
  activeKey,
  scrollToKey,
  rowTone,
  rowHeight = 36,
  height = 'min(70vh, 720px)',
  filterable = true,
  query,
  initialSort,
  exportName,
  toolbar,
  empty,
  className,
}: DataTableProps<T>) {
  const uid = useId();
  const scrollRef = useRef<HTMLDivElement>(null);
  const [vw, setVw] = useState(() => (typeof window === 'undefined' ? 1440 : window.innerWidth));
  const [sort, setSort] = useState<{ key: string; dir: 'asc' | 'desc' } | null>(initialSort ?? null);
  const [filters, setFilters] = useState<Record<string, string>>({});
  const [scrollTop, setScrollTop] = useState(0);
  const [viewH, setViewH] = useState(600);
  const [cursor, setCursor] = useState(-1);

  useEffect(() => {
    const on = () => setVw(window.innerWidth);
    window.addEventListener('resize', on);
    return () => window.removeEventListener('resize', on);
  }, []);
  const columns = useMemo(() => allColumns.filter((c) => !c.hideBelow || vw >= c.hideBelow), [allColumns, vw]);
  const getVal = useCallback((c: Column<T>, r: T) => (c.value ? c.value(r) : (r as Record<string, unknown>)[c.key] as string | number | null | undefined), []);

  const selectOptions = useMemo(() => {
    const o: Record<string, string[]> = {};
    for (const c of columns) {
      if (c.filter !== 'select') continue;
      const set = new Set<string>();
      for (const r of rows) {
        const v = getVal(c, r);
        if (v != null && v !== '') set.add(String(v));
      }
      o[c.key] = [...set].sort(collator.compare);
    }
    return o;
  }, [columns, rows, getVal]);

  const view = useMemo(() => {
    const q = query?.trim().toLowerCase();
    const active = Object.entries(filters).filter(([, v]) => v.trim() !== '');
    let out = rows.filter((r) => {
      for (const [k, v] of active) {
        const c = columns.find((cc) => cc.key === k);
        if (!c) continue;
        const cell = String(getVal(c, r) ?? '');
        if (c.filter === 'select' ? cell !== v : !cell.toLowerCase().includes(v.toLowerCase())) return false;
      }
      if (q) return columns.some((c) => String(getVal(c, r) ?? '').toLowerCase().includes(q));
      return true;
    });
    if (sort) {
      const c = columns.find((cc) => cc.key === sort.key);
      if (c) {
        const m = sort.dir === 'asc' ? 1 : -1;
        out = [...out].sort((a, b) => {
          const va = getVal(c, a);
          const vb = getVal(c, b);
          if (va == null || va === '') return 1;
          if (vb == null || vb === '') return -1;
          if (typeof va === 'number' && typeof vb === 'number') return (va - vb) * m;
          return collator.compare(String(va), String(vb)) * m;
        });
      }
    }
    return out;
  }, [rows, columns, filters, sort, query, getVal]);

  useEffect(() => {
    const el = scrollRef.current;
    if (!el) return;
    const ro = new ResizeObserver(() => setViewH(el.clientHeight));
    ro.observe(el);
    setViewH(el.clientHeight);
    return () => ro.disconnect();
  }, []);

  const headRef = useRef<HTMLDivElement>(null);
  const headerH = headRef.current?.offsetHeight ?? (filterable ? 84 : 42);
  const scrollToIndex = useCallback(
    (i: number, center = false) => {
      const el = scrollRef.current;
      if (!el || i < 0) return;
      const top = i * rowHeight;
      const visibleH = el.clientHeight - headerH;
      if (center) el.scrollTop = Math.max(0, top - visibleH / 2);
      else if (top < el.scrollTop) el.scrollTop = top;
      else if (top + rowHeight > el.scrollTop + visibleH) el.scrollTop = top + rowHeight - visibleH;
    },
    [rowHeight, headerH],
  );

  useEffect(() => {
    if (!scrollToKey) return;
    const i = view.findIndex((r, idx) => rowKey(r, idx) === scrollToKey);
    if (i < 0) return;
    setCursor(i);
    scrollToIndex(i, true);
    // on first load the box and header are not measured yet: centre again once layout has settled
    const raf = requestAnimationFrame(() => scrollToIndex(i, true));
    const t = setTimeout(() => scrollToIndex(i, true), 150);
    return () => {
      cancelAnimationFrame(raf);
      clearTimeout(t);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [scrollToKey, view.length]);

  const overscan = 8;
  const first = Math.max(0, Math.floor(scrollTop / rowHeight) - overscan);
  const last = Math.min(view.length, Math.ceil((scrollTop + viewH) / rowHeight) + overscan);
  const template = columns.map((c) => track(c.width)).join(' ');
  const minWidth = columns.reduce((sum, c) => {
    if (typeof c.width === 'number') return sum + c.width;
    const m = /minmax\(\s*(\d+)px/.exec(c.width ?? '') ?? /^(\d+)px$/.exec(c.width ?? '');
    return sum + (m ? Number(m[1]) : 120);
  }, 0);

  const onKey = (e: KeyboardEvent<HTMLDivElement>) => {
    if ((e.target as HTMLElement).closest('input,select,button')) return;
    const page = Math.max(1, Math.floor((viewH - headerH) / rowHeight) - 1);
    let n = cursor;
    if (e.key === 'ArrowDown') n = Math.min(view.length - 1, cursor + 1);
    else if (e.key === 'ArrowUp') n = Math.max(0, cursor - 1);
    else if (e.key === 'PageDown') n = Math.min(view.length - 1, cursor + page);
    else if (e.key === 'PageUp') n = Math.max(0, cursor - page);
    else if (e.key === 'Home') n = 0;
    else if (e.key === 'End') n = view.length - 1;
    else if (e.key === 'Enter' && cursor >= 0 && onRowClick) {
      e.preventDefault();
      onRowClick(view[cursor]!);
      return;
    } else return;
    e.preventDefault();
    setCursor(n);
    scrollToIndex(n);
  };

  const toggleSort = (key: string) =>
    setSort((cur) => (!cur || cur.key !== key ? { key, dir: 'asc' } : cur.dir === 'asc' ? { key, dir: 'desc' } : null));

  const exportCsv = () => {
    const header = columns.map((c) => c.headerText ?? (typeof c.header === 'string' ? c.header : c.key));
    const body = view.map((r) => columns.map((c) => {
      const v = getVal(c, r);
      return typeof v === 'boolean' ? (v ? 'yes' : '') : v;
    }));
    downloadText(`${exportName}.csv`, toCsv(header, body));
  };

  const hasFilters = Object.values(filters).some((v) => v.trim() !== '');
  const activeDesc = cursor >= 0 && cursor < view.length ? `${uid}-row-${cursor}` : undefined;

  return (
    <div className={cx(s.wrap, className)}>
      <div className={s.bar}>
        {toolbar}
        <span className={s.count} aria-live="polite">
          {view.length === rows.length ? `${rows.length.toLocaleString()} rows` : `${view.length.toLocaleString()} of ${rows.length.toLocaleString()} rows`}
        </span>
        {hasFilters && (
          <Button size="sm" variant="ghost" icon={<X />} onClick={() => setFilters({})}>Clear filters</Button>
        )}
        {exportName && (
          <Button size="sm" variant="ghost" icon={<Download />} onClick={exportCsv} disabled={view.length === 0}>CSV</Button>
        )}
      </div>
      <div
        ref={scrollRef}
        className={s.scroll}
        style={{ height }}
        tabIndex={0}
        role="grid"
        aria-label={label}
        aria-rowcount={view.length + 1}
        aria-colcount={columns.length}
        aria-activedescendant={activeDesc}
        onScroll={(e) => setScrollTop(Math.max(0, (e.target as HTMLDivElement).scrollTop))}
        onKeyDown={onKey}
        onFocus={() => cursor < 0 && view.length > 0 && setCursor(Math.floor(scrollTop / rowHeight))}
      >
        <div className={s.inner} style={{ minWidth }}>
        <div ref={headRef} className={s.head} role="rowgroup">
          <div className={s.headRow} role="row" aria-rowindex={1} style={{ gridTemplateColumns: template }}>
            {columns.map((c) => {
              const sorted = sort?.key === c.key ? sort.dir : null;
              const canSort = c.sortable !== false;
              return (
                <div key={c.key} role="columnheader" aria-sort={sorted === 'asc' ? 'ascending' : sorted === 'desc' ? 'descending' : 'none'} className={cx(s.th, c.align && s[c.align])}>
                  {canSort ? (
                    <button type="button" className={s.sortBtn} onClick={() => toggleSort(c.key)}>
                      <span className={s.thText}>{c.header}</span>
                      {sorted === 'asc' ? <ArrowUp aria-hidden="true" /> : sorted === 'desc' ? <ArrowDown aria-hidden="true" /> : <ArrowUpDown aria-hidden="true" className={s.idle} />}
                    </button>
                  ) : (
                    <span className={s.thText}>{c.header}</span>
                  )}
                </div>
              );
            })}
          </div>
          {filterable && (
            <div className={s.filterRow} role="row" style={{ gridTemplateColumns: template }}>
              {columns.map((c) => {
                const name = c.headerText ?? (typeof c.header === 'string' ? c.header : c.key);
                return (
                  <div key={c.key} role="gridcell" className={s.fcell}>
                    {c.filter === false ? null : c.filter === 'select' ? (
                      <select
                        className={s.filter}
                        value={filters[c.key] ?? ''}
                        onChange={(e) => setFilters((f) => ({ ...f, [c.key]: e.target.value }))}
                        aria-label={`Filter ${name}`}
                      >
                        <option value="">All</option>
                        {(selectOptions[c.key] ?? []).map((o) => <option key={o} value={o}>{o}</option>)}
                      </select>
                    ) : (
                      <input
                        className={s.filter}
                        value={filters[c.key] ?? ''}
                        placeholder="Filter"
                        onChange={(e) => setFilters((f) => ({ ...f, [c.key]: e.target.value }))}
                        aria-label={`Filter ${name}`}
                      />
                    )}
                  </div>
                );
              })}
            </div>
          )}
        </div>
        <div role="rowgroup" className={s.body} style={{ height: view.length * rowHeight }}>
          {view.slice(first, last).map((r, k) => {
            const i = first + k;
            const key = rowKey(r, i);
            const tone = rowTone?.(r);
            return (
              <div
                key={key}
                id={`${uid}-row-${i}`}
                role="row"
                aria-rowindex={i + 2}
                aria-selected={key === activeKey || undefined}
                className={cx(s.row, i % 2 === 1 && s.odd, key === activeKey && s.activeRow, i === cursor && s.cursor, onRowClick && s.clickable, tone && s[tone])}
                style={{ transform: `translateY(${i * rowHeight}px)`, height: rowHeight, gridTemplateColumns: template }}
                onClick={() => {
                  setCursor(i);
                  onRowClick?.(r);
                }}
              >
                {columns.map((c) => (
                  <div key={c.key} role="gridcell" className={cx(s.td, c.mono && s.mono, c.align && s[c.align])}>
                    {c.render ? c.render(r) : String(getVal(c, r) ?? '')}
                  </div>
                ))}
              </div>
            );
          })}
        </div>
        </div>
        {view.length === 0 && <div className={s.empty}>{empty ?? (hasFilters || query ? 'No rows match the filters.' : 'No rows.')}</div>}
      </div>
    </div>
  );
}
