/*
 * Single-WebGL-context coordinator for <PartPreview />.
 * Zero three.js imports (main chunk).
 *
 * Ensures that at most ONE <PartPreview /> on the entire page holds a live WebGL context
 * at any moment. Claiming the slot immediately releases any previously active preview,
 * which triggers its useLazy3D cleanup and calls dispose().
 */
import { useCallback, useEffect, useState } from 'react';

type Listener = (activeId: string | null) => void;

let activeId: string | null = null;
const listeners = new Set<Listener>();

function emit(): void {
  for (const fn of listeners) fn(activeId);
}

export function getActivePartSlot(): string | null {
  return activeId;
}

export function claimPartSlot(id: string): void {
  if (activeId === id) return;
  activeId = id;
  emit();
}

export function releasePartSlot(id: string): void {
  if (activeId !== id) return;
  activeId = null;
  emit();
}

/**
 * Subscribe a <PartPreview /> instance to the single global 3D part slot.
 * When `autoClaim` is true, claims the slot on mount (and releases it on unmount).
 */
export function usePartSlot(id: string, autoClaim: boolean) {
  const [current, setCurrent] = useState<string | null>(() => activeId);

  useEffect(() => {
    const onChange: Listener = (next) => setCurrent(next);
    listeners.add(onChange);
    if (autoClaim) {
      claimPartSlot(id);
    } else {
      setCurrent(activeId);
    }
    return () => {
      listeners.delete(onChange);
      if (activeId === id) releasePartSlot(id);
    };
  }, [id, autoClaim]);

  const claim = useCallback(() => claimPartSlot(id), [id]);
  const release = useCallback(() => releasePartSlot(id), [id]);

  return {
    isActive: current === id,
    claim,
    release,
  };
}
