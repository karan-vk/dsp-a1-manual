import { useId, useRef, useState, type KeyboardEvent, type ReactNode } from 'react';
import { cx } from '../lib/utils.ts';
import s from './Tabs.module.css';

export interface TabDef {
  id: string;
  label: ReactNode;
  /** Panel content. Omit and render panels yourself if you prefer (use `value`). */
  content?: ReactNode;
  disabled?: boolean;
  /** Small count or badge after the label. */
  count?: ReactNode;
}

export interface TabsProps {
  tabs: TabDef[];
  /** Controlled value. */
  value?: string;
  defaultValue?: string;
  onChange?: (id: string) => void;
  /** Accessible name of the tab list. */
  label: string;
  className?: string;
  /** Stretch tabs to fill the width (phones). */
  stretch?: boolean;
}

/** ARIA tabs with arrow-key / Home / End navigation (automatic activation). */
export function Tabs({ tabs, value, defaultValue, onChange, label, className, stretch }: TabsProps) {
  const [inner, setInner] = useState(defaultValue ?? tabs[0]?.id);
  const current = value ?? inner;
  const uid = useId();
  const listRef = useRef<HTMLDivElement>(null);
  const select = (id: string) => {
    if (value === undefined) setInner(id);
    onChange?.(id);
  };
  const onKey = (e: KeyboardEvent) => {
    const enabled = tabs.filter((t) => !t.disabled);
    const i = enabled.findIndex((t) => t.id === current);
    let next = -1;
    if (e.key === 'ArrowRight') next = (i + 1) % enabled.length;
    else if (e.key === 'ArrowLeft') next = (i - 1 + enabled.length) % enabled.length;
    else if (e.key === 'Home') next = 0;
    else if (e.key === 'End') next = enabled.length - 1;
    if (next >= 0) {
      e.preventDefault();
      const t = enabled[next]!;
      select(t.id);
      listRef.current?.querySelector<HTMLButtonElement>(`[data-tab="${CSS.escape(t.id)}"]`)?.focus();
    }
  };
  const active = tabs.find((t) => t.id === current);
  return (
    <div className={cx(s.tabs, className)}>
      <div role="tablist" aria-label={label} className={cx(s.list, stretch && s.stretch)} ref={listRef} onKeyDown={onKey}>
        {tabs.map((t) => {
          const sel = t.id === current;
          return (
            <button
              key={t.id}
              role="tab"
              type="button"
              data-tab={t.id}
              id={`${uid}-tab-${t.id}`}
              aria-selected={sel}
              aria-controls={t.content !== undefined ? `${uid}-panel-${t.id}` : undefined}
              tabIndex={sel ? 0 : -1}
              disabled={t.disabled}
              className={cx(s.tab, sel && s.selected)}
              onClick={() => select(t.id)}
            >
              {t.label}
              {t.count != null && <span className={s.count}>{t.count}</span>}
            </button>
          );
        })}
      </div>
      {active?.content !== undefined && (
        <div role="tabpanel" id={`${uid}-panel-${active.id}`} aria-labelledby={`${uid}-tab-${active.id}`} className={s.panel} tabIndex={0}>
          {active.content}
        </div>
      )}
    </div>
  );
}
