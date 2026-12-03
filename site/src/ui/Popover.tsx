import { useCallback, useEffect, useId, useRef, useState, type ReactNode } from 'react';
import { createPortal } from 'react-dom';
import { cx } from '../lib/utils.ts';
import { useAnchoredPosition, type Placement } from './position.ts';
import s from './Overlay.module.css';

export interface PopoverTriggerProps {
  /** Callback ref: assignable to any element type (button, a, span). */
  ref: (el: HTMLElement | null) => void;
  onClick: () => void;
  onPointerEnter?: (e: React.PointerEvent) => void;
  onPointerLeave?: (e: React.PointerEvent) => void;
  onFocus?: () => void;
  onBlur?: () => void;
  'aria-expanded': boolean;
  'aria-controls': string;
  'aria-haspopup': 'dialog';
}

export interface PopoverProps {
  /** Render the trigger, spreading the given props onto a focusable element. */
  trigger: (props: PopoverTriggerProps) => ReactNode;
  children: ReactNode | ((close: () => void) => ReactNode);
  placement?: Placement;
  /** 'click' (default) toggles on click; 'hover' also opens on mouse hover / keyboard focus (hover cards). Touch always uses tap. */
  openOn?: 'click' | 'hover';
  open?: boolean;
  onOpenChange?: (open: boolean) => void;
  /** Accessible name for the popover panel. */
  label?: string;
  width?: number | string;
  className?: string;
}

/**
 * Anchored panel: click (or hover-card) trigger, closes on outside click / Escape, returns focus.
 *   <Popover label="My unit" trigger={(p) => <Button {...p}>U ▾</Button>}>{(close) => …}</Popover>
 */
export function Popover({ trigger, children, placement = 'bottom-start', openOn = 'click', open: ctl, onOpenChange, label, width, className }: PopoverProps) {
  const [inner, setInner] = useState(false);
  const open = ctl ?? inner;
  const setOpen = useCallback(
    (v: boolean) => {
      if (ctl === undefined) setInner(v);
      onOpenChange?.(v);
    },
    [ctl, onOpenChange],
  );
  const anchor = useRef<HTMLElement | null>(null);
  const panel = useRef<HTMLDivElement>(null);
  const hoverTimer = useRef<number | undefined>(undefined);
  const id = useId();
  const pos = useAnchoredPosition(anchor, panel, open, placement);
  const close = useCallback(() => setOpen(false), [setOpen]);

  useEffect(() => {
    if (!open) return;
    const onDown = (e: PointerEvent) => {
      const t = e.target as Node;
      if (panel.current?.contains(t) || anchor.current?.contains(t)) return;
      setOpen(false);
    };
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        setOpen(false);
        anchor.current?.focus();
      }
    };
    document.addEventListener('pointerdown', onDown, true);
    document.addEventListener('keydown', onKey);
    return () => {
      document.removeEventListener('pointerdown', onDown, true);
      document.removeEventListener('keydown', onKey);
    };
  }, [open, setOpen]);
  useEffect(() => () => window.clearTimeout(hoverTimer.current), []);

  const hoverProps =
    openOn === 'hover'
      ? {
          onPointerEnter: (e: React.PointerEvent) => {
            if (e.pointerType !== 'mouse') return;
            window.clearTimeout(hoverTimer.current);
            hoverTimer.current = window.setTimeout(() => setOpen(true), 280);
          },
          onPointerLeave: (e: React.PointerEvent) => {
            if (e.pointerType !== 'mouse') return;
            window.clearTimeout(hoverTimer.current);
            hoverTimer.current = window.setTimeout(() => setOpen(false), 220);
          },
        }
      : {};

  return (
    <>
      {trigger({
        ref: (el: HTMLElement | null) => {
          anchor.current = el;
        },
        onClick: () => setOpen(!open),
        'aria-expanded': open,
        'aria-controls': id,
        'aria-haspopup': 'dialog',
        ...hoverProps,
      })}
      {open &&
        createPortal(
          <div
            ref={panel}
            id={id}
            role="dialog"
            aria-label={label}
            className={cx(s.popover, className)}
            style={{
              top: pos?.top ?? -9999,
              left: pos?.left ?? -9999,
              maxHeight: pos?.maxHeight,
              width,
              visibility: pos ? 'visible' : 'hidden',
            }}
            onPointerEnter={() => openOn === 'hover' && window.clearTimeout(hoverTimer.current)}
            onPointerLeave={(e) => {
              if (openOn === 'hover' && e.pointerType === 'mouse') {
                hoverTimer.current = window.setTimeout(() => setOpen(false), 220);
              }
            }}
          >
            {typeof children === 'function' ? children(close) : children}
          </div>,
          document.body,
        )}
    </>
  );
}
