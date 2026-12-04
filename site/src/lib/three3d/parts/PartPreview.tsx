/*
 * <PartPreview />: interactive 3D electronic component preview (main chunk, ZERO three.js).
 *
 * Uses the shared 3D kit (useLazy3D, Viewer3D, HotspotLayer, OptIn3D) and dynamically imports
 * ./viewer.ts (which holds three.js and the procedural builders) only after the preview owns
 * the single page-wide WebGL slot and passes the capability gate.
 */
import { useCallback, useEffect, useId, useMemo, useRef, useState } from 'react';
import { AlertTriangle, Box, Coins, EyeOff } from 'lucide-react';
import { cx } from '../../utils.ts';
import {
  CANVAS_CLASS,
  HotspotLayer,
  OptIn3D,
  Viewer3D,
  useLazy3D,
  type HotspotItem,
  type HotspotLayerHandle,
  type Projected,
} from '../index.ts';
import { estimateDimensionsMm, formatDimensionsMm } from './dimensions.ts';
import { PartPoster } from './PartPoster.tsx';
import { usePartSlot } from './partSlot.ts';
import { resolvePartPackage } from './resolve.ts';
import type { PartDimensionsMm, PartInput } from './types.ts';
import s from './PartPreview.module.css';

type PartView = import('./viewer.ts').PartView;

export interface PartPreviewProps {
  /** Component attributes passed to resolvePartPackage() and buildPart(). */
  input: PartInput;
  /**
   * 'auto' claims the single page-wide 3D slot on mount (ideal for detail drawers).
   * 'click' stays on the static SVG poster until the user clicks "Show 3D part".
   */
  trigger?: 'auto' | 'click';
  /** Compact stage height and tighter padding (BuyPanel, SemiPanel, Inspector). */
  compact?: boolean;
  /** Optional eyebrow heading shown above the stage. */
  title?: string;
  /** Override the CSS height of the 3D stage. */
  height?: string;
  /** Force query-param flag name (defaults to 'parts3d'; '?3d=force' always works). */
  flag?: string;
  className?: string;
}

export function PartPreview(props: PartPreviewProps) {
  const { input } = props;
  const inputKey = JSON.stringify([
    input.type ?? '',
    input.desc ?? '',
    input.partNo ?? '',
    input.value ?? '',
    input.rating ?? '',
    input.model ?? '',
    input.ref ?? '',
    input.tolerancePct ?? '',
    input.pins ?? '',
  ]);
  // eslint-disable-next-line react-hooks/exhaustive-deps
  const stableInput = useMemo<PartInput>(() => ({ ...input, showCoin: false }), [inputKey]);
  const spec = useMemo(() => resolvePartPackage(stableInput), [stableInput]);
  if (!spec) return null;
  return <PartPreviewInner key={inputKey} {...props} stableInput={stableInput} spec={spec} />;
}

function PartPreviewInner({
  stableInput,
  spec,
  trigger = 'click',
  compact = false,
  title,
  height,
  flag = 'parts3d',
  className,
}: PartPreviewProps & { stableInput: PartInput; spec: NonNullable<ReturnType<typeof resolvePartPackage>> }) {
  const slotId = useId();
  const slot = usePartSlot(slotId, trigger === 'auto');
  const [showCoin, setShowCoin] = useState(false);
  const [activeSpot, setActiveSpot] = useState<string | null>(null);
  const [hotspots, setHotspots] = useState<HotspotItem[]>([]);
  const [liveDims, setLiveDims] = useState<PartDimensionsMm | null>(null);
  const layerRef = useRef<HotspotLayerHandle>(null);
  const showCoinRef = useRef(showCoin);
  showCoinRef.current = showCoin;

  const onProject = useCallback((list: Projected[]) => {
    layerRef.current?.update(list);
  }, []);

  const mount = useCallback(
    async (canvas: HTMLCanvasElement, ctx: { reducedMotion: boolean; onLost: () => void }) => {
      const { createPartView } = await import('./viewer.ts');
      return createPartView({
        canvas,
        input: stableInput,
        showCoin: showCoinRef.current,
        reducedMotion: ctx.reducedMotion,
        onLost: ctx.onLost,
        onProject,
        onMeta: (meta) => {
          setHotspots(meta.hotspots);
          setLiveDims(meta.dimensionsMm);
        },
      });
    },
    [stableInput, onProject],
  );

  const lazy = useLazy3D<PartView>({
    flag,
    enabled: slot.isActive,
    mount,
    canvasClassName: CANVAS_CLASS,
  });

  // Update the 24 mm scale coin in place without recreating the WebGL context.
  useEffect(() => {
    lazy.api?.setShowCoin(showCoin);
  }, [lazy.api, showCoin]);

  // Project live anchors once <HotspotLayer> has mounted and populated its DOM refs.
  useEffect(() => {
    if (lazy.mode !== '3d' || !lazy.api || hotspots.length === 0) return;
    const raf = requestAnimationFrame(() => lazy.api?.projectNow());
    return () => cancelAnimationFrame(raf);
  }, [lazy.mode, lazy.api, hotspots]);

  const dims = liveDims ?? estimateDimensionsMm(spec);
  const isLive = lazy.mode === '3d';
  const isDisputed = Boolean(spec.leadDisagreement);
  const isSafetyDisagreement = isDisputed && /SAFETY-CRITICAL|mirrors/i.test(spec.caution ?? '');
  const stageHeight = height ?? (compact ? '170px' : '220px');

  return (
    <div className={cx(s.wrap, compact && s.compact, className)} data-part-package={spec.packageId}>
      <div className={s.head}>
        <span className={s.eyebrow}>{title ?? 'What this part looks like'}</span>
        <span className={s.dims}>{formatDimensionsMm(dims)}</span>
      </div>

      <Viewer3D
        state={lazy}
        label={`${spec.caption} Drag or use arrow keys to turn it.`}
        height={stageHeight}
        className={compact ? s.stageCompact : s.stage}
        onNudge={(y, p) => lazy.api?.nudge(y, p)}
        dragHint={isLive ? 'Drag to turn' : false}
        poster={
          <div className={s.posterWrap}>
            <PartPoster spec={spec} />
          </div>
        }
      >
        {isLive && hotspots.length > 0 && (
          <HotspotLayer
            items={hotspots}
            mode="live"
            handle={layerRef}
            active={activeSpot}
            onActive={setActiveSpot}
            onSelect={(item) => setActiveSpot((cur) => (cur === item.id ? null : item.id))}
            small={compact}
          />
        )}
      </Viewer3D>

      <div className={s.metaRow}>
        <p className={s.caption}>{spec.caption}</p>
        <span className={s.scaleInline}>
          {isLive && showCoin ? '1:1 with 24 mm coin' : 'Illustration, not to scale.'}
        </span>
      </div>

      {(spec.viewNote || (spec.leads && spec.leads.length > 0)) && (
        <div className={s.leadsBox}>
          {spec.viewNote && (
            <p className={s.viewNote}>
              <strong>View:</strong> {spec.viewNote}
            </p>
          )}
          {spec.leads && spec.leads.length > 0 && (
            <ul className={s.leadPills} aria-label="Lead order">
              {spec.leads.map((l, i) => (
                <li key={`${l.short}-${i}`} className={cx(s.leadPill, l.danger && s.leadPillDanger)} title={l.label}>
                  {l.short}
                </li>
              ))}
            </ul>
          )}
        </div>
      )}

      {(spec.caution || spec.leadDisagreement) && (
        <div
          className={cx(s.caution, isSafetyDisagreement && s.cautionDanger)}
          role="note"
        >
          <span className={s.cautionTitle}>
            <AlertTriangle aria-hidden="true" />
            {spec.leadDisagreement ? 'Check before fitting: manual and datasheet disagree' : 'Check before fitting'}
          </span>
          {spec.leadDisagreement && (
            <ul className={s.compareList}>
              <li><strong>Maker datasheet:</strong> {spec.leadDisagreement.datasheet}</li>
              <li><strong>Manual chart (p.64):</strong> {spec.leadDisagreement.manual}</li>
            </ul>
          )}
          {spec.caution && <p>{spec.caution}</p>}
        </div>
      )}

      <div className={s.controls} data-print="hide">
        {!slot.isActive && (
          <button type="button" className={s.ctrlBtn} onClick={slot.claim}>
            <Box aria-hidden="true" /> Show 3D part
          </button>
        )}

        {slot.isActive && lazy.canOptIn && (
          <OptIn3D state={lazy} label="Show the 3D model" />
        )}

        {isLive && (
          <button
            type="button"
            className={cx(s.ctrlBtn, showCoin && s.ctrlBtnOn)}
            aria-pressed={showCoin}
            onClick={() => setShowCoin((v) => !v)}
          >
            <Coins aria-hidden="true" /> Next to a 24 mm coin
          </button>
        )}

        {slot.isActive && trigger === 'click' && (
          <button type="button" className={s.ctrlBtn} onClick={slot.release}>
            <EyeOff aria-hidden="true" /> Hide 3D
          </button>
        )}
      </div>

      {slot.isActive && lazy.mode === 'poster' && lazy.reason && !lazy.canOptIn && (
        <p className={s.fallbackNote}>
          3D view is unavailable in this browser; showing the package outline and lead order above.
        </p>
      )}
    </div>
  );
}
