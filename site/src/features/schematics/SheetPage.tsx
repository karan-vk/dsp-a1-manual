/* /schematics/:sheet: the original scan with a live overlay: parts, blocks, signals, printed voltages, checks. */
import { useCallback, useEffect, useMemo, useRef, useState, type KeyboardEvent as RKeyboardEvent } from 'react';
import { Link, useNavigate, useParams, useSearchParams } from 'react-router';
import { ChevronDown, ChevronLeft, ChevronRight, ChevronUp, CircuitBoard, Link2, Pin, Search, X } from 'lucide-react';
import { pin, useCase } from '../../lib/case.ts';
import { links, slug } from '../../lib/links.ts';
import { getPage, manualLabel, useManifest } from '../../lib/pages.ts';
import { boxAround, boxParam, padBox, parseBox } from '../../lib/provenance.ts';
import { boardKey, normRef } from '../../lib/refs.ts';
import type { Bbox, Point } from '../../lib/types.ts';
import { cx, isTypingTarget, useDocumentTitle, useMediaQuery } from '../../lib/utils.ts';
import { Button, Callout, DeepZoom, EmptyState, Tabs, type DeepZoomFocus, type DeepZoomOverlay } from '../../ui/index.ts';
import { BoardPane } from './BoardPane.tsx';
import { hintFor, SHEET_HINTS } from './catalog.ts';
import { ExplorerContext, type Explorer } from './context.ts';
import { buildSheet, kindFromRef, normNet, posOf, regionAtPoint, type FlagHit, type SchComponent, type SchRegion, type SchVoltage } from './model.ts';
import { BlocksList, CompInspector, FlagPanel, NetPanel, NotesList, Overview, PartsList, RegionPanel, SignalsList, VoltPanel, VoltsList } from './Panels.tsx';
import { useRefs, useSheet, useSheetIndex } from './sheets.ts';
import { LAYERS, layersParam, parseLayers, useLayers } from './store.ts';
import s from './Sheet.module.css';

type Sel = { t: 'comp'; id: string } | { t: 'region'; id: string } | { t: 'volt'; id: string } | { t: 'flag'; id: string } | null;
type Hit =
  | { t: 'comp'; c: SchComponent }
  | { t: 'region'; r: SchRegion }
  | { t: 'volt'; v: SchVoltage }
  | { t: 'net'; name: string; at: Point }
  | { t: 'flag'; f: FlagHit };

const inBox = (p: Point, b: Bbox, pad = 0) => p[0] >= b[0] - pad && p[0] <= b[0] + b[2] + pad && p[1] >= b[1] - pad && p[1] <= b[1] + b[3] + pad;
const compBox = (c: SchComponent): Bbox | undefined => c.bbox ?? (c.at ? boxAround(c.at, 110) : undefined);
const compFocus = (c: SchComponent): DeepZoomFocus | null => (c.bbox ? { bbox: c.bbox, pad: Math.max(c.bbox[2], c.bbox[3]) * 0.6 + 120 } : c.at ? { at: c.at, size: 700 } : null);
const union = (boxes: Bbox[]): Bbox | undefined => {
  if (!boxes.length) return undefined;
  const x0 = Math.min(...boxes.map((b) => b[0]));
  const y0 = Math.min(...boxes.map((b) => b[1]));
  const x1 = Math.max(...boxes.map((b) => b[0] + b[2]));
  const y1 = Math.max(...boxes.map((b) => b[1] + b[3]));
  return [x0, y0, x1 - x0, y1 - y0];
};
const PANEL_TABS = ['selected', 'blocks', 'parts', 'signals', 'volts', 'notes'] as const;
type PanelTab = (typeof PANEL_TABS)[number];

export function Component() {
  const { sheet } = useParams();
  const pdf = Number(sheet);
  const manifest = useManifest();
  const navigate = useNavigate();
  const entry = getPage(manifest, pdf);
  const valid = Number.isInteger(pdf) && (entry ? entry.section === 'schematic' : manifest ? false : pdf >= 54 && pdf <= 61);
  const { model: loaded, loading } = useSheet(valid ? pdf : null);
  const refs = useRefs();
  const index = useSheetIndex();
  const hint = hintFor(pdf);
  const missing = valid && !loading && !loaded;
  const wide = useMediaQuery('(min-width: 1100px)');
  const sideBySide = useMediaQuery('(min-width: 1500px)');

  const model = useMemo(
    () => loaded ?? buildSheet({ sheet: { pdfPage: pdf, title: 'Being transcribed', boards: hint ? [hint.name] : [] } }, pdf),
    [loaded, pdf, hint],
  );

  // parts: the sheet's own list + anything the designator index places on this page (later locator passes)
  const comps = useMemo(() => {
    const list = [...model.components];
    if (refs) {
      const have = new Set(list.map((c) => c.id));
      for (const e of Object.values(refs.refs)) {
        for (const loc of e.sch ?? []) {
          if (loc.pdfPage !== pdf) continue;
          const id = `${e.board}:${e.ref}`;
          if (have.has(id)) continue;
          have.add(id);
          const at = loc.at;
          list.push({
            id, ref: e.ref, board: loc.board ?? e.boardName ?? e.board, kind: kindFromRef(e.ref), role: e.role, at, bbox: loc.bbox,
            region: regionAtPoint(model.regions, at ?? (loc.bbox ? [loc.bbox[0] + loc.bbox[2] / 2, loc.bbox[1] + loc.bbox[3] / 2] : undefined))?.id,
            pins: [], terminals: [], facts: [], notes: [], flags: [], thin: true,
            src: { pdfPage: pdf, bbox: loc.bbox ?? (at ? boxAround(at, 160) : undefined) },
          });
        }
      }
    }
    return list;
  }, [model, refs, pdf]);
  const compById = useMemo(() => new Map(comps.map((c) => [c.id, c])), [comps]);
  const compByRef = useMemo(() => {
    const m = new Map<string, SchComponent>();
    for (const c of comps) if (!m.has(c.ref) || (m.get(c.ref)!.thin && !c.thin)) m.set(c.ref, c);
    return m;
  }, [comps]);
  const regionById = useMemo(() => new Map(model.regions.map((r) => [r.id, r])), [model]);
  const voltById = useMemo(() => new Map(model.voltages.map((v) => [v.id, v])), [model]);
  const flagById = useMemo(() => new Map(model.flags.map((f) => [f.id, f])), [model]);
  const netNames = useMemo(() => new Set(model.nets.map((n) => n.name)), [model]);
  const netPins = useMemo(
    () => model.nets.flatMap((n) => n.hits.filter((h) => (h.kind === 'connector-pin' || h.kind === 'label' || h.kind === 'cpu-pin') && h.at).map((h) => ({ name: n.name, at: h.at! }))),
    [model],
  );

  // ---------------------------------------------------------------- state (+ URL)
  const [params, setParams] = useSearchParams();
  const layers = useLayers((st) => st.layers);
  const toggleLayer = useLayers((st) => st.toggle);
  const setLayers = useLayers((st) => st.set);
  const [sel, setSel] = useState<Sel>(null);
  const [net, setNet] = useState<string | null>(null);
  const [pathId, setPathId] = useState<string | null>(null);
  const [tab, setTab] = useState<PanelTab>('selected');
  const [focus, setFocus] = useState<DeepZoomFocus | null>(null);
  const [focusKey, setFocusKey] = useState(0);
  const [hover, setHover] = useState<Hit | null>(null);
  const [visible, setVisible] = useState<Bbox | null>(null);
  const [split, setSplit] = useState(false);
  const [revealBoard, setRevealBoard] = useState(0);
  const [linkBox, setLinkBox] = useState<Bbox | undefined>(undefined);
  const [copied, setCopied] = useState(false);
  const panelRef = useRef<HTMLElement>(null);
  const lastWritten = useRef<string | null>(null);

  const go = useCallback((f: DeepZoomFocus | null) => {
    setFocus(f);
    setFocusKey((k) => k + 1);
  }, []);

  const writeUrl = useCallback(
    (patch: Record<string, string | null>) => {
      const next = new URLSearchParams(params);
      for (const [k, v] of Object.entries(patch)) {
        if (v == null || v === '') next.delete(k);
        else next.set(k, v);
      }
      lastWritten.current = next.toString();
      setParams(next, { replace: true });
    },
    [params, setParams],
  );

  const selectComp = useCallback(
    (c: SchComponent, zoom = false) => {
      setSel({ t: 'comp', id: c.id });
      setTab('selected');
      writeUrl({ ref: c.ref, board: boardKey(c.board), region: null, focus: null, box: null });
      setLinkBox(undefined);
      if (zoom) go(compFocus(c));
    },
    [writeUrl, go],
  );
  const selectRegion = useCallback(
    (id: string, zoom = false) => {
      const r = regionById.get(id);
      if (!r) return;
      setSel({ t: 'region', id });
      setTab('selected');
      writeUrl({ region: id, ref: null, board: null, focus: null, box: null });
      setLinkBox(undefined);
      if (zoom) go({ bbox: r.bbox, pad: 80 });
    },
    [regionById, writeUrl, go],
  );
  const selectNet = useCallback(
    (name: string | null, zoom = false) => {
      setNet(name);
      writeUrl({ net: name });
      if (name) {
        setTab('signals');
        if (!layers.nets) setLayers({ nets: true });
        if (zoom) {
          const n = model.nets.find((x) => x.name === name);
          const boxes = (n?.hits ?? []).flatMap((h) => (h.at ? [boxAround(h.at, 160)] : h.bbox ? [h.bbox] : []));
          const u = union(boxes);
          if (u) go({ bbox: u, pad: 160 });
        }
      }
    },
    [writeUrl, go, model, layers.nets, setLayers],
  );
  const selectVolt = useCallback(
    (v: SchVoltage) => {
      setSel({ t: 'volt', id: v.id });
      setTab('selected');
      if (!layers.volts) setLayers({ volts: true });
      if (v.at) go({ at: v.at, size: 600 });
    },
    [go, layers.volts, setLayers],
  );
  const clear = useCallback(() => {
    setSel(null);
    setNet(null);
    setLinkBox(undefined);
    writeUrl({ ref: null, board: null, region: null, net: null, focus: null, box: null });
  }, [writeUrl]);

  // read the URL (deep links) whenever it changes from outside
  const paramStr = params.toString();
  useEffect(() => {
    if (loading) return;
    if (lastWritten.current === paramStr) return;
    lastWritten.current = paramStr;
    const ref = params.get('ref');
    const board = params.get('board');
    const region = params.get('region');
    const netP = params.get('net');
    const box = parseBox(params.get('focus') ?? params.get('box'));
    const lp = parseLayers(params.get('layers'));
    if (lp) setLayers(lp);
    setSplit(params.get('split') === '1');
    setPathId(params.get('path'));
    setNet(netP ? normNet(netP) : null);
    let f: DeepZoomFocus | null = null;
    let nextSel: Sel = null;
    if (ref) {
      const n = normRef(ref);
      const c = (board ? comps.find((x) => x.ref === n && boardKey(x.board) === boardKey(board)) : undefined) ?? compByRef.get(n);
      if (c) {
        nextSel = { t: 'comp', id: c.id };
        f = compFocus(c);
      }
    }
    if (!nextSel && region && regionById.get(region)) {
      nextSel = { t: 'region', id: region };
      f = { bbox: regionById.get(region)!.bbox, pad: 80 };
    }
    if (box) {
      const r = model.regions.find((x) => x.bbox.every((v, i) => Math.abs(v - box[i]!) < 2));
      if (r && !nextSel) {
        nextSel = { t: 'region', id: r.id };
        setLinkBox(undefined);
      } else setLinkBox(box);
      f ??= { bbox: box };
    } else setLinkBox(undefined);
    if (netP) {
      const n = model.nets.find((x) => x.name === normNet(netP));
      if (n) {
        if (!layers.nets) setLayers({ nets: true });
        const u = union(n.hits.flatMap((h) => (h.at ? [boxAround(h.at, 160)] : h.bbox ? [h.bbox] : [])));
        if (u) f = { bbox: u, pad: 160 };
      }
    }
    setSel(nextSel);
    setTab(netP && !nextSel ? 'signals' : 'selected');
    if (f) go(f);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [paramStr, loading, model, comps]);

  // ---------------------------------------------------------------- measurements → voltage tones
  const kase = useCase();
  const voltNode = useCallback(
    (v: SchVoltage) => {
      const m = /^(\S+) pin (\S+)/.exec(v.where);
      const c = v.ref ? compByRef.get(v.ref) : undefined;
      if (m && c && m[1] === v.ref) return `${boardKey(c.board)}:${c.ref}:pin${m[2]}`;
      return `sch${pdf}:${slug(v.where) || v.id}`;
    },
    [compByRef, pdf],
  );
  const measured = useMemo(() => {
    const out = new Map<string, string>();
    for (const m of kase?.measurements ?? []) out.set(m.node, m.status);
    return out;
  }, [kase]);

  // ---------------------------------------------------------------- overlays
  const zoomedIn = visible ? visible[2] < (model.size?.[0] ?? entry?.width ?? 8000) * 0.4 : false;
  const overlays = useMemo(() => {
    const ov: DeepZoomOverlay[] = [];
    const vis = visible ? padBox(visible, visible[2] * 0.1) : null;
    const seen = (p: Point | undefined) => !p || !vis || inBox(p, vis);
    if (layers.blocks) for (const r of model.regions) ov.push({ id: `r:${r.id}`, bbox: r.bbox, kind: 'region', tone: 'signal', label: r.name });
    const path = pathId ? model.signalPaths.find((p) => p.id === pathId) : undefined;
    if (path) {
      path.steps.forEach((st, i) => {
        const r = regionById.get(st.region);
        if (!r) return;
        if (!layers.blocks) ov.push({ id: `ps:${i}`, bbox: r.bbox, kind: 'region', tone: 'signal', label: r.name });
        ov.push({ id: `s:${i}`, at: [r.bbox[0] + 40, r.bbox[1] + 40], kind: 'point', tone: 'signal', label: `${i + 1} ${r.name}` });
      });
    }
    if (layers.parts) {
      for (const c of comps) {
        const p = posOf(c);
        if (!p || !seen(p)) continue;
        if (c.kind === 'passive' && !zoomedIn) continue;
        const big = c.bbox && Math.max(c.bbox[2], c.bbox[3]) > 70;
        ov.push(big ? { id: `c:${c.id}`, bbox: c.bbox, kind: 'region', tone: 'neutral', label: c.ref } : { id: `c:${c.id}`, at: p, kind: 'point', tone: c.kind === 'trimmer' ? 'accent' : 'neutral', label: c.ref });
      }
    }
    if (layers.volts) {
      for (const v of model.voltages) {
        if (!v.at || !seen(v.at)) continue;
        const st = measured.get(voltNode(v));
        ov.push({ id: `v:${v.id}`, at: v.at, kind: 'point', tone: st === 'ok' ? 'ok' : st === 'low' || st === 'high' ? 'danger' : 'signal', label: `${v.value} ${v.unit}${st && st !== 'unknown' ? ` · you: ${st === 'ok' ? 'in range' : st}` : ''}` });
      }
    }
    if (layers.nets && (zoomedIn || netPins.length < 120)) {
      netPins.forEach((h, i) => {
        if (seen(h.at)) ov.push({ id: `p:${i}`, at: h.at, kind: 'point', tone: 'signal', label: h.name });
      });
    }
    if (layers.flags) for (const f of model.flags) {
      const p = f.at ?? (f.bbox ? posOf({ bbox: f.bbox }) : undefined);
      if (p) ov.push({ id: `f:${f.id}`, at: p, kind: 'pin', tone: 'accent', label: 'check' });
    }
    if (net) {
      const n = model.nets.find((x) => x.name === net);
      n?.hits.forEach((h, i) => {
        if (h.at) ov.push({ id: `n:${i}`, bbox: [h.at[0] - 55, h.at[1] - 30, 110, 60], kind: 'highlight', label: net });
        else if (h.bbox && h.kind === 'region') ov.push({ id: `n:${i}`, bbox: h.bbox, kind: 'region', tone: 'accent', label: `${net} · ${h.text}` });
      });
    }
    if (linkBox) ov.push({ id: 'link', bbox: linkBox, kind: 'highlight', label: 'linked area' });
    if (sel?.t === 'comp') {
      const c = compById.get(sel.id);
      const b = c && compBox(c);
      if (c && b) ov.push({ id: 'sel', bbox: b, kind: 'highlight', label: `${c.ref} · selected` });
    } else if (sel?.t === 'region') {
      const r = regionById.get(sel.id);
      if (r) ov.push({ id: 'sel', bbox: r.bbox, kind: 'region', tone: 'accent', label: r.name });
    } else if (sel?.t === 'volt') {
      const v = voltById.get(sel.id);
      if (v?.at) ov.push({ id: 'sel', bbox: boxAround(v.at, 90), kind: 'highlight', label: `${v.value} ${v.unit}` });
    } else if (sel?.t === 'flag') {
      const f = flagById.get(sel.id);
      const b = f?.bbox ?? (f?.at ? boxAround(f.at, 160) : undefined);
      if (b) ov.push({ id: 'sel', bbox: b, kind: 'highlight', label: 'check' });
    }
    if (hover) {
      if (hover.t === 'comp') {
        const b = compBox(hover.c);
        if (b) ov.push({ id: 'hov', bbox: b, kind: 'region', tone: 'accent', label: `${hover.c.ref}${hover.c.type ? ` · ${hover.c.type}` : ''}` });
      } else if (hover.t === 'region') ov.push({ id: 'hov', bbox: hover.r.bbox, kind: 'region', tone: 'signal', label: hover.r.name });
      else if (hover.t === 'volt' && hover.v.at) ov.push({ id: 'hov', at: hover.v.at, kind: 'point', tone: 'signal', label: `${hover.v.value} ${hover.v.unit} · ${hover.v.where}` });
      else if (hover.t === 'net') ov.push({ id: 'hov', at: hover.at, kind: 'point', tone: 'accent', label: hover.name });
      else if (hover.t === 'flag') ov.push({ id: 'hov', at: hover.f.at ?? posOf({ bbox: hover.f.bbox }), kind: 'pin', tone: 'accent', label: `check: ${hover.f.where}` });
    }
    return ov;
  }, [layers, model, comps, compById, regionById, voltById, flagById, netPins, pathId, sel, net, hover, linkBox, visible, zoomedIn, measured, voltNode]);

  // ---------------------------------------------------------------- tap / hover on the scan
  // DeepZoom `panOverOverlays` hit-tests the drawn overlays (a drag still pans); map an overlay back to what it shows.
  const overlayHit = useCallback(
    (o: DeepZoomOverlay | null): Hit | null => {
      if (!o) return null;
      const [kind, ...rest] = o.id.split(':');
      const key = rest.join(':');
      if (kind === 'c') { const c = compById.get(key); return c ? { t: 'comp', c } : null; }
      if (kind === 'r') { const r = regionById.get(key); return r ? { t: 'region', r } : null; }
      if (kind === 'v') { const v = voltById.get(key); return v ? { t: 'volt', v } : null; }
      if (kind === 'f') { const f = flagById.get(key); return f ? { t: 'flag', f } : null; }
      if (kind === 'p') { const h = netPins[Number(key)]; return h ? { t: 'net', name: h.name, at: h.at } : null; }
      if (kind === 's' || kind === 'ps') {
        const path = pathId ? model.signalPaths.find((x) => x.id === pathId) : undefined;
        const r = path ? regionById.get(path.steps[Number(key)]?.region ?? '') : undefined;
        return r ? { t: 'region', r } : null;
      }
      if (kind === 'hov') return hoverRef.current;
      return null; // 'sel', 'link', net highlights: nothing new to select
    },
    [compById, regionById, voltById, flagById, netPins, pathId, model.signalPaths],
  );

  const onHit = useCallback(
    (h: Hit | null) => {
      if (!h) {
        setSel(null);
        writeUrl({ ref: null, board: null, region: null });
        return;
      }
      if (h.t === 'comp') selectComp(h.c);
      else if (h.t === 'region') selectRegion(h.r.id);
      else if (h.t === 'volt') selectVolt(h.v);
      else if (h.t === 'net') selectNet(net === h.name ? null : h.name);
      else if (h.t === 'flag') {
        setSel({ t: 'flag', id: h.f.id });
        setTab('selected');
      }
    },
    [selectComp, selectRegion, selectVolt, selectNet, net, writeUrl],
  );

  const hoverRef = useRef<Hit | null>(null);
  hoverRef.current = hover;
  const onOverlayClick = useCallback((o: DeepZoomOverlay) => {
    const h = overlayHit(o);
    if (h) onHit(h);
  }, [overlayHit, onHit]);
  const onOverlayHover = useCallback((o: DeepZoomOverlay | null) => {
    if (o?.id === 'hov') return; // the hover outline itself
    setHover(overlayHit(o));
  }, [overlayHit]);

  // ---------------------------------------------------------------- keyboard
  const prev = SHEET_HINTS.filter((h) => h.pdf < pdf).at(-1)?.pdf;
  const next = SHEET_HINTS.find((h) => h.pdf > pdf)?.pdf;
  useEffect(() => {
    const k = (e: KeyboardEvent) => {
      if (isTypingTarget(e.target) || e.metaKey || e.ctrlKey || e.altKey || document.querySelector('dialog[open]')) return;
      if (e.key === 'Escape' && (sel || net || linkBox)) clear();
      else if (e.key === '[' && prev) navigate(`/schematics/${prev}`);
      else if (e.key === ']' && next) navigate(`/schematics/${next}`);
    };
    window.addEventListener('keydown', k);
    return () => window.removeEventListener('keydown', k);
  }, [sel, net, linkBox, clear, prev, next, navigate]);

  // ---------------------------------------------------------------- search
  const [q, setQ] = useState('');
  const [qi, setQi] = useState(0);
  const [qOpen, setQOpen] = useState(false);
  const matches = useMemo(() => {
    const t = q.trim();
    if (!t) return [] as { key: string; label: string; sub: string; run: () => void }[];
    const up = t.toUpperCase();
    const low = t.toLowerCase();
    const cs = comps
      .filter((c) => c.ref.startsWith(normRef(t)) && posOf(c))
      .sort((a, b) => (a.ref === normRef(t) ? -1 : b.ref === normRef(t) ? 1 : a.ref.localeCompare(b.ref, 'en', { numeric: true })))
      .slice(0, 30)
      .map((c) => ({ key: `c:${c.id}`, label: c.ref, sub: `${c.type ?? ''} ${c.role ?? ''}`.trim() || c.kind, run: () => selectComp(c, true) }));
    const ns = model.nets
      .filter((n) => n.name === up || (up.length >= 2 && n.name.startsWith(up)))
      .slice(0, 10)
      .map((n) => ({ key: `n:${n.name}`, label: n.name, sub: `signal · ${n.hits.length} places`, run: () => selectNet(n.name, true) }));
    const rs = low.length >= 3
      ? model.regions.filter((r) => r.name.toLowerCase().includes(low) || (r.printedLabel ?? '').toLowerCase().includes(low)).slice(0, 10)
        .map((r) => ({ key: `r:${r.id}`, label: r.name, sub: 'block', run: () => selectRegion(r.id, true) }))
      : [];
    return [...cs, ...ns, ...rs];
  }, [q, comps, model, selectComp, selectNet, selectRegion]);
  useEffect(() => setQi(0), [q]);
  const runMatch = (i: number) => {
    const m = matches[(i + matches.length) % matches.length];
    if (!m) return;
    setQi((i + matches.length) % matches.length);
    m.run();
  };
  const onSearchKey = (e: RKeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      runMatch(e.shiftKey ? qi - 1 : qi);
      setQOpen(false);
    } else if (e.key === 'ArrowDown') {
      e.preventDefault();
      setQOpen(true);
      setQi((i) => Math.min(matches.length - 1, i + 1));
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      setQi((i) => Math.max(0, i - 1));
    } else if (e.key === 'Escape') {
      setQOpen(false);
    }
  };

  // ---------------------------------------------------------------- explorer context
  const selComp = sel?.t === 'comp' ? compById.get(sel.id) ?? null : null;
  const showBoard = useCallback(
    (ref?: string) => {
      setSplit(true);
      setRevealBoard((n) => n + 1);
      writeUrl({ split: '1' });
      if (ref) {
        const c = compByRef.get(ref);
        if (c) {
          setSel({ t: 'comp', id: c.id });
          writeUrl({ split: '1', ref: c.ref, board: boardKey(c.board), region: null });
        }
      }
    },
    [compByRef, writeUrl],
  );
  const linkFor = useCallback(
    (p: { ref?: string; board?: string; region?: string; net?: string }) => {
      const u = new URLSearchParams();
      for (const [k, v] of Object.entries(p)) if (v) u.set(k, v);
      const str = u.toString();
      return `/schematics/${pdf}${str ? `?${str}` : ''}`;
    },
    [pdf],
  );
  const explorer: Explorer = {
    pdf, model, comps, compByRef, regionById, netNames, refs, index, manifest, activeNet: net, pathId,
    selectComp, selectRef: (r) => { const c = compByRef.get(normRef(r)); if (c) selectComp(c, true); },
    selectRegion, selectVolt, selectNet,
    setPath: (id) => { setPathId(id); writeUrl({ path: id }); if (id) { const p = model.signalPaths.find((x) => x.id === id); const u = union((p?.steps ?? []).flatMap((st) => { const r = regionById.get(st.region); return r ? [r.bbox] : []; })); if (u) go({ bbox: u, pad: 120 }); } },
    focusAt: (b) => go({ bbox: b }),
    showBoard, voltNode, link: linkFor,
  };

  const copyLink = () => {
    const u = new URLSearchParams(params);
    if (visible) u.set('box', boxParam(visible));
    u.set('layers', layersParam(layers));
    if (split) u.set('split', '1');
    const href = `${location.origin}${location.pathname}?${u.toString()}`;
    void navigator.clipboard?.writeText(href).then(() => {
      setCopied(true);
      setTimeout(() => setCopied(false), 1600);
    });
  };
  const pinView = () => {
    if (!visible) return;
    pin({ kind: 'page', key: `${pdf}:${boxParam(visible)}`, label: `Schematic ${model.short}: view`, url: `/schematics/${pdf}?box=${boxParam(visible)}` });
  };

  useDocumentTitle(valid ? `Schematic ${model.short}` : 'Schematics');

  // ---------------------------------------------------------------- render
  if (manifest && !valid) {
    return (
      <div className={s.page}>
        <EmptyState title={`There is no schematic on pdf page ${sheet}`} actions={<><Button to="/schematics">All sheets</Button><Button variant="ghost" to={links.original(Number.isFinite(pdf) ? pdf : undefined)}>Original manual</Button></>}>
          The schematic sheets are pdf pages 54 to 61.
        </EmptyState>
      </div>
    );
  }

  const hazard = model.boards.some((b) => /MAIN|VIDEO/.test(boardKey(b))) || model.regions.some((r) => r.category === 'power-amp' || r.supplies.some((x) => /^[+\-±]B\d?$/.test(x)));
  const viewerH = wide ? 'max(460px, calc(100dvh - var(--topbar-h) - 190px))' : 'max(320px, min(60dvh, 560px))';
  const splitH = wide && sideBySide ? viewerH : wide ? 'max(300px, calc((100dvh - var(--topbar-h) - 250px) / 2))' : 'max(280px, 44dvh)';
  const selRegion = sel?.t === 'region' ? regionById.get(sel.id) : undefined;
  const selVolt = sel?.t === 'volt' ? voltById.get(sel.id) : undefined;
  const selFlag = sel?.t === 'flag' ? flagById.get(sel.id) : undefined;
  const peek = !wide && (selComp || selRegion || selVolt);

  const panelContent: Record<PanelTab, React.ReactNode> = {
    selected: selComp ? <CompInspector c={selComp} /> : selRegion ? <RegionPanel r={selRegion} /> : selVolt ? <VoltPanel v={selVolt} /> : selFlag ? <FlagPanel f={selFlag} /> : net ? <NetPanel name={net} /> : <Overview missing={missing} />,
    blocks: <BlocksList selected={selRegion?.id ?? null} />,
    parts: <PartsList selected={selComp?.id ?? null} />,
    signals: <SignalsList />,
    volts: <VoltsList />,
    notes: <NotesList />,
  };

  return (
    <ExplorerContext.Provider value={explorer}>
      <div className={s.page}>
        <header className={s.bar}>
          <div className={s.titleBlock}>
            <nav aria-label="Breadcrumb" className={s.crumbs}>
              <span>Reference</span>
              <span aria-hidden="true">/</span>
              <Link to="/schematics">Schematics</Link>
            </nav>
            <h1 className={s.h1}>
              <span>{model.short}</span>
              <span className={s.sub}>{loaded ? model.title : missing ? 'being transcribed' : ''}</span>
              <span className={s.pdfSmall}>{entry ? `${manualLabel(entry.manualPage, pdf)} · ` : ''}pdf {pdf}</span>
            </h1>
          </div>
          <nav className={s.sheetNav} aria-label="Schematic sheets">
            <Button variant="secondary" iconOnly icon={<ChevronLeft />} to={prev ? `/schematics/${prev}` : undefined} disabled={!prev} title="Previous sheet ([)">Previous sheet</Button>
            <label className={s.sheetPick}>
              <span className="visually-hidden">Sheet</span>
              <select value={pdf} onChange={(e) => navigate(`/schematics/${e.target.value}`)}>
                {SHEET_HINTS.map((h) => {
                  const sum = index?.find((x) => x.pdfPage === h.pdf);
                  return <option key={h.pdf} value={h.pdf}>{sum?.short ?? h.name}{sum ? '' : ' (being transcribed)'}</option>;
                })}
              </select>
              <ChevronDown size={16} aria-hidden="true" />
            </label>
            <Button variant="secondary" iconOnly icon={<ChevronRight />} to={next ? `/schematics/${next}` : undefined} disabled={!next} title="Next sheet (])">Next sheet</Button>
          </nav>
        </header>

        {hazard && (wide ? (
          <Callout tone="danger" title="Mains and power-amplifier rails" actions={<Button size="sm" variant="secondary" to={links.safety()}>Safety first</Button>}>
            Parts of this sheet carry mains voltage or the power-amplifier supply rails, and the big capacitors stay charged after you unplug. Measure live only when a step tells you to, keep one hand clear, and discharge before touching.
          </Callout>
        ) : (
          <Callout tone="danger" className={s.safetyShort}>
            <strong>Mains and amplifier rails on this sheet.</strong> Unplug and discharge before touching. <Link to={links.safety()}>Safety first</Link>
          </Callout>
        ))}
        {missing && (
          <Callout tone="info" title="Sheet being transcribed: view the original" actions={<Button size="sm" to={links.original(pdf)}>Original page</Button>}>
            The scan below is complete and zoomable. The interactive layer (blocks, parts, signals, voltages) appears here once this sheet has been transcribed.
          </Callout>
        )}

        <div className={s.toolbar} data-print="hide">
          <div role="group" aria-label="Layers" className={s.layers}>
            {LAYERS.map((l) => (
              <button key={l.id} type="button" className={cx(s.layer, layers[l.id] && s.layerOn)} aria-pressed={layers[l.id]} title={l.title} onClick={() => toggleLayer(l.id)} disabled={missing && l.id !== 'parts'}>
                {l.label}
              </button>
            ))}
          </div>
          <div className={s.searchWrap}>
            <label className={s.search}>
              <Search size={16} aria-hidden="true" />
              <span className="visually-hidden">Find a part, signal or block on this sheet</span>
              <input
                value={q}
                onChange={(e) => { setQ(e.target.value); setQOpen(true); }}
                onFocus={() => setQOpen(true)}
                onBlur={() => setTimeout(() => setQOpen(false), 150)}
                onKeyDown={onSearchKey}
                placeholder="Find a part or signal"
                className="mono"
                role="combobox"
                aria-expanded={qOpen && matches.length > 0}
                aria-controls="sch-search-list"
                aria-activedescendant={qOpen && matches[qi] ? `sch-m-${qi}` : undefined}
                autoComplete="off"
                spellCheck={false}
              />
              {q && <span className={s.count} aria-live="polite">{matches.length ? `${qi + 1} of ${matches.length}` : '0'}</span>}
              {q && (
                <>
                  <Button size="sm" variant="ghost" iconOnly icon={<ChevronUp />} onClick={() => runMatch(qi - 1)} disabled={!matches.length}>Previous match</Button>
                  <Button size="sm" variant="ghost" iconOnly icon={<ChevronDown />} onClick={() => runMatch(qi + 1)} disabled={!matches.length}>Next match</Button>
                  <Button size="sm" variant="ghost" iconOnly icon={<X />} onClick={() => setQ('')}>Clear search</Button>
                </>
              )}
            </label>
            {qOpen && matches.length > 0 && (
              <ul id="sch-search-list" role="listbox" className={s.results} aria-label="Matches">
                {matches.slice(0, 8).map((m, i) => (
                  <li key={m.key} id={`sch-m-${i}`} role="option" aria-selected={i === qi}>
                    <button type="button" tabIndex={-1} className={cx(s.result, i === qi && s.resultOn)} onMouseDown={(e) => e.preventDefault()} onClick={() => { runMatch(i); setQOpen(false); }}>
                      <span className="mono">{m.label}</span>
                      <span className={s.resultSub}>{m.sub}</span>
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </div>
          <div className={s.tools}>
            <Button variant="secondary" icon={<CircuitBoard />} pressed={split} aria-pressed={split} aria-label="Show the circuit board beside the schematic" onClick={() => { const v = !split; setSplit(v); if (v) setRevealBoard((n) => n + 1); writeUrl({ split: v ? '1' : null }); }}>
              <span className={s.toolLabel}>Board</span>
            </Button>
            <Button variant="ghost" iconOnly icon={<Link2 />} onClick={copyLink} title="Copy a link to this exact view">{copied ? 'Link copied' : 'Copy link to this view'}</Button>
            <Button variant="ghost" iconOnly icon={<Pin />} onClick={pinView} disabled={!visible} title="Add this view to the case file">Add this view to the case file</Button>
          </div>
        </div>

        <div className={cx(s.work, wide && s.workWide)}>
          <div className={cx(s.viewers, split && sideBySide && wide && s.viewersSplit)}>
            <div className={s.viewerBox}>
              <DeepZoom
                page={pdf}
                overlays={overlays}
                activeId={hover ? 'hov' : sel ? 'sel' : null}
                focus={focus}
                focusKey={focusKey}
                height={split ? splitH : viewerH}
                labels="active"
                panOverOverlays
                onOverlayClick={onOverlayClick}
                onOverlayHover={onOverlayHover}
                onViewportChange={setVisible}
                label={`Schematic ${model.short} (pdf page ${pdf}). Tap a part or block to inspect it; the lists beside the viewer give the same information as text.`}
              />
              {peek && (
                <div className={s.peek}>
                  <div className={s.peekText}>
                    <span className={s.peekRef}>{selComp ? selComp.ref : selVolt ? `${selVolt.value} ${selVolt.unit}` : selRegion?.name}</span>
                    <span className={s.peekRole}>{selComp?.role ?? selComp?.type ?? selVolt?.where ?? selRegion?.beginner ?? ''}</span>
                  </div>
                  <Button size="sm" variant="primary" onClick={() => { setTab('selected'); panelRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' }); }}>Details</Button>
                  <Button size="sm" variant="ghost" iconOnly icon={<X />} onClick={() => { setSel(null); writeUrl({ ref: null, board: null, region: null }); }}>Clear selection</Button>
                </div>
              )}
            </div>
            {split && <BoardPane comp={selComp} sheetKeys={model.components.map((c) => c.id)} refs={refs} height={splitH} reveal={revealBoard} onClose={() => { setSplit(false); writeUrl({ split: null }); }} />}
            <div className={s.legend} aria-hidden="true">
              <span><i className={s.lgSel} />selected</span>
              <span><i className={s.lgBlock} />block / voltage / signal</span>
              <span><i className={s.lgPart} />part</span>
              <span className={s.lgKeys}>tap to inspect · Esc clears · [ ] sheets</span>
            </div>
          </div>

          <aside ref={panelRef} className={cx(s.panel, wide && s.panelWide)} style={wide ? { maxHeight: split && !sideBySide ? `calc(${splitH} * 2 + 60px)` : viewerH } : undefined} aria-label="Sheet details">
            <Tabs
              label="Sheet details"
              value={tab}
              onChange={(id) => setTab(id as PanelTab)}
              tabs={[
                { id: 'selected', label: selComp || selRegion || selVolt || selFlag ? 'Selected' : 'Sheet' },
                { id: 'blocks', label: 'Blocks', count: model.regions.length || undefined },
                { id: 'parts', label: 'Parts', count: comps.length || undefined },
                { id: 'signals', label: 'Signals', count: model.nets.length || undefined },
                { id: 'volts', label: 'Voltages', count: model.voltages.length || undefined },
                { id: 'notes', label: 'Notes' },
              ]}
              className={s.tabs}
            />
            <div className={s.panelBody} role="tabpanel" aria-label={tab}>
              {loading ? <div className={s.loading}>Loading the transcription…</div> : panelContent[tab]}
            </div>
          </aside>
        </div>
      </div>
    </ExplorerContext.Provider>
  );
}
