/*
 * Lightweight static SVG poster for the RAV160 remote control (main chunk, zero three.js).
 * Drawn from the measured proportions in remote3d/measurements.ts so first paint, reduced motion,
 * saveData, low-end hardware and non-WebGL browsers show an accurate, theme-aware illustration.
 */
import type { RemoteState } from './model.ts';
import { BODY_MM, KEY_SPECS, LAMP_SPECS, RINGS_MM } from './remote3d/measurements.ts';
import type { RemoteViewMode } from './remote3d/scene.ts';
import s from './RemotePoster.module.css';

export interface RemotePosterProps {
  view: RemoteViewMode;
  state: RemoteState;
  selectedKey: number | null;
  litLamps: ReadonlySet<string>;
  condLamps: ReadonlySet<string>;
  selectedRef?: string | null;
}

const W = BODY_MM.width; // 61.98 mm
const H = BODY_MM.height; // 234.78 mm

/** Map remote-local mm (x right, y up) into poster SVG coordinates for front view. */
const fx = (mmX: number) => 110 + mmX;
const fy = (mmY: number) => 136 - mmY;

export function RemotePoster({ view, state, selectedKey, litLamps, condLamps, selectedRef }: RemotePosterProps) {
  if (view === 'explode') {
    return (
      <div className={s.wrap}>
        <svg className={s.svg} viewBox="0 0 300 280" role="img" aria-label="RAV160 remote exploded illustration showing parts 1 to 7">
          {/* Body (center-right) */}
          <g transform="translate(158, 148) rotate(-22)">
            <rect x="-26" y="-88" width="52" height="176" rx="6" className={s.shell} />
            <rect x="-21" y="-80" width="42" height="160" rx="3" className={s.deck} />
            <circle cx="8" cy="18" r="10" className={s.ring} />
            <circle cx="8" cy="48" r="12" className={s.ring} />
          </g>
          {/* Ref 2: Lid lifted above */}
          <g transform="translate(178, 92) rotate(-22)" className={selectedRef === '2' ? s.partActive : undefined}>
            <rect x="-25" y="-82" width="50" height="164" rx="5" className={s.lid} />
            <circle cx="8" cy="16" r="10" className={s.cutout} />
            <circle cx="8" cy="44" r="12" className={s.cutout} />
          </g>
          {/* Ref 4: Bracket B */}
          <line x1="94" y1="90" x2="146" y2="218" className={selectedRef === '4' ? s.metalActive : s.metal} strokeWidth="4" />
          {/* Ref 6: Pin */}
          <line x1="74" y1="92" x2="124" y2="214" className={selectedRef === '6' ? s.metalActive : s.pin} strokeWidth="2.5" />
          {/* Ref 3: Bracket A */}
          <line x1="56" y1="98" x2="108" y2="226" className={selectedRef === '3' ? s.partActive : s.shellStroke} strokeWidth="6" />
          {/* Ref 5: Guide pins */}
          <rect x="64" y="80" width="9" height="9" rx="2" className={selectedRef === '5' ? s.partActive : s.shell} />
          <rect x="118" y="214" width="9" height="9" rx="2" className={selectedRef === '5' ? s.partActive : s.shell} />
          {/* Ref 7: Screws */}
          <g className={selectedRef === '7' ? s.metalActive : s.pin}>
            {[0, 1, 2, 3, 4, 5].map((i) => (
              <line key={i} x1={112 + i * 7} y1={118 + i * 17} x2={122 + i * 7} y2={114 + i * 17} strokeWidth="2" />
            ))}
          </g>
          {/* Ref 1: Battery cover detached at bottom */}
          <g transform="translate(88, 232) rotate(-22)" className={selectedRef === '1' ? s.partActive : undefined}>
            <rect x="-18" y="-22" width="36" height="44" rx="4" className={s.shell} />
          </g>
          <text x="150" y="270" textAnchor="middle" className={s.label}>EXPLODED VIEW (PDF P.89) · PARTS 1 TO 7</text>
        </svg>
      </div>
    );
  }

  if (view === 'battery') {
    return (
      <div className={s.wrap}>
        <svg className={s.svg} viewBox="0 0 220 272" role="img" aria-label="RAV160 rear battery bay with two AA cells and removable cover">
          <rect x={fx(-W / 2)} y={fy(H / 2)} width={W} height={H} rx="3.2" className={s.shell} />
          <rect x={fx(-22)} y={fy(65)} width="44" height="28" rx="3" className={s.deck} />
          <text x={fx(0)} y={fy(52)} textAnchor="middle" className={s.micro}>RAV160 · VZ338400</text>
          <text x={fx(0)} y={fy(43)} textAnchor="middle" className={s.micro}>DC 3V (2 x LR6 AA)</text>
          {/* Battery bay cavity */}
          <rect x={fx(-17)} y={fy(-55)} width="34" height="54" rx="2" className={s.bay} />
          {/* Two AA cells */}
          <rect x={fx(-14.5)} y={fy(-52)} width="13" height="48" rx="3" className={s.cell} />
          <rect x={fx(1.5)} y={fy(-52)} width="13" height="48" rx="3" className={s.cell} />
          <text x={fx(-8)} y={fy(-43)} textAnchor="middle" className={s.pol}>+</text>
          <text x={fx(-8)} y={fy(-10)} textAnchor="middle" className={s.pol}>-</text>
          <text x={fx(8)} y={fy(-43)} textAnchor="middle" className={s.pol}>-</text>
          <text x={fx(8)} y={fy(-10)} textAnchor="middle" className={s.pol}>+</text>
          {/* Detached battery cover to the right */}
          <rect x={fx(W / 2 + 12)} y={fy(-48)} width="38" height="54" rx="3" className={s.lid} />
          <text x={fx(W / 2 + 31)} y={fy(-20)} textAnchor="middle" className={s.micro}>COVER</text>
          <text x={fx(W / 2 + 31)} y={fy(-12)} textAnchor="middle" className={s.micro}>REF 1</text>
        </svg>
      </div>
    );
  }

  if (view === 'side') {
    return (
      <div className={s.wrap}>
        <svg className={s.svg} viewBox="0 0 220 272" role="img" aria-label="RAV160 right side view showing SW 2 bank slider, LIGHT key 62 and MACRO SW 3">
          {/* Side profile */}
          <rect x="92" y={fy(H / 2)} width="20" height={H} rx="3" className={s.shell} />
          <line x1="100" y1={fy(H / 2)} x2="100" y2={fy(-H / 2)} className={s.seam} />
          {/* SW 2 */}
          <rect x="108" y={fy(66)} width="7" height="22" rx="2" className={s.keyHi} />
          <text x="122" y={fy(56)} className={s.sideText}>SW 2 · BANK {state.sw2}</text>
          {/* LIGHT key 62 */}
          <rect x="108" y={fy(-22)} width="7" height="17" rx="3" className={selectedKey === 62 ? s.keySel : s.keyHi} />
          <text x="122" y={fy(-29)} className={s.sideText}>LIGHT (key 62)</text>
          {/* SW 3 */}
          <rect x="108" y={fy(-55)} width="7" height="16" rx="2" className={s.keyHi} />
          <text x="122" y={fy(-61)} className={s.sideText}>SW 3 · MACRO {state.sw3}</text>
        </svg>
      </div>
    );
  }

  const closed = state.cover === 'closed';
  return (
    <div className={s.wrap}>
      <svg
        className={s.svg}
        viewBox="0 0 220 272"
        role="img"
        aria-label={`RAV160 remote control front illustration, lid ${state.cover}, bank ${state.sw2}, macro ${state.sw3}`}
      >
        {/* Top IR window */}
        <rect x={fx(-26.3)} y={fy(H / 2 + 2.8)} width="26.9" height="4" rx="1.4" className={s.ir} />
        {/* Open lid swung to the left when cover is open */}
        {!closed && (
          <g opacity="0.58">
            <rect x={fx(-W / 2 - W - 2.6)} y={fy(H / 2)} width={W} height={H} rx="2.5" className={s.lid} />
            <text x={fx(-W - 2.6)} y={fy(95)} textAnchor="middle" className={s.micro}>LID OPEN</text>
          </g>
        )}
        {/* Main body */}
        <rect x={fx(-W / 2)} y={fy(H / 2)} width={W} height={H} rx="2.6" className={s.shell} />
        <rect x={fx(-W / 2 + 2)} y={fy(H / 2 - 2)} width={W - 4} height={H - 4} rx="1.6" className={s.deck} />

        {/* Closed lid overlay */}
        {closed && (
          <rect x={fx(-W / 2 + 0.6)} y={fy(H / 2 - 0.6)} width={W - 1.2} height={H - 1.2} rx="2.4" className={s.lidClosed} />
        )}

        {/* Rings */}
        {(!closed ? [RINGS_MM.tape, RINGS_MM.disc, RINGS_MM.opCtrl] : [RINGS_MM.opCtrl]).map((r, i) => (
          <circle key={i} cx={fx(r.cx)} cy={fy(r.cy)} r={r.bezelOuterR} className={s.ring} />
        ))}
        <circle cx={fx(RINGS_MM.volume.cx)} cy={fy(RINGS_MM.volume.cy)} r={RINGS_MM.volume.bezelOuterR} className={s.ring} />

        {/* Keys */}
        {KEY_SPECS.filter((k) => k.shape !== 'side-pill' && (!closed || !k.underCover)).map((k) => {
          const isSel = selectedKey === k.no;
          const isLit = (k.lamps ?? []).some((id) => litLamps.has(id));
          const isCond = !isLit && (k.lamps ?? []).some((id) => condLamps.has(id));
          const cls = isSel ? s.keySel : isLit ? s.keyLit : isCond ? s.keyCond : s.key;
          if (k.shape === 'mute-circle' || k.shape === 'pinhole') {
            return <circle key={k.no} cx={fx(k.x)} cy={fy(k.y)} r={Math.max(1.4, k.w / 2)} className={cls} />;
          }
          return (
            <rect
              key={k.no}
              x={fx(k.x - k.w / 2)}
              y={fy(k.y + k.h / 2)}
              width={k.w}
              height={k.h}
              rx={Math.min(1.6, k.r)}
              className={cls}
            />
          );
        })}

        {/* Lit lamps */}
        {LAMP_SPECS.map((l) => {
          const on = litLamps.has(l.id);
          const cond = !on && condLamps.has(l.id);
          if (!on && !cond) return null;
          return <circle key={l.id} cx={fx(l.x)} cy={fy(l.y)} r="1.5" className={on ? s.lampOn : s.lampCond} />;
        })}

        {/* Status caption inside poster */}
        <text x={fx(0)} y={fy(-H / 2 - 9)} textAnchor="middle" className={s.label}>
          RAV160 · LID {state.cover.toUpperCase()} · BANK {state.sw2} · MACRO {state.sw3}
        </text>
      </svg>
    </div>
  );
}
