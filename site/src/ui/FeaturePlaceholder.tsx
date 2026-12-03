import { Link } from 'react-router';
import { CheckCircle2, CircleDashed, Hammer } from 'lucide-react';
import { useDataFiles } from '../lib/data.ts';
import { links } from '../lib/links.ts';
import { Page, PageHeader, Section } from './Page.tsx';
import { Callout } from './Callout.tsx';
import { Card } from './Card.tsx';
import s from './FeaturePlaceholder.module.css';

export interface FeaturePlaceholderProps {
  group: string;
  title: string;
  /** One paragraph: what this section is for. */
  summary: string;
  /** What will live here (bullets). */
  plan: string[];
  /** Data files this section will read (paths relative to data/, regex allowed via `dataPattern`). */
  data?: string[];
  /** Regex sources matching data files (e.g. "^manual/schematic-p\\d+$"). */
  dataPatterns?: string[];
  /** Original manual pdf pages that cover this topic. */
  pages?: [number, number];
}

/** Placeholder page for a section that a feature agent has not built yet. States what will live here. */
export function FeaturePlaceholder({ group, title, summary, plan, data = [], dataPatterns = [], pages }: FeaturePlaceholderProps) {
  const { files, loading } = useDataFiles();
  const present = (p: string) => files.find((f) => f.path === p);
  const matched = dataPatterns.flatMap((re) => files.filter((f) => new RegExp(re).test(f.path)));
  return (
    <Page>
      <PageHeader eyebrow={group} title={title} lede={summary} />
      <Callout tone="info" icon={<Hammer />} title="Being built.">
        This section is not finished yet. Everything below is the plan; the data it needs is listed with its current status.
        Meanwhile the original pages are one click away.
      </Callout>
      <div className={s.grid}>
        <Section title="What will live here" level={3}>
          <ul className={s.plan}>
            {plan.map((p) => <li key={p}>{p}</li>)}
          </ul>
        </Section>
        <Section title="Data status" level={3}>
          {loading ? (
            <p className={s.muted}>Checking…</p>
          ) : (
            <ul className={s.data}>
              {data.map((d) => {
                const f = present(d);
                return (
                  <li key={d} className={f ? s.ok : s.pending}>
                    {f ? <CheckCircle2 aria-hidden="true" /> : <CircleDashed aria-hidden="true" />}
                    <span className="mono">data/{d}.json</span>
                    <span className={s.muted}>{f ? `${(f.bytes / 1024).toFixed(0)} KB` : 'not extracted yet'}</span>
                  </li>
                );
              })}
              {matched.map((f) => (
                <li key={f.path} className={s.ok}>
                  <CheckCircle2 aria-hidden="true" />
                  <span className="mono">data/{f.path}.json</span>
                  <span className={s.muted}>{(f.bytes / 1024).toFixed(0)} KB</span>
                </li>
              ))}
              {dataPatterns.length > 0 && matched.length === 0 && (
                <li className={s.pending}>
                  <CircleDashed aria-hidden="true" />
                  <span className="mono">{dataPatterns.map((p) => p.replace(/^\^|\$$/g, '').replace(/\\d\+/g, 'NN')).join(', ')}</span>
                  <span className={s.muted}>not extracted yet</span>
                </li>
              )}
            </ul>
          )}
        </Section>
      </div>
      {pages && (
        <Card to={links.original(pages[0])} pad="lg" className={s.orig}>
          <span className="label">Original manual</span>
          <strong>Read pdf pages {pages[0]}{pages[1] !== pages[0] ? `–${pages[1]}` : ''} of the factory scan</strong>
          <span className={s.muted}>Zoomable, searchable original pages: the source everything here is built from.</span>
        </Card>
      )}
      <p className={s.muted}>
        <Link to="/" className={s.link}>Back to the bench</Link>
      </p>
    </Page>
  );
}
