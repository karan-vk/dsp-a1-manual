import type { KeyboardEvent } from 'react';
import type { Pin, Side, Sides } from './data.ts';
import s from './Ics.module.css';

const perimeter: Side[] = ['top', 'right', 'bottom', 'left'];
const reversed = new Set<Side>(['top', 'right']);

export function defaultSides(count: number, quad: boolean): Sides {
  if (quad) {
    const wide = count === 100 ? 30 : count / 4;
    const half = count / 2;
    return { bottom: [1, wide], right: [wide + 1, half], top: [half + 1, half + wide], left: [half + wide + 1, count] };
  }
  return { left: [1, count / 2], right: [count / 2 + 1, count] };
}

type PackageProps = {
  sides: Sides;
  label: string;
  part?: string;
  notched?: boolean;
  refLabel?: string;
  pins?: Pin[];
  selected?: number;
  preview?: number;
  matches?: Set<number>;
  onPick?: (pin: number) => void;
  onPreview?: (pin?: number) => void;
};

export function PackageDrawing({ sides, label, part, refLabel, notched, pins, selected, preview, matches, onPick, onPreview }: PackageProps) {
  const quad = !!sides.top && !!sides.bottom;
  const wide = quad && sides.bottom && sides.right && sides.bottom[1] - sides.bottom[0] > sides.right[1] - sides.right[0];
  const x = quad ? 78 : 127;
  const w = quad ? 264 : 166;
  const y = 52;
  const h = wide ? 170 : 234;
  const height = y + h + 42;
  const bottom = y + h;
  const right = x + w;
  const notch = x + w / 2;
  const firstSide = perimeter.find((side) => sides[side]?.[0] === 1);
  const dotY = firstSide === 'bottom' ? bottom - 17 : y + 17;
  const eligible = pins?.map((pin) => pin.pin).filter((pin) => !matches || matches.has(pin)) ?? [];
  const tabPin = selected && eligible.includes(selected) ? selected : eligible[0];

  const handleKey = (event: KeyboardEvent<SVGRectElement>, pin: number) => {
    if (event.key === ' ' || event.key === 'Enter') {
      event.preventDefault();
      onPick?.(pin);
    }
    if (['ArrowLeft', 'ArrowUp', 'ArrowDown', 'ArrowRight', 'Home', 'End'].includes(event.key)) {
      event.preventDefault();
      const index = eligible.indexOf(pin);
      const delta = event.key === 'ArrowLeft' || event.key === 'ArrowUp' ? -1 : 1;
      const next = event.key === 'Home' ? eligible[0] : event.key === 'End' ? eligible.at(-1) : eligible[(index + delta + eligible.length) % eligible.length];
      if (next !== undefined) {
        onPick?.(next);
        event.currentTarget.ownerSVGElement?.querySelector<SVGRectElement>(`[data-lead="${next}"]`)?.focus();
      }
    }
  };

  return (
    <svg viewBox={`0 0 420 ${height}`} className={s.packageSvg} role={onPick ? 'group' : 'img'} aria-label={label} onPointerLeave={() => onPreview?.()}>
      <path className={s.packageBody} d={quad
        ? `M ${x + 8} ${y} H ${right - 8} L ${right} ${y + 8} V ${bottom - 8} L ${right - 8} ${bottom} H ${x + 8} L ${x} ${bottom - 8} V ${y + 8} Z`
        : notched ? `M ${x} ${y} H ${notch - 13} A 13 13 0 0 0 ${notch + 13} ${y} H ${right} V ${bottom} H ${x} Z` : `M ${x} ${y} H ${right} V ${bottom} H ${x} Z`} />
      <circle className={s.indexMark} cx={x + 17} cy={dotY} r="4" />
      {part && <text className={s.packagePart} x="210" y={(y + bottom) / 2 - 2} textAnchor="middle">{part}</text>}
      {refLabel && <text className={s.packageRef} x="210" y={(y + bottom) / 2 + 19} textAnchor="middle">{refLabel}</text>}
      {perimeter.map((side) => {
        const range = sides[side];
        if (!range) return null;
        const [start, end] = range;
        const count = end - start + 1;
        const horizontal = side === 'top' || side === 'bottom';
        const pitch = ((horizontal ? w : h) - 20) / count;
        return Array.from({ length: count }, (_, i) => {
          const no = start + i;
          const row = pins?.find((p) => p.pin === no);
          const position = horizontal ? x + 10 : y + 10;
          const along = position + (0.5 + (reversed.has(side) ? count - i - 1 : i)) * pitch;
          const out = side === 'top' ? y - 19 : side === 'bottom' ? bottom : side === 'left' ? x - 19 : right;
          const active = no === (preview ?? selected);
          const dim = Boolean(matches && !matches.has(no));
          const showNumber = i === 0 || i === count - 1 || active;
          return (
            <g key={no} className={s.lead} data-active={active} data-dim={dim}>
              <rect className={s.metal}
                x={horizontal ? along - pitch * 0.29 : out} y={horizontal ? out : along - pitch * 0.29}
                width={horizontal ? pitch * 0.58 : 19} height={horizontal ? 19 : pitch * 0.58} rx="0.6" />
              {showNumber && <text className={s.leadNumber}
                x={horizontal ? along : side === 'left' ? out - 8 : out + 27}
                y={horizontal ? side === 'top' ? out - 8 : out + 32 : along}
                dominantBaseline={horizontal ? 'auto' : 'central'}
                textAnchor={horizontal ? 'middle' : side === 'left' ? 'end' : 'start'}>{no}</text>}
              {onPick && row && !dim && <rect className={s.leadHit} data-lead={no} tabIndex={no === tabPin ? 0 : -1}
                role="button" aria-label={`Pin ${no} · ${row.signal ?? row.name}`} aria-pressed={no === selected}
                x={horizontal ? along - pitch / 2 : out + (side === 'left' ? -17 : -4)}
                y={horizontal ? out + (side === 'top' ? -10 : -4) : along - pitch / 2}
                width={horizontal ? pitch : 40} height={horizontal ? 34 : pitch}
                onPointerEnter={(event) => { if (event.pointerType === 'mouse') onPreview?.(no); }}
                onFocus={() => onPreview?.(no)} onBlur={() => onPreview?.()}
                onClick={() => onPick(no)} onKeyDown={(event) => handleKey(event, no)} />}
            </g>
          );
        });
      })}
    </svg>
  );
}
