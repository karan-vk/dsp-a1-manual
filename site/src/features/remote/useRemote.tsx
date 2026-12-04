import { createContext, useCallback, useContext, useMemo, useState, type ReactNode } from 'react';
import { useSearchParams } from 'react-router';
import { buildModel, parseTab, stateFromParams, stateToParams, type RemoteData, type RemoteModel, type RemoteState, type TabId } from './model.ts';
import type { RemoteViewMode } from './remote3d/scene.ts';

export type RemotePulseKind = 'ir' | 'light' | 'battery' | 'lid' | 'bank';

export interface RemotePulse {
  seq: number;
  kind: RemotePulseKind | null;
}

export interface UrlPatch extends Partial<RemoteState> {
  tab?: TabId;
  key?: number | null;
  symptom?: string | null;
  part?: string | null;
  /** Selected mechanical exploded-view part ref ('1'..'7') in Parts tab / 3D exploded view. */
  ref?: string | null;
  /** Active 3D view mode on the Keys tab. */
  view?: RemoteViewMode | null;
  dead?: number[] | null;
}

interface Ctx {
  data: RemoteData;
  model: RemoteModel;
  state: RemoteState;
  tab: TabId;
  /** Selected key number, if any. */
  key: number | null;
  symptom: string | null;
  part: string | null;
  /** Selected mechanical part ref ('1'..'7'), if any. */
  ref: string | null;
  /** Active 3D camera/view mode on the Keys tab. */
  view: RemoteViewMode;
  /** One-shot visual pulse triggered by "Show me" links. */
  pulse: RemotePulse;
  dead: number[];
  update: (patch: UrlPatch) => void;
  /** Jump to the 3D remote in a target state and fire an optional visual cue. */
  showIn3D: (patch: UrlPatch & { pulse?: RemotePulseKind }) => void;
  /** URL for a state of this page (for links and "add to case file"). */
  href: (patch: UrlPatch) => string;
}

const VALID_VIEWS: readonly RemoteViewMode[] = ['front', 'side', 'battery', 'explode', 'ir'];
const parseView = (v: string | null): RemoteViewMode =>
  VALID_VIEWS.includes(v as RemoteViewMode) ? (v as RemoteViewMode) : 'front';

const RemoteCtx = createContext<Ctx | null>(null);

function apply(sp: URLSearchParams, patch: UrlPatch, current: RemoteState) {
  const next = new URLSearchParams(sp);
  stateToParams({ ...current, ...pick(patch) }, next);
  if (patch.tab) (patch.tab === 'keys' ? next.delete('tab') : next.set('tab', patch.tab));
  if (patch.key !== undefined) (patch.key == null ? next.delete('key') : next.set('key', String(patch.key)));
  if (patch.symptom !== undefined) (patch.symptom == null ? next.delete('symptom') : next.set('symptom', patch.symptom));
  if (patch.part !== undefined) (patch.part == null ? next.delete('part') : next.set('part', patch.part));
  if (patch.ref !== undefined) (patch.ref == null ? next.delete('ref') : next.set('ref', patch.ref));
  if (patch.view !== undefined) (patch.view == null || patch.view === 'front' ? next.delete('view') : next.set('view', patch.view));
  if (patch.dead !== undefined) (patch.dead == null || patch.dead.length === 0 ? next.delete('dead') : next.set('dead', patch.dead.join(',')));
  return next;
}

const pick = (p: UrlPatch): Partial<RemoteState> => {
  const o: Partial<RemoteState> = {};
  if (p.cover) o.cover = p.cover;
  if (p.sw1) o.sw1 = p.sw1;
  if (p.sw2) o.sw2 = p.sw2;
  if (p.sw3) o.sw3 = p.sw3;
  return o;
};

export function RemoteProvider({ data, children }: { data: RemoteData; children: ReactNode }) {
  const [sp, setSp] = useSearchParams();
  const [pulse, setPulse] = useState<RemotePulse>({ seq: 0, kind: null });
  const model = useMemo(() => buildModel(data), [data]);
  const state = useMemo(() => stateFromParams(sp), [sp]);
  const tab = parseTab(sp.get('tab'));
  const keyParam = Number(sp.get('key'));
  const key = Number.isInteger(keyParam) && model.byNo.has(keyParam) ? keyParam : null;
  const symptom = sp.get('symptom');
  const part = sp.get('part');
  const ref = sp.get('ref');
  const view = parseView(sp.get('view'));
  const deadParam = sp.get('dead');
  const dead = useMemo(
    () => (deadParam ? deadParam.split(',').map(Number).filter((n) => Number.isInteger(n) && model.byNo.has(n)) : []),
    [deadParam, model],
  );

  const update = useCallback(
    (patch: UrlPatch) => setSp((cur) => apply(cur, patch, stateFromParams(cur)), { replace: true, preventScrollReset: true }),
    [setSp],
  );

  const showIn3D = useCallback(
    ({ pulse: kind, ...patch }: UrlPatch & { pulse?: RemotePulseKind }) => {
      update({ tab: 'keys', ...patch });
      if (kind) setPulse((prev) => ({ seq: prev.seq + 1, kind }));
      requestAnimationFrame(() => {
        document.getElementById('remote-stage')?.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
      });
    },
    [update],
  );

  const href = useCallback(
    (patch: UrlPatch) => {
      const q = apply(sp, patch, state).toString();
      return `/remote${q ? `?${q}` : ''}`;
    },
    [sp, state],
  );

  const value = useMemo<Ctx>(
    () => ({ data, model, state, tab, key, symptom, part, ref, view, pulse, dead, update, showIn3D, href }),
    [data, model, state, tab, key, symptom, part, ref, view, pulse, dead, update, showIn3D, href],
  );
  return <RemoteCtx.Provider value={value}>{children}</RemoteCtx.Provider>;
}

export function useRemote(): Ctx {
  const c = useContext(RemoteCtx);
  if (!c) throw new Error('useRemote outside RemoteProvider');
  return c;
}
