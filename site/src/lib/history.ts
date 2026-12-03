/*
 * Recently viewed pages and bookmarks (spec §11 power-user affordances).
 * The shell records visits automatically; features may call `bookmark()` / `useBookmarks()`.
 */
import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { jsonStorage } from './persist.ts';

export interface Visit { path: string; title: string; at: string }

interface HistoryState {
  recent: Visit[];
  bookmarks: Visit[];
  visit: (path: string, title: string) => void;
  toggleBookmark: (path: string, title: string) => void;
}

export const useHistory = create<HistoryState>()(
  persist(
    (set) => ({
      recent: [],
      bookmarks: [],
      visit: (path, title) =>
        set((s) => ({ recent: [{ path, title, at: new Date().toISOString() }, ...s.recent.filter((v) => v.path !== path)].slice(0, 20) })),
      toggleBookmark: (path, title) =>
        set((s) =>
          s.bookmarks.some((b) => b.path === path)
            ? { bookmarks: s.bookmarks.filter((b) => b.path !== path) }
            : { bookmarks: [{ path, title, at: new Date().toISOString() }, ...s.bookmarks] },
        ),
    }),
    { name: 'dsp-a1-history', version: 1, storage: jsonStorage() },
  ),
);

export const useIsBookmarked = (path: string) => useHistory((s) => s.bookmarks.some((b) => b.path === path));
