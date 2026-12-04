/*
 * Static front view of the DSP-A1, drawn in panel millimetres after the manual's front-panel drawing.
 * It is the first paint (no script beyond React) and the permanent fallback when 3D is not used.
 * Titanium and Gold add the 19 mm wood side panels (pdf p.5), as the 3D model does; the door is closed
 * unless asked, as on the real unit.
 */
import { FRONT, MM } from './model.ts';
import s from './Hero3D.module.css';

const H = MM.PANEL_H;
const VB_H = MM.H;

/** Poster width in mm and the panel's left edge inside it. */
export const posterBox = (cheeks: boolean) => ({ w: MM.W + (cheeks ? 2 * MM.CHEEK : 0), x0: cheeks ? MM.CHEEK : 0 });

export function Poster({ doorOpen, line1, line2, cheeks = false }: { doorOpen: boolean; line1: string; line2: string; cheeks?: boolean }) {
  const box = posterBox(cheeks);
  const d = FRONT.display;
  const dr = FRONT.door;
  const v = FRONT.volume;
  const sel = FRONT.selector;
  const ticks = Array.from({ length: 37 }, (_, i) => (-135 + (270 * i) / 36) * (Math.PI / 180));
  return (
    <svg className={s.posterSvg} viewBox={`${-box.x0} 0 ${box.w} ${VB_H}`} aria-hidden="true" focusable="false">
      {/* wood side panels (Titanium and Gold) */}
      {cheeks && [-MM.CHEEK, MM.W].map((x) => (
        <g key={x}>
          <rect className={s.pCheek} x={x + 0.3} y={0.3} width={MM.CHEEK - 0.6} height={H - 0.1} rx={2.4} />
          {[0.28, 0.52, 0.74].map((f) => <line key={f} className={s.pHair} x1={x + MM.CHEEK * f} x2={x + MM.CHEEK * f + 0.8} y1={4} y2={H - 4} />)}
        </g>
      ))}
      {/* feet */}
      <rect className={s.pFoot} x={20} y={H} width={81} height={VB_H - H - 0.5} rx={2} />
      <rect className={s.pFoot} x={334} y={H} width={81} height={VB_H - H - 0.5} rx={2} />
      {/* panel */}
      <rect className={s.pPanel} x={0.5} y={0.5} width={MM.W - 1} height={H - 1} rx={2} />
      {FRONT.lines.map((y) => <line key={y} className={s.pGroove} x1={0.5} x2={MM.W - 0.5} y1={y} y2={y} />)}
      <line className={s.pHair} x1={44.2} x2={d.x} y1={FRONT.midLine} y2={FRONT.midLine} />
      <line className={s.pHair} x1={d.x + d.w} x2={FRONT.tape2.x} y1={FRONT.midLine} y2={FRONT.midLine} />
      <line className={s.pHair} x1={FRONT.tape2.x + FRONT.tape2.w} x2={sel.cx - sel.ring} y1={FRONT.midLine} y2={FRONT.midLine} />
      <line className={s.pHair} x1={sel.cx + sel.ring} x2={v.cx - v.scale - 3} y1={FRONT.midLine} y2={FRONT.midLine} />
      <line className={s.pHair} x1={v.cx + v.scale + 3} x2={MM.W - 0.5} y1={FRONT.midLine} y2={FRONT.midLine} />
      <text className={s.pText} x={30} y={FRONT.legendY + 1.2} fontSize={3.2}>AV AMPLIFIER <tspan fontWeight={600} fontSize={3.6}>DSP-A1</tspan></text>
      <text className={s.pText} x={sel.cx} y={FRONT.knobLabelY + 0.9} fontSize={2.5} textAnchor="middle">INPUT SELECTOR</text>
      <text className={s.pText} x={v.cx} y={FRONT.knobLabelY + 0.9} fontSize={2.5} textAnchor="middle">VOLUME</text>
      <text className={s.pText} x={FRONT.tape2.x + FRONT.tape2.w / 2} y={72.8} fontSize={2.2} textAnchor="middle">TAPE 2 MON</text>

      {/* buttons */}
      <rect className={s.pButton} {...FRONT.standby} rx={1} />
      <text className={s.pText} x={FRONT.standby.x + FRONT.standby.w / 2} y={FRONT.standby.y + FRONT.standby.h / 2 + 0.8} fontSize={2.1} textAnchor="middle">STANDBY/ON</text>
      <rect className={s.pButton} {...FRONT.tape2} rx={0.8} />

      {/* display window, always dark glass with a cyan fluorescent read-out */}
      <g data-theme="dark">
        <rect className={s.pGlass} x={d.x} y={d.y} width={d.w} height={d.h} rx={1.2} />
        <rect className={s.pSensor} {...FRONT.sensor} rx={0.6} />
        <text className={s.pVfd} x={d.x + d.w * 0.505} y={d.y + d.h * 0.42} fontSize={8.2} textAnchor="middle">{line1}</text>
        <text className={s.pVfd} x={d.x + d.w * 0.505} y={d.y + d.h * 0.82} fontSize={8.2} textAnchor="middle">{line2}</text>
        <text className={s.pVfdDim} x={d.x + d.w * 0.22} y={d.y + d.h * 0.4} fontSize={2.4} textAnchor="middle">DIGITAL</text>
        <text className={s.pVfdDim} x={d.x + d.w * 0.22} y={d.y + d.h * 0.58} fontSize={2.4} textAnchor="middle">PRO LOGIC</text>
        <text className={s.pVfd} x={d.x + d.w * 0.22} y={d.y + d.h * 0.76} fontSize={2.4} textAnchor="middle">DSP</text>
      </g>

      {/* knobs */}
      <circle className={s.pRing} cx={sel.cx} cy={sel.cy} r={sel.ring} />
      <circle className={s.pKnob} cx={sel.cx} cy={sel.cy} r={sel.r} />
      <circle className={s.pKnobFace} cx={sel.cx} cy={sel.cy} r={sel.r - 2} />
      {ticks.map((a, i) => (
        <circle key={i} className={s.pTick} cx={v.cx + Math.sin(a) * (v.scale - 1.2)} cy={v.cy - Math.cos(a) * (v.scale - 1.2)} r={i % 4 === 0 ? 0.45 : 0.25} />
      ))}
      <circle className={s.pKnob} cx={v.cx} cy={v.cy} r={v.r} />
      <circle className={s.pKnobFace} cx={v.cx} cy={v.cy} r={v.r - 2} />
      <circle className={s.pTick} cx={v.cx} cy={v.cy - v.r * 0.66} r={1.1} />

      {/* the door, or the controls behind it */}
      {doorOpen ? (
        <g>
          <rect className={s.pRecess} x={dr.x} y={dr.y} width={dr.w} height={dr.h} rx={1} />
          <rect className={s.pStrip} {...FRONT.strip} rx={0.8} />
          {FRONT.buttonLegends.map((l) => (
            <text key={l.text} className={s.pTextInv} x={l.cx} y={FRONT.strip.y + 3.9} fontSize={2} textAnchor="middle">{l.text}</text>
          ))}
          {FRONT.buttons.map((b) => <rect key={b.id} className={s.pSmallBtn} x={b.cx - 6.1} y={FRONT.buttonY - 2.3} width={12.2} height={4.6} rx={0.7} />)}
          {[['PHONES', FRONT.phones.cx], ...FRONT.toneKnobs.map((t) => [t.label, t.cx] as const), ['REC OUT', FRONT.recOut.cx]].map(([t, x]) => (
            <text key={t} className={s.pTextInv} x={x} y={FRONT.rowLabelY + 0.8} fontSize={2} textAnchor="middle">{t}</text>
          ))}
          <text className={s.pTextInv} x={FRONT.bassExt.cx} y={FRONT.rowLabelY} fontSize={1.8} textAnchor="middle">BASS EXT.</text>
          <text className={s.pTextInv} x={300.5} y={FRONT.rowLabelY - 0.2} fontSize={1.9} textAnchor="middle">VIDEO AUX</text>
          <circle className={s.pJack} cx={FRONT.phones.cx} cy={FRONT.rowY} r={FRONT.phones.r} />
          <rect className={s.pSmallBtn} x={FRONT.bassExt.cx - 4} y={FRONT.rowY - 2.5} width={8} height={5} rx={0.5} />
          {FRONT.toneKnobs.map((t) => <circle key={t.id} className={s.pSmallKnob} cx={t.cx} cy={FRONT.rowY} r={FRONT.toneR} />)}
          <circle className={s.pSmallKnob} cx={FRONT.recOut.cx} cy={FRONT.rowY} r={FRONT.recOut.r} />
          {FRONT.aux.map((a) => <circle key={a.id} className={s.pJack} cx={a.cx} cy={FRONT.rowY} r={FRONT.auxR} />)}
        </g>
      ) : (
        <rect className={s.pDoor} x={dr.x} y={dr.y} width={dr.w} height={dr.h} rx={1} />
      )}
    </svg>
  );
}
