import { cloneElement, isValidElement, useEffect, useId, useRef, useState, type ReactElement, type ReactNode } from 'react';
import { createPortal } from 'react-dom';
import { useAnchoredPosition, type Placement } from './position.ts';
import s from './Overlay.module.css';

export interface TooltipProps {
  content: ReactNode;
  /** A single focusable element (button, link). It receives aria-describedby. */
  children: ReactElement<Record<string, unknown>>;
  placement?: Placement;
  delay?: number;
}

/**
 * Short non-essential hint on hover/focus (never the only way to get information, since touch has no hover).
 * The child must be a single element that can hold a ref (DOM element or forwardRef component).
 */
export function Tooltip({ content, children, placement = 'top', delay = 350 }: TooltipProps) {
  const [open, setOpen] = useState(false);
  const anchor = useRef<HTMLElement | null>(null);
  const tip = useRef<HTMLDivElement>(null);
  const timer = useRef<number | undefined>(undefined);
  const id = useId();
  const pos = useAnchoredPosition(anchor, tip, open, placement, 6);
  useEffect(() => () => window.clearTimeout(timer.current), []);
  useEffect(() => {
    if (!open) return;
    const k = (e: KeyboardEvent) => e.key === 'Escape' && setOpen(false);
    window.addEventListener('keydown', k);
    return () => window.removeEventListener('keydown', k);
  }, [open]);
  if (!isValidElement(children)) return children;
  const show = () => {
    window.clearTimeout(timer.current);
    timer.current = window.setTimeout(() => setOpen(true), delay);
  };
  const hide = () => {
    window.clearTimeout(timer.current);
    setOpen(false);
  };
  const child = cloneElement(children, {
    ref: (el: HTMLElement | null) => {
      anchor.current = el;
    },
    'aria-describedby': open ? id : undefined,
    onPointerEnter: (e: PointerEvent) => e.pointerType === 'mouse' && show(),
    onPointerLeave: hide,
    onFocus: show,
    onBlur: hide,
  });
  return (
    <>
      {child}
      {open &&
        createPortal(
          <div
            ref={tip}
            id={id}
            role="tooltip"
            className={s.tooltip}
            style={{ top: pos?.top ?? -9999, left: pos?.left ?? -9999, visibility: pos ? 'visible' : 'hidden' }}
          >
            {content}
          </div>,
          document.body,
        )}
    </>
  );
}
