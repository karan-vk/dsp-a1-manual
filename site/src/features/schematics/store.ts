/* Per-user explorer preferences (layer toggles), persisted as dsp-a1-schematics. */
import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { jsonStorage } from '../../lib/persist.ts';

export type LayerId = 'blocks' | 'parts' | 'volts' | 'nets' | 'flags';
export const LAYERS: { id: LayerId; label: string; title: string }[] = [
  { id: 'blocks', label: 'Blocks', title: 'Outline each functional block' },
  { id: 'parts', label: 'Parts', title: 'Mark every component the transcription located' },
  { id: 'volts', label: 'Voltages', title: 'Mark every printed DC voltage (and what you measured)' },
  { id: 'nets', label: 'Signals', title: 'Mark connector pins and signal names' },
  { id: 'flags', label: 'Checks', title: 'Mark readings the transcribers were unsure of' },
];

interface State {
  layers: Record<LayerId, boolean>;
  toggle: (id: LayerId) => void;
  set: (layers: Partial<Record<LayerId, boolean>>) => void;
}

export const DEFAULT_LAYERS: Record<LayerId, boolean> = { blocks: true, parts: true, volts: false, nets: false, flags: false };

export const useLayers = create<State>()(
  persist(
    (set) => ({
      layers: DEFAULT_LAYERS,
      toggle: (id) => set((s) => ({ layers: { ...s.layers, [id]: !s.layers[id] } })),
      set: (l) => set((s) => ({ layers: { ...s.layers, ...l } })),
    }),
    { name: 'dsp-a1-schematics', version: 1, storage: jsonStorage() },
  ),
);

export const layersParam = (l: Record<LayerId, boolean>) => LAYERS.filter((x) => l[x.id]).map((x) => x.id).join('.');
export function parseLayers(s: string | null): Partial<Record<LayerId, boolean>> | null {
  if (s == null) return null;
  const on = new Set(s.split(/[.,]/));
  return Object.fromEntries(LAYERS.map((x) => [x.id, on.has(x.id)]));
}
