/*
 * Short confirmations ("Added MAIN · R333 to the case file"). The shell renders them bottom-centre and reads
 * them out (aria-live polite). Keep them short; never put the only copy of important information in a toast.
 *
 *   toast('Added to the case file', { action: { label: 'Open case', to: '/case' } });
 */
import { create } from 'zustand';

export interface Toast {
  id: number;
  text: string;
  tone?: 'neutral' | 'ok' | 'warn';
  action?: { label: string; to?: string; run?: () => void };
}

let seq = 0;
export const useToasts = create<{ list: Toast[] }>()(() => ({ list: [] }));

export function toast(text: string, opts: Omit<Toast, 'id' | 'text'> & { ms?: number } = {}) {
  const id = ++seq;
  const { ms = 4200, ...rest } = opts;
  useToasts.setState((s) => ({ list: [...s.list.slice(-2), { id, text, ...rest }] }));
  setTimeout(() => dismissToast(id), ms);
  return id;
}

export function dismissToast(id: number) {
  useToasts.setState((s) => ({ list: s.list.filter((t) => t.id !== id) }));
}
