/*
 * Interactive 3D viewer for the RAV160 remote control (main chunk, zero three.js).
 * Uses lib/three3d: useLazy3D, Viewer3D, HotspotLayer, OptIn3D.
 * Lazy-loads remote3d/scene.ts after first paint and keeps the static SVG poster
 * for reduced motion, saveData, low-end devices and non-WebGL browsers.
 */
import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Battery, Eye, Layers, Radio, RotateCcw } from 'lucide-react';
import {
  CANVAS_CLASS,
  HotspotLayer,
  OptIn3D,
  Viewer3D,
  useLazy3D,
  type HotspotItem,
  type HotspotLayerHandle,
  type Projected,
} from '../../lib/three3d/index.ts';
import { Button, Segmented, SourceChip } from '../../ui/index.ts';
import { cx } from '../../lib/utils.ts';
import { ACTION_FLAGS, actionColumn, lampsFor, type RemoteState } from './model.ts';
import { BODY_MM, EXPLODE_PARTS, KEY_SPECS } from './remote3d/measurements.ts';
import type { RemoteView, RemoteViewMode } from './remote3d/scene.ts';
import { RemotePoster } from './RemotePoster.tsx';
import { useRemote } from './useRemote.tsx';
import s from './RemoteViewer3D.module.css';

export interface RemoteViewer3DProps {
  /** 'explorer' for Keys tab (front/side/battery/explode), 'parts' for Parts tab (exploded default). */
  context: 'explorer' | 'parts';
  /** Current selected mechanical part ref ('1'..'7') in Parts tab. */
  selectedRef?: string | null;
  /** Called when a user picks an exploded part ref in 3D or via a balloon hotspot. */
  onPickPartRef?: (ref: string) => void;
  /** Optional button to switch to the flat 2D key drawing. */
  onSwitchTo2D?: () => void;
}

const EXPLORER_VIEWS: { value: RemoteViewMode; label: string }[] = [
  { value: 'front', label: 'Front' },
  { value: 'side', label: 'Side' },
  { value: 'battery', label: 'Battery' },
  { value: 'explode', label: 'Take it apart' },
];

const PARTS_VIEWS: { value: RemoteViewMode; label: string }[] = [
  { value: 'explode', label: 'Take it apart' },
  { value: 'front', label: 'Assembled' },
  { value: 'battery', label: 'Battery' },
];

const NEXT_SW1 = (v: RemoteState['sw1']): RemoteState['sw1'] => (v === 'SET MENU' ? 'PARAMETER' : 'SET MENU');
const NEXT_SW2 = (v: RemoteState['sw2']): RemoteState['sw2'] => (v === 'A' ? 'B' : v === 'B' ? 'C' : 'A');
const NEXT_SW3 = (v: RemoteState['sw3']): RemoteState['sw3'] => (v === 'OFF' ? 'QUICK' : v === 'QUICK' ? 'SLOW' : 'OFF');

/** Does pressing this key transmit an IR signal in the current switch/lid state? */
function keySendsIr(keyNo: number, state: RemoteState, model: ReturnType<typeof useRemote>['model']): boolean {
  const info = model.byNo.get(keyNo);
  if (!info) return false;
  if (info.def.underCover && state.cover === 'closed') return false;
  if (!info.inTables) return false; // 59 MACRO, 60 LEARN, 62 LIGHT, 64 CLEAR
  const code = info.action?.cells[actionColumn(state)];
  const fx = ACTION_FLAGS[code ?? '-'];
  if (!fx) return false;
  return fx.sends === 'fixed' || fx.sends === 'fixedOrLearned' || fx.sends === 'source' || fx.sends === 'macro';
}

/** Poster-mode % positions (mapped from RemotePoster viewBox 0..220 x 0..272) for non-WebGL fallback hotspots. */
function frontPosterPct(mmX: number, mmY: number) {
  return { left: ((110 + mmX) / 220) * 100, top: ((136 - mmY) / 272) * 100 };
}

const EXPLODE_POSTER_PCT: Record<string, { left: number; top: number }> = {
  'part-1': { left: 29, top: 83 },
  'part-2': { left: 62, top: 30 },
  'part-3': { left: 22, top: 52 },
  'part-4': { left: 41, top: 53 },
  'part-5-top': { left: 23, top: 30 },
  'part-5-bottom': { left: 41, top: 78 },
  'part-6': { left: 32, top: 48 },
  'part-7': { left: 46, top: 62 },
};

export function RemoteViewer3D({ context, selectedRef = null, onPickPartRef, onSwitchTo2D }: RemoteViewer3DProps) {
  const { data, model, state, key, view, pulse, update } = useRemote();
  const [localView, setLocalView] = useState<RemoteViewMode>(context === 'parts' ? 'explode' : view);
  const activeView: RemoteViewMode = context === 'parts' ? localView : view;

  const [activeSpot, setActiveSpot] = useState<string | null>(null);
  const [coverOpen, setCoverOpen] = useState(false);
  const [cellsIn, setCellsIn] = useState(true);

  const layerRef = useRef<HotspotLayerHandle>(null);
  const stateRef = useRef(state);
  stateRef.current = state;
  const modelRef = useRef(model);
  modelRef.current = model;
  const viewRef = useRef(activeView);
  viewRef.current = activeView;
  const onPickPartRefRef = useRef(onPickPartRef);
  onPickPartRefRef.current = onPickPartRef;
  const updateRef = useRef(update);
  updateRef.current = update;

  const info = key != null ? model.byNo.get(key) ?? null : null;
  const lamps = useMemo(() => (info ? lampsFor(info, state, data) : { lit: [], conditional: [] }), [info, state, data]);
  const litSet = useMemo(() => new Set(lamps.lit), [lamps]);
  const condSet = useMemo(() => new Set(lamps.conditional.map((c) => c.led)), [lamps]);

  const onProject = useCallback((list: Projected[]) => layerRef.current?.update(list), []);

  const mount = useCallback(
    async (canvas: HTMLCanvasElement, ctx: { reducedMotion: boolean; onLost: () => void }) => {
      const { createRemoteView } = await import('./remote3d/scene.ts');
      const v = await createRemoteView({
        canvas,
        reducedMotion: ctx.reducedMotion,
        onLost: ctx.onLost,
        initialState: stateRef.current,
        initialView: viewRef.current,
        onProject,
        onPickKey: (keyNo) => {
          updateRef.current({ key: keyNo });
          v.triggerKeyPress(keyNo, keySendsIr(keyNo, stateRef.current, modelRef.current));
        },
        onSwitchChange: (patch) => {
          updateRef.current(patch);
        },
        onPickPart: (ref) => {
          if (onPickPartRefRef.current) {
            onPickPartRefRef.current(ref);
          } else {
            updateRef.current({ tab: 'parts', ref });
          }
        },
        onToggleBatteryCover: () => {
          setCoverOpen((prev) => !prev);
        },
        onHover: (id) => setActiveSpot(id),
      });
      // Diagnostic hook for automated perf/geometry verification
      (window as unknown as { __remote3dInfo?: () => ReturnType<RemoteView['info']> }).__remote3dInfo = () => v.info();
      return {
        view: v,
        dispose() {
          delete (window as unknown as { __remote3dInfo?: unknown }).__remote3dInfo;
          v.dispose();
        },
      };
    },
    [onProject],
  );

  const lazy = useLazy3D({ flag: 'remote3d', mount, canvasClassName: CANVAS_CLASS });
  const api: RemoteView | null = lazy.api?.view ?? null;
  const is3d = lazy.mode === '3d';

  // Sync page state -> 3D remote
  useEffect(() => {
    api?.setRemoteState(state);
  }, [api, state]);

  useEffect(() => {
    api?.setViewMode(activeView);
    setCoverOpen(activeView === 'battery');
  }, [api, activeView]);

  useEffect(() => {
    api?.setSelectedKey(key);
    if (api && key != null) {
      const kInfo = model.byNo.get(key);
      const covered = Boolean(kInfo?.def.underCover) && state.cover === 'closed';
      if (!covered) {
        api.triggerKeyPress(key, keySendsIr(key, state, model));
      }
    }
  }, [api, key, state.cover, state.sw2, state.sw3, model]);

  useEffect(() => {
    api?.setLitLamps(litSet, condSet);
  }, [api, litSet, condSet]);

  useEffect(() => {
    api?.setBatteryCoverOpen(coverOpen);
  }, [api, coverOpen]);

  useEffect(() => {
    api?.setBatteriesVisible(cellsIn);
  }, [api, cellsIn]);

  useEffect(() => {
    api?.setHighlightedPart(selectedRef);
  }, [api, selectedRef]);

  // Respond to explicit "Show me" pulses from the Troubleshoot tab
  useEffect(() => {
    if (!api || pulse.seq === 0) return;
    if (pulse.kind === 'ir') {
      api.triggerIrDemo();
    } else if (pulse.kind === 'light') {
      api.triggerKeyPress(62, false);
    } else if (pulse.kind === 'battery') {
      setCoverOpen(true);
    }
  }, [api, pulse]);

  // Build accessible DOM hotspot items for the current view mode
  const items = useMemo<HotspotItem[]>(() => {
    const out: HotspotItem[] = [];

    if (activeView === 'explode') {
      for (const p of EXPLODE_PARTS) {
        out.push({
          id: p.id,
          label: `Ref ${p.ref}: ${p.desc}`,
          short: p.ref,
          what: `Part ${p.partNo}. Select to view in the parts list.`,
          chip: true,
          poster: EXPLODE_POSTER_PCT[p.id],
        });
      }
      return out;
    }

    if (activeView === 'battery') {
      out.push(
        {
          id: 'part-1',
          label: 'Battery cover (Ref 1)',
          short: 'Ref 1 Cover',
          what: coverOpen ? 'CX680040. Select to close the battery cover.' : 'CX680040. Select to slide the cover off.',
          chip: true,
          poster: { left: 79, top: 59 },
        },
        {
          id: 'battery-bay',
          label: 'Battery bay (2 x LR6 AA)',
          short: cellsIn ? 'AA cells' : 'Empty bay',
          what: cellsIn ? 'Two 1.5 V AA cells in series. Select to inspect contacts.' : 'Polarity marks and coil springs. Select to fit cells.',
          chip: true,
          poster: { left: 50, top: 58 },
        },
      );
      return out;
    }

    if (activeView === 'side') {
      out.push(
        {
          id: 'sw-2',
          label: `SW 2: Bank ${state.sw2}`,
          short: `SW 2 · ${state.sw2}`,
          what: 'Three-position bank slider (A, B, C). Select to switch bank.',
          chip: true,
          poster: { left: 50, top: 28 },
        },
        {
          id: 'key-62',
          label: 'Key 62: LIGHT',
          short: 'LIGHT (62)',
          what: 'Lights key lamps Z1 to Z19 (open) or Z1 to Z16 (closed).',
          chip: true,
          poster: { left: 50, top: 56 },
        },
        {
          id: 'sw-3',
          label: `SW 3: Macro ${state.sw3}`,
          short: `SW 3 · ${state.sw3}`,
          what: 'Macro speed when lid is closed (OFF, QUICK, SLOW). Select to switch.',
          chip: true,
          poster: { left: 50, top: 70 },
        },
        {
          id: 'ir-window',
          label: 'Infrared window (D1 / D2)',
          short: 'IR window',
          what: 'Top transmit LED D1 and learning sensor D2. Select to test IR flash.',
          chip: true,
          poster: { left: 48, top: 6 },
        },
      );
      return out;
    }

    if (activeView === 'ir') {
      out.push(
        {
          id: 'ir-window',
          label: 'Infrared emitter D1',
          short: 'IR emitter D1',
          what: 'Invisible near-IR lamp checked with a phone camera. Select to flash.',
          chip: true,
          poster: frontPosterPct(-13, BODY_MM.height / 2 + 2),
        },
        {
          id: 'transmit-led',
          label: 'TRANSMIT / LEARN LED (D3)',
          short: 'TRANSMIT D3',
          what: 'Visible red indicator driven separately from IR diode D1.',
          chip: true,
          poster: frontPosterPct(14, 96),
        },
        {
          id: 'key-23',
          label: 'Key 23: MUTE',
          short: 'Test MUTE',
          what: 'Always sends built-in code (action A). Select to press and flash IR.',
          chip: true,
          poster: frontPosterPct(14, -67),
        },
      );
      return out;
    }

    // Front view: accessible keys + lid/SW4 + SW1 + IR window
    const closed = state.cover === 'closed';
    for (const spec of KEY_SPECS) {
      if (spec.shape === 'side-pill') continue;
      if (closed && spec.underCover) continue;
      const kInfo = model.byNo.get(spec.no);
      const col = actionColumn(state);
      const act = kInfo?.action?.cells[col];
      const shortAct = act ? ACTION_FLAGS[act]?.short : undefined;
      out.push({
        id: spec.id,
        label: `Key ${spec.no}: ${spec.name}`,
        what: shortAct ?? (spec.no === 62 ? 'Key lamp switch.' : 'Select to inspect key details.'),
        poster: frontPosterPct(spec.x, spec.y),
      });
    }

    out.push({
      id: 'sw-4',
      label: `Lid switch SW 4 (lid ${state.cover})`,
      short: state.cover === 'open' ? 'Close lid' : 'Open lid',
      what: state.cover === 'open' ? 'Select to close the hinged lid.' : 'Select to open the lid and uncover 38 more keys.',
      chip: true,
      poster: frontPosterPct(-26, -78),
    });

    if (!closed) {
      out.push({
        id: 'sw-1',
        label: `SW 1: ${state.sw1}`,
        short: state.sw1 === 'SET MENU' ? 'SW 1 · Set' : 'SW 1 · Param',
        what: 'Changes the built-in code sent by the four ring keys. Select to flip.',
        chip: true,
        poster: frontPosterPct(-11, -30),
      });
    }

    out.push({
      id: 'ir-window',
      label: 'IR window (D1 / D2)',
      short: 'IR',
      what: 'Top infrared transmit LED D1. Select to test an IR flash.',
      chip: true,
      poster: frontPosterPct(-13, BODY_MM.height / 2 + 2),
    });

    return out;
  }, [activeView, state, model, coverOpen, cellsIn]);

  const handleHotspotSelect = useCallback(
    (item: HotspotItem) => {
      if (item.id.startsWith('key-')) {
        const no = Number(item.id.slice(4));
        if (Number.isInteger(no)) {
          update({ key: no });
          api?.triggerKeyPress(no, keySendsIr(no, state, model));
        }
        return;
      }
      if (item.id === 'sw-4') {
        update({ cover: state.cover === 'open' ? 'closed' : 'open' });
        return;
      }
      if (item.id === 'sw-1') {
        update({ sw1: NEXT_SW1(state.sw1) });
        return;
      }
      if (item.id === 'sw-2') {
        update({ sw2: NEXT_SW2(state.sw2) });
        return;
      }
      if (item.id === 'sw-3') {
        update({ sw3: NEXT_SW3(state.sw3) });
        return;
      }
      if (item.id === 'ir-window' || item.id === 'transmit-led') {
        api?.triggerIrDemo();
        return;
      }
      if (item.id === 'part-1' && activeView === 'battery') {
        setCoverOpen((v) => !v);
        return;
      }
      if (item.id === 'battery-bay') {
        setCellsIn((v) => !v);
        return;
      }
      if (item.id.startsWith('part-')) {
        const spec = EXPLODE_PARTS.find((p) => p.id === item.id);
        if (spec) {
          if (onPickPartRef) onPickPartRef(spec.ref);
          else update({ tab: 'parts', ref: spec.ref });
        }
      }
    },
    [api, state, model, activeView, onPickPartRef, update],
  );

  const chooseView = (next: RemoteViewMode) => {
    setActiveSpot(null);
    if (context === 'parts') setLocalView(next);
    else update({ view: next });
  };

  const selectedSpotId =
    activeView === 'explode'
      ? EXPLODE_PARTS.find((p) => p.ref === selectedRef)?.id ?? null
      : key != null
        ? `key-${key}`
        : null;

  const cardHint = useCallback((item: HotspotItem) => {
    if (item.id.startsWith('part-') && activeView === 'explode') {
      return context === 'parts' ? 'Select to highlight row' : 'Open in Parts tab';
    }
    if (item.id.startsWith('sw-')) return 'Select to switch';
    if (item.id === 'ir-window') return 'Select to flash IR';
    if (item.id === 'battery-bay') return 'Select to toggle AA cells';
    return 'Select to press key';
  }, [activeView, context]);

  return (
    <figure className={cx(s.wrap, context === 'parts' && s.partsWrap)} aria-label="Interactive 3D RAV160 remote control">
      <div className={s.toolbar} data-print="hide">
        <Segmented<RemoteViewMode>
          label="3D remote angle"
          size="sm"
          wrap
          value={activeView === 'ir' ? 'front' : activeView}
          onChange={chooseView}
          options={context === 'parts' ? PARTS_VIEWS : EXPLORER_VIEWS}
        />
        <div className={s.toolbarRight}>
          {activeView === 'battery' && is3d && (
            <>
              <Button size="sm" variant="ghost" icon={<Layers size={14} />} onClick={() => setCoverOpen((v) => !v)}>
                {coverOpen ? 'Close cover' : 'Open cover'}
              </Button>
              <Button size="sm" variant="ghost" icon={<Battery size={14} />} onClick={() => setCellsIn((v) => !v)}>
                {cellsIn ? 'Remove cells' : 'Fit cells'}
              </Button>
            </>
          )}
          {(activeView === 'front' || activeView === 'side' || activeView === 'ir') && is3d && (
            <Button
              size="sm"
              variant="ghost"
              icon={<Radio size={14} />}
              onClick={() => api?.triggerIrDemo()}
              title="Press MUTE and flash the top IR emitter D1 and TRANSMIT LED D3"
            >
              Test IR
            </Button>
          )}
          {activeView === 'ir' && (
            <Button size="sm" variant="ghost" icon={<RotateCcw size={14} />} onClick={() => chooseView('front')}>
              Full view
            </Button>
          )}
          {onSwitchTo2D && (
            <Button size="sm" variant="ghost" icon={<Eye size={14} />} onClick={onSwitchTo2D}>
              2D face
            </Button>
          )}
          <OptIn3D state={lazy} />
        </div>
      </div>

      <Viewer3D
        state={lazy}
        className={cx(s.stage, context === 'parts' && s.stageParts)}
        label="RAV160 remote control 3D model. Drag to turn, arrow keys rotate, tab moves across keys and switches."
        onNudge={(y, p) => api?.nudge(y, p)}
        dragHint={activeView === 'explode' ? 'Drag to turn · tap a part' : 'Drag to turn · tap keys'}
        poster={
          <div className={s.posterHost}>
            <RemotePoster
              view={activeView}
              state={state}
              selectedKey={key}
              litLamps={litSet}
              condLamps={condSet}
              selectedRef={selectedRef}
            />
            {!is3d && (
              <HotspotLayer
                items={items}
                mode="poster"
                active={activeSpot}
                onActive={setActiveSpot}
                selected={selectedSpotId}
                onSelect={handleHotspotSelect}
                cardHint={cardHint}
                small={activeView === 'front'}
                className={activeView === 'front' ? s.denseKeys : undefined}
              />
            )}
          </div>
        }
      >
        {is3d && (
          <HotspotLayer
            items={items}
            mode="live"
            handle={layerRef}
            active={activeSpot}
            onActive={setActiveSpot}
            selected={selectedSpotId}
            onSelect={handleHotspotSelect}
            cardHint={cardHint}
            small={activeView === 'front'}
            className={activeView === 'front' ? s.denseKeys : undefined}
          />
        )}
      </Viewer3D>

      <figcaption className={s.caption}>
        <span>
          Illustration, not to scale. Proportions scaled from manual pp.100 and 103 (no outer dimensions printed).
        </span>
        <span className={s.captionSources}>
          <SourceChip of={data.keyArrangement} what="key drawing" />
          {activeView === 'explode' && <SourceChip of={data.explodedView} what="exploded view" />}
        </span>
      </figcaption>
    </figure>
  );
}
