/* Persisted choices for the refurbish planner (localStorage key dsp-a1-refurbish). */
import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { jsonStorage } from '../../lib/persist.ts';

interface RefurbishState {
  /** Ticked task ids. null = the reader has not chosen yet (the page then starts from Essential). */
  selected: string[] | null;
  /** Tools the reader already owns, by tool id. */
  owned: Record<string, boolean>;
  setSelected: (ids: string[]) => void;
  toggleOwned: (id: string) => void;
  reset: () => void;
}

export const useRefurbish = create<RefurbishState>()(
  persist(
    (set) => ({
      selected: null,
      owned: {},
      setSelected: (selected) => set({ selected }),
      toggleOwned: (id) => set((s) => ({ owned: { ...s.owned, [id]: !s.owned[id] } })),
      reset: () => set({ selected: null, owned: {} }),
    }),
    { name: 'dsp-a1-refurbish', version: 1, storage: jsonStorage() },
  ),
);
