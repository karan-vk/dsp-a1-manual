import type { ReactNode } from 'react';
import s from './Kbd.module.css';

/** Keyboard key. <Kbd>⌘</Kbd><Kbd>K</Kbd> */
export function Kbd({ children }: { children: ReactNode }) {
  return <kbd className={s.kbd}>{children}</kbd>;
}
