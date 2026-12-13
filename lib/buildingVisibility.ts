import { Box3, Mesh, Object3D, Ray, Spherical, Vector3 } from "three";
import type { BuildingDefinition } from "@/types/building";

export type VisibilityIndex = { boxes: Box3[]; named: Map<string, Box3> };
const cache = new WeakMap<Object3D, { matrix: string; index: VisibilityIndex }>();

// Build once from the actual transformed map. Characters and UI are excluded
// by indexing only the map root that owns the selected roof mesh.
export function getVisibilityIndex(root: Object3D): VisibilityIndex {
  root.updateWorldMatrix(true, true);
  const matrix = root.matrixWorld.elements.join(",");
  const existing = cache.get(root);
  if (existing?.matrix === matrix) return existing.index;
  const index: VisibilityIndex = { boxes: [], named: new Map() };
  root.traverse((object) => {
    if (!(object instanceof Mesh) || !object.visible) return;
    const materials = Array.isArray(object.material) ? object.material : [object.material];
    if (materials.every((material) => !material.visible || (material.transparent && material.opacity < 0.1))) return;
    object.geometry.computeBoundingBox();
    if (!object.geometry.boundingBox) return;
    const bounds = object.geometry.boundingBox.clone().applyMatrix4(object.matrixWorld);
    index.named.set(object.name, bounds);
    if (!bounds.isEmpty() && bounds.max.y > 0.12) index.boxes.push(bounds);
  });
  cache.set(root, { matrix, index });
  return index;
}

export function chooseBuildingView(index: VisibilityIndex, building: BuildingDefinition, preferredOffset: Vector3) {
  const height = Math.max(0.6, building.position[1] - 0.25);
  const center = new Vector3(building.position[0], height / 2, building.position[2]);
  const roof = index.named.get(building.roofMesh);
  // Include both roof halves when the configured anchor is their midpoint.
  const halfX = roof ? Math.max(Math.abs(roof.min.x - center.x), Math.abs(roof.max.x - center.x)) + 0.1 : 0.8;
  const halfZ = roof ? Math.max(Math.abs(roof.min.z - center.z), Math.abs(roof.max.z - center.z)) + 0.1 : 0.8;
  const blockers = index.boxes.filter((box) => {
    const ownFootprint = box.min.x >= center.x - halfX - 0.15 && box.max.x <= center.x + halfX + 0.15 && box.min.z >= center.z - halfZ - 0.15 && box.max.z <= center.z + halfZ + 0.15;
    return !ownFootprint && box.distanceToPoint(center) < 15;
  });
  const targets: Vector3[] = [];
  for (const y of [0.25, 0.55, 0.85]) for (const x of [-0.65, 0, 0.65]) for (const z of [-0.65, 0, 0.65]) {
    targets.push(new Vector3(center.x + x * halfX, height * y, center.z + z * halfZ));
  }
  const ray = new Ray();
  const hit = new Vector3();
  const direction = new Vector3();
  const origin = new Vector3();
  const blockedFraction = (offset: Vector3) => {
    direction.copy(offset).normalize().negate();
    let blocked = 0;
    for (const target of targets) {
      origin.copy(target).add(offset);
      ray.set(origin, direction);
      // A box enclosing the target sample belongs to/overlaps the selected
      // structure; it is not a separate foreground obstruction.
      if (blockers.some((box) => !box.containsPoint(target) && ray.intersectBox(box, hit) && origin.distanceTo(hit) < offset.length() - 0.08)) blocked++;
    }
    return blocked / targets.length;
  };
  const original = new Spherical().setFromVector3(preferredOffset);
  original.phi = Math.max(Math.PI / 5, Math.min(Math.PI / 2.5, original.phi));
  let best = new Vector3().setFromSpherical(original);
  const initialBlocked = blockedFraction(best);
  if (initialBlocked === 0) return { offset: best, blocked: 0, initialBlocked };
  let bestBlocked = initialBlocked;
  let bestCost = initialBlocked * 100;
  // Test yaw in both directions, then a higher view within OrbitControls limits.
  for (const phi of [original.phi, Math.PI / 5]) for (let step = 0; step < 16; step++) {
    const theta = original.theta + step * Math.PI / 8;
    const candidate = new Vector3().setFromSpherical(new Spherical(original.radius, phi, theta));
    const blocked = blockedFraction(candidate);
    const turn = Math.abs(Math.atan2(Math.sin(theta - original.theta), Math.cos(theta - original.theta)));
    const cost = blocked * 100 + turn * 0.1 + Math.abs(phi - original.phi) * 0.2;
    if (cost < bestCost) { best = candidate; bestCost = cost; bestBlocked = blocked; }
  }
  return { offset: best, blocked: bestBlocked, initialBlocked };
}
