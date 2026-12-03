/*
 * Keep the screen awake (Screen Wake Lock API). The shell holds the lock while bench mode is on and the
 * "keep the screen awake" setting is set; features can read the status for their own hints.
 *
 *   useWakeLock(enabled)            // acquire while enabled (re-acquired when the tab becomes visible again)
 *   const w = useWakeLockStatus()   // 'off' | 'on' | 'unsupported' | 'denied'
 */
import { useEffect } from 'react';
import { create } from 'zustand';

export type WakeStatus = 'off' | 'on' | 'unsupported' | 'denied';

interface WakeLockSentinelLike extends EventTarget {
  released: boolean;
  release: () => Promise<void>;
}
interface WakeLockLike {
  request: (type: 'screen') => Promise<WakeLockSentinelLike>;
}

export const wakeLockSupported = () => typeof navigator !== 'undefined' && 'wakeLock' in navigator;

const useWakeStore = create<{ status: WakeStatus }>()(() => ({ status: 'off' }));
export const useWakeLockStatus = () => useWakeStore((s) => s.status);

/** Short plain-language note for when the browser cannot keep the screen on. */
export const WAKE_FALLBACK_NOTE =
  "This browser can't keep the screen on by itself. Set your device's auto-lock (screen timeout) to a longer time while you work, and set it back afterwards.";

export function useWakeLock(enabled: boolean) {
  useEffect(() => {
    if (!enabled) {
      useWakeStore.setState({ status: 'off' });
      return;
    }
    if (!wakeLockSupported()) {
      useWakeStore.setState({ status: 'unsupported' });
      return;
    }
    const wl = (navigator as Navigator & { wakeLock: WakeLockLike }).wakeLock;
    let sentinel: WakeLockSentinelLike | null = null;
    let live = true;
    const acquire = async () => {
      if (!live || document.visibilityState !== 'visible' || (sentinel && !sentinel.released)) return;
      try {
        sentinel = await wl.request('screen');
        if (!live) return void sentinel.release();
        useWakeStore.setState({ status: 'on' });
        sentinel.addEventListener('release', () => {
          if (live) useWakeStore.setState({ status: 'off' });
        });
      } catch {
        // NotAllowedError (battery saver, not visible, permissions policy)
        useWakeStore.setState({ status: 'denied' });
      }
    };
    void acquire();
    const onVis = () => void acquire();
    document.addEventListener('visibilitychange', onVis);
    return () => {
      live = false;
      document.removeEventListener('visibilitychange', onVis);
      void sentinel?.release().catch(() => {});
      useWakeStore.setState({ status: 'off' });
    };
  }, [enabled]);
}
