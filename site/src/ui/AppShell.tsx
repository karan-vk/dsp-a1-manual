import { useEffect, useMemo, useRef, useState, type ComponentType, type KeyboardEvent as ReactKeyboardEvent, type ReactNode } from 'react';
import { Link, NavLink, matchPath, useLocation, useNavigate } from 'react-router';
import { BookOpen, Check, ChevronDown, Menu, Moon, Search, Sun, X } from 'lucide-react';
import { NEW_ISSUE_CHOOSER_URL } from '../lib/links.github.ts';
import { MARKETS, marketName } from '../lib/markets.ts';
import { resolveTheme, useSettings, type Level } from '../lib/settings.ts';
import { cx, isMac, useMediaQuery } from '../lib/utils.ts';
import { Button } from './Button.tsx';
import { Kbd } from './Kbd.tsx';
import { Popover } from './Popover.tsx';
import { Segmented } from './Segmented.tsx';
import s from './AppShell.module.css';

export interface ShellNavItem {
  label: string;
  to: string;
  icon?: ComponentType<{ size?: number; 'aria-hidden'?: boolean | 'true' }>;
  /** Small trailing badge (e.g. "soon"). */
  badge?: string;
  end?: boolean;
  /** Nested under the previous item (indented). */
  indent?: boolean;
  /** Extra words the sidebar filter matches. */
  keywords?: string;
}
export interface ShellNavGroup {
  group: string;
  items: ShellNavItem[];
}

export interface AppShellProps {
  nav: ShellNavGroup[];
  /** Opens the command palette; the sidebar filter passes its text as `query`. */
  onOpenSearch: (query?: string) => void;
  /** Extra top-bar controls (offline status, split view, bench mode), placed before the theme toggle. */
  topbarExtra?: ReactNode;
  /** Bottom tab bar shown below 600 px (DESIGN.md §5.1: Bench · Diagnose · Find part · Schematics). */
  tabs?: ShellNavItem[];
  children: ReactNode;
}

/**
 * Sidebar navigation (drawer below 900 px) + sticky top bar with search trigger, "My unit" market picker,
 * theme toggle and a link to the original pages; reading-level switch at the foot of the sidebar.
 */
export function AppShell({ nav, onOpenSearch, topbarExtra, tabs, children }: AppShellProps) {
  const narrow = useMediaQuery('(max-width: 899px)');
  const phone = useMediaQuery('(max-width: 599px)');
  const [drawer, setDrawer] = useState(false);
  const loc = useLocation();
  useEffect(() => setDrawer(false), [loc.pathname]);
  useEffect(() => {
    if (!drawer) return;
    const k = (e: KeyboardEvent) => e.key === 'Escape' && setDrawer(false);
    window.addEventListener('keydown', k);
    document.body.style.overflow = 'hidden';
    return () => {
      window.removeEventListener('keydown', k);
      document.body.style.overflow = '';
    };
  }, [drawer]);

  return (
    <div className={s.shell}>
      <a href="#main" className="skip-link">Skip to content</a>
      {narrow && drawer && <div className={s.scrim} onClick={() => setDrawer(false)} aria-hidden="true" />}
      <nav
        id="app-nav"
        aria-label="Sections"
        className={cx(s.sidebar, narrow && s.sidebarDrawer, narrow && drawer && s.open)}
        aria-hidden={narrow && !drawer ? true : undefined}
        inert={narrow && !drawer ? true : undefined}
      >
        <div className={s.sidebarHead}>
          <div className={s.brandRow}>
            <Link to="/" className={s.brand}>
              <span className={s.model}>DSP-A1</span>
              <span className={s.sub}>Service manual · rebuilt</span>
            </Link>
            {narrow && <Button variant="ghost" iconOnly icon={<X />} onClick={() => setDrawer(false)}>Close menu</Button>}
          </div>
        </div>
        <SidebarNav nav={nav} onOpenSearch={onOpenSearch} />
        <SettingsBox />
      </nav>

      <div className={s.main}>
        <header className={s.topbar} data-shell>
          {narrow && (
            <Button variant="ghost" iconOnly icon={<Menu />} onClick={() => setDrawer(true)} aria-expanded={drawer} aria-controls="app-nav">
              Open menu
            </Button>
          )}
          {narrow && (
            <Link to="/" className={s.brandSmall} aria-label="DSP-A1 home">DSP-A1</Link>
          )}
          <button type="button" className={s.search} onClick={() => onOpenSearch()} aria-label="Search the manual" aria-keyshortcuts={isMac ? 'Meta+K /' : 'Control+K /'}>
            <Search size={16} aria-hidden="true" />
            <span className={s.searchText}>
              {narrow ? 'Search' : 'Search a part, a pin, a symptom. Try R333, IC301, “no sound”'}
            </span>
            {!narrow && (
              <span className={s.kbd}>
                <Kbd>{isMac ? '⌘' : 'Ctrl'}</Kbd>
                <Kbd>K</Kbd>
              </span>
            )}
          </button>
          <MarketPicker compact={narrow} />
          {!narrow && (
            <Button to="/original" variant="secondary" icon={<BookOpen />} className={s.originalBtn}>Original pages</Button>
          )}
          {topbarExtra}
          <ThemeToggle />
        </header>
        <main id="main" className={s.content} tabIndex={-1}>
          {children}
        </main>
        <footer className={s.footer} data-shell>
          <p>
            <strong>Unofficial community rebuild, not affiliated with Yamaha.</strong> Not endorsed or sponsored by Yamaha
            Corporation. Built from the factory service manual (91-page scan) and labelled external research.
            Work on mains-powered equipment at your own risk.
          </p>
          <p className={s.footLinks}>
            <Link to="/original">Original manual</Link>
            <Link to="/safety">Safety first</Link>
            <Link to="/about">About and credits</Link>
            <a href={NEW_ISSUE_CHOOSER_URL} target="_blank" rel="noreferrer noopener">
              Report a problem<span className="visually-hidden"> (opens GitHub in a new tab)</span>
            </a>
          </p>
        </footer>
      </div>
      {phone && tabs && tabs.length > 0 && (
        <nav className={s.tabbar} aria-label="Quick sections" data-shell>
          {tabs.map((it) => (
            <NavLink key={it.to} to={it.to} end={it.end ?? it.to === '/'} className={({ isActive }) => cx(s.tab, isActive && s.tabActive)}>
              {it.icon && <it.icon size={20} aria-hidden="true" />}
              <span>{it.label}</span>
            </NavLink>
          ))}
        </nav>
      )}
    </div>
  );
}

const norm = (t: string) => t.toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g, '');

/** Sticky filter + collapsible groups. The group holding the current page always shows that page. */
function SidebarNav({ nav, onOpenSearch }: { nav: ShellNavGroup[]; onOpenSearch: (query?: string) => void }) {
  const [q, setQ] = useState('');
  const collapsed = useSettings((st) => st.navCollapsed);
  const toggleGroup = useSettings((st) => st.toggleNavGroup);
  const loc = useLocation();
  const navigate = useNavigate();
  const input = useRef<HTMLInputElement>(null);
  // an item's `to` may carry ?query / #hash (sub-entries of a tabbed feature): it is active when the path matches
  // and every param / the hash agree. The most specific active item gets the highlight.
  const isActive = (it: ShellNavItem) => {
    const u = new URL(it.to, 'http://x');
    const path = u.pathname;
    const pathOk =
      Boolean(matchPath({ path, end: it.end ?? path === '/' }, loc.pathname)) || (path !== '/' && loc.pathname.startsWith(`${path}/`));
    if (!pathOk) return false;
    const cur = new URLSearchParams(loc.search);
    for (const [k, v] of u.searchParams) if (cur.get(k) !== v) return false;
    return !u.hash || u.hash === loc.hash;
  };
  const activeTo = nav
    .flatMap((g) => g.items)
    .filter(isActive)
    .reduce<string | null>((best, it) => (best == null || it.to.length > best.length ? it.to : best), null);
  // keep the current page's item visible above the reading-level box
  const scroller = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const sc = scroller.current;
    const el = sc?.querySelector<HTMLElement>('[aria-current="page"]');
    if (!sc || !el) return;
    // scroll only the nav list (scrollIntoView would also move the page)
    const a = el.getBoundingClientRect();
    const b = sc.getBoundingClientRect();
    if (a.bottom > b.bottom - 8) sc.scrollTop += a.bottom - b.bottom + 16;
    else if (a.top < b.top + 8) sc.scrollTop -= b.top - a.top + 16;
  }, [activeTo]);
  const nq = norm(q.trim());
  const filtered = useMemo(
    () =>
      nav
        .map((g) => ({ ...g, items: nq ? g.items.filter((it) => norm(`${it.label} ${it.keywords ?? ''} ${g.group}`).includes(nq)) : g.items }))
        .filter((g) => g.items.length > 0),
    [nav, nq],
  );
  const flat = filtered.flatMap((g) => g.items);
  const onKey = (e: ReactKeyboardEvent<HTMLInputElement>) => {
    if (e.key === 'Escape' && q) {
      e.stopPropagation();
      setQ('');
    } else if (e.key === 'Enter') {
      e.preventDefault();
      const first = flat[0];
      if (first) {
        navigate(first.to);
        setQ('');
        input.current?.blur();
      } else if (q.trim()) onOpenSearch(q.trim());
    }
  };
  return (
    <>
      <div className={s.filterRow} role="search">
        <Search size={15} aria-hidden="true" className={s.filterIcon} />
        <input
          ref={input}
          type="search"
          className={s.filter}
          value={q}
          onChange={(e) => setQ(e.target.value)}
          onKeyDown={onKey}
          placeholder="Filter sections"
          aria-label="Filter sections"
          aria-controls="app-nav-groups"
          autoComplete="off"
          spellCheck={false}
        />
      </div>
      <div id="app-nav-groups" ref={scroller} className={s.navScroll}>
        {filtered.map((g) => {
          const isCollapsed = !nq && Boolean(collapsed[g.group]);
          const shown = isCollapsed ? g.items.filter(isActive) : g.items;
          const gid = `nav-group-${norm(g.group).replace(/\W+/g, '-')}`;
          return (
            <div key={g.group} className={s.group}>
              <button
                type="button"
                className={s.groupBtn}
                aria-expanded={!isCollapsed}
                aria-controls={gid}
                onClick={() => toggleGroup(g.group)}
                disabled={Boolean(nq)}
              >
                <span className={s.groupLabel}>{g.group}</span>
                {isCollapsed && <span className={s.groupCount}>{g.items.length}</span>}
                <ChevronDown size={14} aria-hidden="true" className={cx(s.groupChev, isCollapsed && s.groupChevClosed)} />
              </button>
              <div id={gid} className={s.groupItems}>
                {shown.map((it) => (
                  <Link
                    key={it.to}
                    to={it.to}
                    aria-current={it.to === activeTo ? 'page' : undefined}
                    className={cx(s.item, it.indent && s.indent, it.to === activeTo && s.active)}
                    onClick={() => setQ('')}
                  >
                    {it.icon && <it.icon size={16} aria-hidden="true" />}
                    <span className={s.itemLabel}>{it.label}</span>
                    {it.badge && <span className={s.badge}>{it.badge}</span>}
                  </Link>
                ))}
              </div>
            </div>
          );
        })}
        {nq && (
          <button type="button" className={s.filterSearch} onClick={() => onOpenSearch(q.trim())}>
            <Search size={15} aria-hidden="true" />
            <span>
              Search the manual for <strong>“{q.trim()}”</strong>
            </span>
          </button>
        )}
      </div>
    </>
  );
}

function SettingsBox() {
  const level = useSettings((st) => st.level);
  const setLevel = useSettings((st) => st.setLevel);
  return (
    <div className={s.settings}>
      <span className={s.settingsLabel}>Explain things for a</span>
      <Segmented<Level>
        label="Reading level"
        value={level}
        onChange={setLevel}
        full
        options={[
          { value: 'beginner', label: 'Beginner' },
          { value: 'technician', label: 'Technician' },
        ]}
      />
    </div>
  );
}

function ThemeToggle() {
  const theme = useSettings((st) => st.theme);
  const setTheme = useSettings((st) => st.setTheme);
  const resolved = resolveTheme(theme);
  return (
    <Button
      variant="ghost"
      iconOnly
      icon={resolved === 'dark' ? <Sun /> : <Moon />}
      onClick={() => setTheme(resolved === 'dark' ? 'light' : 'dark')}
      title={resolved === 'dark' ? 'Switch to light (paper) theme' : 'Switch to dark (bench) theme'}
    >
      {resolved === 'dark' ? 'Switch to light theme' : 'Switch to dark theme'}
    </Button>
  );
}

export function MarketPicker({ compact }: { compact?: boolean }) {
  const market = useSettings((st) => st.market);
  const setMarket = useSettings((st) => st.setMarket);
  return (
    <div className={s.market}>
      {!compact && <span className={s.marketLabel} id="market-label">My unit</span>}
      <Popover
        label="My unit: market model"
        placement="bottom-end"
        width={260}
        trigger={(p) => (
          <button {...p} ref={p.ref as React.Ref<HTMLButtonElement>} type="button" className={s.marketBtn} aria-label={`My unit: ${market ? `${market} ${marketName(market)}` : 'not set'}. Change market model`}>
            <span className="mono">{market ? (compact ? market : `${market} · ${marketName(market)}`) : compact ? 'Unit' : 'Not set'}</span>
            <ChevronDown size={14} aria-hidden="true" />
          </button>
        )}
      >
        {(close) => (
          <div className={s.marketMenu}>
            <p className={s.marketHelp}>Which market model is your unit? The code is on the rear-panel label. Lists highlight parts and values for your model; nothing is hidden.</p>
            <ul role="listbox" aria-label="Market model">
              {[{ code: null, name: 'Not set: show all equally', short: 'All' }, ...MARKETS].map((m) => (
                <li key={m.code ?? 'none'}>
                  <button
                    type="button"
                    role="option"
                    aria-selected={market === m.code}
                    className={cx(s.marketOpt, market === m.code && s.marketSel)}
                    onClick={() => {
                      setMarket(m.code as typeof market);
                      close();
                    }}
                  >
                    <span className={cx('mono', s.code)}>{m.code ?? 'n/a'}</span>
                    <span className={s.optName}>{m.name}</span>
                    {market === m.code && <Check size={16} aria-hidden="true" />}
                  </button>
                </li>
              ))}
            </ul>
          </div>
        )}
      </Popover>
    </div>
  );
}
