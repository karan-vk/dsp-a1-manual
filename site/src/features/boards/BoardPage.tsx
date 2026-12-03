import { useCallback, useEffect, useMemo, useState, type FormEvent } from 'react';
import { Link, useNavigate, useParams, useSearchParams } from 'react-router';
import { ChevronLeft, ChevronRight, Columns2, FlipHorizontal2, Layers, Pin, Search, X } from 'lucide-react';
import { pin } from '../../lib/case.ts';
import { links } from '../../lib/links.ts';
import { getPage, manualLabel, useManifest } from '../../lib/pages.ts';
import { boxParam, parseBox } from '../../lib/provenance.ts';
import { boardKey, normRef } from '../../lib/refs.ts';
import { cx, isTypingTarget, useDocumentTitle, useMediaQuery } from '../../lib/utils.ts';
import { Button, Callout, DeepZoom, EmptyState, Explain, Skeleton, SourceChip, Tooltip, type DeepZoomFocus, type DeepZoomOverlay } from '../../ui/index.ts';
import { CapPanel } from './CapPanel.tsx';
import { HAZARD_TEXT, hazardFor } from './bits.tsx';
import { ComponentPanel, BoardLink } from './ComponentPanel.tsx';
import { IdlingPanel, idlingKeys } from './IdlingPanel.tsx';
import {
  CATS, PCB_FIRST, PCB_LAST, PCB_PAGES, SCHEMATIC_BASIS, boardId, entrySource, entryVariants, entryWhere, compCenter, normName, pageComps, schematicFor, useBoardsModel, useParts,
  type BoardSummary, type Cat, type Comp,
} from './model.ts';
import s from './BoardPage.module.css';
import p from './Panels.module.css';

type Layer = 'el' | 'idle';
const csv = (v: string | null) => new Set((v ?? '').split(',').map((x) => x.trim()).filter(Boolean));

export function Component() {
  const { page: pageParam } = useParams();
  const n = Number(pageParam);
  const navigate = useNavigate();
  const manifest = useManifest();
  const model = useBoardsModel();
  const [params, setParams] = useSearchParams();
  const isNarrow = useMediaQuery('(max-width: 1100px)');
  const isWide = useMediaQuery('(min-width: 1700px)');
  const isPhone = useMediaQuery('(max-width: 720px)');

  const refParam = params.get('ref');
  const boardParam = params.get('board');
  const focusParam = parseBox(params.get('focus'));
  const layers = csv(params.get('layers')) as Set<Layer>;
  const types = csv(params.get('types')) as Set<Cat>;
  const mirror = params.get('mirror') === '1';
  const split = params.get('split') === '1';
  const sheetParam = Number(params.get('sheet')) || undefined;

  const setP = useCallback(
    (patch: Record<string, string | null | undefined>) => {
      setParams(
        (prev) => {
          const next = new URLSearchParams(prev);
          for (const [k, v] of Object.entries(patch)) if (v == null || v === '') next.delete(k); else next.set(k, v);
          return next;
        },
        { replace: true },
      );
    },
    [setParams],
  );
  const toggleIn = (key: 'layers' | 'types', set: Set<string>, id: string) => {
    const next = new Set(set);
    if (next.has(id)) next.delete(id); else next.add(id);
    setP({ [key]: [...next].join(',') || null });
  };

  const entry = getPage(manifest, n);
  const pg = model.pages.find((x) => x.pdfPage === n);
  const comps = useMemo(() => pageComps(pg, model.refs), [pg, model.refs]);
  const boardsHere = useMemo(() => model.boards.filter((b) => b.pages.includes(n)), [model.boards, n]);
  const families = useMemo(() => [...new Set(boardsHere.map((b) => b.family))], [boardsHere]);
  const idleSet = useMemo(() => idlingKeys(model), [model]);
  const keyOf = (c: Comp) => `${boardKey(c.board)}:${c.ref ?? ''}`;
  const hasIdle = comps.some((c) => idleSet.has(keyOf(c))) || families.includes('MAIN') || families.includes('VIDEO');
  const { fam, missing: partsMissing } = useParts();

  const boardSel: BoardSummary | undefined = useMemo(() => {
    if (!boardParam) return boardsHere.length === 1 ? boardsHere[0] : undefined;
    const bn = normName(boardParam);
    return boardsHere.find((b) => normName(b.name) === bn) ?? boardsHere.find((b) => b.family === boardKey(boardParam) && boardsHere.filter((x) => x.family === b.family).length === 1);
  }, [boardParam, boardsHere]);

  const selected: Comp | undefined = useMemo(() => {
    if (!refParam) return undefined;
    const r = normRef(refParam);
    const cands = comps.filter((c) => c.ref === r || c.label === refParam);
    if (!boardParam) return cands[0];
    const bn = normName(boardParam);
    return cands.find((c) => normName(c.board) === bn) ?? cands.find((c) => boardKey(c.board) === boardKey(boardParam)) ?? cands[0];
  }, [refParam, boardParam, comps]);
  const selBoard = selected ? model.boards.find((b) => normName(b.name) === normName(selected.board)) : boardSel;

  useDocumentTitle(
    `${selected ? `${selected.board} · ${selected.label}: ` : ''}Circuit board ${entry ? manualLabel(entry.manualPage, n) : `pdf ${n}`}${boardsHere.length ? ` (${boardsHere.map((b) => b.name).join(', ')})` : ''}`,
  );

  // ---- mirror: DeepZoom `flip` mirrors the scan, overlays, focus and minimap itself; coordinates stay unmirrored here.

  // ---- focus
  const [focus, setFocus] = useState<DeepZoomFocus | null>(null);
  const [focusKey, setFocusKey] = useState(0);
  const focusOn = useCallback((f: DeepZoomFocus | null) => {
    setFocus(f);
    setFocusKey((k) => k + 1);
  }, []);
  const compFocus = useCallback(
    (c: Comp): DeepZoomFocus | null => {
      if (c.bbox) return { bbox: c.bbox, pad: Math.max(520, Math.max(c.bbox[2], c.bbox[3])) };
      const at = compCenter(c);
      return at ? { at, size: 1300 } : null;
    },
    [],
  );
  // follow the URL selection (deep links, search, list clicks)
  const selId = selected?.id;
  useEffect(() => {
    if (selected) focusOn(compFocus(selected));
    else if (focusParam) focusOn(focusParam);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selId, n, params.get('focus'), comps.length > 0]);

  const select = useCallback(
    (c: Comp) => {
      setP({ ref: c.ref ?? c.label, board: c.board, focus: null });
      if (c.id === selId) focusOn(compFocus(c));
    },
    [setP, selId, focusOn, compFocus],
  );
  const selectRef = useCallback(
    (ref: string, board?: string) => {
      const r = normRef(ref);
      const fam0 = boardKey(board ?? selected?.board ?? boardParam ?? '');
      const c = comps.find((x) => x.ref === r && (!fam0 || boardKey(x.board) === fam0)) ?? comps.find((x) => x.ref === r);
      if (c) select(c);
      else setP({ ref: r, board: board ?? selected?.board ?? boardParam });
    },
    [comps, select, setP, selected, boardParam],
  );

  // ---- search
  const [q, setQ] = useState('');
  const [hitIdx, setHitIdx] = useState(0);
  const qn = q.trim();
  const exact = useMemo(() => {
    if (!qn) return [];
    const r = normRef(qn);
    return comps.filter((c) => c.ref === r || c.label.toUpperCase() === qn.toUpperCase());
  }, [qn, comps]);
  const prefix = useMemo(() => {
    if (qn.length < 2 || exact.length) return [];
    const r = normRef(qn);
    return comps.filter((c) => (c.ref ?? c.label.toUpperCase()).startsWith(r)).slice(0, 10);
  }, [qn, comps, exact.length]);
  const elsewhere = useMemo(() => {
    if (!qn || exact.length || !model.refs) return [];
    const r = normRef(qn);
    return Object.values(model.refs.refs).filter((e) => e.ref === r);
  }, [qn, exact.length, model.refs]);
  const onSearch = (e: FormEvent) => {
    e.preventDefault();
    if (!exact.length) return;
    const i = selected && exact[hitIdx]?.id === selected.id ? (hitIdx + 1) % exact.length : hitIdx % exact.length;
    setHitIdx(i);
    select(exact[i]!);
  };
  useEffect(() => setHitIdx(0), [qn]);

  // ---- keyboard: [ ] previous / next page
  const go = useCallback(
    (to: number) => {
      if (to < PCB_FIRST || to > PCB_LAST) return;
      const keep = new URLSearchParams();
      for (const k of ['layers', 'types', 'mirror', 'split']) {
        const v = params.get(k);
        if (v) keep.set(k, v);
      }
      const qs = keep.toString();
      navigate(`/boards/${to}${qs ? `?${qs}` : ''}`);
    },
    [navigate, params],
  );
  useEffect(() => {
    const k = (e: KeyboardEvent) => {
      if (isTypingTarget(e.target) || e.metaKey || e.ctrlKey || e.altKey || document.querySelector('dialog[open]')) return;
      if (e.key === '[') go(n - 1);
      else if (e.key === ']') go(n + 1);
    };
    window.addEventListener('keydown', k);
    return () => window.removeEventListener('keydown', k);
  }, [go, n]);

  // ---- overlays
  const layersOn = layers.size > 0;
  const capValue = (c: Comp) => {
    const part = model.refs?.refs[keyOf(c)]?.parts?.[0];
    return part?.value ?? part?.desc;
  };
  const shown = useMemo(() => {
    let list: Comp[];
    if (layersOn) list = comps.filter((c) => (layers.has('el') && c.cat === 'electrolytic') || (layers.has('idle') && idleSet.has(keyOf(c))));
    else if (types.size) list = comps.filter((c) => types.has(c.cat));
    else list = comps;
    if (selected && !list.includes(selected)) list = [...list, selected];
    return list;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [comps, layersOn, params.get('layers'), params.get('types'), selected, idleSet]);

  const overlays: DeepZoomOverlay[] = useMemo(() => {
    const o: DeepZoomOverlay[] = [];
    for (const b of boardsHere)
      for (const v of b.views)
        if (v.pdfPage === n && v.view.bbox)
          o.push({ id: `view:${v.view.id}`, bbox: v.view.bbox, kind: 'region', tone: 'neutral', label: `${v.view.board}${v.view.modelsLabel ? ` · ${v.view.modelsLabel.replace(/^[●•]\s*/, '')}` : ''}`, title: `Board ${v.view.board}` });
    for (const c of shown) {
      const isLayer = layersOn && c.id !== selected?.id;
      const label = layers.has('el') && c.cat === 'electrolytic' ? [c.label, capValue(c)].filter(Boolean).join(' · ') : c.label;
      const title = `${c.board} · ${c.label}${c.what ? `: ${c.what}` : ''}`;
      if (c.bbox && (c.measureFor || c.cat === 'testpoint')) o.push({ id: c.id, bbox: c.bbox, kind: 'region', tone: 'accent', label, title });
      else {
        const at = compCenter(c);
        if (at) o.push({ id: c.id, at: at, kind: 'point', tone: c.id === selected?.id || isLayer || c.cat === 'testpoint' ? 'accent' : 'signal', label, title });
      }
      if (layers.has('idle') && c.measureFor) {
        const m = c.measureFor.measureAcross?.find((x) => x.ref === c.ref);
        (m?.probePoints ?? []).forEach((pp, i) => o.push({ id: `probe:${c.id}:${i}`, at: pp, kind: 'pin', tone: 'accent', title: `Probe point ${i + 1} for ${c.label}` }));
      }
    }
    return o;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [boardsHere, shown, n, layersOn, selected?.id, model.refs]);

  const onOverlayClick = (o: DeepZoomOverlay) => {
    if (o.id.startsWith('view:')) {
      const v = boardsHere.flatMap((b) => b.views).find((x) => `view:${x.view.id}` === o.id);
      if (v) setP({ board: v.view.board, ref: null });
      return;
    }
    const id = o.id.startsWith('probe:') ? o.id.split(':').slice(1, -1).join(':') : o.id;
    const c = comps.find((x) => x.id === id);
    if (c) select(c);
  };
  const activeOverlay = selected?.id ?? (boardSel ? `view:${boardSel.views.find((v) => v.pdfPage === n)?.view.id}` : null);
  const labelsMode = layersOn || shown.length <= 30 ? 'always' : 'active';

  // ---- split view: the matching schematic sheet
  const selEntry = selected?.ref ? model.refs?.refs[keyOf(selected)] : undefined;
  const sheetFor = (b?: BoardSummary) => (b ? schematicFor(b.name)?.pdfPage : undefined);
  const sheetPage = sheetParam ?? selEntry?.sch?.[0]?.pdfPage ?? sheetFor(selBoard) ?? sheetFor(boardsHere[0]);
  const schOverlays: DeepZoomOverlay[] = useMemo(() => {
    if (!split || !sheetPage || !model.refs) return [];
    const o: DeepZoomOverlay[] = [];
    const seen = new Set<string>();
    for (const c of comps) {
      if (!c.ref) continue;
      const k = keyOf(c);
      if (seen.has(k)) continue;
      seen.add(k);
      const loc = model.refs.refs[k]?.sch?.find((l) => l.pdfPage === sheetPage);
      if (!loc) continue;
      const isSel = selected && keyOf(selected) === k;
      if (isSel && loc.bbox) o.push({ id: `sch:${c.id}`, bbox: loc.bbox, kind: 'highlight', label: `${c.label} · selected` });
      else if (loc.at || loc.bbox) o.push({ id: `sch:${c.id}`, at: loc.at, bbox: loc.at ? undefined : loc.bbox, kind: 'point', tone: isSel ? 'accent' : 'signal', label: c.label, title: `${c.board} · ${c.label}` });
    }
    return o;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [split, sheetPage, comps, model.refs, selected?.id]);
  const schLoc = selEntry?.sch?.find((l) => l.pdfPage === sheetPage);
  const schFocus: DeepZoomFocus | null = schLoc ? (schLoc.bbox ? { bbox: schLoc.bbox, pad: 500 } : schLoc.at ? { at: schLoc.at, size: 1400 } : null) : null;

  // ---- side / drawing notes for the board in focus
  const noteBoard = selBoard ?? (boardsHere.length === 1 ? boardsHere[0] : undefined);
  const noteViews = noteBoard?.views.filter((v) => v.pdfPage === n) ?? [];

  const shareUrl = `/boards/${n}?${params.toString()}`;
  const viewerH = isPhone ? '62vh' : split && isNarrow ? '52vh' : 'calc(100vh - 260px)';

  if (!Number.isFinite(n) || n < PCB_FIRST || n > PCB_LAST) {
    return (
      <div className={s.wrap}>
        <EmptyState title={`pdf page ${pageParam ?? ''} is not a circuit-board page`} actions={<Button to="/boards">All circuit boards</Button>}>
          The printed-circuit-board drawings are on pdf pages {PCB_FIRST}–{PCB_LAST}.
        </EmptyState>
      </div>
    );
  }

  const pageBoards = boardsHere.map((b) => b.name);
  const mirrorBtn = (
    <div className={s.tbGroup}>
      <Tooltip content={mirror ? 'Show as printed' : 'Mirror left–right (for the other side of the board)'}>
        <Button size="sm" variant="ghost" iconOnly pressed={mirror} icon={<FlipHorizontal2 />} onClick={() => setP({ mirror: mirror ? null : '1' })}>
          {mirror ? 'Show as printed' : 'Mirror left–right'}
        </Button>
      </Tooltip>
    </div>
  );

  return (
    <div className={s.wrap}>
      <div className={s.bar}>
        <div className={s.titleBlock}>
          <nav aria-label="Breadcrumb" className={s.crumbs}>
            <span>Reference</span>
            <span aria-hidden="true">/</span>
            <Link to="/boards">Circuit boards</Link>
          </nav>
          <h1 className={s.h1}>
            <span className={s.mpBig}>{entry ? manualLabel(entry.manualPage, n) : `pdf ${n}`}</span>
            <span className={s.titleText}>{pageBoards.length ? pageBoards.join(' · ') : 'Printed circuit boards'}</span>
            <span className={s.pdfSmall}>pdf p.{n}</span>
            <SourceChip src={{ pdfPage: n }} what="the original board page" />
          </h1>
        </div>
        <div className={s.pager}>
          <Button size="sm" variant="secondary" iconOnly icon={<ChevronLeft />} disabled={n <= PCB_FIRST} onClick={() => go(n - 1)}>Previous board page ([)</Button>
          <label className={s.pageSel}>
            <span className="visually-hidden">Board page</span>
            <select value={n} onChange={(e) => go(Number(e.target.value))}>
              {PCB_PAGES.map((pp) => {
                const names = model.boards.filter((b) => b.pages.includes(pp)).map((b) => b.name);
                const mp0 = getPage(manifest, pp)?.manualPage;
                return (
                  <option key={pp} value={pp}>
                    {mp0 ? manualLabel(mp0, pp) : `pdf ${pp}`}: {names.length ? names.join(', ') : 'not mapped yet'}
                  </option>
                );
              })}
            </select>
          </label>
          <Button size="sm" variant="secondary" iconOnly icon={<ChevronRight />} disabled={n >= PCB_LAST} onClick={() => go(n + 1)}>Next board page (])</Button>
        </div>
      </div>

      {boardsHere.length > 0 && (
        <div className={s.chips} role="group" aria-label="Boards on this page">
          {boardsHere.map((b) => {
            const on = boardSel?.name === b.name && !selected;
            return (
              <button
                key={b.name}
                type="button"
                className={cx(s.chip, on && s.chipOn)}
                aria-pressed={on}
                onClick={() => {
                  setP({ board: b.name, ref: null, focus: null });
                  const vb = b.views.find((v) => v.pdfPage === n)?.view.bbox;
                  if (vb) focusOn({ bbox: vb, pad: 120 });
                }}
              >
                {b.name}
              </button>
            );
          })}
        </div>
      )}

      <div className={s.toolbar} data-print="hide">
        <form className={s.find} onSubmit={onSearch} role="search">
          <Search size={15} aria-hidden="true" />
          <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Find a part (R333, IC301 …)" aria-label="Find a part on this page" spellCheck={false} />
          {qn && (
            <>
              <span className={s.hitCount} aria-live="polite">{exact.length ? `${(hitIdx % exact.length) + 1} of ${exact.length}` : '0'}</span>
              <button type="button" className={s.clear} onClick={() => setQ('')} aria-label="Clear search"><X size={14} /></button>
            </>
          )}
        </form>
        {isPhone ? (
          <details className={s.phoneTools}>
            <summary>
              Highlight &amp; layers{types.size + layers.size + (mirror ? 1 : 0) + (split ? 1 : 0) ? ` (${types.size + layers.size + (mirror ? 1 : 0) + (split ? 1 : 0)} on)` : ''}
            </summary>
            <div className={s.phoneToolsBody}>
        <div className={s.tGroup} role="group" aria-label="Highlight by type">
          <span className={cx('label', s.tLabel)}>Highlight</span>
          {CATS.map((c) => {
            const count = comps.filter((x) => x.cat === c.id).length;
            const on = types.has(c.id);
            return (
              <button key={c.id} type="button" className={cx(s.toggle, on && s.toggleOn)} aria-pressed={on} disabled={!count && !on} title={c.label} onClick={() => toggleIn('types', types, c.id)}>
                {c.short} <span className={s.count}>{count}</span>
              </button>
            );
          })}
        </div>
        <div className={s.tGroup} role="group" aria-label="Layers">
          <span className={cx('label', s.tLabel)}><Layers size={13} aria-hidden="true" /> Layers</span>
          <button type="button" className={cx(s.toggle, layers.has('el') && s.toggleOn)} aria-pressed={layers.has('el')} onClick={() => toggleIn('layers', layers, 'el')}>
            Electrolytic map
          </button>
          {hasIdle && (
            <button type="button" className={cx(s.toggle, layers.has('idle') && s.toggleOn)} aria-pressed={layers.has('idle')} onClick={() => toggleIn('layers', layers, 'idle')}>
              Idling test points
            </button>
          )}
          <button type="button" className={cx(s.toggle, mirror && s.toggleOn)} aria-pressed={mirror} onClick={() => setP({ mirror: mirror ? null : '1' })}>
            <FlipHorizontal2 size={14} aria-hidden="true" /> Mirror
          </button>
          <button type="button" className={cx(s.toggle, split && s.toggleOn)} aria-pressed={split} onClick={() => setP({ split: split ? null : '1', sheet: null })}>
            <Columns2 size={14} aria-hidden="true" /> Schematic
          </button>
        </div>
            </div>
          </details>
        ) : (
          <>
        <div className={s.tGroup} role="group" aria-label="Highlight by type">
          <span className={cx('label', s.tLabel)}>Highlight</span>
          {CATS.map((c) => {
            const count = comps.filter((x) => x.cat === c.id).length;
            const on = types.has(c.id);
            return (
              <button key={c.id} type="button" className={cx(s.toggle, on && s.toggleOn)} aria-pressed={on} disabled={!count && !on} title={c.label} onClick={() => toggleIn('types', types, c.id)}>
                {c.short} <span className={s.count}>{count}</span>
              </button>
            );
          })}
        </div>
        <div className={s.tGroup} role="group" aria-label="Layers">
          <span className={cx('label', s.tLabel)}><Layers size={13} aria-hidden="true" /> Layers</span>
          <button type="button" className={cx(s.toggle, layers.has('el') && s.toggleOn)} aria-pressed={layers.has('el')} onClick={() => toggleIn('layers', layers, 'el')}>
            Electrolytic map
          </button>
          {hasIdle && (
            <button type="button" className={cx(s.toggle, layers.has('idle') && s.toggleOn)} aria-pressed={layers.has('idle')} onClick={() => toggleIn('layers', layers, 'idle')}>
              Idling test points
            </button>
          )}
          <button type="button" className={cx(s.toggle, mirror && s.toggleOn)} aria-pressed={mirror} onClick={() => setP({ mirror: mirror ? null : '1' })}>
            <FlipHorizontal2 size={14} aria-hidden="true" /> Mirror
          </button>
          <button type="button" className={cx(s.toggle, split && s.toggleOn)} aria-pressed={split} onClick={() => setP({ split: split ? null : '1', sheet: null })}>
            <Columns2 size={14} aria-hidden="true" /> Schematic
          </button>
        </div>
          </>
        )}
      </div>

      {qn && !exact.length && (
        <div className={s.searchNote} role="status">
          {prefix.length > 0 && (
            <span className={s.inline}>
              On this page:{' '}
              {prefix.map((c) => (
                <button key={c.id} type="button" className={p.refBtn} onClick={() => { setQ(c.label); select(c); }}>{c.label}</button>
              ))}
            </span>
          )}
          {elsewhere.map((e) => {
            const loc = e.pcb?.[0];
            return loc ? (
              <Link key={`${e.board}:${e.ref}`} className={p.refLink} to={links.board(loc.pdfPage, { ref: e.ref, board: e.board })}>
                {e.board} · {e.ref} <span className={p.dim}>is on p.{loc.pdfPage}</span>
              </Link>
            ) : (
              <span key={`${e.board}:${e.ref}`} className={s.inline}>
                <span className="mono">{e.board} · {e.ref}</span> is in the parts list but its position on the board has not been mapped yet.{' '}
                <Link to={links.part(e.board, e.ref)}>Parts</Link>
                {e.sch?.[0] && <> · <Link to={links.schematic(e.sch[0].pdfPage, { ref: e.ref, board: e.board })}>Schematic</Link></>}
              </span>
            );
          })}
          {!prefix.length && !elsewhere.length && <span>Nothing called “{qn}” on the boards or in the parts list.</span>}
        </div>
      )}

      {noteViews.length > 0 && noteBoard && (
        <details className={s.sideNote}>
          <summary>
            <span className="label">{noteBoard.name}</span>{' '}
            {noteViews.length > 1
              ? `This page prints ${noteViews.length} drawings of this board. See which side each one shows.`
              : `Drawn from the ${noteViews[0]!.view.side === 'component' ? 'component (parts)' : noteViews[0]!.view.side === 'foil' ? 'foil (solder)' : 'unstated'} side.`}{' '}
            {mirror && <strong className={s.mirrored}>Mirrored</strong>}
          </summary>
          <ul className={s.viewList}>
            {noteViews.map(({ view: v }) => (
              <li key={v.id}>
                <button type="button" className={p.refBtn} onClick={() => v.bbox && focusOn({ bbox: v.bbox, pad: 120 })}>
                  {noteViews.length > 1 ? `Drawing ${v.id.split('-').pop()}` : 'Show drawing'}
                </button>{' '}
                {v.modelsLabel && <span className="mono">{v.modelsLabel} </span>}
                {v.viewNote ?? 'No note on which side this drawing shows.'} <SourceChip kind="derived" basis="Read from the drawing by the extractor (component outlines, pin numbering, page title)." />
                {v.differences?.text && <p className={p.small}>{v.differences.text}</p>}
              </li>
            ))}
          </ul>
          <p className={p.small}>
            The manual titles every board page “PRINTED CIRCUIT BOARD (Foil side)”. Use <strong>Mirror</strong> to flip the drawing left–right so it matches the
            board when you hold it the other way up. <SourceChip src={{ pdfPage: n }} what="page title" />
          </p>
        </details>
      )}

      <div className={cx(s.main, (isNarrow || (split && !isWide)) && s.mainStack)}>
        <div className={cx(s.viewers, split && s.split, split && isNarrow && s.splitStack)}>
          <div className={s.viewerCol}>
            <DeepZoom
              page={n}
              height={viewerH}
              overlays={overlays}
              focus={focus}
              focusKey={focusKey}
              activeId={activeOverlay}
              onOverlayClick={onOverlayClick}
              labels={labelsMode}
              toolbarExtra={mirrorBtn}
              wheelZoom={!isPhone}
              flip={mirror}
              label={`Circuit board page ${entry ? manualLabel(entry.manualPage, n) : n}${mirror ? ', mirrored' : ''}: ${pageBoards.join(', ')}`}
            />
            <div className={s.status}>
              <span>{boardsHere.length ? pageBoards.join(' · ') : 'Board page'} · pdf p.{n}{mirror ? ' · mirrored' : ''}</span>
              <span className={s.legend}>
                <i className={s.dotSel} aria-hidden="true" /> selected
                <i className={s.dotSig} aria-hidden="true" /> part
                <i className={s.boxNeutral} aria-hidden="true" /> board outline
              </span>
            </div>
          </div>
          {split && (
            <div className={s.viewerCol}>
              {sheetPage ? (
                <>
                  <DeepZoom
                    page={sheetPage}
                    height={viewerH}
                    overlays={schOverlays}
                    focus={schFocus}
                    focusKey={selected?.id}
                    activeId={selected ? `sch:${selected.id}` : null}
                    labels="active"
                    wheelZoom={!isPhone}
                    minimap={false}
                    onOverlayClick={(o) => {
                      const c = comps.find((x) => `sch:${x.id}` === o.id);
                      if (c) select(c);
                    }}
                    label={`Schematic sheet pdf ${sheetPage}`}
                  />
                  <div className={s.status}>
                    <span>
                      Schematic pdf p.{sheetPage}
                      {selected?.ref && !schLoc && <> · {selected.label} is not located on this sheet yet</>}
                    </span>
                    <span className={s.inline}>
                      <SourceChip kind="derived" basis={SCHEMATIC_BASIS} confidence="high" />
                      <Link to={links.schematic(sheetPage, selected?.ref ? { ref: selected.ref, board: boardKey(selected.board) } : {})}>Open sheet</Link>
                    </span>
                  </div>
                </>
              ) : (
                <EmptyState compact title="No schematic sheet is known for this board" />
              )}
            </div>
          )}
        </div>

        <aside className={s.rail} aria-label="Details">
          {model.loading && <Skeleton lines={6} label="Loading board data" />}
          {!model.loading && !pg && (
            <EmptyState
              compact
              title="The parts on this page have not been mapped yet"
              missing={[`a pcb-*.json entry for pdfPage ${n}`]}
            >
              The scan is shown in full; search, highlights and the inspector work once the extraction for this page lands.
              {model.covered.has(n) ? ' The extraction file lists this page but has no drawings for it yet.' : ''}
            </EmptyState>
          )}
          {selected && (
            <ComponentPanel
              key={selected.id}
              comp={selected}
              model={model}
              board={selBoard}
              onSelectRef={selectRef}
              onClose={() => setP({ ref: null })}
              shareUrl={shareUrl}
            />
          )}
          {!selected && refParam && !model.loading && pg && (
            <div className={p.panel}>
              <p>
                <span className="mono">{refParam}</span> is not marked on this page.
              </p>
              <Button size="sm" variant="ghost" onClick={() => setP({ ref: null })}>Clear</Button>
            </div>
          )}
          {layers.has('idle') && !model.loading && (
            <IdlingPanel model={model} comps={comps} pdfPage={n} onSelect={select} activeId={selected?.id} shareUrl={shareUrl} />
          )}
          {layers.has('el') && !model.loading && families.length > 0 && (
            <CapPanel families={families} fam={fam} partsMissing={partsMissing} comps={comps} model={model} onSelect={select} activeId={selected?.id} />
          )}
          {!selected && !model.loading && boardsHere.length > 0 && (
            <BoardsHerePanel boards={boardSel ? [boardSel] : boardsHere} model={model} n={n} fam={fam} shareUrl={shareUrl} />
          )}
          {(pg?.waveforms?.length ?? 0) > 0 && (
            <details className={p.panel}>
              <summary className={p.summary}>
                Oscilloscope figures on this page <span className={p.dim}>({pg!.waveforms!.length})</span>
              </summary>
              <ul className={p.compList}>
                {pg!.waveforms!.map((w) => (
                  <li key={w.id}>
                    <button type="button" className={p.compBtn} disabled={!w.figureBbox} onClick={() => w.figureBbox && focusOn({ bbox: w.figureBbox, pad: 120 })}>
                      <span className="mono">{w.id}</span>
                      <span className={p.compWhat}>{[w.where, w.board].filter(Boolean).join(' · ')}</span>
                    </button>
                  </li>
                ))}
              </ul>
            </details>
          )}
          {comps.length > 0 && <CompList comps={comps} types={types} selectedId={selected?.id} onSelect={select} boards={boardsHere} />}
        </aside>
      </div>
    </div>
  );
}

function BoardsHerePanel({ boards, model, n, fam, shareUrl }: { boards: BoardSummary[]; model: ReturnType<typeof useBoardsModel>; n: number; fam: ReturnType<typeof useParts>['fam']; shareUrl: string }) {
  return (
    <section className={p.panel} aria-label="Boards on this page">
      {boards.map((b) => {
        const fn = b.entry?.function;
        const c = b.callout;
        const fp = fam.get(b.family);
        const v = b.views.find((x) => x.pdfPage === n)?.view;
        return (
          <div key={b.name} className={p.block}>
            <div className={p.panelHead}>
              <h2 className={p.h2}>{b.name}</h2>
              <Button
                size="sm"
                variant="ghost"
                iconOnly
                icon={<Pin />}
                onClick={() => pin({ kind: 'region', key: `${n}:${v?.bbox ? boxParam(v.bbox) : b.id}`, label: `Circuit board ${b.name} (pdf p.${n})`, url: shareUrl })}
              >
                Add this board to the case file
              </Button>
            </div>
            {fn?.beginner || fn?.technician ? (
              <Explain beginner={fn.beginner} technician={fn.technician} source={entrySource(b.entry)} reading={false} />
            ) : c?.beginner ? (
              <Explain beginner={c.beginner} technician={c.technician} source={c} reading={false} />
            ) : (
              <p className={p.quiet}>A plain-words description of this board has not been written yet.</p>
            )}
            {hazardFor(b) === 'mains' && (
              <Callout tone="danger" title={HAZARD_TEXT.mains.title}>{HAZARD_TEXT.mains.body}</Callout>
            )}
            <dl className={p.dl}>
              {c?.where ? (
                <>
                  <dt>In the unit</dt>
                  <dd>{c.where} <SourceChip of={c} /></dd>
                </>
              ) : entryWhere(b.entry) ? (
                <>
                  <dt>In the unit</dt>
                  <dd>{entryWhere(b.entry)!.text} <SourceChip of={entryWhere(b.entry)!.src} /></dd>
                </>
              ) : null}
              {entryVariants(b.entry) && (
                <>
                  <dt>Variants</dt>
                  <dd>{entryVariants(b.entry)}</dd>
                </>
              )}
              {b.connections.length > 0 && (
                <>
                  <dt>Connects to</dt>
                  <dd className={p.connList}>
                    {[...new Set(b.connections.map((x) => x.otherBoard).filter(Boolean))].map((ob) => (
                      <BoardLink key={ob} model={model} name={ob!} />
                    ))}
                  </dd>
                </>
              )}
              {fp && (
                <>
                  <dt>Parts</dt>
                  <dd>
                    <span className="mono">{fp.total}</span> in the {b.family} parts list (all {b.family} boards together) · <span className="mono">{b.located}</span> marked on its drawing{b.views.length > 1 ? 's' : ''}
                  </dd>
                </>
              )}
            </dl>
            <div className={p.actionsRow}>
              <Button size="sm" variant="ghost" to={`/boards#${boardId(b.name)}`}>Board summary</Button>
              {b.sheet && <Button size="sm" variant="ghost" to={links.schematic(b.sheet.pdfPage, { board: b.family })}>Schematic {b.sheet.title}</Button>}
            </div>
          </div>
        );
      })}
    </section>
  );
}

function CompList({ comps, types, selectedId, onSelect, boards }: { comps: Comp[]; types: Set<Cat>; selectedId?: string; onSelect: (c: Comp) => void; boards: BoardSummary[] }) {
  const list = types.size ? comps.filter((c) => types.has(c.cat)) : comps;
  const byBoard = new Map<string, Comp[]>();
  for (const c of list) {
    const k = c.board;
    if (!byBoard.has(k)) byBoard.set(k, []);
    byBoard.get(k)!.push(c);
  }
  const order = boards.map((b) => b.name);
  const keys = [...byBoard.keys()].sort((a, b) => (order.indexOf(a) + 1 || 99) - (order.indexOf(b) + 1 || 99));
  return (
    <details className={p.panel} open={list.length <= 40}>
      <summary className={p.summary}>
        Everything marked on this page <span className={p.dim}>({list.length}{types.size ? ' highlighted' : ''})</span>
      </summary>
      {keys.map((k) => (
        <div key={k} className={p.block}>
          <h3 className={p.h3}>{k}</h3>
          <ul className={p.compList}>
            {byBoard
              .get(k)!
              .sort((a, b) => a.label.localeCompare(b.label, undefined, { numeric: true }))
              .map((c) => (
                <li key={c.id}>
                  <button type="button" className={cx(p.compBtn, c.id === selectedId && p.compBtnOn)} aria-pressed={c.id === selectedId} onClick={() => onSelect(c)}>
                    <span className="mono">{c.label}</span>
                    <span className={p.compWhat}>{c.what ?? c.partDesc ?? ''}</span>
                  </button>
                </li>
              ))}
          </ul>
        </div>
      ))}
    </details>
  );
}
