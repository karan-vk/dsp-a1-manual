/*
 * Journey progress (spec §12): where the reader is in a repair guide or a wizard run, saved to the active
 * case file (`CaseFile.journeys[id]`) so "resume where you left off" works across visits and the case report
 * shows how far each job got. A case is created on demand the first time progress is recorded.
 *
 * Guides (step lists):
 *   const j = useJourney('flickering-display', { kind: 'guide', title: 'The display flickers', steps: ['unplug', 'panel', …] });
 *   j.status('panel')        // 'done' | 'current' | 'todo'  (current = j.current, else the first step not done)
 *   j.complete('panel')      // mark done and move to the next step not done
 *   j.setDone('panel', false); j.setCurrent('unplug'); j.stuck('panel', 'no screw found'); j.reset();
 *   j.percent, j.finished, j.progress (raw record or undefined)
 *
 * Wizard (question trail):
 *   const w = useJourney('wizard', { kind: 'wizard', title: 'Diagnosis wizard' });
 *   w.answer('display-lights', 'no', { label: 'No', question: 'Does the display light up?' });
 *   w.answers                 // the trail, oldest first
 *   w.backTo(1)               // drop answers from index 1 on (tap a breadcrumb to change an answer)
 *
 * Resume lists:
 *   const list = useJourneys({ unfinished: true })   // most recently touched first, active case only
 *
 * Every write logs nothing by itself except `stuck()` and finishing a journey, which add a line to the case log.
 */
import { useMemo } from 'react';
import { addLog, ensureCase, useCaseStore } from './case.ts';
import { withoutSplit } from './split.ts';

export type JourneyKind = 'guide' | 'wizard' | 'procedure' | 'tracer' | 'other';

export interface JourneyAnswer {
  /** Question node id. */
  node: string;
  /** Answer value (stable id), e.g. 'yes', 'no', 'unsure'. */
  value: string;
  /** Answer as shown, for the trail. */
  label?: string;
  /** The question as shown, for the trail and the case report. */
  question?: string;
  at: string;
}

export interface JourneyProgress {
  id: string;
  kind: JourneyKind;
  title?: string;
  /** Where to resume (defaults to the page the progress was recorded on). */
  url?: string;
  started: string;
  updated: string;
  finished?: string;
  /** Step the reader is on (guides) or question node (wizard). */
  current?: string;
  /** Number of steps, when known (for "step 2 of 6"). */
  total?: number;
  /** stepId -> ISO time it was done. */
  done: Record<string, string>;
  /** stepId -> ISO time the reader said "I am stuck". */
  stuck: Record<string, string>;
  /** Wizard answer trail, oldest first. */
  answers: JourneyAnswer[];
  /** Free notes per step. */
  notes?: Record<string, string>;
  /** Signature of the step list the progress was recorded against (see JourneyMeta.version). */
  version?: string;
}

export interface JourneyMeta {
  kind?: JourneyKind;
  title?: string;
  url?: string;
  /** Ordered step ids (guides). Enables status(), complete() moving on, percent and finished. */
  steps?: string[];
  /** Signature of the step content (e.g. `stepsVersion(titles)`). When it changes, saved progress is reset,
   *  because step ids like `s3` would otherwise point at different steps. */
  version?: string;
}

/** A short stable signature of a step list (FNV-1a over the joined texts). */
export function stepsVersion(parts: readonly string[]): string {
  let h = 0x811c9dc5;
  for (const ch of parts.join('\u0001')) {
    h ^= ch.codePointAt(0)!;
    h = Math.imul(h, 0x01000193) >>> 0;
  }
  return h.toString(36);
}

/** Journeys whose steps changed before versions were recorded: progress saved without a version is stale.
 *  j-idling-current went from 8 to 9 steps in the astra-A review (discharge and stop steps added). */
const CHANGED_BEFORE_VERSIONING = new Set(['j-idling-current']);

function isStale(p: JourneyProgress | undefined, version: string | undefined): boolean {
  if (!p || !version) return false;
  if (p.version) return p.version !== version;
  return CHANGED_BEFORE_VERSIONING.has(p.id);
}

/**
 * Drop saved progress that no longer matches its journey, in every case file (called once at start-up).
 * Only journeys known to have changed without a recorded version are touched here; versioned journeys are
 * checked when they are opened (useJourney).
 */
export function migrateStaleJourneys() {
  const st = useCaseStore.getState();
  for (const c of Object.values(st.cases)) {
    const stale = Object.values(c.journeys ?? {}).filter((j) => !j.version && CHANGED_BEFORE_VERSIONING.has(j.id));
    if (!stale.length) continue;
    const journeys = { ...c.journeys };
    for (const j of stale) delete journeys[j.id];
    st.updateCase(c.id, { journeys });
  }
}

const now = () => new Date().toISOString();
// pass meta.url (e.g. links.guide(id)) when the journey can render in the split view's side pane
const here = () => (typeof location !== 'undefined' ? location.pathname + withoutSplit(location.search) : undefined);

function blank(id: string, meta: JourneyMeta): JourneyProgress {
  const t = now();
  return { id, kind: meta.kind ?? 'guide', title: meta.title, url: meta.url ?? here(), started: t, updated: t, done: {}, stuck: {}, answers: [], total: meta.steps?.length };
}

/** Read the progress of a journey in the active case (non-reactive). */
export function getJourney(id: string): JourneyProgress | undefined {
  const s = useCaseStore.getState();
  return s.activeId ? s.cases[s.activeId]?.journeys?.[id] : undefined;
}

/** Low-level update: patch a journey's record in the active case (creating case and record as needed). */
export function updateJourney(id: string, meta: JourneyMeta, fn: (p: JourneyProgress) => JourneyProgress) {
  const caseId = ensureCase();
  const st = useCaseStore.getState();
  const c = st.cases[caseId]!;
  const saved = c.journeys?.[id];
  const prev = saved && !isStale(saved, meta.version) ? saved : blank(id, meta);
  const next = fn({ ...prev, title: meta.title ?? prev.title, kind: meta.kind ?? prev.kind, total: meta.steps?.length ?? prev.total, url: meta.url ?? prev.url ?? here(), version: meta.version ?? prev.version });
  st.updateCase(caseId, { journeys: { ...(c.journeys ?? {}), [id]: { ...next, updated: now() } } });
}

export function resetJourney(id: string) {
  const st = useCaseStore.getState();
  const c = st.activeId ? st.cases[st.activeId] : undefined;
  if (!c?.journeys?.[id]) return;
  const journeys = { ...c.journeys };
  delete journeys[id];
  st.updateCase(c.id, { journeys });
}

/** Reactive progress record of one journey in the active case. */
export const useJourneyProgress = (id: string) =>
  useCaseStore((s) => (s.activeId ? s.cases[s.activeId]?.journeys?.[id] : undefined));

export type StepStatus = 'done' | 'current' | 'todo';

export function useJourney(id: string, meta: JourneyMeta = {}) {
  const saved = useJourneyProgress(id);
  // Progress recorded against a different step list is ignored (and replaced on the next write).
  const progress = isStale(saved, meta.version) ? undefined : saved;
  const steps = meta.steps;
  const stepsKey = steps?.join('\u0000');
  return useMemo(() => {
    const done = progress?.done ?? {};
    const firstOpen = steps?.find((s) => !done[s]);
    const current = progress?.current && !done[progress.current] ? progress.current : firstOpen;
    const doneCount = steps ? steps.filter((s) => done[s]).length : Object.keys(done).length;
    const total = steps?.length ?? progress?.total ?? 0;
    const finished = Boolean(progress?.finished) || (total > 0 && doneCount >= total);
    const write = (fn: (p: JourneyProgress) => JourneyProgress) => updateJourney(id, meta, fn);
    const nextOpen = (after: string, d: Record<string, string>) => {
      if (!steps) return undefined;
      const i = steps.indexOf(after);
      return steps.slice(i + 1).find((s) => !d[s]) ?? steps.find((s) => !d[s]);
    };
    const maybeFinish = (p: JourneyProgress): JourneyProgress => {
      if (!steps || p.finished || !steps.every((s) => p.done[s])) return p;
      addLog(`Finished "${p.title ?? id}" (all ${steps.length} steps done).`);
      return { ...p, finished: now(), current: undefined };
    };
    return {
      progress,
      current,
      doneCount,
      total,
      percent: total ? Math.round((doneCount / total) * 100) : 0,
      finished,
      answers: progress?.answers ?? [],
      isDone: (step: string) => Boolean(done[step]),
      status: (step: string): StepStatus => (done[step] ? 'done' : step === current ? 'current' : 'todo'),
      /** Mark a step done (or not) without moving the current step. */
      setDone: (step: string, value = true) =>
        write((p) => {
          const d = { ...p.done };
          if (value) d[step] = now();
          else delete d[step];
          return maybeFinish({ ...p, done: d, finished: value ? p.finished : undefined });
        }),
      /** "Done, next step": mark done and move to the next step that is not done. */
      complete: (step: string) =>
        write((p) => {
          const d = { ...p.done, [step]: now() };
          return maybeFinish({ ...p, done: d, current: nextOpen(step, d) });
        }),
      setCurrent: (step: string) => write((p) => ({ ...p, current: step })),
      /** "I am stuck": recorded on the step and in the case log. */
      stuck: (step: string, note?: string) => {
        write((p) => ({ ...p, stuck: { ...p.stuck, [step]: now() }, notes: note ? { ...(p.notes ?? {}), [step]: note } : p.notes }));
        const n = steps ? steps.indexOf(step) + 1 : 0;
        addLog(`Stuck at ${n ? `step ${n}` : `"${step}"`} of "${meta.title ?? progress?.title ?? id}"${note ? `: ${note}` : '.'}`);
      },
      note: (step: string, text: string) => write((p) => ({ ...p, notes: { ...(p.notes ?? {}), [step]: text } })),
      /** Wizard: record an answer (replaces a later answer to the same node) and move to `next` if given. */
      answer: (node: string, value: string, opts: { label?: string; question?: string; next?: string } = {}) =>
        write((p) => {
          const i = p.answers.findIndex((a) => a.node === node);
          const trail = i >= 0 ? p.answers.slice(0, i) : p.answers;
          return { ...p, answers: [...trail, { node, value, label: opts.label, question: opts.question, at: now() }], current: opts.next ?? p.current };
        }),
      /** Wizard: drop the answers from `index` on (change an earlier answer). */
      backTo: (index: number) =>
        write((p) => ({ ...p, answers: p.answers.slice(0, Math.max(0, index)), current: p.answers[index]?.node ?? p.current, finished: undefined })),
      finish: (summary?: string) => {
        write((p) => ({ ...p, finished: now() }));
        addLog(summary ?? `Finished "${meta.title ?? progress?.title ?? id}".`);
      },
      reset: () => resetJourney(id),
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [progress, id, stepsKey, meta.title, meta.kind, meta.url, meta.version]);
}

export type JourneyApi = ReturnType<typeof useJourney>;

/** Journeys in the active case, most recently touched first. */
export function useJourneys(opts: { unfinished?: boolean; kind?: JourneyKind } = {}): JourneyProgress[] {
  const map = useCaseStore((s) => (s.activeId ? s.cases[s.activeId]?.journeys : undefined));
  return useMemo(
    () =>
      Object.values(map ?? {})
        .filter((j) => (!opts.unfinished || !j.finished) && (!opts.kind || j.kind === opts.kind))
        .sort((a, b) => b.updated.localeCompare(a.updated)),
    [map, opts.unfinished, opts.kind],
  );
}
