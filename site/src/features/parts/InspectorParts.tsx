import { Link } from 'react-router';
import type { InspectorSectionProps } from '../../app/types.ts';
import { useData } from '../../lib/data.ts';
import { links } from '../../lib/links.ts';
import { refKind } from '../../lib/refs.ts';
import { MarketTag, Skeleton } from '../../ui/index.ts';
import { describe, rowsForRef, useCatalogue } from './model.ts';
import { BuySummary } from './BuyPanel.tsx';
import { rowContext } from './modern.ts';
import { AddToBomButton, RowFlags, TypeExplain } from './PartDetail.tsx';
import { SemiPanel } from './SemiPanel.tsx';
import type { ChartFile, SemiResearchFile } from './semis.ts';
import s from './PartDetail.module.css';

/** Component-inspector section: the part in plain words, its marks and flags, datasheet and substitutes. */
export default function InspectorParts({ designator, board }: InspectorSectionProps) {
  const { cat, loading } = useCatalogue();
  const rows = cat && board ? rowsForRef(cat, designator, board) : [];
  const semi = rows.some((r) => ['transistor', 'diode', 'ic'].includes(r.cat));
  const research = useData<SemiResearchFile>(semi ? 'research/semiconductors' : null);
  const chart = useData<ChartFile>(semi ? 'manual/semiconductors' : null);

  if (loading) return <Skeleton lines={3} />;
  if (!cat) return <p className={s.muted}>The parts catalogue is not available.</p>;
  if (!board) return <p className={s.muted}>Pick a board to see this part's details.</p>;
  if (rows.length === 0) {
    return (
      <p className={s.muted}>
        {refKind(designator) === 'R'
          ? 'Not in the board parts lists. Ordinary carbon and chip resistors are ordered by value from the resistor tables. '
          : 'No parts-list row for this reference. '}
        <Link className={s.link} to={refKind(designator) === 'R' ? '/parts?tab=resistors' : links.partsQuery(designator)}>
          {refKind(designator) === 'R' ? 'Resistor tables' : 'Search the parts list'}
        </Link>
      </p>
    );
  }
  return (
    <div className={s.detail}>
      {rows.map((r) => (
        <div key={r.id} className={s.block}>
          <p className={s.lede}>
            {describe(r, cat.types)} {r.markets?.length ? <MarketTag codes={r.markets} /> : null}
          </p>
          <TypeExplain row={r} cat={cat} />
          <RowFlags row={r} cat={cat} />
          <BuySummary partNos={[r.partNo]} context={rowContext(r)} />
          {rows.length > 1 && <AddToBomButton row={r} />}
        </div>
      ))}
      {semi && rows[0] && (research.data || chart.data) && <SemiPanel row={rows[0]} research={research.data} chart={chart.data} />}
      <Link className={s.link} to={links.part(board, designator)}>Full details in the parts list →</Link>
    </div>
  );
}
