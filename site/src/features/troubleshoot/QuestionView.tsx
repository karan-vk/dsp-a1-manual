import { Link } from 'react-router';
import type { JourneyProgress } from '../../lib/journey.ts';
import { links } from '../../lib/links.ts';
import type { DiagFile } from '../../lib/types.ts';
import { Callout, QuestionCard, VideoChip } from '../../ui/index.ts';
import { Chips } from '../guides/shared/Prov.tsx';
import { firstSentence, OPENING_TIERS, VIDEO_TITLE, videoBase, type Tree } from '../guides/shared/model.ts';
import type { Answer, DiagRef, TreeNode } from '../guides/shared/types.ts';
import { CausesCard, DisplayCard, ManualCausesCard, TierLadder } from './Rail.tsx';
import s from './Troubleshoot.module.css';

const STAGE: Record<string, string> = {
  'no-tools': 'no-tools',
  diag: 'Built-in self-test · no tools',
  'basic-tools': 'Simple tools',
  meter: 'multimeter',
  technician: 'advanced',
};

/** Split an instruction paragraph into steps (sentences). */
export function sentences(text: string): string[] {
  return text
    .split(/(?<=[.!?])\s+(?=[A-Z0-9“"])/)
    .map((x) => x.trim())
    .filter(Boolean);
}

export function DiagLink({ d }: { d: DiagRef }) {
  const no = typeof d.menu === 'number' ? d.menu : undefined;
  return (
    <Link className={s.inline} to={links.diagMenu(no, no ? d.subMenu : undefined)}>
      {no ? `DIAG menu ${no}${d.subMenu ? ` · ${d.subMenu}` : ''}` : `DIAG mode${d.what ? ` · ${d.what}` : ''}`} · how to use it →
    </Link>
  );
}

const looksLikeDisplay = (label: string) => /^[A-Z0-9 :%.]+$/.test(label.replace(/\bn%/, '0%'));

export function QuestionView({
  node, tree, run, diag, onAnswer, onEditTrail,
}: {
  node: TreeNode;
  tree: Tree;
  run: JourneyProgress;
  diag: DiagFile | undefined;
  onAnswer: (a: Answer) => void;
  onEditTrail: (i: number) => void;
}) {
  const answers = node.answers ?? [];
  const real = answers.filter((a) => !a.notSure);
  const unsure = answers.find((a) => a.notSure);
  const tier = node.tier ? tree.tierById.get(node.tier) : undefined;
  const opens = node.tier ? OPENING_TIERS.has(node.tier) : false;
  const startEntry = run.notes?.start ? tree.entryByNode.get(run.notes.start) : undefined;
  const trail = run.answers.map((a) => ({ question: firstSentence(a.question, 64) ?? a.node, answer: a.label ?? a.value }));
  const vbase = node.kind === 'external' ? videoBase(node.url) : undefined;

  return (
    <div className={s.layout}>
      <div className={s.main}>
        {opens && (
          <Callout
            tone={node.tier === 'basic-tools' ? 'warn' : 'danger'}
            title={node.tier === 'basic-tools' ? 'Safety level: the cover may come off.' : 'Safety level: live work inside the unit.'}
          >
            {tier?.plain}{' '}
            {node.tier === 'basic-tools'
              ? 'Pull the mains plug before any screw comes out, and do not rely on the POWER key.'
              : 'Mains voltages and charged power-amp rails are exposed. If you are not used to live mains work, choose “Not sure / can’t check” and the wizard takes a safer route.'}{' '}
            <Link className={s.inline} to={links.safety()}>
              Safety first →
            </Link>
          </Callout>
        )}
        <QuestionCard
          id={node.id}
          question={node.question ?? node.id}
          why={node.whyWeAsk}
          stage={node.tier ? (STAGE[node.tier] ?? tier?.label) : undefined}
          progress={`Question ${run.answers.length + 1}`}
          trail={trail}
          onEditTrail={onEditTrail}
          columns={node.readingList ? 2 : undefined}
          answers={real.map((a) => ({
            value: a.id,
            label: a.label ?? a.id,
            hint: a.detail,
            mono: Boolean(node.readingList && a.label && looksLikeDisplay(a.label)),
          }))}
          notSure={
            unsure
              ? {
                  label: unsure.label ?? 'Not sure / can’t check',
                  value: unsure.id,
                  help: unsure.how ? <p className={s.helpText}>{unsure.how}</p> : undefined,
                  hint: unsure.how ? 'Show me another way' : undefined,
                  continueLabel: 'Take the other route',
                }
              : false
          }
          onAnswer={(v) => {
            const a = answers.find((x) => x.id === v);
            if (a) onAnswer(a);
          }}
          footer={
            <span className={s.footerRow}>
              <Chips of={node} what="this question" max={2} />
              {vbase && typeof node.t === 'number' && <VideoChip url={vbase} t={node.t} label="see it in the video" title={VIDEO_TITLE} />}
            </span>
          }
        >
          {node.do && (
            <div className={s.doBox}>
              <span className="label">Do this</span>
              <ol className={s.doList}>
                {sentences(node.do).map((x, i) => (
                  <li key={i}>{x}</li>
                ))}
              </ol>
            </div>
          )}
          {node.help && (
            <p className={s.helpText}>
              <span className="label">How to check</span> {node.help}
            </p>
          )}
          {node.diag && <DiagLink d={node.diag} />}
        </QuestionCard>
      </div>
      <aside className={s.rail} aria-label="About this diagnosis">
        <DisplayCard node={node} diag={diag} display={startEntry?.display} />
        <CausesCard tree={tree} run={run} />
        <ManualCausesCard diag={diag} symptom={run.notes?.symptom} />
        <TierLadder tree={tree} current={node.tier} />
      </aside>
    </div>
  );
}
