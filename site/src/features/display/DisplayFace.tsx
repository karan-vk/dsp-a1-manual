import { glyph } from '../../ui/flfont.ts';
import { cx } from '../../lib/utils.ts';
import { legendAnode, legendLabel, type DisplayData, type Grid, type Legend, type Phase, type Selection } from './displayData.ts';
import s from './Display.module.css';

const sample = ['DSP-A1', 'DISPLAY MAP'];
const leftLegendCount = 9;
const latticeLegendAnodes = new Set(['P14A', 'P16A', 'P17A', 'P18A', 'P19A', 'P20A',
  'P26A', 'P27A', 'P28A', 'P30A', 'P33A', 'P34A']);

function DotGlyph({ char, pattern, selected }: {
  char: string;
  pattern: NonNullable<Phase['display']>['type'];
  selected?: number;
}) {
  const bits = glyph(char);
  return (
    <svg viewBox="0 0 5 7" aria-hidden="true" className={s.glyph}>
      {Array.from({ length: 35 }, (_, index) => {
        const x = index % 5;
        const y = Math.floor(index / 5);
        const lit = pattern === 'allOn' || (pattern === 'lattice' && (x + y) % 2 === 0)
          || (pattern === 'text' && Boolean((bits?.[x] ?? 0) & (1 << y)));
        return <rect className={cx(lit ? s.lit : s.unlit, selected === index && s.selectedPixel)} data-pixel={index} key={index} x={x + 0.1} y={y + 0.1} width={0.8} height={0.8} />;
      })}
    </svg>
  );
}

export function DisplayFace({ grids, legends, selected, choose, phase, matrices, overview = false }: {
  grids: Grid[];
  legends: Legend[];
  selected: Selection;
  choose?: (selection: Selection) => void;
  phase?: Phase;
  matrices?: NonNullable<DisplayData['segmentDesignation']>['matrices'];
  overview?: boolean;
}) {
  const pattern = phase?.display?.type ?? 'text';
  const lines = choose || overview ? sample : phase?.display?.flLines ?? [];
  const symbolsGrid = grids.find((grid) => grid.grid === '16GA');
  const drawLegend = (legend: Legend) => {
    const anode = legendAnode(legend);
    const active = selected.grid === symbolsGrid?.grid && selected.anode === anode;
    const lit = choose || overview || pattern === 'allOn' || (pattern === 'text' && ['P26A', 'P21A'].includes(anode ?? ''))
      || (pattern === 'lattice' && latticeLegendAnodes.has(anode ?? ''));
    const classes = cx(s.legend, lit && s.legendLit, active && !!choose && s.legendActive);
    const key = legendLabel(legend);
    return choose && symbolsGrid && anode
      ? <button type="button" key={key} className={classes} aria-label={key} aria-pressed={active}
          onClick={() => choose({ grid: symbolsGrid.grid, anode })}>{legend.text}</button>
      : <span key={key} className={classes}>{legend.text}</span>;
  };

  return (
    <div className={s.glass} tabIndex={choose ? 0 : undefined} role={choose ? 'region' : 'img'}
      aria-label={choose ? 'Front display replica. Scroll within the display to see both ends.' : overview ? 'Entire display face with sample text and the two indicator banks' : phase?.label}>
      <div className={cx(s.face, choose ? s.interactiveFace : s.testFace, phase?.dimmerPercent === 50 && s.dimFace)}
        aria-hidden={choose ? undefined : true}>
        <div className={s.leftBank}>{legends.slice(0, leftLegendCount).map(drawLegend)}</div>
        <div className={s.characters}>
          {(['upper', 'lower'] as const).map((row, rowIndex) => (
            <div key={row} className={s.charactersRow} role={choose ? 'group' : undefined} aria-label={choose ? `${row} text line` : undefined}>
              {grids.filter((grid) => grid.row === row && grid.grid !== '16GA').map((grid, index) => {
                const active = grid.grid === selected.grid;
                const dots = matrices?.find((matrix) => matrix.letter === (row === 'upper' ? 'A' : 'B'))?.dots;
                const dot = active ? dots?.find((item) => item.anode === selected.anode) : undefined;
                const selectedPixel = dot && (dot.row - 1) * 5 + dot.column - 1;
                const display = <DotGlyph char={lines[rowIndex]?.[index] ?? ' '} pattern={pattern} selected={selectedPixel} />;
                return choose
                  ? <button key={grid.grid} type="button" aria-label={`Grid ${grid.grid}`} aria-pressed={active}
                      className={s.character} onClick={(event) => {
                        const pixel = event.target instanceof Element ? event.target.getAttribute('data-pixel') : null;
                        const anode = pixel == null ? undefined : dots?.find((item) =>
                          (item.row - 1) * 5 + item.column - 1 === Number(pixel))?.anode;
                        choose({ grid: grid.grid, anode });
                      }}>{display}</button>
                  : <span className={s.character} key={grid.grid}>{display}</span>;
              })}
            </div>
          ))}
        </div>
        <div className={s.rightBank}>{legends.slice(leftLegendCount).map(drawLegend)}</div>
      </div>
    </div>
  );
}
