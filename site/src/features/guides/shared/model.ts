/*
 * Data access and joins for the diagnosis wizard (troubleshoot) and the repair guides (guides).
 *
 *   const tree = useTree();       // { data: Tree | undefined, loading, missing }
 *   const guides = useGuides();   // { data: Guides | undefined, … }
 *   resolveSymptom('shuts-off', ctx)  // → { node, label, … } for /troubleshoot?symptom=
 */
import { useMemo } from 'react';
import { useData } from '../../../lib/data.ts';
import { slug } from '../../../lib/links.ts';
import { SYMPTOMS, OTHER_SYMPTOM } from '../../../lib/symptoms.ts';
import type { ResearchUnitFile, SrcObject } from '../../../lib/types.ts';
import type { Cause, EntryPoint, Journey, JourneysFile, MultiSrc, SymptomMap, SymptomsFile, Tier, TreeNode, TroubleshootingFile } from './types.ts';

export type FaultReport = NonNullable<ResearchUnitFile['faultReports']>[number];

// ---------------------------------------------------------------- loading

export interface Tree {
  nodes: Map<string, TreeNode>;
  causes: Map<string, Cause>;
  tiers: Tier[];
  tierById: Map<string, Tier>;
  entries: EntryPoint[];
  /** entry point whose start node is this node */
  entryByNode: Map<string, EntryPoint>;
}

export function buildTree(f: TroubleshootingFile): Tree {
  const nodes = new Map((f.nodes ?? []).filter((n) => n && typeof n.id === 'string').map((n) => [n.id, n]));
  const causes = new Map((f.causes ?? []).filter((c) => c && typeof c.id === 'string').map((c) => [c.id, c]));
  const tiers = (f.tiers ?? []).filter((t) => t && typeof t.id === 'string');
  const entries = (f.entryPoints ?? []).filter((e) => e && typeof e.id === 'string');
  const entryByNode = new Map<string, EntryPoint>();
  for (const e of entries) if (e.node && !entryByNode.has(e.node)) entryByNode.set(e.node, e);
  return { nodes, causes, tiers, tierById: new Map(tiers.map((t) => [t.id, t])), entries, entryByNode };
}

export function useTree() {
  const st = useData<TroubleshootingFile>('synth/troubleshooting');
  const data = useMemo(() => (st.data ? buildTree(st.data) : undefined), [st.data]);
  return { ...st, data };
}

export interface Guides {
  list: Journey[];
  byId: Map<string, Journey>;
}

export function useGuides() {
  const st = useData<JourneysFile>('synth/journeys');
  const data = useMemo<Guides | undefined>(() => {
    if (!st.data) return undefined;
    const list = (st.data.journeys ?? []).filter((j) => j && typeof j.id === 'string');
    return { list, byId: new Map(list.map((j) => [j.id, j])) };
  }, [st.data]);
  return { ...st, data };
}

export function useSymptomMap() {
  const st = useData<SymptomsFile>('synth/symptoms');
  const data = useMemo(() => {
    const all: SymptomMap[] = [...(st.data?.existing ?? []), ...(st.data?.new ?? [])].filter((s) => s && typeof s.id === 'string');
    return { all, byId: new Map(all.map((s) => [s.id, s])) };
  }, [st.data]);
  return { ...st, data: st.data ? data : undefined };
}

export function useUnitResearch() {
  return useData('research/unit');
}

// ---------------------------------------------------------------- provenance helpers

/** `src` as a list of objects (the synth files use one object or an array). */
export function srcList(src: MultiSrc | undefined | null): SrcObject[] {
  if (!src) return [];
  const arr = Array.isArray(src) ? src : [src];
  return arr.filter((s): s is SrcObject => Boolean(s) && typeof s === 'object' && typeof (s as SrcObject).pdfPage === 'number');
}

export const VIDEO_URL = 'https://www.youtube.com/watch?v=i4gIRO4OwXs';
export const VIDEO_TITLE = 'Servicing a Yamaha DSP-A1 Integrated Amplifier (Bughunter, 2014)';
export const videoAtSec = (t: number) => `${VIDEO_URL}&t=${Math.max(0, Math.round(t))}s`;

/** The video's base URL (without t=) when a record's url points at the Bughunter video. */
export function videoBase(url: string | undefined): string | undefined {
  if (!url) return undefined;
  try {
    const u = new URL(url);
    if (!/youtube\.com$|youtu\.be$/.test(u.hostname)) return undefined;
    u.searchParams.delete('t');
    return u.toString();
  } catch {
    return undefined;
  }
}

// ---------------------------------------------------------------- symptoms → wizard

/** Bench-tile/group labels for entry point groups. */
export const GROUPS: { id: string; label: string; lede: string }[] = [
  { id: 'power', label: 'Power and shutting off', lede: 'Won’t switch on, switches itself off, protection messages.' },
  { id: 'sound', label: 'Sound', lede: 'Silent speakers, hum, digital sound, effects, crackle.' },
  { id: 'front', label: 'Front panel and display', lede: 'Display, buttons, remote, lost settings.' },
  { id: 'other', label: 'Other', lede: 'Video, after a repair, a unit that has been stored.' },
];

/**
 * Owner fault reports (research/unit.json faultReports[].id) → the guides they bear on and the wizard symptom
 * to start from. Editorial mapping made by this feature (the report records carry no guide ids).
 */
export const FAULT_LINKS: Record<string, { journeys: string[]; symptom: string }> = {
  'display-dry-joints': { journeys: ['j-display-flicker', 'j-display-dark-dim', 'j-display-second-line'], symptom: 'display' },
  'memory-cap-leak-control-faults': { journeys: ['j-settings-forgotten', 'j-main-lr-silent', 'j-buttons-remote'], symptom: 'forgets-settings' },
  'no-surround-no-digital-ribbon': { journeys: ['j-no-digital', 'j-effects-wrong'], symptom: 'no-effect' },
  'dsp-board-failure': { journeys: ['j-effects-wrong', 'j-no-digital'], symptom: 'no-effect' },
  'shutdown-heatsink-insulators': { journeys: ['j-protect-i', 'j-protect-dc'], symptom: 'shuts-off' },
  'shutdown-protection-transistors': { journeys: ['j-protect-i', 'j-protect-dc'], symptom: 'shuts-off' },
  'shutdown-regulator-joints': { journeys: ['j-protect-ps', 'j-protect-tmp'], symptom: 'shuts-off' },
  'shutdown-dry-joints-relay-or-display-board': { journeys: ['j-protect-ps', 'j-wont-turn-on'], symptom: 'shuts-off' },
  'relay-not-engaging-jp': { journeys: ['j-speaker-relays', 'j-protect-i'], symptom: 'no-sound' },
  'shutdown-external-causes': { journeys: ['j-protect-i'], symptom: 'i-protection' },
  'channels-dead-at-switch-on': { journeys: ['j-speaker-relays', 'j-one-channel-silent'], symptom: 'one-channel' },
  'channel-weak-or-dropping-jumpers': { journeys: ['j-one-channel-silent', 'j-main-lr-silent'], symptom: 'one-channel' },
  'volume-pot-worn': { journeys: ['j-clean-controls', 'j-one-channel-silent'], symptom: 'noise-controls' },
  'digital-inputs-dead': { journeys: ['j-no-digital'], symptom: 'no-digital' },
  'ax1-rxv1-switched-preout-jacks': { journeys: ['j-one-channel-silent'], symptom: 'one-channel' },
};

export function reportsForJourney(journeyId: string, unit: ResearchUnitFile | undefined): FaultReport[] {
  return (unit?.faultReports ?? []).filter((f) => FAULT_LINKS[f.id]?.journeys.includes(journeyId));
}

export interface ResolvedStart {
  node: string;
  /** What the reader picked, in words. */
  label: string;
  symptomId?: string;
  entry?: EntryPoint;
  /** Set when the symptom came from an owner fault report (search index link). */
  report?: FaultReport;
}

/**
 * Resolve `?symptom=<id>`. Accepted, in order: symptoms.json ids (existing + new), entry point ids (ep-*),
 * slugs of the manual's trouble-cause headings (search index), slugs of owner fault reports (search index),
 * protection display ids/slugs.
 */
export function resolveSymptom(
  raw: string,
  ctx: { tree: Tree; symptoms?: { byId: Map<string, SymptomMap> }; unit?: ResearchUnitFile },
): ResolvedStart | undefined {
  const id = raw.trim();
  if (!id) return undefined;
  const { tree } = ctx;
  const fromSym = (sid: string, report?: FaultReport): ResolvedStart | undefined => {
    const m = ctx.symptoms?.byId.get(sid);
    const node = m?.node ?? tree.entries.find((e) => e.id === m?.entryPoint)?.node;
    if (!m || !node || !tree.nodes.has(node)) return undefined;
    const entry = tree.entries.find((e) => e.id === m.entryPoint);
    const label = m.label ?? SYMPTOMS.find((s) => s.id === sid)?.label ?? (sid === OTHER_SYMPTOM.id ? 'Something else / not sure' : undefined) ?? entry?.label ?? sid;
    return { node, label, symptomId: sid, entry, report };
  };
  // 1. symptom ids
  const a = fromSym(id);
  if (a) return a;
  // 2. entry point ids
  const ep = tree.entries.find((e) => e.id === id);
  if (ep?.node && tree.nodes.has(ep.node)) {
    const sid = ctx.symptoms ? [...ctx.symptoms.byId.values()].find((s) => s.entryPoint === ep.id && s.node === ep.node)?.id : undefined;
    return { node: ep.node, label: ep.label ?? ep.id, symptomId: sid, entry: ep };
  }
  const sl = slug(id);
  // 3. manual trouble-cause headings
  const man = SYMPTOMS.find((s) => s.manual && slug(s.manual) === sl);
  if (man) {
    const r = fromSym(man.id);
    if (r) return r;
  }
  // 4. owner fault reports
  const rep = ctx.unit?.faultReports?.find((f) => f.id === id || slug(f.symptom) === sl);
  if (rep && FAULT_LINKS[rep.id]) {
    const r = fromSym(FAULT_LINKS[rep.id]!.symptom, rep);
    if (r) return r;
  }
  // 5. protection messages by display id
  if (ctx.symptoms) {
    const p = [...ctx.symptoms.byId.values()].find((s) => s.protection && slug(s.protection) === sl);
    if (p) return fromSym(p.id);
  }
  return undefined;
}

/** The symptom id a Bench-style tile for this entry point should link to (falls back to the entry id). */
export function symptomForEntry(e: EntryPoint, symptoms?: { all: SymptomMap[] }): string {
  const list = symptoms?.all ?? [];
  return (
    list.find((s) => s.entryPoint === e.id && s.node === e.node)?.id ??
    list.find((s) => s.entryPoint === e.id)?.id ??
    e.id
  );
}

// ---------------------------------------------------------------- safety words

export const SAFETY_LEVEL: Record<string, { label: string; plain: string; tone: 'ok' | 'warn' | 'danger' }> = {
  none: { label: 'Cover stays on', plain: 'Nothing is opened. Front-panel checks only.', tone: 'ok' },
  unplugged: { label: 'Unplugged work', plain: 'The cover comes off with the mains plug pulled and the big capacitors drained.', tone: 'warn' },
  live: { label: 'Live mains work', plain: 'Measurements with the cover off and the power on. Mains voltages and charged power-amp rails are exposed.', tone: 'danger' },
};

export const safetyOf = (level: string | undefined) => SAFETY_LEVEL[level ?? ''] ?? undefined;

export const EVIDENCE: Record<string, { label: string; tone: 'ok' | 'signal' | 'warn' }> = {
  strong: { label: 'Strong evidence', tone: 'ok' },
  moderate: { label: 'Moderate evidence', tone: 'signal' },
  thin: { label: 'Thin evidence', tone: 'warn' },
};

/** Tiers that may involve opening the unit (wizard shows the safety level first). */
export const OPENING_TIERS = new Set(['basic-tools', 'meter', 'technician']);

/** The first sentence of a text (step summaries). */
export function firstSentence(text: string | undefined, max = 140): string | undefined {
  if (!text) return undefined;
  const m = /^(.+?[.!?])(\s|$)/.exec(text);
  const s = m ? m[1]! : text;
  return s.length > max ? `${s.slice(0, max - 1).trimEnd()}…` : s;
}
