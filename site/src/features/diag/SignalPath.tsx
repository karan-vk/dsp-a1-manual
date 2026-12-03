import { Fragment } from 'react';
import { Link } from 'react-router';
import { cx } from '../../lib/utils.ts';
import { SourceChip } from '../../ui/index.ts';
import { icLink } from './model.ts';
import type { DiagData, SignalPath as Path, SubMenu } from './types.ts';
import s from './Diag.module.css';

interface Props {
  path: Path;
  sub?: SubMenu;
  catalog?: DiagData['blocksCatalog'];
  /** Source of the diagram (sub-menu src). */
  chipSrc?: SubMenu['src'];
}

/**
 * "Where the sound goes in this test": the blocks of the manual's signal-path drawing, in the order
 * they are drawn, each marked working / bypassed / not working. State is always written out, never colour alone.
 */
export function SignalPath({ path, sub, catalog, chipSrc }: Props) {
  const blocks = path.blocks ?? [];
  const analogTest = /analog/i.test(sub?.conditions?.input ?? '');
  const what = (id: string) => catalog?.find((b) => b.id === id);
  if (!blocks.length) {
    if (!path.flow?.length) return path.note ? <p className={s.pathNote}>{path.note}</p> : null;
    return path.flow?.length ? (
      <div className={s.flowOnly}>
        <ul className={s.flowList}>{path.flow.map((f) => <li key={f}>{f}</li>)}</ul>
      </div>
    ) : null;
  }
  // Group the three channel D/A converters into one "Outputs" end cap like the design does.
  return (
    <div className={s.path}>
      <ol className={s.pathRow} aria-label="Signal path blocks, left to right">
        {blocks.map((b, i) => {
          const off = b.state !== 'active' || b.shaded;
          const cat = what(b.id);
          const status = off ? (b.state === 'bypassed' ? 'bypassed' : 'not working') : analogTest ? (b.inAnalogTestPath ? 'carries the test signal' : 'idle (digital sources only)') : 'working';
          const ic = cat?.ic ?? undefined;
          return (
            <Fragment key={`${b.id}-${i}`}>
              {i > 0 && <li className={s.arrow} aria-hidden="true">→</li>}
              <li className={cx(s.block, off && s.blockOff, !off && analogTest && b.inAnalogTestPath && s.blockLive)} title={cat?.what}>
                <strong>{b.label}</strong>
                {cat?.channel && <span className={s.blockSub}>{cat.channel}</span>}
                <span className={s.blockState}>{status}</span>
                {ic && (
                  <Link className={s.blockLink} to={icLink(ic)} aria-label={`Open ${ic} reference`}>
                    {ic} →
                  </Link>
                )}
              </li>
            </Fragment>
          );
        })}
      </ol>
      {path.bypass?.state === 'active' && (
        <p className={s.pathNote}>
          <strong>Analog bypass is active:</strong> {path.bypass.drawnAs ? `the manual draws it as a ${path.bypass.drawnAs}.` : 'the main L/R signal skips the digital section.'}
        </p>
      )}
      {path.outputs && path.outputs.length > 0 && (
        <p className={s.pathNote}>
          <span className="label">Outputs</span> {path.outputs.map((o) => <code key={o} className={s.chipCode}>{o}</code>)}
          {path.outputsExplain && <span className={s.dim}> {path.outputsExplain}</span>}
        </p>
      )}
      {path.legend && <p className={s.pathLegend}>Manual legend: {path.legend}</p>}
      {path.flow && path.flow.length > 0 && (
        <details className={s.flowDetails}>
          <summary>Technician view: the signal flow as the manual draws it</summary>
          <ul className={s.flowList}>{path.flow.map((f) => <li key={f}>{f}</li>)}</ul>
          {path.routing && <p className={s.dim}>{path.routing}</p>}
        </details>
      )}
      <div className={s.chipRow}>
        <SourceChip src={path.pdfPage ? { pdfPage: path.pdfPage, bbox: path.figureBbox } : chipSrc} what="signal-path drawing" />
      </div>
    </div>
  );
}
