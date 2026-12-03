import { useMemo, useState } from 'react';
import { Link } from 'react-router';
import { ArrowRight, BookOpenCheck, CircleHelp, OctagonAlert, Search } from 'lucide-react';
import type { JourneyProgress } from '../../lib/journey.ts';
import { links } from '../../lib/links.ts';
import { cx } from '../../lib/utils.ts';
import { Button, Callout, Page, PageHeader, Section } from '../../ui/index.ts';
import { GROUPS, symptomForEntry, type Guides, type Tree } from '../guides/shared/model.ts';
import type { EntryPoint, SymptomMap } from '../guides/shared/types.ts';
import { TierLadder } from './Rail.tsx';
import { nodeUrl } from './run.ts';
import s from './Troubleshoot.module.css';

export function StartScreen({
  tree, symptoms, run, notice, guides,
}: {
  tree: Tree;
  symptoms: { all: SymptomMap[] } | undefined;
  run: JourneyProgress | undefined;
  notice: string | null;
  guides: Guides | undefined;
}) {
  const [q, setQ] = useState('');
  const term = q.trim().toLowerCase();
  const match = (e: EntryPoint) => !term || [e.label, e.display, e.group].filter(Boolean).join(' ').toLowerCase().includes(term);
  const urgent = tree.entries.filter((e) => e.urgent && match(e));
  const notSure = tree.entries.find((e) => e.id === 'ep-not-sure');
  const regular = tree.entries.filter((e) => !e.urgent && e !== notSure);
  const groups = GROUPS.map((g) => ({ ...g, items: regular.filter((e) => (e.group ?? 'other') === g.id && match(e)) })).filter((g) => g.items.length);
  const guideHits = useMemo(
    () => (term && guides ? guides.list.filter((j) => `${j.title} ${j.summary?.plain ?? ''}`.toLowerCase().includes(term)).slice(0, 4) : []),
    [term, guides],
  );
  const href = (e: EntryPoint) => {
    const id = symptomForEntry(e, symptoms);
    return id === e.id && e.node ? nodeUrl(e.node) : links.symptom(id);
  };
  const resumeNode = run?.current ? tree.nodes.get(run.current) : undefined;

  return (
    <Page width="wide">
      <PageHeader
        crumbs={[{ label: 'Diagnose' }, { label: 'Troubleshooter' }]}
        title="What is your DSP-A1 doing?"
        docTitle="Troubleshooter"
        lede="Pick the closest. You get one simple question per screen, in everyday words. Checks that need no tools come first; the wizard only asks you to open the case or use a meter when the easy checks run out, and it always says so first."
      />
      {notice && (
        <Callout tone="info" title="Pick a symptom">
          {notice}
        </Callout>
      )}
      {run && resumeNode && (
        <div className={s.resume}>
          <div>
            <span className="label">{run.finished ? 'Your last diagnosis' : 'Continue where you left off'}</span>
            <p className={s.resumeTitle}>{run.notes?.label ?? run.title}</p>
            <p className={s.resumeMeta}>
              {run.finished ? `Result: ${resumeNode.title ?? resumeNode.id}` : `${run.answers.length} answer${run.answers.length === 1 ? '' : 's'} so far · question ${run.answers.length + 1}`}
            </p>
          </div>
          <Button to={nodeUrl(resumeNode.id)} variant="primary" iconRight={<ArrowRight />}>
            {run.finished ? 'See the result' : 'Resume'}
          </Button>
        </div>
      )}

      <label className={s.search}>
        <Search size={18} aria-hidden="true" />
        <span className="visually-hidden">Search the symptoms</span>
        <input type="search" value={q} onChange={(e) => setQ(e.target.value)} placeholder="Describe it: shuts off, hum, display, PS PRT…" />
      </label>

      {urgent.map((e) => (
        <Link key={e.id} to={href(e)} className={cx(s.tile, s.tileUrgent)}>
          <OctagonAlert size={22} aria-hidden="true" />
          <span className={s.tileLabel}>{e.label}</span>
          <span className={s.tileHint}>Unplug it first. Tap here for what to do.</span>
        </Link>
      ))}

      {groups.map((g) => (
        <Section key={g.id} id={`group-${g.id}`} title={g.label} description={g.lede}>
          <ul className={s.tiles}>
            {g.items.map((e) => (
              <li key={e.id}>
                <Link to={href(e)} className={s.tile}>
                  <span className={s.tileLabel}>{e.label}</span>
                  {e.display && <span className={s.tileDisplay}>{e.display}</span>}
                  <ArrowRight size={18} aria-hidden="true" className={s.tileArrow} />
                </Link>
              </li>
            ))}
          </ul>
        </Section>
      ))}

      {term && groups.length === 0 && urgent.length === 0 && (
        <p className={s.panelHint}>No symptom matches “{q}”. Try other words, or start with the general questions below.</p>
      )}
      {guideHits.length > 0 && (
        <Section level={3} title="Repair guides that match">
          <ul className={s.guideHits}>
            {guideHits.map((j) => (
              <li key={j.id}>
                <Link className={s.inline} to={links.guide(j.id)}>
                  <BookOpenCheck size={14} aria-hidden="true" /> {j.title}
                </Link>
              </li>
            ))}
          </ul>
        </Section>
      )}

      {notSure && (
        <Link to={href(notSure)} className={cx(s.tile, s.tileNotSure)}>
          <CircleHelp size={22} aria-hidden="true" />
          <span className={s.tileLabel}>{notSure.label}</span>
          <span className={s.tileHint}>A few general questions narrow it down.</span>
          <ArrowRight size={18} aria-hidden="true" className={s.tileArrow} />
        </Link>
      )}

      <div className={s.startFoot}>
        <TierLadder tree={tree} />
        <section className={s.panel}>
          <h2 className={s.panelTitle}>Already know what is wrong?</h2>
          <p className={s.panelHint}>Go straight to a step-by-step repair. Each one starts with what it costs, what you need and the safety to read first.</p>
          <div>
            <Button to={links.guide()} variant="secondary" icon={<BookOpenCheck />}>
              All repair guides
            </Button>
          </div>
        </section>
      </div>
    </Page>
  );
}
