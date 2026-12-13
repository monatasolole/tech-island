import type { Group } from "three";

// Mutable scene objects are kept outside Zustand: no React renders per frame.
export const characterTracking = new Map<string, { object: Group; facingOffset: number }>();
