import { createJSONStorage, type StateStorage } from 'zustand/middleware';

const memory = new Map<string, string>();
/** localStorage that never throws (private mode, blocked storage); falls back to memory. */
export const safeStorage: StateStorage = {
  getItem: (k) => {
    try { return window.localStorage.getItem(k); } catch { return memory.get(k) ?? null; }
  },
  setItem: (k, v) => {
    try { window.localStorage.setItem(k, v); } catch { memory.set(k, v); }
  },
  removeItem: (k) => {
    try { window.localStorage.removeItem(k); } catch { memory.delete(k); }
  },
};
export const jsonStorage = () => createJSONStorage(() => safeStorage);
export const uid = () => (crypto.randomUUID ? crypto.randomUUID() : `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 8)}`);
