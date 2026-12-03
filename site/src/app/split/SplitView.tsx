/*
 * Global split view (spec §11). The main page stays in the app's browser router; the side pane runs the same
 * route table in its own memory router, rendered into a separate React root (a router cannot nest inside
 * another), so links inside it navigate only the side pane. Both panes share every store (case file, BOM,
 * settings, inspector), so a measurement logged on the left shows up on the right at once.
 *
 * The side pane's location is mirrored into `?beside=` on the main URL by useSplitUrlSync().
 */
import { StrictMode, useEffect, useMemo, useRef, useState, type KeyboardEvent, type PointerEvent, type ReactNode } from 'react';
import { createRoot } from 'react-dom/client';
import { createMemoryRouter, Outlet, RouterProvider, useLocation, useNavigate, type RouteObject } from 'react-router';
import { ArrowLeft, ArrowLeftRight, ArrowRight, ChevronDown, Maximize2, X } from 'lucide-react';
import { useSettings } from '../../lib/settings.ts';
import {
  closeSplit, normSplitPath, PaneContext, promoteSplit, SPLIT_MIN_WIDTH, SPLIT_PARAM, swapSplit, useSplit, withoutSplit,
} from '../../lib/split.ts';
import { cx, paneWidthStore, PaneWidthContext, useMediaQuery, type PaneWidthStore } from '../../lib/utils.ts';
import { Button, Popover } from '../../ui/index.ts';
import { featureRoutes, navGroups, navItems } from '../registry.ts';
import { NotFound, RouteError } from '../RouteError.tsx';
import s from './SplitView.module.css';

/** Mirror the split store into ?beside= (replace), and adopt ?beside= from the URL on first load. */
export function useSplitUrlSync() {
  const loc = useLocation();
  const navigate = useNavigate();
  const path = useSplit((st) => st.path);
  const first = useRef(true);

  useEffect(() => {
    useSplit.setState({ navigateMain: (to: string) => navigate(to) });
    return () => useSplit.setState({ navigateMain: null });
  }, [navigate]);

  useEffect(() => {
    const sp = new URLSearchParams(loc.search);
    const inUrl = normSplitPath(sp.get(SPLIT_PARAM));
    if (first.current) {
      first.current = false;
      if (inUrl && inUrl !== path) {
        useSplit.setState((st) => ({ path: inUrl, nonce: st.nonce + 1 }));
        return;
      }
    }
    if ((path ?? null) === inUrl) return;
    if (path) sp.set(SPLIT_PARAM, path);
    else sp.delete(SPLIT_PARAM);
    const search = sp.toString();
    navigate({ pathname: loc.pathname, search: search ? `?${search}` : '', hash: loc.hash }, { replace: true, state: loc.state, preventScrollReset: true });
  }, [loc, path, navigate]);
}

/** Best nav label for a path (longest matching `to`). */
function labelFor(path: string): string {
  const p = path.split(/[?#]/)[0] ?? '/';
  let best: { to: string; label: string } | undefined;
  for (const it of navItems) {
    if (it.to === '/' ? p === '/' : p === it.to || p.startsWith(`${it.to}/`)) if (!best || it.to.length > best.to.length) best = it;
  }
  return best?.label ?? (p.startsWith('/_kitchen') ? 'Widget kitchen' : 'Page');
}

/** Wraps the main page. Without split view it is a plain column, so the page tree never remounts. */
export function SplitLayout({ children }: { children: ReactNode }) {
  const path = useSplit((st) => st.path);
  const wide = useMediaQuery(`(min-width: ${SPLIT_MIN_WIDTH}px)`);
  const ratio = useSettings((st) => st.splitRatio);
  const setRatio = useSettings((st) => st.setSplitRatio);
  const row = useRef<HTMLDivElement>(null);
  const show = Boolean(path) && wide;
  // in split view the main page lays out for its pane width, like the side page does
  const primary = useRef<HTMLDivElement>(null);
  const [mainWidth, setMainWidth] = useState<PaneWidthStore | null>(null);
  useEffect(() => {
    if (!show || !primary.current) {
      setMainWidth(null);
      return;
    }
    const st = paneWidthStore(primary.current);
    setMainWidth(st);
    return () => st.dispose();
  }, [show]);

  const onPointerDown = (e: PointerEvent<HTMLDivElement>) => {
    const el = row.current;
    if (!el) return;
    e.preventDefault();
    (e.target as HTMLElement).setPointerCapture(e.pointerId);
    const rect = el.getBoundingClientRect();
    const move = (ev: globalThis.PointerEvent) => setRatio((ev.clientX - rect.left) / rect.width);
    const up = () => {
      window.removeEventListener('pointermove', move);
      window.removeEventListener('pointerup', up);
    };
    window.addEventListener('pointermove', move);
    window.addEventListener('pointerup', up);
  };
  const onKey = (e: KeyboardEvent<HTMLDivElement>) => {
    if (e.key === 'ArrowLeft') setRatio(ratio - 0.05);
    else if (e.key === 'ArrowRight') setRatio(ratio + 0.05);
    else if (e.key === 'Home') setRatio(0.3);
    else if (e.key === 'End') setRatio(0.7);
    else return;
    e.preventDefault();
  };

  return (
    <div ref={row} className={cx(s.row, show && s.split)} style={show ? ({ '--split-ratio': ratio } as React.CSSProperties) : undefined}>
      <div ref={primary} className={s.primary} data-pane="main">
        <PaneWidthContext.Provider value={mainWidth}>{children}</PaneWidthContext.Provider>
      </div>
      {show && path && (
        <>
          <div
            className={s.divider}
            role="separator"
            aria-orientation="vertical"
            aria-label="Resize split view"
            aria-valuemin={30}
            aria-valuemax={70}
            aria-valuenow={Math.round(ratio * 100)}
            tabIndex={0}
            onPointerDown={onPointerDown}
            onKeyDown={onKey}
            onDoubleClick={() => setRatio(0.5)}
          />
          <SidePane />
        </>
      )}
      {path && !wide && <NarrowBar path={path} />}
    </div>
  );
}

function NarrowBar({ path }: { path: string }) {
  return (
    <div className={s.narrow} role="region" aria-label="Split view" data-shell>
      <span className={s.narrowText}>
        Split view needs a wider window. Side page: <strong>{labelFor(path)}</strong>
      </span>
      <Button size="sm" variant="secondary" onClick={promoteSplit}>Open it</Button>
      <Button size="sm" variant="ghost" iconOnly icon={<X />} onClick={closeSplit}>Close split view</Button>
    </div>
  );
}

/* ------------------------------------------------------------------ the side pane */

function PaneRoot() {
  const loc = useLocation();
  const ref = useRef<HTMLDivElement>(null);
  const [width, setWidth] = useState<PaneWidthStore | null>(null);
  useEffect(() => {
    if (!ref.current) return;
    const st = paneWidthStore(ref.current);
    setWidth(st);
    return () => st.dispose();
  }, []);
  useEffect(() => {
    const p = loc.pathname + loc.search + loc.hash;
    const st = useSplit.getState();
    if (st.path && st.path !== p) useSplit.setState({ path: p });
    if (!loc.hash) ref.current?.closest('[data-pane-scroll]')?.scrollTo(0, 0);
  }, [loc.pathname, loc.search, loc.hash]);
  return (
    <div ref={ref} className={s.paneRoot}>
      <PaneWidthContext.Provider value={width}>
        <Outlet />
      </PaneWidthContext.Provider>
    </div>
  );
}

function PaneLoading() {
  return <div className={s.loading} role="status">Loading…</div>;
}

const paneRoutes: RouteObject[] = [
  {
    path: '/',
    Component: PaneRoot,
    HydrateFallback: PaneLoading,
    children: [
      {
        errorElement: <RouteError />,
        children: [...featureRoutes, { path: '_kitchen', lazy: () => import('../kitchen/Kitchen.tsx') }, { path: '*', Component: NotFound }],
      },
    ],
  },
];

type PaneRouter = ReturnType<typeof createMemoryRouter>;

function SidePane() {
  const host = useRef<HTMLDivElement>(null);
  const [router, setRouter] = useState<PaneRouter | null>(null);
  const [loc, setLoc] = useState<string>(() => useSplit.getState().path ?? '/');
  const [hist, setHist] = useState({ back: false, fwd: false });
  const path = useSplit((st) => st.path);
  const nonce = useSplit((st) => st.nonce);
  const mainLoc = useLocation();
  const dir = useRef(-1);

  useEffect(() => {
    if (!host.current) return;
    // a fresh container per mount: StrictMode re-runs this effect before the deferred unmount below
    const el = document.createElement('div');
    el.className = s.paneHost!;
    host.current.appendChild(el);
    const start = useSplit.getState().path ?? '/';
    const r = createMemoryRouter(paneRoutes, { initialEntries: [start] });
    let idx = 0;
    let max = 0;
    const unsub = r.subscribe((st) => {
      const l = st.location;
      if (st.historyAction === 'PUSH') max = ++idx;
      else if (st.historyAction === 'POP') idx = Math.max(0, Math.min(max, idx + dir.current));
      setLoc(l.pathname + l.search + l.hash);
      setHist({ back: idx > 0, fwd: idx < max });
    });
    const root = createRoot(el);
    root.render(
      <StrictMode>
        <PaneContext.Provider value="side">
          <RouterProvider router={r} />
        </PaneContext.Provider>
      </StrictMode>,
    );
    setRouter(r);
    return () => {
      unsub();
      setRouter(null);
      // unmount after the current render pass (React warns when a root unmounts synchronously during one)
      setTimeout(() => {
        root.unmount();
        r.dispose();
        el.remove();
      }, 0);
    };
  }, []);

  // retarget when something outside asks the pane to go somewhere
  useEffect(() => {
    if (!router || !path) return;
    const l = router.state.location;
    if (l.pathname + l.search + l.hash !== path) void router.navigate(path);
  }, [router, path, nonce]);

  const go = (to: string) => void router?.navigate(to);
  const title = labelFor(loc);
  const mainPath = mainLoc.pathname + withoutSplit(mainLoc.search) + mainLoc.hash;

  return (
    <aside className={s.side} aria-label={`Side page: ${title}`}>
      <div className={s.paneBar} data-print="hide">
        <Button size="sm" variant="ghost" iconOnly icon={<ArrowLeft />} disabled={!hist.back} onClick={() => { dir.current = -1; void router?.navigate(-1); }}>Back in side page</Button>
        <Button size="sm" variant="ghost" iconOnly icon={<ArrowRight />} disabled={!hist.fwd} onClick={() => { dir.current = 1; void router?.navigate(1); }}>Forward in side page</Button>
        <PagePicker title={title} path={loc} onPick={go} />
        <span className={s.paneSpacer} />
        <Button size="sm" variant="ghost" iconOnly icon={<ArrowLeftRight />} onClick={() => swapSplit(mainPath)}>Swap the two pages</Button>
        <Button size="sm" variant="ghost" iconOnly icon={<Maximize2 />} onClick={promoteSplit}>Show this page full width</Button>
        <Button size="sm" variant="ghost" iconOnly icon={<X />} onClick={closeSplit}>Close split view</Button>
      </div>
      <div className={s.paneScroll} data-pane-scroll>
        <div ref={host} className={s.paneHost} />
      </div>
    </aside>
  );
}

function PagePicker({ title, path, onPick }: { title: string; path: string; onPick: (to: string) => void }) {
  const groups = useMemo(() => navGroups, []);
  return (
    <Popover
      label="Choose the side page"
      placement="bottom-start"
      width={300}
      trigger={(p) => (
        <button {...p} ref={p.ref as React.Ref<HTMLButtonElement>} type="button" className={s.picker} title={path}>
          <span className={s.pickerTitle}>{title}</span>
          <span className={s.pickerPath}>{path}</span>
          <ChevronDown size={14} aria-hidden="true" />
        </button>
      )}
    >
      {(close) => (
        <div className={s.pickerMenu}>
          {groups.map((g) => (
            <div key={g.group} className={s.pickerGroup}>
              <span className={s.pickerGroupLabel}>{g.group}</span>
              {g.items.map((it) => (
                <button
                  key={it.to}
                  type="button"
                  className={cx(s.pickerItem, it.parent && s.pickerIndent)}
                  onClick={() => {
                    onPick(it.to);
                    close();
                  }}
                >
                  {it.icon && <it.icon size={15} aria-hidden="true" />}
                  {it.label}
                </button>
              ))}
            </div>
          ))}
        </div>
      )}
    </Popover>
  );
}
