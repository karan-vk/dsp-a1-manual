/*
 * Static SVG posters of the unit, drawn from the same measurements as the 3D model (main chunk, no three).
 * They paint first, stay for reduced motion, saveData, no WebGL and low-end devices, and carry the hotspots
 * in poster mode (place a HotspotLayer inside the frame; item.poster is a percentage of the frame).
 */
import type { ReactNode } from 'react';
import { DIM, INSIDE, REAR_BOXES_PX, REAR_PX, REAR_RCA_PX, rearPx, type RearMarket } from './measurements.ts';
import s from './Posters.module.css';

const H = DIM.PANEL_H;
const W = DIM.W;
const BODY = DIM.BODY_D - DIM.PANEL_T;

/** Rear mm to a percentage of the rear poster frame. */
export const rearPosterPct = (u: number, v: number) => ({ left: (u / W) * 100, top: (v / H) * 100 });
/** Inside mm (x from the left, z back from the front face) to a percentage of the inside poster frame. */
export const insidePosterPct = (x: number, z: number) => ({ left: (x / W) * 100, top: ((DIM.BODY_D - z) / DIM.BODY_D) * 100 });

/** Frame that keeps the drawing's aspect ratio inside a stage; put the poster HotspotLayer in `children`. */
export function PosterFrame({ aspect, children }: { aspect: number; children: ReactNode }) {
  return (
    <div className={s.box}>
      <div className={s.frame} style={{ aspectRatio: String(aspect), width: `min(100cqw, calc(100cqh * ${aspect.toFixed(4)}))` }}>{children}</div>
    </div>
  );
}

export function RearPoster({ market }: { market: RearMarket }) {
  const p = (x: number, y: number) => rearPx(x, y);
  const single = market === 'A' || market === 'B' || market === 'G';
  return (
    <svg className={s.svg} viewBox={`0 0 ${W} ${H}`} aria-hidden="true" focusable="false">
      <rect className={s.panel} x={0.5} y={0.5} width={W - 1} height={H - 1} rx={2} />
      {REAR_BOXES_PX.filter((b, i, all) => all.findIndex((c) => c.box.join() === b.box.join()) === i).map((b) => {
        const [u0, v0] = p(b.box[0], b.box[1]);
        const [u1, v1] = p(b.box[2], b.box[3]);
        return <rect key={b.box.join()} className={s.box2} x={u0} y={v0} width={u1 - u0} height={v1 - v0} rx={1} />;
      })}
      {[...REAR_RCA_PX.digitalCoax, ...REAR_RCA_PX.audio, ...REAR_RCA_PX.ext, ...REAR_RCA_PX.avAudio, ...REAR_RCA_PX.video, ...REAR_RCA_PX.coupler].map(([x, y]) => {
        const [u, v] = p(x, y);
        return <circle key={`${x}-${y}`} className={s.jack} cx={u} cy={v} r={4.2} />;
      })}
      {REAR_RCA_PX.svideo.map(([x, y]) => {
        const [u, v] = p(x, y);
        return <circle key={`s${y}`} className={s.jack} cx={u} cy={v} r={5.6} />;
      })}
      {REAR_PX.optical.map(([x, y]) => {
        const [u, v] = p(x, y);
        return <rect key={`o${y}`} className={s.jack} x={u - 4.8} y={v - 4.8} width={9.6} height={9.6} rx={1} />;
      })}
      {REAR_RCA_PX.posts.map(([x, y]) => {
        const [u, v] = p(x, y);
        return <circle key={`p${x}-${y}`} className={s.post} cx={u} cy={v} r={REAR_PX.postR} />;
      })}
      {(() => {
        const [u, v] = p(...REAR_PX.cord);
        return <circle className={s.cord} cx={u} cy={v} r={9} />;
      })()}
      {(() => {
        const [u, v] = p(...REAR_PX.impedanceSwitch);
        return <rect className={s.part} x={u - 4.5} y={v - 3.5} width={9} height={7} rx={0.8} />;
      })()}
      {!single && REAR_PX.outlets.map(([x, y]) => {
        const [u, v] = p(x, y);
        return <rect key={`a${x}`} className={s.part} x={u - 6.5} y={v - 10.5} width={13} height={21} rx={1.6} />;
      })}
      {single && (() => {
        const [u, v] = p(1995, 2745);
        return <circle className={s.part} cx={u} cy={v} r={15} />;
      })()}
      {market === 'RT' && (() => {
        const [u, v] = p(...REAR_PX.voltage);
        return <circle className={s.part} cx={u} cy={v} r={6.2} />;
      })()}
    </svg>
  );
}

export function InsidePoster() {
  return (
    <svg className={s.svg} viewBox={`0 0 ${W} ${DIM.BODY_D}`} aria-hidden="true" focusable="false">
      <rect className={s.panel} x={0.5} y={0.5} width={W - 1} height={BODY} rx={2} />
      <rect className={s.front} x={0.5} y={BODY} width={W - 1} height={DIM.PANEL_T - 0.5} rx={1} />
      <text className={s.text} x={W / 2} y={BODY + DIM.PANEL_T / 2 + 1.6} textAnchor="middle" fontSize={6}>FRONT</text>
      {INSIDE.map((q) => {
        const y = DIM.BODY_D - q.z1;
        const h = q.z1 - q.z0;
        const cls = q.kind === 'pcb' ? (q.lay === 'flat' ? s.pcb : s.pcbEdge) : q.kind === 'heatsink' ? s.sink : s.part;
        return <rect key={q.id} className={cls} x={q.x0} y={y} width={q.x1 - q.x0} height={h} rx={q.kind === 'fan' ? 6 : 0.8} />;
      })}
      {INSIDE.filter((q) => q.kind === 'heatsink').flatMap((q) =>
        Array.from({ length: 29 }, (_, i) => {
          const y = DIM.BODY_D - (q.z0 + 2 + i * 9.7);
          return <line key={`${q.id}-${i}`} className={s.fin} x1={q.x0 + 1} x2={q.x1 - 1} y1={y} y2={y} />;
        }))}
    </svg>
  );
}
