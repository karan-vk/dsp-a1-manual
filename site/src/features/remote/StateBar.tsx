import { Segmented, SourceChip } from '../../ui/index.ts';
import { cx } from '../../lib/utils.ts';
import { BANKS, SPEEDS, type Bank, type Cover, type MacroSpeed, type Sw1 } from './model.ts';
import { useRemote } from './useRemote.tsx';
import s from './StateBar.module.css';

interface SwDraw { atSide?: unknown; atOpen?: unknown }
/** Where the manual's drawing shows a switch (we do not guess beyond the drawing). */
const drawnIn = (x: SwDraw | undefined) =>
  !x ? 'drawn on page 86' : x.atSide ? 'drawn on the right-hand side view' : x.atOpen ? 'drawn on the front view with the lid open' : 'drawn on the key-number drawing';

/** The lid and the three sliders: the "mode" of the remote. Everything on the Keys tab follows these. */
export function StateBar() {
  const { state, update, data, model } = useRemote();
  const covered = model.keys.filter((k) => k.def.underCover).length;
  const sw = data.keyArrangement?.switches ?? [];
  const find = (n: string) => sw.find((x) => x.name === n);
  const open = state.cover === 'open';
  return (
    <div className={s.bar} role="group" aria-label="Remote switch positions">
      <div className={s.field}>
        <span className="label">Lid <span className={s.sw}>SW 4</span></span>
        <Segmented<Cover>
          label="Lid"
          value={state.cover}
          onChange={(v) => update({ cover: v })}
          options={[
            { value: 'open', label: 'Open' },
            { value: 'closed', label: 'Closed' },
          ]}
        />
        <p className={s.hint}>Opening the lid uncovers {covered} more keys.</p>
      </div>
      <div className={s.field}>
        <span className="label">Bank <span className={s.sw}>SW 2</span></span>
        <Segmented<Bank>
          label="Bank (SW 2)"
          value={state.sw2}
          onChange={(v) => update({ sw2: v })}
          options={BANKS.map((b) => ({ value: b, label: b }))}
        />
        <p className={cx(s.hint, !open && s.off)}>{open ? 'Picks which of three command sets the keys use.' : 'Used with the lid open.'}</p>
      </div>
      <div className={s.field}>
        <span className="label">Macro <span className={s.sw}>SW 3</span></span>
        <Segmented<MacroSpeed>
          label="Macro speed (SW 3)"
          value={state.sw3}
          onChange={(v) => update({ sw3: v })}
          options={SPEEDS.map((b) => ({ value: b, label: b[0] + b.slice(1).toLowerCase() }))}
        />
        <p className={cx(s.hint, open && s.off)}>{open ? 'Used with the lid closed.' : 'Off = single commands. Quick or Slow = macros on.'}</p>
      </div>
      <div className={s.field}>
        <span className="label">Set <span className={s.sw}>SW 1</span></span>
        <Segmented<Sw1>
          label="SET MENU or PARAMETER (SW 1)"
          value={state.sw1}
          onChange={(v) => update({ sw1: v })}
          options={[
            { value: 'SET MENU', label: 'Set menu' },
            { value: 'PARAMETER', label: 'Parameter' },
          ]}
        />
        <p className={s.hint}>Changes the code the four ring keys send.</p>
      </div>
      <details className={s.where} data-print="hide">
        <summary>Where are the switches?</summary>
        <ul>
          {['SW 1', 'SW 2', 'SW 3', 'SW 4'].map((n) => {
            const x = find(n);
            return (
              <li key={n}>
                <b className="mono">{n}</b>: {x?.plain ?? 'Switch'} ({drawnIn(x as SwDraw | undefined)}). {x && <SourceChip of={x} what={n} />}
              </li>
            );
          })}
        </ul>
      </details>
    </div>
  );
}
