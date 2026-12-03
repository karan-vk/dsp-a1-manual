import { isMac } from '../lib/utils.ts';
import { Dialog, Kbd } from '../ui/index.ts';
import s from './ShortcutsDialog.module.css';

const ROWS: [string[], string][] = [
  [[isMac ? '⌘' : 'Ctrl', 'K'], 'Search / command palette'],
  [['/'], 'Search / command palette'],
  [['?'], 'This list'],
  [['Esc'], 'Close a panel or dialog'],
  [['['], 'Previous page (original manual)'],
  [[']'], 'Next page (original manual)'],
  [['+', '−'], 'Zoom in / out (in a page viewer)'],
  [['0'], 'Fit the page (in a page viewer)'],
  [['←', '↑', '→', '↓'], 'Pan (in a page viewer)'],
  [['r'], 'Rotate 90° (in a page viewer)'],
  [['↑', '↓', 'Enter'], 'Move and open rows (in tables)'],
];

export function ShortcutsDialog({ open, onClose }: { open: boolean; onClose: () => void }) {
  return (
    <Dialog open={open} onClose={onClose} title="Keyboard shortcuts">
      <dl className={s.list}>
        {ROWS.map(([keys, what]) => (
          <div key={what + keys.join()} className={s.row}>
            <dt className={s.keys}>{keys.map((k) => <Kbd key={k}>{k}</Kbd>)}</dt>
            <dd>{what}</dd>
          </div>
        ))}
      </dl>
    </Dialog>
  );
}
