import { useEffect, useState } from 'react';
import { Play, Square } from 'lucide-react';
import { useData } from '../../lib/data.ts';
import { links } from '../../lib/links.ts';
import { useReducedMotion } from '../../lib/utils.ts';
import { Badge, Button, EmptyState, Skeleton, SourceChip } from '../../ui/index.ts';
import { DisplayFace } from './DisplayFace.tsx';
import { diagFile, type DiagData, type Grid, type Legend, type Phase, type Selection } from './displayData.ts';
import s from './Display.module.css';

const phaseNames: Record<string, string> = {
  initial: 'Initial display',
  allOff: 'All off',
  allOn100: 'Full brightness',
  allOn50: 'Half brightness',
  lattice: 'Lattice',
};

export function DisplayTest({ grids, legends, selection }: { grids: Grid[]; legends: Legend[]; selection: Selection }) {
  const { data, loading } = useData<DiagData>(diagFile);
  const menu = data?.menus?.find((item) => item.no === 6);
  const sequence = menu?.sequence ?? [];
  const [picked, setPicked] = useState<string>();
  const [playing, setPlaying] = useState(false);
  const reducedMotion = useReducedMotion();
  const initial = sequence.find((phase) => phase.id === 'initial') ?? sequence[0];
  const phase = sequence.find((candidate) => candidate.id === picked) ?? initial;

  useEffect(() => {
    if (!playing || reducedMotion || !phase?.durationSeconds || !phase.next?.to) return;
    const timeout = setTimeout(() => {
      const next = sequence.find((candidate) => candidate.id === phase.next?.to);
      setPicked(next?.id ?? initial?.id);
      if (!next?.durationSeconds) setPlaying(false);
    }, phase.durationSeconds * 1000);
    return () => clearTimeout(timeout);
  }, [phase, sequence, playing, reducedMotion, initial]);

  if (loading) return <Skeleton height={144} label="Loading display check" />;
  if (!phase?.display) {
    return <EmptyState compact title="The display-check sequence is unavailable"
      missing={['data/manual/diag.json → menu 6 sequence']} actions={<Button to={links.diagMenu(6)}>Open DIAG menu 6</Button>} />;
  }

  const playable = hasTimedCycle(initial, sequence);
  return (
    <>
      <DisplayFace grids={grids} legends={legends} selected={selection} phase={phase} />
      <div className={s.testControls}>
        {!reducedMotion && playable && (
          <Button variant="primary" icon={playing ? <Square /> : <Play />}
            onClick={() => {
              setPicked(playing ? initial?.id : initial?.next?.to);
              setPlaying(!playing);
            }}>{playing ? 'Stop test' : 'Run test'}</Button>
        )}
        <div className={s.toolbar} role="group" aria-label="Test patterns">
          {sequence.filter((candidate) => candidate.display).map((candidate) => (
            <Button key={candidate.id} pressed={phase.id === candidate.id} onClick={() => {
              setPlaying(false);
              setPicked(candidate.id);
            }}>{phaseNames[candidate.id] ?? candidate.label}</Button>
          ))}
        </div>
      </div>
      <div className={s.phaseText} aria-live="polite">
        <div className={s.toolbar}>
          <strong>{phaseNames[phase.id] ?? phase.label}</strong>
          {phase.durationSeconds != null && <span className="mono">{phase.durationSeconds} s</span>}
          {phase.dimmerPercent != null && <span className="mono">{phase.dimmerPercent}%</span>}
          <SourceChip src={phase.src} what={phase.label} />
        </div>
        {phase.plain && <p>{phase.plain} {phase.plainKind && <SourceChip of={phase} kind={phase.plainKind} />}</p>}
        {phase.id === 'lattice' && menu?.latticeInset && <div><SourceChip src={menu.latticeInset.src}>Normal and shorted dots</SourceChip></div>}
      </div>
      <p className={s.muted}>Indicator lighting is approximate. The manual’s small drawings show the indicators as bars.{' '}
        <SourceChip kind="derived" src={phase.src} basis="The figure draws small bars and blocks at the two ends of the tube; their placement is compared with the grid-assignment drawing." />
      </p>
      {reducedMotion && <p className={s.muted}>Choose each pattern manually when reduced motion is enabled.</p>}
      {!playable && <p className={s.muted}>The available patterns can be viewed individually. The complete timed sequence is unavailable.</p>}
      <details className={s.disclosure}>
        <summary><Badge tone="warn">Check</Badge> Reading the timing diagram</summary>
        <div className={s.disclosureBody}>
          {sequence.filter((candidate) => candidate.uncertain || candidate.next?.uncertain).map((candidate) => (
            <p key={candidate.id}>{candidate.durationNote ?? candidate.next?.note ?? candidate.note}{' '}
              <SourceChip src={candidate.src} />
            </p>
          ))}
          {!(sequence.some((candidate) => candidate.uncertain || candidate.next?.uncertain)) && (
            (data?.openDoubts ?? []).filter((doubt) => doubt.where.toLowerCase().includes('menu 6')).map((doubt) => (
              <p key={doubt.doubt}>{doubt.doubt} <SourceChip src={doubt.src} /></p>
            ))
          )}
        </div>
      </details>
      <Button to={links.diagMenu(6)}>Open DIAG menu 6</Button>
    </>
  );
}

function hasTimedCycle(initial: Phase | undefined, sequence: Phase[]) {
  if (!initial?.display || !initial.next?.to) return false;
  const visited = new Set([initial.id]);
  let next = sequence.find((candidate) => candidate.id === initial.next?.to);
  while (next && !visited.has(next.id)) {
    if (!next.display || !next.durationSeconds || !next.next?.to) return false;
    visited.add(next.id);
    const nextId = next.next.to;
    next = sequence.find((candidate) => candidate.id === nextId);
  }
  return next?.id === initial.id && visited.size > 1;
}
