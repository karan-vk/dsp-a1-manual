import { Skeleton, EmptyState, Page, PageHeader, SourceChip, Tabs } from '../../ui/index.ts';
import { useData } from '../../lib/data.ts';
import { CircuitTab } from './CircuitTab.tsx';
import { ConceptsTab } from './ConceptsTab.tsx';
import { KeysTab } from './KeysTab.tsx';
import { PartsTab } from './PartsTab.tsx';
import { TroubleTab } from './TroubleTab.tsx';
import { RemoteProvider, useRemote } from './useRemote.tsx';
import type { RemoteData, TabId } from './model.ts';
import s from './RemotePage.module.css';

export function Component() {
  const { data, loading, missing, error } = useData<RemoteData>('manual/remote');
  return (
    <Page width="wide">
      {loading ? (
        <>
          <PageHeader title="Remote control" crumbs={[{ label: 'Reference' }, { label: 'Remote control' }]} />
          <Skeleton height={320} label="Loading the remote control data" />
        </>
      ) : !data ? (
        <>
          <PageHeader title="Remote control" crumbs={[{ label: 'Reference' }, { label: 'Remote control' }]} />
          <EmptyState title={missing ? 'The remote-control data is not available yet' : 'The remote-control data could not be read'} missing={['data/manual/remote.json']}>
            {error && !missing ? error.message : 'Extraction of PDF pages 85–89 has not delivered this file.'}
          </EmptyState>
        </>
      ) : (
        <RemoteProvider data={data}>
          <Inner />
        </RemoteProvider>
      )}
    </Page>
  );
}

const TABS: { id: TabId; label: string }[] = [
  { id: 'keys', label: 'Keys' },
  { id: 'how', label: 'How it works' },
  { id: 'fix', label: 'Troubleshoot' },
  { id: 'circuit', label: 'Circuit' },
  { id: 'parts', label: 'Parts' },
];

function Inner() {
  const { data, tab, update } = useRemote();
  const m = data.model;
  return (
    <>
      <PageHeader
        crumbs={[{ label: 'Reference' }, { label: 'Remote control' }]}
        title="Remote control"
        docTitle={`Remote control${m?.type ? ` ${m.type}` : ''}`}
        lede={
          <>
            The learning remote that came with the amplifier{m?.type ? <> (<span className="mono">{m.type}</span>)</> : ''}. Tap a key to see what it sends in each mode, and whether it can copy or run a macro.
          </>
        }
        actions={<SourceChip src={{ pdfPage: 85 }} what="remote control pages">manual pp.99–103</SourceChip>}
      />
      <div className={s.tabs}>
        <Tabs
          label="Remote control sections"
          value={tab}
          onChange={(id) => update({ tab: id as TabId })}
          tabs={TABS.map((t) => ({ id: t.id, label: t.label }))}
        />
      </div>
      <div role="tabpanel" aria-label={TABS.find((t) => t.id === tab)?.label} className={s.panel}>
        {tab === 'keys' && <KeysTab />}
        {tab === 'how' && <ConceptsTab />}
        {tab === 'fix' && <TroubleTab />}
        {tab === 'circuit' && <CircuitTab />}
        {tab === 'parts' && <PartsTab />}
      </div>
    </>
  );
}
