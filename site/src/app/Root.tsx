import { lazy, Suspense, useCallback, useEffect, useState } from 'react';
import { Outlet, useLocation, useNavigation } from 'react-router';
import { CircuitBoard, Gauge, ListChecks, PackageSearch } from 'lucide-react';
import { useBom } from '../lib/bom.ts';
import { useCaseStore } from '../lib/case.ts';
import { useHistory } from '../lib/history.ts';
import { registerServiceWorker } from '../lib/offline.ts';
import { resolveTheme, useSettings } from '../lib/settings.ts';
import { withoutSplit } from '../lib/split.ts';
import { isTypingTarget } from '../lib/utils.ts';
import { useWakeLock } from '../lib/wakelock.ts';
import { AppShell, SourceDrawer } from '../ui/index.ts';
import { useInspector } from '../lib/inspector.ts';
import { installPrefetchOnIntent } from './prefetch.ts';
import { navGroups } from './registry.ts';
import { ShortcutsDialog } from './ShortcutsDialog.tsx';
import { SplitLayout, useSplitUrlSync } from './split/SplitView.tsx';
import { BenchControls, OfflineStatus, SplitToggle, useOfflineRefresh } from './TopbarControls.tsx';
import { Toaster } from './Toaster.tsx';
import s from './Root.module.css';

/** Applies the theme to <html> and follows the OS when the preference is "system". */
function useThemeSync() {
  const theme = useSettings((st) => st.theme);
  useEffect(() => {
    const apply = () => {
      const d = document.documentElement;
      d.setAttribute('data-theme', resolveTheme(theme));
      if (theme === 'amber') d.setAttribute('data-hc', 'amber');
      else d.removeAttribute('data-hc');
    };
    apply();
    if (theme !== 'system') return;
    const m = window.matchMedia('(prefers-color-scheme: light)');
    m.addEventListener('change', apply);
    return () => m.removeEventListener('change', apply);
  }, [theme]);
}

/** Bench mode: <html data-bench> (bigger type and targets) and the screen wake lock. */
function useBenchMode() {
  const bench = useSettings((st) => st.bench);
  const wake = useSettings((st) => st.wake);
  useEffect(() => {
    document.documentElement.toggleAttribute('data-bench', bench);
  }, [bench]);
  useWakeLock(bench && wake);
}

/** Other tabs (and the installed app) write the same localStorage: pick their changes up. */
function useCrossTabSync() {
  useEffect(() => {
    const stores: Record<string, { persist: { rehydrate: () => Promise<void> | void } }> = {
      'dsp-a1-cases': useCaseStore,
      'dsp-a1-settings': useSettings,
      'dsp-a1-history': useHistory,
      'dsp-a1-bom': useBom,
    };
    const onStorage = (e: StorageEvent) => {
      const st = e.key ? stores[e.key] : undefined;
      if (st) void st.persist.rehydrate();
    };
    window.addEventListener('storage', onStorage);
    return () => window.removeEventListener('storage', onStorage);
  }, []);
}

function useRecordVisits() {
  const loc = useLocation();
  const visit = useHistory((st) => st.visit);
  useEffect(() => {
    // wait for the page to set its title
    const t = setTimeout(() => {
      const title = document.title.replace(/ · DSP-A1 Service Manual$/, '');
      if (loc.pathname !== '/_kitchen') visit(loc.pathname + withoutSplit(loc.search), title || loc.pathname);
    }, 600);
    return () => clearTimeout(t);
  }, [loc.pathname, loc.search, visit]);
}

// Loaded on first use (keeps MiniSearch and the inspector out of the first-paint bundle).
const CommandPalette = lazy(() => import('./search/CommandPalette.tsx').then((m) => ({ default: m.CommandPalette })));
const ComponentInspector = lazy(() => import('./inspector/ComponentInspector.tsx').then((m) => ({ default: m.ComponentInspector })));

/** Phone bottom tab bar (DESIGN.md §5.1). */
const TABS = [
  { label: 'Bench', to: '/', icon: Gauge },
  { label: 'Diagnose', to: '/troubleshoot', icon: ListChecks },
  { label: 'Find part', to: '/parts', icon: PackageSearch },
  { label: 'Schematics', to: '/schematics', icon: CircuitBoard },
];

export function Root() {
  useThemeSync();
  useBenchMode();
  useCrossTabSync();
  useRecordVisits();
  useSplitUrlSync();
  useOfflineRefresh();
  useEffect(() => registerServiceWorker(), []);
  const nav = useNavigation();
  const loc = useLocation();
  const [palette, setPalette] = useState(false);
  const [paletteQuery, setPaletteQuery] = useState<string | undefined>(undefined);
  const [paletteUsed, setPaletteUsed] = useState(false);
  const inspectorUsed = useInspector((st) => st.open) || undefined;
  const [inspectorMounted, setInspectorMounted] = useState(false);
  useEffect(() => {
    if (palette) setPaletteUsed(true);
  }, [palette]);
  useEffect(() => {
    if (inspectorUsed) setInspectorMounted(true);
  }, [inspectorUsed]);
  const [keys, setKeys] = useState(false);
  const closePalette = useCallback(() => {
    setPalette(false);
    setPaletteQuery(undefined);
  }, []);
  const closeKeys = useCallback(() => setKeys(false), []);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        setPaletteQuery(undefined);
        setPalette((p) => !p);
        return;
      }
      if (isTypingTarget(e.target) || e.metaKey || e.ctrlKey || e.altKey) return;
      if (document.querySelector('dialog[open]')) return;
      if (e.key === '/') {
        e.preventDefault();
        setPalette(true);
      } else if (e.key === '?') {
        e.preventDefault();
        setKeys(true);
      }
    };
    const onShortcuts = () => setKeys(true);
    // window.dispatchEvent(new CustomEvent('dsp:search', { detail: 'R333' })) opens the palette with a query
    const onSearch = (e: Event) => {
      const q = (e as CustomEvent<string | undefined>).detail;
      setPaletteQuery(typeof q === 'string' ? q : undefined);
      setPalette(true);
    };
    window.addEventListener('keydown', onKey);
    window.addEventListener('dsp:shortcuts', onShortcuts);
    window.addEventListener('dsp:search', onSearch);
    return () => {
      window.removeEventListener('keydown', onKey);
      window.removeEventListener('dsp:shortcuts', onShortcuts);
      window.removeEventListener('dsp:search', onSearch);
    };
  }, []);

  // move focus to the content on route change (keyboard / screen reader users), scroll to top
  useEffect(() => {
    if (!loc.hash) window.scrollTo(0, 0);
  }, [loc.pathname, loc.hash]);

  useEffect(() => installPrefetchOnIntent(), []);

  const shellNav = navGroups.map((g) => ({
    group: g.group,
    items: g.items.map((it) => ({
      label: it.label,
      to: it.to,
      icon: it.icon,
      badge: it.badge ?? (it.placeholder ? 'soon' : undefined),
      indent: Boolean(it.parent),
      keywords: it.keywords,
    })),
  }));

  return (
    <>
      {nav.state === 'loading' && <div className={s.progress} role="progressbar" aria-label="Loading page" />}
      <AppShell
        nav={shellNav}
        tabs={TABS}
        onOpenSearch={(q) => {
          setPaletteQuery(q);
          setPalette(true);
        }}
        topbarExtra={
          <>
            <OfflineStatus />
            <SplitToggle />
            <BenchControls />
          </>
        }
      >
        <SplitLayout>
          <Outlet />
        </SplitLayout>
      </AppShell>
      {(palette || paletteUsed) && (
        <Suspense fallback={null}>
          <CommandPalette open={palette} onClose={closePalette} initialQuery={paletteQuery} />
        </Suspense>
      )}
      <ShortcutsDialog open={keys} onClose={closeKeys} />
      <Toaster />
      <SourceDrawer />
      {inspectorMounted && (
        <Suspense fallback={null}>
          <ComponentInspector />
        </Suspense>
      )}
    </>
  );
}
