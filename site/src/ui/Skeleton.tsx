import { cx } from '../lib/utils.ts';
import s from './Skeleton.module.css';

export interface SkeletonProps {
  width?: number | string;
  height?: number | string;
  /** Render N text lines instead of one block. */
  lines?: number;
  radius?: number;
  className?: string;
  label?: string;
}

/** Loading placeholder (static shimmer-free bars; respects reduced motion). */
export function Skeleton({ width = '100%', height = 16, lines, radius, className, label = 'Loading' }: SkeletonProps) {
  if (lines) {
    return (
      <div className={cx(s.lines, className)} role="status" aria-label={label}>
        {Array.from({ length: lines }, (_, i) => (
          <span key={i} className={s.bar} style={{ width: i === lines - 1 ? '62%' : '100%', height }} />
        ))}
      </div>
    );
  }
  return <span role="status" aria-label={label} className={cx(s.bar, className)} style={{ width, height, borderRadius: radius }} />;
}
