import { useEffect, useMemo, useRef, useState, type KeyboardEvent } from 'react';
import { useNavigate } from 'react-router';
import { ArrowRight, BookOpen, Clock, CornerDownLeft, FileText, Search, Star, Terminal } from 'lucide-react';
import { pin } from '../../lib/case.ts';
import { useHistory } from '../../lib/history.ts';
import { openInspector } from '../../lib/inspector.ts';
import { links } from '../../lib/links.ts';
import { downloadEverything, promptInstall, useOffline } from '../../lib/offline.ts';
import { DESIGNATOR_RE, findRefs, findRefsSync, loadRefs, refKey, resolveRef } from '../../lib/refs.ts';
import type { RefsFile } from '../../lib/types.ts';
import { resolveTheme, useSettings } from '../../lib/settings.ts';
import { closeSplit, openSplit, swapSplit, useSplit, withoutSplit } from '../../lib/split.ts';
import { SYMPTOMS } from '../../lib/symptoms.ts';
import { toast } from '../../lib/toast.ts';
import { cx, useDebounced } from '../../lib/utils.ts';
import { Kbd } from '../../ui/Kbd.tsx';
import { allCommands, navItems } from '../registry.ts';
import type { PaletteCommand } from '../types.ts';
import { GROUP_LABEL, GROUP_ORDER, preload, searchAll, type Hit } from './engine.ts';
import s from './CommandPalette.module.css';

interface Item extends Hit {
  run?: () => void;
}

const BUILTIN: PaletteCommand[] = [
  {
    id: 'theme',
    title: 'Toggle dark / light theme',
    keywords: 'theme dark light paper bench colour color',
    run: () => {
      const st = useSettings.getState();
      st.setTheme(resolveTheme(st.theme) === 'dark' ? 'light' : 'dark');
    },
  },
  {
    id: 'paper',
    title: 'Toggle paper (original) rendering of scans',
    keywords: 'paper original scan invert line art',
    run: () => useSettings.getState().setPaper(!useSettings.getState().paper),
  },
  { id: 'beginner', title: 'Explain for a beginner', keywords: 'reading level beginner plain', run: () => useSettings.getState().setLevel('beginner') },
  { id: 'technician', title: 'Explain for a technician', keywords: 'reading level technician exact', run: () => useSettings.getState().setLevel('technician') },
  {
    id: 'locate',
    title: 'Locate a component',
    keywords: 'locate find inspect component designator',
    match: (q) => {
      const m = /^(?:locate|find|inspect)?\s*([A-Za-z]+\s*:\s*)?((?:IC|VR|CB|CN|RY|SW|TH|PJ|JK|LED|[RCLQDFTXWJVK])\d{1,4}[A-Z]?)$/i.exec(q.trim());
      if (!m || !DESIGNATOR_RE.test(m[2]!.toUpperCase())) return null;
      const board = m[1]?.replace(':', '').trim().toUpperCase();
      return { title: `Inspect ${board ? `${board} · ` : ''}${m[2]!.toUpperCase()}`, subtitle: 'Component inspector: what it is, where it is, its part number' };
    },
    run: ({ query }) => {
      const m = /([A-Za-z]+\s*:\s*)?([A-Za-z]+\d+[A-Za-z]?)\s*$/.exec(query.trim());
      if (m) openInspector(m[2]!, m[1]?.replace(':', '').trim());
    },
  },
  { id: 'original', title: 'Open the original manual', keywords: 'original scan pages pdf manual', run: ({ navigate }) => navigate('/original') },
  ...SPEC_ACTIONS(),
  { id: 'shortcuts', title: 'Keyboard shortcuts', keywords: 'keys shortcuts help ?', run: () => window.dispatchEvent(new CustomEvent('dsp:shortcuts')) },
];

/* ---------- §11 actions: add to case, open split, go to ref, start wizard, bench, offline ---------- */

const REF_SRC = '(?:IC|VR|CB|CN|RY|SW|TH|PJ|JK|LED|[RCLQDFTXWJVK])\\d{1,4}[A-Z]?';
const pagePath = () => location.pathname.replace(new RegExp(`^${import.meta.env.BASE_URL.replace(/\/$/, '')}`), '') + withoutSplit(location.search);
const pageTitle = () => document.title.replace(/ · DSP-A1 Service Manual$/, '') || pagePath();

// refs.json, once loaded, lets parameterised actions say which boards a designator is on
let refsNow: RefsFile | null = null;
const warmRefs = () => void loadRefs().then((r) => (refsNow = r));

/** "On 2 boards: MAIN, VIDEO. Type e.g. …" when a board-less designator is ambiguous. */
function boardsHint(ref: string, board: string | undefined, verb: string): string | undefined {
  if (board || !refsNow) return undefined;
  const c = findRefsSync(refsNow, ref);
  if (c.length < 2) return c.length === 0 ? `${ref} is not in the parts lists` : undefined;
  return `On ${c.length} boards: ${c.map((e) => e.board).join(', ')}. Type e.g. “${verb} ${c[0]!.board}:${ref}”, or press Enter to choose`;
}

/** "MAIN:R333" | "main R333" | "R333" → { ref, board? } */
function parseRef(text: string): { ref: string; board?: string } | null {
  const m = new RegExp(`^(?:([A-Za-z][A-Za-z ()0-9]*?)\\s*(?:[:·]|\\s)\\s*)?(${REF_SRC})$`, 'i').exec(text.trim());
  if (!m || !DESIGNATOR_RE.test(m[2]!.toUpperCase())) return null;
  return { ref: m[2]!.toUpperCase(), board: m[1]?.trim().toUpperCase() };
}

/** Best nav item for `text`: every word must appear in the label or keywords; label-word prefixes score highest, then the shorter label. */
function findSection(text: string) {
  const words = text.toLowerCase().split(/\s+/).filter(Boolean);
  if (!words.length) return undefined;
  let best: { it: (typeof navItems)[number]; score: number } | undefined;
  for (const it of navItems) {
    const label = it.label.toLowerCase();
    const lw = label.split(/[^a-z0-9]+/);
    const kw = `${it.keywords ?? ''} ${it.featureLabel}`.toLowerCase();
    let score = 0;
    for (const w of words) {
      if (lw.some((x) => x.startsWith(w))) score += 2;
      else if (label.includes(w)) score += 1;
      else if (kw.includes(w)) score += 0.5;
      else {
        score = -1;
        break;
      }
    }
    if (score < 0) continue;
    score -= label.length / 1000;
    if (!best || score > best.score) best = { it, score };
  }
  return best?.it;
}

function SPEC_ACTIONS(): PaletteCommand[] {
  return [
    {
      id: 'case.add-page',
      title: 'Add this page to the case file',
      subtitle: 'Pins the current page to your workbench',
      keywords: 'add to case pin page workbench save case file',
      run: () => {
        const path = pagePath();
        pin({ kind: 'page', key: path, label: pageTitle(), url: path });
        toast(`Added “${pageTitle()}” to the case file`, { tone: 'ok', action: { label: 'Open case', to: links.caseFile() } });
      },
    },
    {
      id: 'case.add-ref',
      title: 'Add a part to the case file',
      match: (q) => {
        const m = /^(?:add|pin)\s+(.+?)(?:\s+to\s+(?:the\s+|my\s+)?(?:case|workbench|case file))?$/i.exec(q.trim());
        const r = m ? parseRef(m[1]!) : null;
        if (!r) return null;
        return { title: `Add ${r.board ? `${r.board} · ` : ''}${r.ref} to the case file`, subtitle: boardsHint(r.ref, r.board, 'add') ?? 'Pins the part to your workbench' };
      },
      run: async ({ query }) => {
        const m = /^(?:add|pin)\s+(.+?)(?:\s+to\s+(?:the\s+|my\s+)?(?:case|workbench|case file))?$/i.exec(query.trim());
        const r = m ? parseRef(m[1]!) : null;
        if (!r) return;
        const entry = await resolveRef(r.ref, r.board);
        const cands = entry ? [entry] : await findRefs(r.ref);
        if (!entry && cands.length !== 1) {
          // ambiguous (same designator on several boards) or unknown: let the inspector show the choices
          openInspector(r.ref, r.board);
          toast(cands.length ? `${r.ref} is on ${cands.length} boards. Pick one, then use "Pin to case"` : `No part ${r.ref} found in the parts lists`, { tone: 'warn' });
          return;
        }
        const e = entry ?? cands[0]!;
        pin({ kind: 'part', key: refKey(e.ref, e.board), label: `${e.board} · ${e.ref}`, url: links.part(e.board, e.ref) });
        toast(`Added ${e.board} · ${e.ref} to the case file`, { tone: 'ok', action: { label: 'Open case', to: links.caseFile() } });
      },
    },
    {
      id: 'goto.ref',
      title: 'Go to a part on the schematic or board',
      match: (q) => {
        const m = /^(?:go\s*to|goto|jump\s*to|show)\s+(.+?)(?:\s+on\s+(?:the\s+)?(schematic|board|pcb))?$/i.exec(q.trim());
        const r = m ? parseRef(m[1]!) : null;
        if (!r) return null;
        const where = /board|pcb/i.test(m![2] ?? '') ? 'circuit board' : 'schematic';
        return {
          title: `Go to ${r.board ? `${r.board} · ` : ''}${r.ref} on the ${where}`,
          subtitle: boardsHint(r.ref, r.board, 'go to') ?? 'Opens the page zoomed to the part (or the inspector when it has no position yet)',
        };
      },
      run: async ({ query, navigate }) => {
        const m = /^(?:go\s*to|goto|jump\s*to|show)\s+(.+?)(?:\s+on\s+(?:the\s+)?(schematic|board|pcb))?$/i.exec(query.trim());
        const r = m ? parseRef(m[1]!) : null;
        if (!r) return;
        const onBoard = /board|pcb/i.test(m![2] ?? '');
        const entry = await resolveRef(r.ref, r.board);
        const loc = entry ? (onBoard ? entry.pcb?.[0] : entry.sch?.[0] ?? entry.pcb?.[0]) : undefined;
        if (!entry || !loc) {
          openInspector(r.ref, r.board);
          return;
        }
        const isPcb = onBoard || !entry.sch?.[0];
        navigate(isPcb ? links.board(loc.pdfPage, { ref: entry.ref, board: entry.board }) : links.schematic(loc.pdfPage, { ref: entry.ref, board: entry.board }));
      },
    },
    {
      id: 'split.open',
      title: 'Open split view',
      subtitle: 'Two pages side by side, e.g. a schematic and its board',
      keywords: 'split side by side two panes compare beside second page',
      match: (q) => {
        const m = /^(?:open\s+)?(?:split(?:\s+view)?|side\s+by\s+side|beside|compare)\s*(?:with\s+)?(.*)$/i.exec(q.trim());
        if (!m) return null;
        const rest = m[1]!.trim();
        if (!rest) return { title: useSplit.getState().path ? 'Change the side page of split view' : 'Open split view', subtitle: 'Shows the last page you visited beside this one' };
        if (rest.startsWith('/')) return { title: `Open ${rest} beside this page` };
        const sec = findSection(rest);
        return sec ? { title: `Open ${sec.label} beside this page`, subtitle: 'Split view' } : null;
      },
      run: ({ query }) => {
        const m = /^(?:open\s+)?(?:split(?:\s+view)?|side\s+by\s+side|beside|compare)\s*(?:with\s+)?(.*)$/i.exec(query.trim());
        const rest = m?.[1]?.trim() ?? '';
        const here = pagePath().split('?')[0];
        const target = rest.startsWith('/')
          ? rest
          : rest
            ? findSection(rest)?.to
            : useHistory.getState().recent.find((v) => v.path.split('?')[0] !== here)?.path ?? '/schematics';
        if (target) openSplit(target);
      },
    },
    {
      id: 'split.close',
      title: 'Close split view',
      match: (q) => (useSplit.getState().path && /^(close|exit|end)?\s*split|^close\s+side/i.test(q.trim()) ? { title: 'Close split view' } : null),
      run: () => closeSplit(),
    },
    {
      id: 'split.swap',
      title: 'Swap the two pages of split view',
      match: (q) => (useSplit.getState().path && /swap|switch\s+panes|exchange/i.test(q) ? { title: 'Swap the two pages of split view' } : null),
      run: () => swapSplit(pagePath()),
    },
    {
      id: 'wizard.start',
      title: 'Start the diagnosis wizard',
      subtitle: 'Simple questions, from what you see to the fix',
      keywords: 'start wizard diagnose troubleshoot troubleshooter what is wrong broken fault symptom help',
      match: (q) => {
        const m = /^(?:start\s+(?:the\s+)?)?(?:wizard|diagnose|troubleshoot)\s+(.+)$/i.exec(q.trim());
        if (!m) return null;
        const words = m[1]!.toLowerCase().split(/\s+/);
        const sym = SYMPTOMS.find((sy) => words.every((w) => sy.label.toLowerCase().includes(w) || sy.id.includes(w)));
        return sym ? { title: `Start the wizard: ${sym.label}` } : { title: 'Start the diagnosis wizard', subtitle: `“${m[1]}”: answer a few simple questions` };
      },
      run: ({ query, navigate }) => {
        const m = /^(?:start\s+(?:the\s+)?)?(?:wizard|diagnose|troubleshoot)\s+(.+)$/i.exec(query.trim());
        const words = m?.[1]?.toLowerCase().split(/\s+/) ?? [];
        const sym = words.length ? SYMPTOMS.find((sy) => words.every((w) => sy.label.toLowerCase().includes(w) || sy.id.includes(w))) : undefined;
        navigate(sym ? links.symptom(sym.id) : '/troubleshoot');
      },
    },
    {
      id: 'bench',
      title: 'Bench mode: bigger text, screen stays on',
      keywords: 'bench mode large big text type font arm length wake lock screen awake',
      run: () => {
        const st = useSettings.getState();
        st.setBench(!st.bench);
        toast(st.bench ? 'Bench mode off' : 'Bench mode on: bigger text, screen stays on');
      },
    },
    {
      id: 'amber',
      title: 'High-contrast amber-on-black theme',
      keywords: 'amber high contrast theme black dark workshop',
      run: () => {
        const st = useSettings.getState();
        st.setTheme(st.theme === 'amber' ? 'system' : 'amber');
      },
    },
    {
      id: 'offline.download',
      title: 'Download everything for offline use',
      keywords: 'offline download save cache bench no internet pwa',
      run: () => {
        if (useOffline.getState().sw !== 'ready') {
          toast('Offline saving is not available here yet (it runs in the built site once it has loaded).', { tone: 'warn' });
          return;
        }
        void downloadEverything();
        toast('Saving every page and all data for offline use…', { tone: 'ok' });
      },
    },
    {
      id: 'install',
      title: 'Install as an app',
      keywords: 'install app pwa home screen dock',
      run: async () => {
        if (!(await promptInstall())) toast("Use your browser's menu: Install app / Add to Home Screen.");
      },
    },
  ];
}

function commandHits(q: string): Item[] {
  const nq = q.trim().toLowerCase();
  if (!nq) return [];
  const out: Item[] = [];
  for (const c of [...BUILTIN, ...allCommands]) {
    const m = c.match?.(q);
    if (m) out.push({ id: `cmd:${c.id}`, group: 'command', type: 'command', title: m.title, subtitle: m.subtitle, url: '' , run: undefined, ...{ cmd: c } } as Item & { cmd: PaletteCommand });
    else if (!c.match && `${c.title} ${c.keywords ?? ''}`.toLowerCase().includes(nq))
      out.push({ id: `cmd:${c.id}`, group: 'command', type: 'command', title: c.title, subtitle: c.subtitle, url: '', ...{ cmd: c } } as Item & { cmd: PaletteCommand });
  }
  return out.slice(0, 5);
}

export interface CommandPaletteProps {
  open: boolean;
  onClose: () => void;
  /** Text to start with (e.g. from the sidebar filter). */
  initialQuery?: string;
}

/** ⌘K / "/" command palette: grouped results, ↑↓ to move, Enter to open, Esc to close. */
export function CommandPalette({ open, onClose, initialQuery }: CommandPaletteProps) {
  const navigate = useNavigate();
  const dlg = useRef<HTMLDialogElement>(null);
  const input = useRef<HTMLInputElement>(null);
  const listRef = useRef<HTMLDivElement>(null);
  const [q, setQ] = useState('');
  const dq = useDebounced(q, 90);
  const [hits, setHits] = useState<Hit[]>([]);
  const [busy, setBusy] = useState(false);
  const [active, setActive] = useState(0);
  const recent = useHistory((st) => st.recent);
  const bookmarks = useHistory((st) => st.bookmarks);

  useEffect(() => {
    const d = dlg.current;
    if (!d) return;
    if (open && !d.open) {
      if (initialQuery != null) setQ(initialQuery);
      d.showModal();
      preload();
      warmRefs();
      setTimeout(() => input.current?.select(), 0);
    } else if (!open && d.open) d.close();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [open]);

  useEffect(() => {
    let live = true;
    if (!dq.trim()) {
      setHits([]);
      setBusy(false);
      return;
    }
    setBusy(true);
    searchAll(dq).then((h) => {
      if (!live) return;
      setHits(h);
      setBusy(false);
      setActive(0);
    });
    return () => {
      live = false;
    };
  }, [dq]);

  const items: Item[] = useMemo(() => {
    if (!q.trim()) {
      const b = bookmarks.slice(0, 5).map((v) => ({ id: `bm:${v.path}`, group: 'bookmarks', type: 'recent' as const, title: v.title, subtitle: v.path, url: v.path }));
      const r = recent.slice(0, 6).map((v) => ({ id: `rc:${v.path}`, group: 'recent', type: 'recent' as const, title: v.title, subtitle: v.path, url: v.path }));
      return [...b, ...r];
    }
    const cmds = commandHits(q);
    const byGroup = new Map<string, Hit[]>();
    for (const h of hits) {
      const arr = byGroup.get(h.group) ?? [];
      const limit = h.group === 'ocr' ? 8 : h.group === 'part' ? 8 : 6;
      if (arr.length < limit && !arr.some((x) => x.url === h.url && x.title === h.title)) arr.push(h);
      byGroup.set(h.group, arr);
    }
    const ordered = [...byGroup.keys()].sort((a, b) => GROUP_ORDER.indexOf(a) - GROUP_ORDER.indexOf(b));
    return [...cmds, ...ordered.flatMap((g) => byGroup.get(g)!)];
  }, [q, hits, recent, bookmarks]);

  const choose = (it: Item) => {
    const cmd = (it as Item & { cmd?: PaletteCommand }).cmd;
    onClose();
    if (cmd) cmd.run({ navigate, query: q, close: onClose });
    else if (it.url) navigate(it.url);
  };

  useEffect(() => {
    listRef.current?.querySelector(`[data-idx="${active}"]`)?.scrollIntoView({ block: 'nearest' });
  }, [active]);

  const onKey = (e: KeyboardEvent) => {
    if (e.key === 'ArrowDown') {
      e.preventDefault();
      setActive((a) => Math.min(items.length - 1, a + 1));
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      setActive((a) => Math.max(0, a - 1));
    } else if (e.key === 'Enter') {
      e.preventDefault();
      const it = items[active];
      if (it) choose(it);
    }
  };

  useEffect(() => {
    const d = dlg.current;
    if (!d) return;
    const cancel = (e: Event) => {
      e.preventDefault();
      onClose();
    };
    const click = (e: MouseEvent) => e.target === d && onClose();
    d.addEventListener('cancel', cancel);
    d.addEventListener('click', click);
    return () => {
      d.removeEventListener('cancel', cancel);
      d.removeEventListener('click', click);
    };
  }, [onClose]);

  let lastGroup = '';
  const label = (g: string) => (g === 'command' ? 'Actions' : g === 'recent' ? 'Recently viewed' : g === 'bookmarks' ? 'Bookmarks' : GROUP_LABEL[g] ?? g);
  const icon = (it: Item) =>
    it.group === 'command' ? <Terminal aria-hidden="true" /> : it.group === 'recent' ? <Clock aria-hidden="true" /> : it.group === 'bookmarks' ? <Star aria-hidden="true" /> : it.group === 'ocr' || it.group === 'page' ? <BookOpen aria-hidden="true" /> : <FileText aria-hidden="true" />;

  return (
    <dialog ref={dlg} className={s.dialog} aria-label="Search the manual">
      {open && (
        <div className={s.panel}>
          <div className={s.inputRow}>
            <Search aria-hidden="true" className={s.searchIcon} />
            <input
              ref={input}
              className={s.input}
              value={q}
              onChange={(e) => setQ(e.target.value)}
              onKeyDown={onKey}
              placeholder="Search parts, pins, symptoms, DIAG, the original text… or type an action"
              role="combobox"
              aria-expanded={items.length > 0}
              aria-controls="palette-list"
              aria-activedescendant={items[active] ? `palette-${active}` : undefined}
              aria-autocomplete="list"
              autoComplete="off"
              spellCheck={false}
            />
            {busy && <span className={s.busy}>searching…</span>}
            <Kbd>Esc</Kbd>
          </div>
          <div ref={listRef} id="palette-list" role="listbox" className={s.list} aria-label="Results">
            {items.length === 0 && (
              <div className={s.empty}>
                {q.trim() ? (busy ? 'Searching…' : `Nothing found for “${q}”. Try a designator (R333), a part number, a DIAG string, or "p 73" for a manual page.`) : (
                  <>
                    <p>Try <span className="mono">R333</span>, <span className="mono">IC301</span>, <span className="mono">PROTECTION</span>, <span className="mono">no sound</span>, <span className="mono">p 73</span> or <span className="mono">pdf 61</span>.</p>
                    <p>Text typed here also searches every word of the original scan.</p>
                  </>
                )}
              </div>
            )}
            {items.map((it, i) => {
              const head = it.group !== lastGroup;
              lastGroup = it.group;
              return (
                <div key={it.id + i}>
                  {head && <div className={s.group} role="presentation">{label(it.group)}</div>}
                  <div
                    id={`palette-${i}`}
                    data-idx={i}
                    role="option"
                    data-prefetch={it.url || undefined}
                    aria-selected={i === active}
                    className={cx(s.item, i === active && s.active)}
                    onMouseMove={() => setActive(i)}
                    onClick={() => choose(it)}
                  >
                    <span className={s.icon}>{icon(it)}</span>
                    <span className={s.texts}>
                      <span className={cx(s.title, (it.type === 'part' || it.type === 'pin' || it.type === 'ocr') && 'mono')}>
                        {it.match ? <Highlight text={it.title} q={it.match} /> : it.title}
                      </span>
                      {it.subtitle && <span className={s.sub}>{it.subtitle}</span>}
                    </span>
                    {i === active ? <CornerDownLeft aria-hidden="true" className={s.enter} /> : <ArrowRight aria-hidden="true" className={s.arrow} />}
                  </div>
                </div>
              );
            })}
          </div>
          <div className={s.foot}>
            <span><Kbd>↑</Kbd><Kbd>↓</Kbd> move</span>
            <span><Kbd>Enter</Kbd> open</span>
            <span><Kbd>?</Kbd> shortcuts</span>
          </div>
        </div>
      )}
    </dialog>
  );
}

function Highlight({ text, q }: { text: string; q: string }) {
  const i = text.toLowerCase().indexOf(q.toLowerCase());
  if (i < 0) return <>{text}</>;
  return (
    <>
      {text.slice(0, i)}
      <mark>{text.slice(i, i + q.length)}</mark>
      {text.slice(i + q.length)}
    </>
  );
}
