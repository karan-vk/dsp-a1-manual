import { Link } from 'react-router';
import type { InspectorSectionProps } from '../../app/types.ts';
import { useData } from '../../lib/data.ts';
import { useInspector } from '../../lib/inspector.ts';
import { links } from '../../lib/links.ts';
import { Badge, EmptyState, Skeleton, SourceChip } from '../../ui/index.ts';
import { cellMatches, researchFile, semiconductorsFile, shortRoles, typeKey, type ChartFile, type ResearchFile, useChips } from './data.ts';
import { PartResearch } from './PartResearch.tsx';
import s from './Ics.module.css';

export default function IcInspector({ designator, board, entry }: InspectorSectionProps) {
  const isIc = /^IC\d/i.test(designator);
  const { chips, loading, unavailable } = useChips(isIc);
  const chart = useData<ChartFile>(isIc ? semiconductorsFile : null);
  const research = useData<ResearchFile>(isIc ? researchFile : null);
  if (!isIc) return null;
  if (loading || chart.loading) return <Skeleton lines={2} />;

  const chip = chips.find((item) => item.id === entry?.ic || (item.board === board && item.ref === designator));
  const partText = entry?.parts?.flatMap((part) => [part.type, ...(part.desc?.split(/\s+/) ?? [])])
    .filter((part): part is string => Boolean(part)) ?? [];
  const candidates = chip ? [chip.partNumber] : partText;
  const chartCell = chart.data?.groups?.flatMap((group) => group.cells ?? []).find((cell) =>
    candidates.some((candidate) => cellMatches(cell, candidate)));
  const matches = research.data?.parts?.filter((part) => candidates.some((candidate) => typeKey(candidate) === typeKey(part.type)));
  const close = useInspector.getState().close;

  if (!chip && !chartCell && !matches?.length) return <EmptyState compact title="No matching pin table or package outline"
    missing={[...unavailable, ...(chart.data ? [] : [semiconductorsFile])].map((file) => `data/${file}.json`)} />;

  return <div className={s.inspectorContent}>
    {chip && <>
      <p><strong className="mono">{chip.partNumber}</strong> <SourceChip src={chip.headingSrc} /></p>
      <p>{shortRoles[chip.id] ?? chip.role?.beginner} <SourceChip of={chip.role} /></p>
      <div className={s.actions}>
        <Link className={s.circuitLink} to={links.ic(chip.id)} onClick={close}>Open pin explorer</Link>
        {chip.package?.pinCount && <span className="label">{chip.package.type} · {chip.package.pinCount} pins</span>}
      </div>
    </>}
    {chartCell && <div className={s.actions}>
      <Link className={s.circuitLink} to={`${links.ic('semiconductors')}#outline-${chartCell.id}`} onClick={close}>{chip ? 'Semiconductor outline' : chartCell.types?.join(' · ')}</Link>
      {(chartCell.uncertain || chartCell.caution || chartCell.viewNote) && <Badge tone="warn">Check lead order</Badge>}
    </div>}
    {matches?.map((part) => <PartResearch key={part.type} part={part} />)}
  </div>;
}
