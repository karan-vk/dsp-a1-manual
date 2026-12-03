import { SourceChip } from '../../ui/index.ts';
import type { ResearchPart } from './data.ts';
import s from './Ics.module.css';

export function PartResearch({ part }: { part: ResearchPart }) {
  return (
    <div className={s.research}>
      <h4 className="mono">{part.type}</h4>
      {part.pinout && <p>{part.pinout}</p>}
      <div className={s.actions}>{part.sources?.filter((source) => ['datasheet', 'manufacturer'].includes(source.type ?? '')).map((source) => (
        <SourceChip key={source.url} kind="external" url={source.url} sourceTitle={source.title} confidence={part.confidence}>{source.type === 'datasheet' ? 'Datasheet ↗' : 'Manufacturer ↗'}</SourceChip>
      ))}</div>
      {part.replacements?.map((replacement) => (
        <p key={replacement.type}><strong className="mono">{replacement.type}</strong> · {replacement.relation}. {replacement.caveats}{' '}
          {replacement.sources?.map((source) => <SourceChip key={source.url} kind="external" url={source.url} sourceTitle={source.title} />)}
        </p>
      ))}
    </div>
  );
}
