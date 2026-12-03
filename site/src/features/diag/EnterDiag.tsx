import { Callout, Explain, Figure, FLDisplay, Kbd, SourceChip } from '../../ui/index.ts';
import type { FigureHotspot } from '../../ui/index.ts';
import { useData } from '../../lib/data.ts';
import { prov } from './model.ts';
import type { DiagData } from './types.ts';
import s from './Diag.module.css';

interface FrontFeature { label: string; at: [number, number] }
interface OverviewLoose {
  coverFigures?: { id: string; bbox?: [number, number, number, number]; src?: { pdfPage: number }; features?: FrontFeature[] }[];
}

/** "How to enter DIAG": the three keys on the real front panel, then what you will see. */
export function EnterDiag({ diag }: { diag: DiagData }) {
  const ov = useData<OverviewLoose>('manual/overview');
  const fig = ov.data?.coverFigures?.find((f) => f.id === 'front-panel');
  const at = (label: string) => fig?.features?.find((f) => f.label.includes(label))?.at;
  const standby = at('STANDBY/ON');
  const setMenu = at('SET MENU');
  const next = at('NEXT');
  const hotspots: FigureHotspot[] = [];
  if (standby) hotspots.push({ id: 'power', at: standby, label: '3 · POWER (STANDBY/ON)', tone: 'accent' });
  if (setMenu) hotspots.push({ id: 'set', at: [setMenu[0] + 28, setMenu[1]], label: '1 · SET MENU +', tone: 'accent' });
  if (next) hotspots.push({ id: 'next', at: next, label: '2 · NEXT', tone: 'accent' });
  const start = diag.start;
  const opening = diag.opening;
  const history = diag.protection?.displays ?? [];

  return (
    <div className={s.enter}>
      <div className={s.enterText}>
        <ol className={s.holdSteps}>
          <li>
            <span className={s.stepNo}>1</span>
            <div>
              <strong>Put the amplifier in standby.</strong>
              <p>It must be off (standby) before you start.</p>
            </div>
          </li>
          <li>
            <span className={s.stepNo}>2</span>
            <div>
              <strong>Open the hinged front-panel door.</strong>
              <p>
                <Kbd>SET MENU +</Kbd> and <Kbd>NEXT</Kbd> live behind it. {start?.where ? <>The manual calls the door the “sealing panel”.</> : null}{' '}
                <SourceChip of={start} what="where the DIAG keys are" />
              </p>
            </div>
          </li>
          <li>
            <span className={s.stepNo}>3</span>
            <div>
              <strong>Hold <Kbd>SET MENU +</Kbd> and <Kbd>NEXT</Kbd> down together.</strong>
              <p>Keep holding both.</p>
            </div>
          </li>
          <li>
            <span className={s.stepNo}>4</span>
            <div>
              <strong>Still holding, press <Kbd>POWER (STANDBY/ON)</Kbd> on the amplifier itself.</strong>
              <p>
                The manual names the main unit’s own POWER key here (it does not give a remote-control way in). DIAG starts as the amplifier powers up.{' '}
                {start && <SourceChip of={start} what="start key combination" />}
              </p>
            </div>
          </li>
          <li>
            <span className={s.stepNo}>5</span>
            <div>
              <strong>Read the display for two seconds.</strong>
              <p>
                {opening?.explain ?? opening?.plain ?? 'The display shows an opening message, then menu 1.'} {opening && <SourceChip of={opening} what="opening display" />}
              </p>
            </div>
          </li>
        </ol>
        {start && (
          <Explain text={start.text} plain={start.plain} source={prov(start, start.plainKind)} />
        )}
        <Callout tone="warn" title="Keep the speakers disconnected for the maximum-volume tests.">
          The manual’s level checks use the volume knob at MAX. Do those only with the speakers disconnected (or proper dummy loads); for listening tests keep the volume low.{' '}
          {diag.usage?.safety && <SourceChip of={diag.usage.safety} what="reference-level safety note" />}
        </Callout>
      </div>
      <div className={s.enterFigure}>
        {fig && fig.src ? (
          <Figure
            page={fig.src.pdfPage}
            bbox={fig.bbox}
            alt="Line drawing of the amplifier's front panel. Upper half: STANDBY/ON button, display window, INPUT SELECTOR and VOLUME. Lower half behind the door: SET MENU, NEXT, PROGRAM and other keys."
            caption="Hold keys 1 and 2, then press 3. Keys 1 and 2 are under the door. Marker positions are placed over the manual's cover drawing."
            hotspots={hotspots}
            maxHeight={360}
          />
        ) : (
          <p className={s.dim}>The front-panel drawing is not available yet, so the picture is missing. The steps on the left are complete without it.</p>
        )}
        <div className={s.openingPair}>
          <div>
            <span className="label">No protection stored</span>
            <FLDisplay lines={opening?.flLines ?? ['DSP-A1 SUM:FD80', ' DIAGNOSTIC MODE']} label={(opening?.flLines ?? []).join(' / ')} />
          </div>
          {history[0] && (
            <div>
              <span className="label">If a protection trip is stored</span>
              <FLDisplay lines={history[0].flLines ?? []} />
              <span className={s.dim}>One of four messages replaces “DIAGNOSTIC MODE”. Line 1 is the model and the main CPU checksum, <code>SUM:FD80</code> in the manual’s example.</span>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
