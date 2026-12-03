import { useMemo, useState } from 'react';
import { Link, useSearchParams } from 'react-router';
import { ArrowRight, Search, Stethoscope } from 'lucide-react';
import { useJourneys, type JourneyProgress } from '../../lib/journey.ts';
import { links } from '../../lib/links.ts';
import { cx } from '../../lib/utils.ts';
import { Badge, Button, EmptyState, Page, PageHeader, Section, Segmented, Skeleton } from '../../ui/index.ts';
import { EVIDENCE, safetyOf, useGuides, useSymptomMap } from './shared/model.ts';
import type { Journey } from './shared/types.ts';
import s from './Guides.module.css';

/** Areas for the index (editorial grouping; a guide not listed lands in "More guides"). */
export const AREAS: { id: string; title: string; lede: string; ids: string[] }[] = [
  {
    id: 'classic',
    title: 'The classic DSP-A1 faults',
    lede: 'The repairs owners report most, three of them filmed start to finish.',
    ids: ['j-display-flicker', 'j-settings-forgotten', 'j-main-lr-silent', 'j-display-second-line'],
  },
  {
    id: 'protection',
    title: 'It switches itself off',
    lede: 'One guide per protection message the display can show.',
    ids: ['j-protect-i', 'j-protect-ps', 'j-protect-dc', 'j-protect-tmp'],
  },
  {
    id: 'power',
    title: 'Power',
    lede: 'Dead units, fuses, and waking up an amplifier that has been stored.',
    ids: ['j-wont-turn-on', 'j-fuses', 'j-first-power-up'],
  },
  {
    id: 'sound',
    title: 'Sound',
    lede: 'Silent channels, relays, hum, digital inputs, effects, crackle.',
    ids: ['j-one-channel-silent', 'j-speaker-relays', 'j-hum', 'j-no-digital', 'j-pro-logic', 'j-effects-wrong', 'j-clean-controls'],
  },
  {
    id: 'front',
    title: 'Front panel, display and video',
    lede: 'Dim or dark display, dead buttons or remote, missing on-screen menus.',
    ids: ['j-display-dark-dim', 'j-buttons-remote', 'j-video-osd'],
  },
  {
    id: 'procedures',
    title: 'Procedures and maintenance',
    lede: 'The self-test, opening the case, the fan, bias and the checks after a refurbishment.',
    ids: ['j-diag-mode', 'j-opening-unit', 'j-fan', 'j-idling-current', 'j-after-refurb'],
  },
];

export const areaOf = (id: string) => AREAS.find((a) => a.ids.includes(id));

type GroupBy = 'area' | 'symptom';

export function Component() {
  const { data, loading, missing } = useGuides();
  const sym = useSymptomMap();
  const [params, setParams] = useSearchParams();
  const by: GroupBy = params.get('by') === 'symptom' ? 'symptom' : 'area';
  const [q, setQ] = useState(params.get('q') ?? '');
  const progress = useJourneys({ kind: 'guide' });
  const progById = useMemo(() => new Map(progress.map((p) => [p.id, p])), [progress]);

  const filtered = useMemo(() => {
    const list = data?.list ?? [];
    const t = q.trim().toLowerCase();
    if (!t) return list;
    return list.filter((j) =>
      [j.title, j.summary?.plain, j.summary?.skill, ...(j.summary?.boards ?? []), ...(j.parts ?? []).map((p) => `${p.ref} ${p.partNo ?? ''}`)]
        .filter(Boolean)
        .join(' ')
        .toLowerCase()
        .includes(t),
    );
  }, [data, q]);

  const groups = useMemo(() => {
    if (!data) return [];
    const ids = new Set(filtered.map((j) => j.id));
    if (by === 'area') {
      const used = new Set<string>();
      const out = AREAS.map((a) => {
        a.ids.forEach((id) => used.add(id));
        return { id: a.id, title: a.title, lede: a.lede, items: a.ids.map((id) => data.byId.get(id)).filter((j): j is Journey => Boolean(j) && ids.has(j!.id)) };
      });
      const rest = filtered.filter((j) => !used.has(j.id));
      if (rest.length) out.push({ id: 'more', title: 'More guides', lede: '', items: rest });
      return out.filter((g) => g.items.length);
    }
    const bySym = new Map<string, Journey[]>();
    for (const j of filtered) {
      const keys = j.symptoms?.length ? j.symptoms : ['_none'];
      for (const k of keys) bySym.set(k, [...(bySym.get(k) ?? []), j]);
    }
    const label = (id: string) => sym.data?.byId.get(id)?.label ?? SYMPTOM_LABELS[id] ?? id;
    return [...bySym.entries()]
      .sort(([a], [b]) => (a === '_none' ? 1 : b === '_none' ? -1 : label(a).localeCompare(label(b))))
      .map(([k, items]) => ({
        id: k,
        title: k === '_none' ? 'Procedures you may need along the way' : label(k),
        lede: k === '_none' ? '' : '',
        symptom: k === '_none' ? undefined : k,
        items,
      }));
  }, [data, filtered, by, sym.data]);

  const inProgress = progress.filter((p) => !p.finished && data?.byId.has(p.id) && Object.keys(p.done).length > 0).slice(0, 3);

  return (
    <Page width="wide">
      <PageHeader
        crumbs={[{ label: 'Diagnose' }, { label: 'Repair guides' }]}
        title="Repair guides"
        lede="Step-by-step repairs in plain words, like a repair video you can pause: what it costs, what you need, the safety to read first, one action per step with the real part shown on the manual's pages, and a test after each fix."
        actions={
          <Button to={links.symptom()} variant="secondary" icon={<Stethoscope />}>
            Not sure what is wrong? Ask the wizard
          </Button>
        }
      />
      {loading && <Skeleton lines={8} label="Loading repair guides" />}
      {missing && <EmptyState title="The repair guides are not available yet" missing={['data/synth/journeys.json']} />}
      {data && (
        <>
          {inProgress.length > 0 && (
            <section className={s.resume} aria-label="Continue where you left off">
              <span className="label">Continue where you left off</span>
              <ul className={s.resumeList}>
                {inProgress.map((p) => {
                  const j = data.byId.get(p.id)!;
                  return (
                    <li key={p.id}>
                      <Link to={links.guide(p.id)} className={s.resumeItem}>
                        <span className={s.resumeTitle}>{j.title}</span>
                        <span className={s.resumeMeta}>
                          {Object.keys(p.done).length} of {j.steps?.length ?? p.total ?? '?'} steps done
                        </span>
                        <ArrowRight size={16} aria-hidden="true" />
                      </Link>
                    </li>
                  );
                })}
              </ul>
            </section>
          )}
          <div className={s.toolbar} data-print="hide">
            <label className={s.search}>
              <Search size={16} aria-hidden="true" />
              <span className="visually-hidden">Search the guides</span>
              <input
                type="search"
                value={q}
                placeholder="Search: display, C21, relay, hum…"
                onChange={(e) => setQ(e.target.value)}
              />
            </label>
            <Segmented<GroupBy>
              label="Group guides"
              value={by}
              onChange={(v) => {
                const next = new URLSearchParams(params);
                if (v === 'area') next.delete('by');
                else next.set('by', v);
                setParams(next, { replace: true });
              }}
              options={[
                { value: 'area', label: 'By area' },
                { value: 'symptom', label: 'By symptom' },
              ]}
            />
            <span className={s.count} aria-live="polite">
              {filtered.length} of {data.list.length} guides
            </span>
          </div>
          {groups.length === 0 && <EmptyState compact title={`No guide matches “${q}”`} actions={<Button onClick={() => setQ('')}>Clear the search</Button>} />}
          {groups.map((g) => (
            <Section
              key={g.id}
              id={g.id}
              title={g.title}
              description={g.lede || undefined}
              aside={
                'symptom' in g && g.symptom ? (
                  <Link className={s.asideLink} to={links.symptom(g.symptom as string)}>
                    Diagnose this first <ArrowRight size={14} aria-hidden="true" />
                  </Link>
                ) : undefined
              }
            >
              <ul className={s.grid}>
                {g.items.map((j) => (
                  <li key={j.id}>
                    <GuideCard j={j} progress={progById.get(j.id)} />
                  </li>
                ))}
              </ul>
            </Section>
          ))}
        </>
      )}
    </Page>
  );
}

const SYMPTOM_LABELS: Record<string, string> = {
  'shuts-off': 'Turns on, then shuts off',
  'no-digital': 'No digital sound',
  'no-ac3': 'AC-3 sound is not produced',
  'no-pro-logic': 'Pro Logic sound is not produced',
  'no-effect': 'Effect sound is not produced',
};

export function GuideCard({ j, progress, compact }: { j: Journey; progress?: JourneyProgress; compact?: boolean }) {
  const safe = safetyOf(j.safetyLevel);
  const ev = EVIDENCE[j.evidence?.strength ?? ''];
  const total = j.steps?.length ?? 0;
  const done = progress ? Object.keys(progress.done).filter((k) => (j.steps ?? []).some((st) => `s${st.n}` === k)).length : 0;
  const boards = (j.summary?.boards ?? []).filter((b) => !/^(all|none)/i.test(b));
  return (
    <Link to={links.guide(j.id)} className={cx(s.card, compact && s.cardCompact)}>
      <span className={s.cardTitle}>{j.title}</span>
      {!compact && j.summary?.plain && <span className={s.cardText}>{j.summary.plain}</span>}
      <dl className={s.facts}>
        {j.summary?.skill && (
          <div>
            <dt>Skill</dt>
            <dd>{j.summary.skill}</dd>
          </div>
        )}
        {j.summary?.time && (
          <div>
            <dt>Time</dt>
            <dd>{j.summary.time}</dd>
          </div>
        )}
        {j.summary?.cost && (
          <div>
            <dt>Cost</dt>
            <dd>{j.summary.cost}</dd>
          </div>
        )}
      </dl>
      <span className={s.badges}>
        {safe && (
          <Badge tone={safe.tone === 'ok' ? 'neutral' : safe.tone} title={safe.plain}>
            {safe.label}
          </Badge>
        )}
        {boards.map((b) => (
          <Badge key={b} mono tone="signal">
            {b}
          </Badge>
        ))}
        {ev && !compact && <Badge tone="neutral">{ev.label}</Badge>}
        {total > 0 && progress && (
          <Badge tone={progress.finished || done >= total ? 'ok' : 'accent'}>
            {progress.finished || done >= total ? 'Done' : `Step ${Math.min(done + 1, total)} of ${total}`}
          </Badge>
        )}
      </span>
    </Link>
  );
}
