import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { useLocation, useNavigate, useParams } from 'react-router';
import { Page, PageHeader, EmptyState, Skeleton, Segmented, SourceChip } from '../../ui/index.ts';
import { useData } from '../../lib/data.ts';
import { useLevel, useSettings, type Level } from '../../lib/settings.ts';
import { cx, useReducedMotion } from '../../lib/utils.ts';
import { BoardMap } from './BoardMap.tsx';
import { ChapterView, ProtectionMessages } from './ChapterView.tsx';
import { useGlossaryEntries } from './linkify.tsx';
import { SignalOverview } from './SignalOverview.tsx';
import type { HiwFile, HiwKeyPart } from './types.ts';
import s from './HowItWorks.module.css';

export function Component() {
  const { data, loading, missing, error } = useData<HiwFile>('synth/how-it-works');
  const glossary = useGlossaryEntries();
  const level = useLevel();
  const setLevel = useSettings((st) => st.setLevel);
  const reduced = useReducedMotion();
  const navigate = useNavigate();
  const { topic } = useParams();
  const { hash, pathname } = useLocation();
  const [active, setActive] = useState<string>('');
  const railRef = useRef<HTMLElement>(null);

  const chapters = data?.chapters ?? [];
  const allParts = useMemo<HiwKeyPart[]>(() => chapters.flatMap((c) => c.keyParts ?? []), [chapters]);
  const bigPicture = chapters.find((c) => c.id === 'big-picture');

  const goTo = useCallback(
    (id: string) => {
      const el = document.getElementById(id);
      if (el) el.scrollIntoView({ behavior: reduced ? 'auto' : 'smooth', block: 'start' });
      navigate({ pathname: '/how-it-works', hash: `#${id}` }, { replace: true, preventScrollReset: true });
    },
    [navigate, reduced],
  );

  // Deep link: /how-it-works/:topic or /how-it-works#topic
  const target = topic ?? decodeURIComponent(hash.replace(/^#/, ''));
  const jumped = useRef('');
  useEffect(() => {
    if (!data || !target || jumped.current === target) return;
    const el = document.getElementById(target);
    if (el && chapters.some((c) => c.id === target)) {
      jumped.current = target;
      requestAnimationFrame(() => el.scrollIntoView({ block: 'start' }));
      if (topic) navigate({ pathname: '/how-it-works', hash: `#${topic}` }, { replace: true, preventScrollReset: true });
    }
  }, [data, target, topic, chapters, navigate, pathname]);

  // Which chapter is being read
  useEffect(() => {
    if (chapters.length === 0) return;
    const els = chapters.map((c) => document.getElementById(c.id)).filter((e): e is HTMLElement => e != null);
    const inView = new Set<string>();
    const io = new IntersectionObserver(
      (entries) => {
        for (const e of entries) {
          if (e.isIntersecting) inView.add(e.target.id);
          else inView.delete(e.target.id);
        }
        const first = els.find((el) => inView.has(el.id));
        if (first) setActive(first.id);
      },
      { rootMargin: '-15% 0px -70% 0px', threshold: 0 },
    );
    els.forEach((e) => io.observe(e));
    return () => io.disconnect();
  }, [chapters]);

  // keep the active chip in view on the phone strip
  useEffect(() => {
    const nav = railRef.current;
    const el = nav?.querySelector<HTMLElement>('[aria-current="true"]');
    if (!nav || !el || nav.scrollWidth <= nav.clientWidth) return;
    nav.scrollTo({ left: el.offsetLeft - nav.clientWidth / 2 + el.clientWidth / 2, behavior: reduced ? 'auto' : 'smooth' });
  }, [active, reduced]);

  return (
    <Page>
      <PageHeader
        crumbs={[{ label: 'Understand' }, { label: 'How it works' }]}
        title="How the DSP-A1 works"
        docTitle="How it works"
        lede="Follow the sound from the input jack to the speaker. Each chapter explains one stage in plain words, shows the real pages it comes from, names the parts that matter, and ends with what goes wrong there."
        actions={
          <Segmented<Level>
            label="Reading level"
            size="sm"
            value={level}
            onChange={setLevel}
            options={[{ value: 'beginner', label: 'Beginner' }, { value: 'technician', label: 'Technician' }]}
          />
        }
      />

      {loading && (
        <div role="status" aria-label="Loading">
          <Skeleton lines={6} />
        </div>
      )}
      {(missing || error) && (
        <EmptyState title="The explainer text has not been generated yet" missing={['data/synth/how-it-works.json']}>
          This page is built from that file. Run the data build once it exists.
        </EmptyState>
      )}

      {data && (
        <>
          <SignalOverview source={bigPicture?.claims?.[0]} onChapter={goTo} />

          <div className={s.layout}>
            <nav ref={railRef} className={s.rail} aria-label="Chapters">
              <span className={cx('label', s.railLabel)}>Chapters</span>
              <ol className={s.railList}>
                {chapters.map((c, i) => (
                  <li key={c.id}>
                    <a
                      href={`#${c.id}`}
                      className={cx(s.railLink, active === c.id && s.railOn)}
                      aria-current={active === c.id ? 'true' : undefined}
                      onClick={(e) => {
                        e.preventDefault();
                        goTo(c.id);
                      }}
                    >
                      <span className={s.railNum}>{String(i + 1).padStart(2, '0')}</span>
                      <span className={s.railText}>{c.title}</span>
                    </a>
                  </li>
                ))}
              </ol>
            </nav>

            <div className={s.chapters}>
              {chapters.map((c, i) => (
                <ChapterView
                  key={c.id}
                  chapter={c}
                  index={i}
                  glossary={glossary}
                  extra={
                    c.id === 'protection' ? <ProtectionMessages chapter={c} /> : c.id === 'board-map' ? <BoardMap chapter={c} allKeyParts={allParts} /> : undefined
                  }
                />
              ))}
              <p className={s.end}>
                Every statement above is synthesised from the service manual. The chip after it shows where it came from: a solid chip opens the scanned page, a dashed one explains the reasoning.{' '}
                <SourceChip kind="general" basis="Chapter text is written for this site from the manual's pages; each claim carries its own source." confidence="high">about the sources</SourceChip>
              </p>
            </div>
          </div>
        </>
      )}
    </Page>
  );
}
