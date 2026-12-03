/*
 * The wizard run, stored in the active case file as journey "wizard" (lib/journey.ts):
 *   answers:  the trail, oldest first (node, answer id, labels as shown)
 *   current:  the node on screen
 *   notes:    { start, label, symptom, report } of this run
 *   url:      /troubleshoot?node=<current>, so the workbench's "resume" opens the right screen
 * Reaching an outcome finishes the run and adds one line to the case log.
 */
import { addLog, ensureCase, useCaseStore } from '../../lib/case.ts';
import { getJourney, resetJourney, updateJourney, useJourneyProgress, type JourneyMeta } from '../../lib/journey.ts';
import type { Answer, TreeNode } from '../guides/shared/types.ts';

export const WIZ = 'wizard';
export const nodeUrl = (node: string) => `/troubleshoot?node=${encodeURIComponent(node)}`;

const meta = (title?: string, node?: string): JourneyMeta => ({ kind: 'wizard', title, url: node ? nodeUrl(node) : undefined });
const now = () => new Date().toISOString();

export const useRun = () => useJourneyProgress(WIZ);
export const getRun = () => getJourney(WIZ);

export function startRun(node: string, label: string, opts: { symptom?: string; report?: string; deepLink?: boolean } = {}) {
  resetJourney(WIZ);
  const title = `Diagnosis: ${label}`;
  updateJourney(WIZ, meta(title, node), (p) => ({
    ...p,
    current: node,
    answers: [],
    finished: undefined,
    notes: { start: node, label, ...(opts.symptom ? { symptom: opts.symptom } : {}), ...(opts.report ? { report: opts.report } : {}) },
  }));
  if (opts.deepLink) {
    addLog(`Opened the diagnosis wizard at step “${node}” from a link.`);
    return;
  }
  // the symptom goes on the case's symptom chips too
  const id = ensureCase();
  const st = useCaseStore.getState();
  const c = st.cases[id];
  if (c && !c.symptoms.includes(label)) st.updateCase(id, { symptoms: [...c.symptoms, label] });
  addLog(`Started the diagnosis wizard: “${label}”.`);
}

export function answerRun(q: TreeNode, a: Answer) {
  const next = a.next;
  if (!next) return;
  const prev = getRun();
  updateJourney(WIZ, meta(prev?.title, next), (p) => {
    const i = p.answers.findIndex((x) => x.node === q.id);
    const trail = i >= 0 ? p.answers.slice(0, i) : p.answers;
    return {
      ...p,
      answers: [...trail, { node: q.id, value: a.id, label: a.label, question: q.question, at: now() }],
      current: next,
      finished: undefined,
    };
  });
}

/** Change the answer at `index`: drop it and everything after, go back to that question. */
export function backToRun(index: number) {
  const prev = getRun();
  const node = prev?.answers[index]?.node;
  if (!prev || !node) return;
  updateJourney(WIZ, meta(prev.title, node), (p) => ({ ...p, answers: p.answers.slice(0, index), current: node, finished: undefined }));
}

export function finishRun(outcome: TreeNode) {
  const prev = getRun();
  if (!prev || prev.finished) return;
  const again = prev.notes?.outcome === outcome.id;
  updateJourney(WIZ, meta(prev.title, outcome.id), (p) => ({ ...p, finished: now(), notes: { ...(p.notes ?? {}), outcome: outcome.id } }));
  if (again) return; // same result reached again after changing an answer: no second log line
  const label = prev.notes?.label ?? 'diagnosis';
  addLog(`Wizard “${label}” → ${outcome.title ?? outcome.id} (after ${prev.answers.length} answer${prev.answers.length === 1 ? '' : 's'}).`);
}
