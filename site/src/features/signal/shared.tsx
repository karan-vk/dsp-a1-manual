import { useEffect, useState, type ReactNode } from 'react';
import { NavLink } from 'react-router';
import { Bookmark, PanelRightOpen } from 'lucide-react';
import { pin, useCase } from '../../lib/case.ts';
import { loadAll, useDataFiles } from '../../lib/data.ts';
import { links } from '../../lib/links.ts';
import { openSplit, usePane } from '../../lib/split.ts';
import { Button, Callout, Page, PageHeader, SourceChip } from '../../ui/index.ts';
import type { Sheet } from './model.ts';
import styles from './Signal.module.css';

export function TracePage({ title, lede, children }: { title: string; lede: string; children: ReactNode }) {
  return (
    <Page width="wide" className={styles.page}>
      <PageHeader crumbs={[{ label: 'Understand' }, { label: 'Tracer' }]} title={title} lede={lede}
        actions={<nav className={styles.tabs} aria-label="Tracer views">
          <NavLink end to={links.signalFlow()}>Signal</NavLink>
          <NavLink end to="/power-tree">Power</NavLink>
          <NavLink end to="/interconnect">Boards</NavLink>
        </nav>} />
      {children}
    </Page>
  );
}

const SCHEMATICS = /^manual\/schematic-p\d+$/;
const SCHEMATIC_PAGES = [54, 55, 56, 57, 58, 59, 60, 61];

export function useSheets() {
  const { files, loading: indexing } = useDataFiles(SCHEMATICS);
  const keys = files.map((f) => f.path).join('|');
  const [state, setState] = useState<{ keys: string; sheets: Sheet[] }>();
  useEffect(() => {
    let live = true;
    if (keys) void loadAll<Sheet>(keys.split('|')).then((list) => {
      if (live) setState({ keys, sheets: list.map((item) => item.data).filter((data) => data.sheet?.pdfPage) });
    });
    return () => { live = false; };
  }, [keys]);
  const sheets = state?.sheets ?? [];
  const loading = indexing || Boolean(keys && state?.keys !== keys);
  return { sheets, loading, missing: SCHEMATIC_PAGES.filter((page) => !sheets.some((sheet) => sheet.sheet.pdfPage === page)) };
}

export function PinToCase({ itemKey, label, url }: { itemKey: string; label: string; url: string }) {
  const existing = useCase()?.pins.some((item) => item.kind === 'other' && item.key === itemKey);
  return existing
    ? <Button to={links.caseFile()} icon={<Bookmark size={16} />}>Saved in case file</Button>
    : <Button type="button" icon={<Bookmark size={16} />} onClick={() => pin({ kind: 'other', key: itemKey, label, url })}>Pin to case file</Button>;
}

export function SplitButton({ to }: { to: string }) {
  const pane = usePane();
  return pane === 'main'
    ? <Button type="button" icon={<PanelRightOpen size={16} />} onClick={() => openSplit(to)}>View beside tracer</Button>
    : null;
}

export function ElectricalSafety({ power = false }: { power?: boolean }) {
  return (
    <Callout tone="danger" title={power ? 'Mains voltage and stored charge' : 'Live circuitry and stored charge'}
      actions={<Button to={links.safety()} variant="ghost">Read safety first</Button>}>
      {power
        ? 'Unplug the amplifier before opening it. Power-amp capacitors can hold a dangerous charge after unplugging. Leave live supply measurements to a qualified technician.'
        : 'Leave internal live measurements to a qualified technician. The mains area can be live in standby, and the power-amp capacitors can hold a charge after unplugging.'}
      {' '}<SourceChip src={{ pdfPage: 2 }} />
    </Callout>
  );
}

export function Check({ reason }: { reason?: string }) {
  if (!reason) return null;
  return <details className={styles.check}><summary>Check</summary><p>{reason}</p></details>;
}
