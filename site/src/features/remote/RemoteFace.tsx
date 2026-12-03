import { cx } from '../../lib/utils.ts';
import { KEY_FLAGS, keyLabel, type KeyDef, type RemoteModel, type RemoteState } from './model.ts';
import s from './RemoteFace.module.css';

/*
 * A clean redraw of the RAV160 front (lid open) using the key positions printed on PDF p.86.
 * Coordinates below are page pixels of the "front view, cover open" drawing; the outline and the lid
 * shape are illustrative, the key centres are the manual's.
 */
const X0 = 838;
const Y0 = 436;
const W = 360;
const H = 1264;
const KW = 54;
const KH = 43;

const pctX = (x: number) => `${(((x - X0) / W) * 100).toFixed(3)}%`;
const pctY = (y: number) => `${(((y - Y0) / H) * 100).toFixed(3)}%`;

/** Outline of the lid in the same coordinates (stepped so it clears the ring keys). */
const LID: [number, number][] = [
  [842, 474],
  [1036, 474],
  [1036, 1332],
  [1010, 1332],
  [1010, 1514],
  [842, 1514],
];

export interface RemoteFaceProps {
  model: RemoteModel;
  state: RemoteState;
  selected: number | null;
  onSelect: (no: number) => void;
  lit: ReadonlySet<string>;
  conditional: ReadonlySet<string>;
  labels: 'names' | 'numbers';
}

export function RemoteFace({ model, state, selected, onSelect, lit, conditional, labels }: RemoteFaceProps) {
  const closed = state.cover === 'closed';
  const keys = model.keys.filter((k) => k.def.atOpenView).map((k) => k.def);
  return (
    <div className={s.face} role="group" aria-label={`Remote control, lid ${state.cover}. Every key is a button.`}>
      <svg className={s.art} viewBox={`${X0} ${Y0} ${W} ${H}`} aria-hidden="true" focusable="false">
        <defs>
          <pattern id="remote-hatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
            <line x1="0" y1="0" x2="0" y2="8" className={s.hatch} />
          </pattern>
        </defs>
        <rect x={X0 + 2} y={Y0 + 2} width={W - 4} height={H - 4} rx={36} className={s.body} />
        <polygon points={LID.map((p) => p.join(',')).join(' ')} className={cx(s.lid, closed && s.lidClosed)} />
        {closed && <polygon points={LID.map((p) => p.join(',')).join(' ')} fill="url(#remote-hatch)" />}
        <text x={850} y={Y0 + 28} className={s.cap}>
          {closed ? 'LID CLOSED: keys under it are covered' : 'LID OPEN'}
        </text>
        {model.lamps.map((l) => {
          if (!l.at) return null;
          const on = lit.has(l.id);
          const c = conditional.has(l.id);
          return (
            <g key={l.id}>
              {(on || c) && <circle cx={l.at[0]} cy={l.at[1]} r={8.5} className={cx(s.ring, c && !on && s.ringCond)} />}
              <circle cx={l.at[0]} cy={l.at[1]} r={4.5} className={cx(s.lamp, on && s.lampOn)} />
              {(on || c) && (
                <text x={l.at[0] + 11} y={l.at[1] + 3.5} className={s.lampText}>
                  {l.id}
                </text>
              )}
            </g>
          );
        })}
        <rect x={1084} y={488} width={24} height={9} rx={4.5} className={s.indicator} />
        <text x={1114} y={497} className={s.cap}>
          TRANSMIT
        </text>
      </svg>
      {keys.map((k) => (
        <KeyButton key={k.no} k={k} closed={closed} selected={selected === k.no} onSelect={onSelect} labels={labels} />
      ))}
    </div>
  );
}

function KeyButton({ k, closed, selected, onSelect, labels }: { k: KeyDef; closed: boolean; selected: boolean; onSelect: (n: number) => void; labels: 'names' | 'numbers' }) {
  const [x, y] = k.atOpenView!;
  const covered = Boolean(k.underCover) && closed;
  return (
    <button
      type="button"
      className={cx(s.key, selected && s.sel, covered && s.covered, KEY_FLAGS[k.no] && s.flagged)}
      style={{ left: pctX(x - KW / 2), top: pctY(y - KH / 2), width: `${(KW / W) * 100}%`, height: `${(KH / H) * 100}%` }}
      onClick={() => onSelect(k.no)}
      aria-pressed={selected}
      aria-label={`Key ${k.no}, ${k.name}${k.underCover ? ', under the lid' : ''}${covered ? ' (covered while the lid is closed)' : ''}${KEY_FLAGS[k.no] ? ', has a source note to check' : ''}`}
      title={`Key ${k.no} · ${k.name}`}
    >
      <span className={labels === 'numbers' ? s.num : s.lbl}>{labels === 'numbers' ? k.no : keyLabel(k)}</span>
    </button>
  );
}
