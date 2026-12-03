import { useEffect, useMemo, useState, type FormEvent } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router';
import { Search } from 'lucide-react';
import { manualLabel, pdfPageForManual, thumbUrl, useManifest, type PageEntry } from '../../lib/pages.ts';
import { useDebounced } from '../../lib/utils.ts';
import { loadOcrText } from '../../app/search/engine.ts';
import { Button, EmptyState, Page, PageHeader, Section, Skeleton } from '../../ui/index.ts';
import s from './Original.module.css';

interface PageHit { page: number; lines: { i: number; text: string }[]; total: number }

export function Component() {
  const manifest = useManifest();
  const navigate = useNavigate();
  const [params, setParams] = useSearchParams();
  const [q, setQ] = useState(params.get('q') ?? '');
  const dq = useDebounced(q, 200);
  const [hits, setHits] = useState<PageHit[] | null>(null);
  const [ocrMissing, setOcrMissing] = useState(false);
  const [jump, setJump] = useState('');
  const [jumpErr, setJumpErr] = useState('');

  useEffect(() => {
    const t = dq.trim();
    setParams(t ? { q: t } : {}, { replace: true });
    if (t.length < 2) {
      setHits(null);
      return;
    }
    let live = true;
    loadOcrText().then((ocr) => {
      if (!live) return;
      if (!ocr) {
        setOcrMissing(true);
        setHits([]);
        return;
      }
      const nq = t.toLowerCase();
      const out: PageHit[] = [];
      for (const [p, lines] of Object.entries(ocr.pages)) {
        const m = lines.map((text, i) => ({ i, text })).filter((l) => l.text.toLowerCase().includes(nq));
        if (m.length) out.push({ page: Number(p), lines: m.slice(0, 4), total: m.length });
      }
      out.sort((a, b) => a.page - b.page);
      setHits(out);
    });
    return () => {
      live = false;
    };
  }, [dq, setParams]);

  const bySection = useMemo(() => {
    if (!manifest) return [];
    return manifest.sections
      .map((sec) => ({ ...sec, pages: manifest.pages.filter((p) => p.pdfPage >= sec.from && p.pdfPage <= sec.to) }))
      .filter((sec) => sec.pages.length > 0);
  }, [manifest]);

  const onJump = (e: FormEvent) => {
    e.preventDefault();
    const v = jump.trim().toLowerCase();
    const pdf = /^(?:pdf\s*)(\d+)$/.exec(v);
    const n = Number(v.replace(/^p\.?\s*/, ''));
    const target = pdf ? Number(pdf[1]) : Number.isFinite(n) ? pdfPageForManual(manifest, n) : undefined;
    if (target && manifest?.pages.some((p) => p.pdfPage === target)) navigate(`/original/${target}`);
    else setJumpErr(`No page “${jump}”. Type a printed page number (1–104) or “pdf 61”.`);
  };

  const total = hits?.reduce((a, h) => a + h.total, 0) ?? 0;

  return (
    <Page width="wide">
      <PageHeader
        eyebrow="Reference"
        title="Original manual"
        lede="The factory service manual exactly as scanned: 90 pages, every one zoomable and searchable. Everything else on this site is built from these pages and links back to them."
      />
      <div className={s.tools}>
        <label className={s.searchBox}>
          <Search size={16} aria-hidden="true" />
          <span className="visually-hidden">Search the text of the original scan</span>
          <input type="search" value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search the scanned text, e.g. IDLING, R333, PROTECTION" />
        </label>
        <form className={s.jump} onSubmit={onJump}>
          <label htmlFor="jump-page" className={s.jumpLabel}>Go to page</label>
          <input id="jump-page" className={s.jumpInput} value={jump} onChange={(e) => { setJump(e.target.value); setJumpErr(''); }} placeholder="73" inputMode="text" aria-describedby={jumpErr ? 'jump-err' : undefined} />
          <Button type="submit" variant="secondary">Open</Button>
        </form>
      </div>
      {jumpErr && <p id="jump-err" role="alert" className={s.err}>{jumpErr}</p>}

      {hits ? (
        <Section title={hits.length ? `${total} matches on ${hits.length} pages` : 'No matches'} aside="OCR of a scan: misreads happen (0/O, 1/I, 5/S). Try a shorter fragment.">
          {ocrMissing && <EmptyState title="Search text not built" missing={['data/ocr/text.json']}>Run <code>npm run data</code> to build the OCR search files.</EmptyState>}
          <ul className={s.hits}>
            {hits.map((h) => {
              const p = manifest?.pages.find((x) => x.pdfPage === h.page);
              return (
                <li key={h.page}>
                  <Link to={`/original/${h.page}?q=${encodeURIComponent(dq.trim())}&line=${h.lines[0]!.i}`} className={s.hit}>
                    <img src={thumbUrl(h.page)} alt="" className={s.hitThumb} loading="lazy" width={80} height={p ? Math.round((80 * p.thumb[1]) / p.thumb[0]) : 113} />
                    <span className={s.hitBody}>
                      <span className={s.hitHead}>
                        <span className="mono">{manualLabel(p?.manualPage, h.page)}</span> · {p?.title} <span className={s.dim}>· pdf p.{h.page} · {h.total} {h.total === 1 ? 'match' : 'matches'}</span>
                      </span>
                      {h.lines.map((l) => (
                        <span key={l.i} className={s.snippet}><Mark text={l.text} q={dq.trim()} /></span>
                      ))}
                    </span>
                  </Link>
                </li>
              );
            })}
          </ul>
        </Section>
      ) : !manifest ? (
        <Skeleton lines={6} height={24} />
      ) : (
        bySection.map((sec) => (
          <Section key={sec.id} id={`sec-${sec.id}`} title={sec.title} aside={`pdf pages ${sec.from}${sec.to !== sec.from ? `–${sec.to}` : ''}`}>
            <ul className={s.grid}>
              {sec.pages.map((p) => <Thumb key={p.pdfPage} p={p} />)}
            </ul>
          </Section>
        ))
      )}
    </Page>
  );
}

function Thumb({ p }: { p: PageEntry }) {
  return (
    <li>
      <Link to={`/original/${p.pdfPage}`} className={s.card} aria-label={`Manual ${manualLabel(p.manualPage, p.pdfPage)}, ${p.title}, pdf page ${p.pdfPage}`}>
        <span className={s.thumbFrame}>
          <img src={thumbUrl(p.pdfPage)} alt="" loading="lazy" decoding="async" width={p.thumb[0]} height={p.thumb[1]} className={s.thumb} />
        </span>
        <span className={s.cardMeta}>
          <span className={s.mp}>{manualLabel(p.manualPage, p.pdfPage)}</span>
          <span className={s.pdf}>pdf {p.pdfPage}</span>
        </span>
        <span className={s.cardTitle}>{p.title}</span>
      </Link>
    </li>
  );
}

export function Mark({ text, q }: { text: string; q: string }) {
  if (!q) return <>{text}</>;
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
