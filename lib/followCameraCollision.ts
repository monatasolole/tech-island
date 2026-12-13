import { Box3, Ray, Vector3 } from "three";

const ray = new Ray();
const direction = new Vector3();
const intersection = new Vector3();

// Shorten the target-to-camera segment before a wall/tree. Bounding boxes are
// conservative; boxes enclosing the target cannot define a foreground wall.
export function safeFollowPosition(target: Vector3, desired: Vector3, boxes: readonly Box3[], result: Vector3) {
  direction.subVectors(desired, target);
  const distance = direction.length();
  if (distance < 0.00001) return result.copy(desired);
  direction.divideScalar(distance);
  ray.set(target, direction);
  let safeDistance = distance;
  for (const box of boxes) {
    if (box.containsPoint(target) || !ray.intersectBox(box, intersection)) continue;
    const hitDistance = target.distanceTo(intersection);
    safeDistance = Math.min(safeDistance, Math.max(0.04, hitDistance - 0.12));
  }
  return result.copy(target).addScaledVector(direction, safeDistance);
}
