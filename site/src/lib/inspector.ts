/*
 * The shared component inspector (spec §11): one panel for any designator, opened from anywhere.
 *   openInspector('R333', 'MAIN (1)')
 * Features contribute sections via `inspector` in their FeatureDef (see app/types.ts).
 */
import { create } from 'zustand';
import { boardKey, normRef } from './refs.ts';

interface InspectorState {
  open: boolean;
  ref: string;
  board: string;
  show: (ref: string, board?: string | null) => void;
  close: () => void;
}

export const useInspector = create<InspectorState>((set) => ({
  open: false,
  ref: '',
  board: '',
  show: (ref, board) => set({ open: true, ref: normRef(ref), board: boardKey(board) }),
  close: () => set({ open: false }),
}));

export const openInspector = (ref: string, board?: string | null) => useInspector.getState().show(ref, board);
