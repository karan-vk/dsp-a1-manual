import { Fragment } from 'react';
import { Link } from 'react-router';
import type { Expected, Measurement } from '../../lib/case.ts';
import { links } from '../../lib/links.ts';
import { Badge, BiasOrder, Button, EmptyState, Ref, Section, Skeleton, SourceChip } from '../../ui/index.ts';
import type { IdleTarget, useManual } from './manual.ts';
import { expectedText, latest, matches, measuredText, pinIdentity, result, safeLink, type Target } from './model.ts';
import s from './Workbench.module.css';

export const powerTree = '/power-tree';

export function withSavedExpectation(target: Target, measurements: Measurement[]): Target {
  const m = latest(target, measurements);
  if (!m?.expected || (target.expected && !pinIdentity(m))) return target;
  return { ...target, expected: m.expected, unit: m.expected.unit, src: m.src ?? target.src };
}

export function Comparison({ measurement, expected, unverified }: {
  measurement?: Measurement; expected?: Expected; unverified?: boolean;
}) {
  const label = result(measurement, expected, unverified);
  const tone = ['In range', 'Matches'].includes(label) ? 'ok'
    : ['Below range', 'Above range', 'Differs'].includes(label) ? 'warn' : 'neutral';
  return <Badge mono tone={tone}>{label}</Badge>;
}

function Check({ reason }: { reason: string }) {
  return <details className={s.check}><summary>Check source</summary><p>{reason}</p></details>;
}

function ExpectedCell({ target }: { target: Target }) {
  return (
    <>
      <span className={target.expected ? 'mono' : s.meta}>{expectedText(target.expected)}</span>
      {target.src && <SourceChip src={target.src} what={target.label} />}
    </>
  );
}

function IdleTable({ targets, measurements, open }: {
  targets: IdleTarget[]; measurements: Measurement[]; open: (node: string) => void;
}) {
  return (
    <div className={s.tableFrame}>
      <table className={s.table} role="table" aria-label="Idling current measurements">
        <thead role="rowgroup"><tr role="row">
          <th scope="col">Channel</th><th scope="col">Measure across</th><th scope="col">Trimmer</th>
          <th scope="col">Expected</th><th scope="col">Measured</th><th scope="col">Result</th>
          <th scope="col" data-print="hide"><span className="visually-hidden">Actions</span></th>
        </tr></thead>
        <tbody role="rowgroup">
          {targets.map((target) => {
            const m = latest(target, measurements);
            const status = result(m, target.expected);
            return (
              <tr role="row" key={target.channel} className={['Below range', 'Above range'].includes(status) ? s.attention : undefined}>
                <th scope="row" className="mono">{target.channel}</th>
                <td><span className={s.cellLabel}>Measure across</span>
                  {target.refs.length ? target.refs.map((ref, index) => <Fragment key={ref}>
                    {index > 0 && ' or '}<Ref board={target.board} designator={ref} showBoard={false} className={s.testRef} />
                  </Fragment>) : 'Test point unavailable'}
                  {target.across && <small className={s.across}>{target.across}</small>}
                  {target.check && <Check reason={target.check} />}
                </td>
                <td><span className={s.cellLabel}>Trimmer</span>{target.adjust ? <Ref designator={target.adjust} board={target.board} showBoard className={s.testRef} /> : 'Unrecorded'}</td>
                <td><span className={s.cellLabel}>Expected</span><ExpectedCell target={target} /></td>
                <td><span className={s.cellLabel}>Measured</span><span className="mono">{m ? measuredText(m) : 'none'}</span></td>
                <td><span className={s.cellLabel}>Result</span><Comparison measurement={m} expected={target.expected} /></td>
                <td data-print="hide"><Button variant="ghost" onClick={() => open(target.node)} aria-label={`Log ${target.label}`}>Log</Button></td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}

export function Readings({ manual, measurements, open }: {
  manual: ReturnType<typeof useManual>; measurements: Measurement[]; open: (node: string) => void;
}) {
  const { adjustmentData, adjustmentsLoading, rails, railsLoading, pinnedIcTargets, pinDataLoading, pinDataMissing } = manual;
  const idle = manual.idle.map((target) => ({ ...target, ...withSavedExpectation(target, measurements) }));
  const visibleIc = pinnedIcTargets;
  const other = measurements.filter((m) => ![...idle, ...rails, ...visibleIc].some((target) => matches(target, m)));
  return (
    <>
      <Section title="Idling current" id="idling-current"
        aside={<span className="mono">Seven channels · mV DC {adjustmentData?.tableSrc && <SourceChip src={adjustmentData.tableSrc} />}</span>}>
        {adjustmentData?.precondition && (
          <BiasOrder printed={adjustmentData.precondition} printedSrc={adjustmentData.preconditionSrc} />
        )}
        {adjustmentsLoading ? <Skeleton lines={3} label="Loading idling current readings" /> : <>
          {!adjustmentData?.rows?.length && <EmptyState compact title="Idling current table unavailable" missing={['data/manual/adjustments.json']}
            actions={<Button to={links.original(10)}>Open original page</Button>} />}
          <IdleTable targets={idle} measurements={measurements} open={open} />
        </>}
      </Section>
      <Section title="Supply rails" id="supply-rails" aside={manual.railSource && <SourceChip src={manual.railSource} what="Monitored supply rails" />} description="The voltages supplied to different parts of the amplifier.">
        <div className={s.railGrid}>
          {rails.map((item) => {
            const target = withSavedExpectation(item, measurements);
            const m = latest(target, measurements);
            return (
              <article className={s.rail} key={target.node}>
                <h3 className="mono">{target.label.replace(/^-/, '−')}</h3>
                <dl>
                  <div><dt>Expected</dt><dd>{railsLoading && !target.expected ? 'Checking schematics…' : <ExpectedCell target={target} />}</dd></div>
                  <div><dt>Measured</dt><dd className="mono">{m ? measuredText(m) : 'none'}</dd></div>
                </dl>
                <div><Comparison measurement={m} expected={target.expected} unverified={target.rangeUnverified} /></div>
                {target.check && <Check reason={target.check} />}
                {!target.expected && !railsLoading && <Link className={s.textLink} to={target.url ?? links.original(60)}>Original page</Link>}
                <div data-print="hide"><Button variant="ghost" onClick={() => open(target.node)} aria-label={`Log ${target.label} rail`}>Log reading</Button></div>
              </article>
            );
          })}
          <div className={s.tracer} data-print="hide"><Button to={powerTree}>Open the power tree</Button></div>
        </div>
        {!railsLoading && rails.some((target) => !target.expected && !latest(target, measurements)?.expected) && (
          <p className={s.meta}>Missing expected values can be checked on the original schematic pages.</p>
        )}
      </Section>
      <Section title="IC pin readings" id="ic-pins">
        {pinDataLoading && <Skeleton lines={2} label="Loading IC pins" />}
        {pinDataMissing.length > 0 && <EmptyState compact title="Some pin reference data is unavailable" missing={pinDataMissing} />}
        {visibleIc.length ? <ul className={s.readingList}>
          {visibleIc.map((item) => {
            const target = withSavedExpectation(item, measurements);
            const m = latest(target, measurements);
            return <li key={target.node}>
              <Link className={s.textLink} to={safeLink(target.url) ?? links.ic('')}>{target.label}</Link>
              <dl>
                <div><dt>Expected</dt><dd><ExpectedCell target={target} /></dd></div>
                <div><dt>Measured</dt><dd className="mono">{m ? measuredText(m) : 'none'}</dd></div>
              </dl>
              <Comparison measurement={m} expected={target.expected} unverified={target.rangeUnverified} />
              {target.check && <Check reason={target.check} />}
              <div data-print="hide"><Button variant="ghost" onClick={() => open(target.node)} aria-label={`Log ${target.label}`}>Log reading</Button></div>
            </li>;
          })}
        </ul> : <EmptyState compact title="No IC pins recorded" actions={<span data-print="hide"><Button to={links.ic('')}>Browse IC pinouts</Button></span>}>
          Pin a test point or log a reading from an IC’s page to see it here.
        </EmptyState>}
      </Section>
      {other.length > 0 && <Section title="Other readings" id="other-readings">
        <ul className={s.readingList}>
          {[...new Map(other.map((m) => [m.node, m])).values()].map((m) =>
            <li key={m.node}>
              {safeLink(m.url) ? <Link className={s.textLink} to={m.url!}>{m.label}</Link> : <strong>{m.label}</strong>}
              <dl>
                <div><dt>Expected</dt><dd><ExpectedCell target={m} /></dd></div>
                <div><dt>Measured</dt><dd className="mono">{measuredText(m)}</dd></div>
              </dl>
              <Comparison measurement={m} />
              <div data-print="hide"><Button variant="ghost" onClick={() => open(m.node)} aria-label={`Log ${m.label}`}>Log reading</Button></div>
            </li>)}
        </ul>
      </Section>}
    </>
  );
}
