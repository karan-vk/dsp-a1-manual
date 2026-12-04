import { memo, useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Link, useLocation, useSearchParams } from 'react-router';
import { Check, Link2, Search, X } from 'lucide-react';
import { useData } from '../../lib/data.ts';
import { useProgressiveCount } from '../../lib/progressive.ts';
import { links, slug } from '../../lib/links.ts';
import { useReducedMotion, cx, useDebounced } from '../../lib/utils.ts';
import { Badge, Button, EmptyState, Explain, Figure, Page, PageHeader, Skeleton, SourceChip } from '../../ui/index.ts';
import type { Bbox } from '../../lib/types.ts';
import { PartPreview } from '../../lib/three3d/parts/PartPreview.tsx';
import { resolvePartPackage } from '../../lib/three3d/parts/resolve.ts';
import type { GlossaryTerm } from '../how-it-works/types.ts';
import { byAlpha, CATEGORIES, indexTerms, LETTERS, letterOf, searchTerms, type CatKey } from './search.ts';
import s from './Glossary.module.css';

interface GlossaryFile {
  terms: GlossaryTerm[];
}

const CAT_NAME: Record<string, string> = { concept: 'Concept', 'manual usage': 'In this manual', 'parts abbreviation': 'Parts list' };
const CAT_TONE: Record<string, 'neutral' | 'signal' | 'accent'> = { concept: 'neutral', 'manual usage': 'signal', 'parts abbreviation': 'accent' };

function Highlight({ text, q }: { text: string; q: string }) {
  const needle = q.trim();
  if (!needle) return <>{text}</>;
  const i = text.toLowerCase().indexOf(needle.toLowerCase());
  if (i < 0) return <>{text}</>;
  return (
    <>
      {text.slice(0, i)}
      <mark className={s.mark}>{text.slice(i, i + needle.length)}</mark>
      {text.slice(i + needle.length)}
    </>
  );
}

/** Crop of the original page row, padded a little so the line is easy to read. */
function padBox(b: Bbox): Bbox {
  const pad = Math.max(10, Math.min(40, b[3] * 0.6));
  return [Math.max(0, b[0] - pad), Math.max(0, b[1] - pad), b[2] + pad * 2, b[3] + pad * 2];
}

const TermCard = memo(function TermCard({ t, q, nameOf, current, onCopy, copied, show3d, onToggle3d }: {
  t: GlossaryTerm;
  q: string;
  nameOf: (id: string) => string | undefined;
  current: boolean;
  onCopy: (id: string) => void;
  copied: boolean;
  show3d: boolean;
  onToggle3d: (id: string) => void;
}) {
  const [showPage, setShowPage] = useState(false);
  const technician = t.technician ? `${t.short} ${t.technician}` : undefined;
  const src = t.src && typeof t.src === 'object' && !Array.isArray(t.src) ? t.src : undefined;
  const related = (t.related ?? []).filter((r) => nameOf(r));
  const partInput = useMemo(() => ({ type: t.term, desc: t.text }), [t.term, t.text]);
  const has3d = useMemo(() => Boolean(resolvePartPackage(partInput)), [partInput]);
  return (
    <article id={t.id} className={cx(s.card, current && s.current)} aria-labelledby={`${t.id}-t`}>
      <header className={s.cardHead}>
        <h3 id={`${t.id}-t`} className={s.term}><Highlight text={t.term} q={q} /></h3>
        <Badge tone={CAT_TONE[t.category] ?? 'neutral'}>{CAT_NAME[t.category] ?? t.category}</Badge>
        <button type="button" className={s.perma} onClick={() => onCopy(t.id)} aria-label={`Copy link to ${t.term}`} data-print="hide">
          {copied ? <Check aria-hidden="true" /> : <Link2 aria-hidden="true" />}
        </button>
      </header>

      {t.text && (
        <p className={s.printed}>
          <span className="label">Printed in the parts list</span>
          <span className={s.printedText}>{t.text}</span>
        </p>
      )}

      <Explain beginner={t.short} technician={technician} source={t} reading={false} />

      {(t.aka?.length ?? 0) > 0 && (
        <p className={s.aka}><span className="label">Also called</span> {t.aka!.join(' · ')}</p>
      )}

      <div className={s.cardFoot}>
        {related.length > 0 && (
          <ul className={s.related} aria-label={`Terms related to ${t.term}`}>
            {related.map((r) => (
              <li key={r}>
                <Link to={links.glossary(r)} className={s.rel}>{nameOf(r)}</Link>
              </li>
            ))}
          </ul>
        )}
        {(src || has3d) && (
          <span className={s.srcRow}>
            {src && <SourceChip src={src} kind="manual" what={t.term} />}
            {src && (
              <button type="button" className={s.showPage} aria-expanded={showPage} onClick={() => setShowPage(!showPage)} data-print="hide">
                {showPage ? 'Hide the page crop' : 'Show the printed entry'}
              </button>
            )}
            {has3d && (
              <button type="button" className={s.showPage} aria-expanded={show3d} onClick={() => onToggle3d(t.id)} data-print="hide">
                {show3d ? 'Hide 3D part' : 'Show 3D part'}
              </button>
            )}
          </span>
        )}
      </div>
      {showPage && src && (
        <Figure
          page={src.pdfPage}
          bbox={src.bbox ? padBox(src.bbox) : undefined}
          alt={`Original manual page showing the entry for ${t.term}`}
          caption={t.text ?? t.term}
          maxHeight={src.bbox && src.bbox[3] > 300 ? 360 : 140}
        />
      )}
      {show3d && has3d && (
        <PartPreview input={partInput} trigger="auto" compact title={`3D example: ${t.term}`} />
      )}
    </article>
  );
});

export function Component() {
  const { data, loading, missing, error } = useData<GlossaryFile>('synth/glossary');
  const [params, setParams] = useSearchParams();
  const { hash } = useLocation();
  const reduced = useReducedMotion();
  const [qRaw, setQRaw] = useState(params.get('q') ?? '');
  const q = useDebounced(qRaw, 60);
  const cat = (CATEGORIES.some((c) => c.key === params.get('cat')) ? params.get('cat') : 'all') as CatKey;
  const [copied, setCopied] = useState<string | null>(null);
  const [open3dId, setOpen3dId] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const toggle3d = useCallback((id: string) => {
    setOpen3dId((cur) => (cur === id ? null : id));
  }, []);

  const terms = useMemo(() => [...(data?.terms ?? [])].sort(byAlpha), [data]);
  const names = useMemo(() => new Map(terms.map((t) => [t.id, t.term])), [terms]);
  const idx = useMemo(() => indexTerms(terms), [terms]);
  const nameOf = useCallback((id: string) => names.get(id), [names]);
  const counts = useMemo(() => Object.fromEntries(CATEGORIES.map((c) => [c.key, terms.filter(c.match).length])), [terms]);

  const results = useMemo(() => {
    const match = CATEGORIES.find((c) => c.key === cat)!.match;
    return searchTerms(idx, q).filter(match);
  }, [idx, q, cat]);

  const ranked = q.trim().length > 0;
  const groups = useMemo(() => {
    if (ranked) return [];
    const m = new Map<string, GlossaryTerm[]>();
    for (const t of results) {
      const L = letterOf(t.term);
      (m.get(L) ?? m.set(L, []).get(L)!).push(t);
    }
    return LETTERS.filter((L) => m.has(L)).map((L) => ({ letter: L, items: m.get(L)! }));
  }, [results, ranked]);
  const present = useMemo(() => new Set(groups.map((g) => g.letter)), [groups]);

  const hashId = decodeURIComponent(hash.replace(/^#/, ''));
  // Render in slices (the full list is 270 cards). A deep link to a term, or a letter jump, includes its target at once.
  const hashIdx = hashId ? results.findIndex((t) => t.id === hashId || slug(t.term) === hashId) : -1;
  const shown = useProgressiveCount(results.length, { initial: 36, step: 54, resetKey: `${cat}|${q}`, ensure: hashIdx });
  const [jumpAll, setJumpAll] = useState(false);
  const limit = jumpAll ? results.length : shown;
  const visibleGroups = useMemo(() => {
    let budget = limit;
    const out: typeof groups = [];
    for (const g of groups) {
      if (budget <= 0) break;
      out.push(budget >= g.items.length ? g : { letter: g.letter, items: g.items.slice(0, budget) });
      budget -= g.items.length;
    }
    return out;
  }, [groups, limit]);

  const setCat = (c: CatKey) => {
    const next = new URLSearchParams(params);
    if (c === 'all') next.delete('cat'); else next.set('cat', c);
    setParams(next, { replace: true, preventScrollReset: true });
  };
  useEffect(() => {
    const next = new URLSearchParams(params);
    if (q.trim()) next.set('q', q.trim()); else next.delete('q');
    if (next.toString() !== params.toString()) setParams(next, { replace: true, preventScrollReset: true });
  }, [q]); // eslint-disable-line react-hooks/exhaustive-deps

  // /glossary#term: clear any filter that hides it, then scroll to it
  const scrolled = useRef('');
  useEffect(() => {
    if (!data || !hashId || /^letter-/.test(hashId) || scrolled.current === hashId) return;
    const target = terms.find((t) => t.id === hashId || slug(t.term) === hashId);
    if (!target) return;
    if (!results.includes(target)) {
      setQRaw('');
      setCat('all');
      return;
    }
    const el = document.getElementById(target.id);
    if (el) {
      scrolled.current = hashId;
      requestAnimationFrame(() => el.scrollIntoView({ behavior: 'auto', block: 'center' }));
    }
  }, [data, hashId, terms, results]); // eslint-disable-line react-hooks/exhaustive-deps

  const jumpLetter = (L: string) => {
    const id = `letter-${L === '#' ? 'num' : L.toLowerCase()}`;
    const go = () => document.getElementById(id)?.scrollIntoView({ behavior: reduced ? 'auto' : 'smooth', block: 'start' });
    if (document.getElementById(id)) go();
    else {
      // the letter is still waiting to be rendered: render the rest now, then scroll
      setJumpAll(true);
      requestAnimationFrame(() => requestAnimationFrame(go));
    }
  };

  const copy = useCallback((id: string) => {
    const url = `${window.location.origin}${window.location.pathname}#${id}`;
    navigator.clipboard?.writeText(url).catch(() => undefined);
    setCopied(id);
    window.setTimeout(() => setCopied((c) => (c === id ? null : c)), 1600);
  }, []);

  const currentId = terms.find((t) => t.id === hashId || slug(t.term) === hashId)?.id;

  return (
    <Page>
      <PageHeader
        crumbs={[{ label: 'Understand' }, { label: 'Glossary' }]}
        title="Glossary"
        lede="Every term the manual uses, in plain words first. Hover a dotted term anywhere on the site for a quick definition, or look it up here."
      />

      {loading && <Skeleton lines={8} />}
      {(missing || error) && (
        <EmptyState title="The glossary data is not available yet" missing={['data/synth/glossary.json']}>
          The glossary is built from that file. Run the data build once it exists.
        </EmptyState>
      )}

      {data && (
        <>
          <div className={s.toolbar} data-print="hide">
            <div className={s.searchRow}>
              <label className={s.search}>
                <Search aria-hidden="true" />
                <span className="visually-hidden">Search the glossary</span>
                <input
                  ref={inputRef}
                  type="search"
                  value={qRaw}
                  onChange={(e) => setQRaw(e.target.value)}
                  placeholder="Search terms, abbreviations, printed names"
                  autoComplete="off"
                  spellCheck={false}
                  enterKeyHint="search"
                />
                {qRaw && (
                  <button type="button" className={s.clear} aria-label="Clear search" onClick={() => { setQRaw(''); inputRef.current?.focus(); }}>
                    <X aria-hidden="true" />
                  </button>
                )}
              </label>
              <p className={s.count} role="status" aria-live="polite">
                {results.length === terms.length ? `${terms.length} terms` : `${results.length} of ${terms.length} terms`}
              </p>
            </div>
            <div className={s.cats} role="group" aria-label="Filter by kind of term">
              {CATEGORIES.map((c) => (
                <button key={c.key} type="button" className={cx(s.chip, cat === c.key && s.chipOn)} aria-pressed={cat === c.key} onClick={() => setCat(c.key)} title={c.hint}>
                  {c.label} <span className={s.chipN}>{counts[c.key]}</span>
                </button>
              ))}
            </div>
            {!ranked && (
              <nav className={s.az} aria-label="Jump to letter">
                {LETTERS.map((L) =>
                  present.has(L) ? (
                    <button key={L} type="button" className={s.letter} onClick={() => jumpLetter(L)} aria-label={L === '#' ? 'Numbers and symbols' : `Letter ${L}`}>{L}</button>
                  ) : (
                    <span key={L} className={cx(s.letter, s.letterOff)} aria-hidden="true">{L}</span>
                  ),
                )}
              </nav>
            )}
          </div>

          {results.length === 0 ? (
            <EmptyState
              title={`No term matches “${q.trim()}”`}
              compact
              actions={<>
                <Button size="sm" variant="secondary" onClick={() => { setQRaw(''); setCat('all'); }}>Clear filters</Button>
                <Button size="sm" variant="secondary" to={links.partsQuery(q.trim())}>Look in the parts list</Button>
              </>}
            >
              Try a shorter word, the printed abbreviation, or a part number.
            </EmptyState>
          ) : ranked ? (
            <div className={s.list}>
              {results.slice(0, limit).map((t) => (
                <TermCard key={t.id} t={t} q={q} nameOf={nameOf} current={t.id === currentId} onCopy={copy} copied={copied === t.id} show3d={open3dId === t.id} onToggle3d={toggle3d} />
              ))}
            </div>
          ) : (
            visibleGroups.map((g) => (
              <section key={g.letter} className={s.group} aria-labelledby={`letter-${g.letter === '#' ? 'num' : g.letter.toLowerCase()}`}>
                <h2 id={`letter-${g.letter === '#' ? 'num' : g.letter.toLowerCase()}`} className={s.letterHead}>
                  {g.letter}
                  <span className={s.letterN}>{g.items.length}</span>
                </h2>
                <div className={s.list}>
                  {g.items.map((t) => (
                    <TermCard key={t.id} t={t} q="" nameOf={nameOf} current={t.id === currentId} onCopy={copy} copied={copied === t.id} show3d={open3dId === t.id} onToggle3d={toggle3d} />
                  ))}
                </div>
              </section>
            ))
          )}
        </>
      )}
    </Page>
  );
}
