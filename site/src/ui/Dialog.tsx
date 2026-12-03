import { useEffect, useRef, type ReactNode } from 'react';
import { X } from 'lucide-react';
import { cx } from '../lib/utils.ts';
import { Button } from './Button.tsx';
import s from './Overlay.module.css';

function useNativeDialog(open: boolean, onClose: () => void) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const d = ref.current;
    if (!d) return;
    if (open && !d.open) {
      d.showModal();
    } else if (!open && d.open) d.close();
  }, [open]);
  useEffect(() => {
    const d = ref.current;
    if (!d) return;
    const onCancel = (e: Event) => {
      e.preventDefault();
      onClose();
    };
    const onClick = (e: MouseEvent) => {
      // click on the backdrop (the dialog element itself, outside its content box)
      if (e.target !== d) return;
      const r = d.getBoundingClientRect();
      const inside = e.clientX >= r.left && e.clientX <= r.right && e.clientY >= r.top && e.clientY <= r.bottom;
      if (!inside) onClose();
    };
    d.addEventListener('cancel', onCancel);
    d.addEventListener('click', onClick);
    return () => {
      d.removeEventListener('cancel', onCancel);
      d.removeEventListener('click', onClick);
    };
  }, [onClose]);
  return ref;
}

export interface DialogProps {
  open: boolean;
  onClose: () => void;
  title: ReactNode;
  children?: ReactNode;
  footer?: ReactNode;
  wide?: boolean;
  /** Remove body padding (for full-bleed content). */
  flush?: boolean;
  className?: string;
}

/** Modal dialog (native <dialog>: focus trap, Escape, top layer). */
export function Dialog({ open, onClose, title, children, footer, wide, flush, className }: DialogProps) {
  const ref = useNativeDialog(open, onClose);
  return (
    <dialog ref={ref} className={cx(s.dialog, wide && s.dialogWide, className)} aria-label={typeof title === 'string' ? title : undefined}>
      {open && (
        <>
          <div className={s.head}>
            <h2 className={s.headTitle}>{title}</h2>
            <Button variant="ghost" iconOnly icon={<X />} onClick={onClose}>Close</Button>
          </div>
          <div className={cx(s.body, flush && s.bodyFlush)}>{children}</div>
          {footer && <div className={s.foot}>{footer}</div>}
        </>
      )}
    </dialog>
  );
}

export interface DrawerProps {
  open: boolean;
  onClose: () => void;
  title: ReactNode;
  children?: ReactNode;
  footer?: ReactNode;
  side?: 'right' | 'left' | 'bottom';
  /** Width for left/right drawers (CSS length). */
  width?: string;
  /** Extra header controls before the close button. */
  headerExtra?: ReactNode;
  flush?: boolean;
  className?: string;
}

/** Side sheet (native <dialog>). Right by default; use side="bottom" for phone sheets. */
export function Drawer({ open, onClose, title, children, footer, side = 'right', width, headerExtra, flush, className }: DrawerProps) {
  const ref = useNativeDialog(open, onClose);
  return (
    <dialog
      ref={ref}
      className={cx(s.drawer, side === 'left' && s.drawerLeft, side === 'bottom' && s.drawerBottom, className)}
      style={width ? ({ '--drawer-w': width } as React.CSSProperties) : undefined}
      aria-label={typeof title === 'string' ? title : undefined}
    >
      {open && (
        <>
          <div className={s.head}>
            <h2 className={s.headTitle}>{title}</h2>
            {headerExtra && <div className={s.headExtra}>{headerExtra}</div>}
            <Button variant="ghost" iconOnly icon={<X />} onClick={onClose}>Close</Button>
          </div>
          <div className={cx(s.body, flush && s.bodyFlush)}>{children}</div>
          {footer && <div className={s.foot}>{footer}</div>}
        </>
      )}
    </dialog>
  );
}
