import { createContext, useCallback, useContext, useMemo, type ReactNode } from 'react';
import { useSearchParams } from 'react-router';
import { buildModel, parseTab, stateFromParams, stateToParams, type RemoteData, type RemoteModel, type RemoteState, type TabId } from './model.ts';

export interface UrlPatch extends Partial<RemoteState> {
  tab?: TabId;
  key?: number | null;
  symptom?: string | null;
  part?: string | null;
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
  dead: number[];
  update: (patch: UrlPatch) => void;
  /** URL for a state of this page (for links and "add to case file"). */
  href: (patch: UrlPatch) => string;
}

const RemoteCtx = createContext<Ctx | null>(null);

function apply(sp: URLSearchParams, patch: UrlPatch, current: RemoteState) {
  const next = new URLSearchParams(sp);
  stateToParams({ ...current, ...pick(patch) }, next);
  if (patch.tab) (patch.tab === 'keys' ? next.delete('tab') : next.set('tab', patch.tab));
  if (patch.key !== undefined) (patch.key == null ? next.delete('key') : next.set('key', String(patch.key)));
  if (patch.symptom !== undefined) (patch.symptom == null ? next.delete('symptom') : next.set('symptom', patch.symptom));
  if (patch.part !== undefined) (patch.part == null ? next.delete('part') : next.set('part', patch.part));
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
  const model = useMemo(() => buildModel(data), [data]);
  const state = useMemo(() => stateFromParams(sp), [sp]);
  const tab = parseTab(sp.get('tab'));
  const keyParam = Number(sp.get('key'));
  const key = Number.isInteger(keyParam) && model.byNo.has(keyParam) ? keyParam : null;
  const symptom = sp.get('symptom');
  const part = sp.get('part');
  const deadParam = sp.get('dead');
  const dead = useMemo(
    () => (deadParam ? deadParam.split(',').map(Number).filter((n) => Number.isInteger(n) && model.byNo.has(n)) : []),
    [deadParam, model],
  );

  const update = useCallback(
    (patch: UrlPatch) => setSp((cur) => apply(cur, patch, stateFromParams(cur)), { replace: true, preventScrollReset: true }),
    [setSp],
  );
  const href = useCallback(
    (patch: UrlPatch) => {
      const q = apply(sp, patch, state).toString();
      return `/remote${q ? `?${q}` : ''}`;
    },
    [sp, state],
  );

  const value = useMemo<Ctx>(
    () => ({ data, model, state, tab, key, symptom, part, dead, update, href }),
    [data, model, state, tab, key, symptom, part, dead, update, href],
  );
  return <RemoteCtx.Provider value={value}>{children}</RemoteCtx.Provider>;
}

export function useRemote(): Ctx {
  const c = useContext(RemoteCtx);
  if (!c) throw new Error('useRemote outside RemoteProvider');
  return c;
}
