/*
 * 3D anchors projected to screen positions for the DOM hotspot layer, plus a raycast picker.
 * The stage calls the projector after every rendered frame; the layer writes positions straight to the DOM.
 */
import { Raycaster, Vector3, type Object3D } from 'three';
import { pointerNdc } from './orbit.ts';
import type { Stage } from './stage.ts';
import type { Projected } from './types.ts';

export interface Anchor {
  id: string;
  /** World position (scene units). */
  pos: Vector3;
  /** Outward normal: the anchor hides when the camera is behind its surface. */
  normal?: Vector3;
  /** Extra visibility rule, checked every frame (e.g. only while the door is open). */
  visible?: () => boolean;
}

export interface Projector {
  set(anchors: Anchor[]): void;
  project(): void;
  dispose(): void;
}

export function createProjector(stage: Stage, onProject: (list: Projected[]) => void, anchors: Anchor[] = []): Projector {
  let list = anchors;
  let out: Projected[] = list.map((a) => ({ id: a.id, x: 0, y: 0, shown: false }));
  const tmp = new Vector3();
  const project = () => {
    const { camera, size } = stage;
    list.forEach((a, i) => {
      const p = out[i]!;
      let shown = a.visible ? a.visible() : true;
      if (shown && a.normal) shown = tmp.copy(camera.position).sub(a.pos).dot(a.normal) > 0;
      tmp.copy(a.pos).project(camera);
      p.x = (tmp.x * 0.5 + 0.5) * size.width;
      p.y = (-tmp.y * 0.5 + 0.5) * size.height;
      p.shown = shown && tmp.z < 1 && tmp.z > -1;
    });
    onProject(out);
  };
  const off = stage.onRender(project);
  return {
    set(next) {
      list = next;
      out = list.map((a) => ({ id: a.id, x: 0, y: 0, shown: false }));
      stage.kick();
    },
    project,
    dispose: off,
  };
}

/**
 * The first object under the pointer whose ancestors carry `userData[key]`; returns that value.
 * Tag pickable groups with e.g. `group.userData.spot = 'b-main1'`.
 */
export function pickAt(stage: Stage, e: { clientX: number; clientY: number }, objects: Object3D[], key = 'spot'): string | null {
  const ray = new Raycaster();
  ray.setFromCamera(pointerNdc(stage, e), stage.camera);
  for (const hit of ray.intersectObjects(objects, true)) {
    let ob: Object3D | null = hit.object;
    while (ob && ob.userData[key] === undefined) ob = ob.parent;
    if (ob) return ob.userData[key] as string;
  }
  return null;
}
