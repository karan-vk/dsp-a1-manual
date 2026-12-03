import { createContext, useContext } from 'react';
import type { PageManifest } from '../../lib/pages.ts';
import type { RefsFile } from '../../lib/types.ts';
import type { SchComponent, SchRegion, SchVoltage, SheetModel, SheetSummary } from './model.ts';

export interface Explorer {
  pdf: number;
  model: SheetModel;
  comps: SchComponent[];
  compByRef: Map<string, SchComponent>;
  regionById: Map<string, SchRegion>;
  netNames: Set<string>;
  refs: RefsFile | null;
  index: SheetSummary[] | null;
  manifest: PageManifest | null;
  activeNet: string | null;
  pathId: string | null;
  selectComp: (c: SchComponent, zoom?: boolean) => void;
  selectRef: (ref: string) => void;
  selectRegion: (id: string, zoom?: boolean) => void;
  selectVolt: (v: SchVoltage) => void;
  selectNet: (name: string | null, zoom?: boolean) => void;
  setPath: (id: string | null) => void;
  focusAt: (box: [number, number, number, number]) => void;
  showBoard: (ref?: string) => void;
  /** Case-file node id for a printed voltage. */
  voltNode: (v: SchVoltage) => string;
  /** A deep link to this sheet with a selection. */
  link: (p: { ref?: string; board?: string; region?: string; net?: string }) => string;
}

export const ExplorerContext = createContext<Explorer | null>(null);
export function useExplorer(): Explorer {
  const x = useContext(ExplorerContext);
  if (!x) throw new Error('useExplorer outside ExplorerContext');
  return x;
}
