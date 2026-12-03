/* Right rail of the wizard: what the display shows, likely causes re-ranked by the answers, the manual's own
 * cause list for this symptom, and the ladder of check levels. */
import { Link } from 'react-router';
import { ArrowRight } from 'lucide-react';
import type { JourneyProgress } from '../../lib/journey.ts';
import { links, slug } from '../../lib/links.ts';
import { SYMPTOMS } from '../../lib/symptoms.ts';
import type { DiagFile } from '../../lib/types.ts';
import { cx } from '../../lib/utils.ts';
import { FLDisplay, SourceChip } from '../../ui/index.ts';
import { Chips } from '../guides/shared/Prov.tsx';
import type { Tree } from '../guides/shared/model.ts';
import type { Cause, TreeNode } from '../guides/shared/types.ts';
import s from './Troubleshoot.module.css';

/** Qualitative re-ranking: each answer's raises (+1) and lowers (−1). No percentages. */
export function rankCauses(tree: Tree, run: JourneyProgress | undefined): { more: Cause[]; less: Cause[] } {
  const score = new Map<string, number>();
  for (const a of run?.answers ?? []) {
    const ans = tree.nodes.get(a.node)?.answers?.find((x) => x.id === a.value);
    for (const c of ans?.raises ?? []) score.set(c, (score.get(c) ?? 0) + 1);
    for (const c of ans?.lowers ?? []) score.set(c, (score.get(c) ?? 0) - 1);
  }
  const entries = [...score.entries()].filter(([id]) => tree.causes.has(id));
  const more = entries.filter(([, v]) => v > 0).sort((a, b) => b[1] - a[1]).map(([id]) => tree.causes.get(id)!);
  const less = entries.filter(([, v]) => v < 0).map(([id]) => tree.causes.get(id)!);
  return { more, less };
}

export function CausesCard({ tree, run, current }: { tree: Tree; run: JourneyProgress | undefined; current?: TreeNode }) {
  const { more, less } = rankCauses(tree, run);
  if (!more.length && !less.length) return null;
  return (
    <section className={s.panel} aria-labelledby="likely-causes">
      <h2 id="likely-causes" className={s.panelTitle}>
        What your answers point to
      </h2>
      <p className={s.panelHint}>Ranked by your answers so far, most likely first. A guess that sharpens with each answer, not a verdict.</p>
      {more.length > 0 && (
        <ol className={s.causes}>
          {more.slice(0, 5).map((c) => (
            <li key={c.id} className={cx(s.cause, current?.journey && c.journey === current.journey && s.causeHit)}>
              <div className={s.causeHead}>
                <span className={s.causeLabel}>{c.label}</span>
                <Chips of={c} what={c.label} max={1} />
              </div>
              {c.plain && <p className={s.causeText}>{c.plain}</p>}
              {c.journey && (
                <Link className={s.inline} to={links.guide(c.journey)}>
                  Repair guide <ArrowRight size={12} aria-hidden="true" />
                </Link>
              )}
            </li>
          ))}
        </ol>
      )}
      {less.length > 0 && (
        <p className={s.less}>
          <span className="label">Less likely now</span> {less.map((c) => c.label).join(' · ')}
        </p>
      )}
    </section>
  );
}

/** The manual's "trouble causes" list when the run started from one of its five symptoms. */
export function ManualCausesCard({ diag, symptom }: { diag: DiagFile | undefined; symptom: string | undefined }) {
  const manual = SYMPTOMS.find((x) => x.id === symptom)?.manual;
  const tc = manual ? diag?.troubleCauses?.find((t) => t.symptom === manual) : undefined;
  if (!tc?.causes?.length) return null;
  return (
    <section className={s.panel} aria-labelledby="manual-causes">
      <h2 id="manual-causes" className={s.panelTitle}>
        Where the manual says to look <SourceChip src={tc.src} what="trouble causes" />
      </h2>
      <ol className={s.manualList}>
        {tc.causes.map((c, i) => (
          <li key={i}>
            <span>{c.title}</span>
            <span className={s.manualMeta}>
              {(c.menus ?? []).map((m) => (
                <Link key={m} to={links.diagMenu(m)} className={s.inline}>
                  DIAG {m}
                </Link>
              ))}
              <SourceChip src={c.src} what={c.title} />
            </span>
          </li>
        ))}
      </ol>
    </section>
  );
}

/** What the front display shows for this question (readings list) or for this entry (protection message). */
export function DisplayCard({ node, diag, display }: { node: TreeNode; diag: DiagFile | undefined; display?: string }) {
  const prot = display ? diag?.protection?.displays?.find((d) => slug(d.id) === slug(display)) : undefined;
  if (node.readingList && diag?.opening?.flLines) {
    return (
      <section className={s.panel} aria-label="The display at the start of DIAG">
        <span className="label">The display, first 2 seconds of DIAG</span>
        <FLDisplay lines={diag.opening.flLines} label={`Display: ${diag.opening.flLines.join(' / ')}`} />
        <p className={s.panelHint}>
          This is what a unit with no stored shutdown shows. If it ever shut itself down, line 2 shows the reason instead, for example:
        </p>
        <div className={s.flGrid}>
          {(diag.protection?.displays ?? []).slice(0, 4).map((d) => (
            <FLDisplay key={d.id} lines={d.flLines} dot={2} label={`Display: ${d.flLines.join(' / ')}`} />
          ))}
        </div>
        <SourceChip src={diag.opening.src} what="opening message" />
      </section>
    );
  }
  if (prot) {
    return (
      <section className={s.panel} aria-label="The message you saw">
        <span className="label">The message you saw</span>
        <FLDisplay lines={prot.flLines} label={`Display: ${prot.flLines.join(' / ')}`} />
        {prot.beginner && <p className={s.panelHint}>{prot.beginner}</p>}
        <span className={s.rowWrap}>
          <SourceChip of={prot} what={prot.id} />
          <Link className={s.inline} to={links.protection(prot.id)}>
            About this message <ArrowRight size={12} aria-hidden="true" />
          </Link>
        </span>
      </section>
    );
  }
  return null;
}

export function TierLadder({ tree, current }: { tree: Tree; current?: string }) {
  if (!tree.tiers.length) return null;
  return (
    <section className={s.panel} aria-labelledby="tiers">
      <h2 id="tiers" className={s.panelTitle}>
        How the checks are ordered
      </h2>
      <ol className={s.tiers}>
        {tree.tiers.map((t) => (
          <li key={t.id} className={cx(s.tier, t.id === current && s.tierOn)} aria-current={t.id === current ? 'step' : undefined}>
            <span className={s.tierLabel}>{t.label}</span>
            <span className={s.tierText}>{t.plain}</span>
          </li>
        ))}
      </ol>
    </section>
  );
}
