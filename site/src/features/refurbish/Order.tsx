import { Link } from 'react-router';
import { links } from '../../lib/links.ts';
import { Badge, BiasOrder, Button, Callout, Explain, SourceChip, Steps, type StepDef } from '../../ui/index.ts';
import { Check, Chip } from './shared.tsx';
import { chipFromSource, clean, type PlanModel } from './model.ts';
import type { RefurbData } from './types.ts';
import s from './Refurbish.module.css';

const HAZARD = /plug|switch on|mains|bulb/i;

export function OrderOfWork({ data, model, selected }: { data: RefurbData; model: PlanModel; selected: string[] }) {
  const dim = data.practices?.find((p) => p.id === 'dim-bulb-tester');
  const discharge = data.practices?.find((p) => p.id === 'capacitor-discharge');
  const dc = data.practices?.find((p) => p.id === 'dc-offset-check');
  const fp = data.firstPowerUp;
  const idle = data.idlingCurrent;
  const set = new Set(selected);
  const middle = model.tasks.filter((t) => set.has(t.id) && t.id !== 'powerup' && t.id !== 'idle');

  const steps: StepDef[] = (fp?.steps ?? []).map((text, i) => ({
    id: `s${i + 1}`,
    title: clean(text),
    hazard: HAZARD.test(text) && !/^Before plugging in/i.test(text),
    aside: /DIAG/.test(text) ? (
      <Link to={links.diagMenu()} className={s.moreLink}>
        DIAG mode →
      </Link>
    ) : /idling current/i.test(text) ? (
      <Link to={links.adjustments()} className={s.moreLink}>
        Adjustments →
      </Link>
    ) : undefined,
  }));

  return (
    <ol className={s.phases}>
      <li className={s.phase} id="order-1">
        <div className={s.phaseHead}>
          <span className={`mono ${s.phaseNo}`}>1</span>
          <h3 className={s.h3}>Safe first power-up</h3>
          {fp && <SourceChip kind={fp.kind ?? 'general'} confidence={fp.confidence ?? 'high'} basis={fp.label} />}
        </div>
        <Callout tone="danger" title="Mains voltage and stored charge.">
          The inside of the amplifier is live at mains voltage, and the two 27,000 µF reservoir capacitors (MAIN C111 and C112) can stay charged after the plug is out. A dim-bulb tester limits the current but does not isolate you from the mains.{' '}
          <Link to={links.safety()}>Read Safety first</Link> before you open the case.
        </Callout>
        {fp?.audience && (
          <Callout tone="warn" title="Who this is for.">
            {clean(fp.audience)}
          </Callout>
        )}
        {fp?.neverTouch && (
          <Callout tone="danger" title="Never touch live parts.">
            {clean(fp.neverTouch)}
          </Callout>
        )}
        {discharge && (
          <Explain beginner={clean(discharge.beginner)} technician={clean(discharge.technician)} reading={false} source={{ kind: discharge.kind ?? 'general', confidence: 'high', basis: discharge.title }} />
        )}
        {dim && (
          <div className={s.practice}>
            <h4 className={s.miniHead}>{dim.title}</h4>
            <Explain beginner={clean(dim.beginner)} technician={clean(dim.technician)} reading={false} />
            {dim.cautions && dim.cautions.length > 0 && (
              <ul className={s.cautions}>
                {dim.cautions.map((c) => (
                  <li key={c}>{clean(c)}</li>
                ))}
              </ul>
            )}
            {dim.sourceConflict && <Check>Sources disagree on the bulb size. {clean(dim.sourceConflict)}</Check>}
            <div className={s.chips}>
              {(dim.sources ?? []).slice(0, 3).map((src, i) => (
                <Chip key={i} spec={chipFromSource(src, 'high')} />
              ))}
            </div>
          </div>
        )}
        {steps.length > 0 ? <Steps id="refurbish-powerup" steps={steps} /> : <p className={s.dim}>The first power-up steps are not in the data yet.</p>}
        {dc && (
          <div className={s.practice}>
            <h4 className={s.miniHead}>{dc.title}</h4>
            <Explain beginner={clean(dc.beginner)} technician={clean(dc.technician)} reading={false} source={{ kind: dc.kind ?? 'general', confidence: 'medium', basis: 'General practice: the service manual (pdf p.10) gives no offset figure.' }} />
          </div>
        )}
      </li>

      <li className={s.phase} id="order-2">
        <div className={s.phaseHead}>
          <span className={`mono ${s.phaseNo}`}>2</span>
          <h3 className={s.h3}>The work you ticked</h3>
        </div>
        {middle.length === 0 ? (
          <p className={s.dim}>Nothing ticked in the planner between the first power-up and the idling-current re-set.</p>
        ) : (
          <ol className={s.miniList}>
            {middle.map((t) => (
              <li key={t.id}>
                <a href={`#task-${t.id}`}>{t.title}</a>
                {t.conditional && <Badge tone="neutral">only if needed</Badge>}
              </li>
            ))}
          </ol>
        )}
        <p className={s.small}>Test after each fix with DIAG mode before going on, the way the filmed repair does, and bring the unit up on the dim bulb again after any capacitor work.</p>
      </li>

      <li className={s.phase} id="order-3">
        <div className={s.phaseHead}>
          <span className={`mono ${s.phaseNo}`}>3</span>
          <h3 className={s.h3}>Re-set the idling current</h3>
          {idle?.src && <SourceChip src={{ pdfPage: idle.src.pdfPage, manualPage: idle.src.manualPage }} what="Idling current adjustment" />}
        </div>
        {!idle ? (
          <p className={s.dim}>The idling-current data is not available yet.</p>
        ) : (
          <>
            <Explain
              beginner={`After any work near the power amplifiers, each channel’s standing current must be checked again. Follow the safe order below, then turn the trimmer for that channel until the meter reads ${idle.target ?? 'the target value'}.`}
              technician={`${idle.target ?? ''}. Safe order below: discharge, clip on with power off, watch at switch-on, stop on 0 mV or a fast rise, then warm up and adjust.`}
              reading={false}
            />
            <BiasOrder
              link={false}
              printed={idle.precondition}
              printedSrc={idle.src ? { pdfPage: idle.src.pdfPage, manualPage: idle.src.manualPage } : undefined}
            />
            <div className={s.tableBox} tabIndex={0} role="region" aria-label="Idling current test points">
              <table className={s.capTable}>
                <caption className="visually-hidden">Trimmer and test point for each channel</caption>
                <thead>
                  <tr>
                    <th scope="col">Channel</th>
                    <th scope="col">Board · trimmer</th>
                    <th scope="col">Measure across</th>
                  </tr>
                </thead>
                <tbody>
                  {(idle.channels ?? []).map((c) => (
                    <tr key={`${c.channel}`}>
                      <th scope="row">{c.channel}</th>
                      <td className="mono">
                        {c.board} · {c.trimmer}
                      </td>
                      <td>
                        {c.measure}
                        {c.erratum && <Check>{clean(c.erratum)}</Check>}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <p className={s.small}>VR301 and VR302 exist on both MAIN and VIDEO. They are different channels, so always say which board.</p>
            {idle.procedure?.audience && (
              <Callout tone="warn" title="Who this is for.">
                {clean(idle.procedure.audience)}
              </Callout>
            )}
            {idle.procedure?.neverTouch && (
              <Callout tone="danger" title="Never touch live parts.">
                {clean(idle.procedure.neverTouch)}
              </Callout>
            )}
            {idle.procedure?.steps && (
              <details className={s.details}>
                <summary>Procedure ({idle.procedure.steps.length} steps)</summary>
                <ol className={s.procList}>
                  {idle.procedure.steps.map((st) => (
                    <li key={st}>{clean(st)}</li>
                  ))}
                </ol>
                <div className={s.chips}>
                  <SourceChip kind="general" confidence={idle.procedure.confidence ?? 'high'} basis="General bench practice built on the manual’s adjustment table." />
                  {idle.procedure.why && <SourceChip kind="derived" confidence="high" basis={clean(idle.procedure.why)}>derived: why 2.5–6 mV</SourceChip>}
                </div>
              </details>
            )}
            {idle.whenToDo && <p className={s.small}>{idle.whenToDo}</p>}
            <div className={s.btnRow}>
              <Button variant="primary" to={links.adjustments()}>
                Open the Adjustments page
              </Button>
              <Button to={`${links.adjustments()}#readings`}>Log my readings</Button>
            </div>
          </>
        )}
      </li>
    </ol>
  );
}
