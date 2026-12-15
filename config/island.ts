import type { IslandConfig } from "@/types/island";
import { cityRoads } from "./roads";

// All coordinates use the same world space as the map.
export const islandConfig: IslandConfig = {
  map: {
    url: "/models/maps/jujutsu_shenanigans_map.glb",
    // Center the 24-unit map footprint and bring the street to Y = 0.
    scale: 2.45586606,
    position: [2.26037928, -0.04367414, -3.11435782],
  },
  characters: [
    {
      id: "doctor",
      name: "Doctor",
      startNode: "inner-s",
      speed: 0.65,
      asset: {
        url: "/models/characters/Doctor.glb",
        walkClip: "Walk",
        motions: [
          { clip: "Walk", label: "Walk", speedMultiplier: 1 },
          { clip: "Idle", label: "Idle", speedMultiplier: 0 },
          { clip: "Run", label: "Run", speedMultiplier: 2 },
          { clip: "Wave", label: "Wave", speedMultiplier: 1 },
        ],
        animationTimeScale: 1,
        scale: 0.42,
        facingOffset: 0,
        labelHeight: 0.85,
        hitArea: { size: [0.55, 0.8, 0.4], position: [0, 0.4, 0] },
      },
    },
    {
      id: "boby",
      name: "Boby",
      startNode: "west-junction",
      asset: {
        url: "/models/characters/pinguin_boby.glb",
        walkClip: "Walking.004",
        animationTimeScale: 1.3,
        scale: 0.16,
        position: [0, -0.0063, 0],
        facingOffset: 0,
      },
    },
    {
      id: "duckey",
      name: "Duckey",
      startNode: "east-junction",
      speed: 0.5,
      asset: {
        url: "/models/characters/duck_walk_free.glb",
        walkClip: "walk",
        animationTimeScale: 1,
        scale: 1.3,
        position: [0, 0.0247, 0],
        facingOffset: 0,
        hitArea: { size: [0.55, 0.65, 0.8], position: [0, 0.32, -0.07] },
      },
    },
  ],
  // First route: back and forth along the open cross-town street.
  path: [
    [-6.5, 0.008, -3],
    [-2, 0.008, -3],
    [-1.6, 0.033, -3],
    [0.6, 0.033, -3],
    [1.1, 0.008, -3],
    [6.5, 0.008, -3],
    // Return along the same street, including its raised crossing.
    [1.1, 0.008, -3],
    [0.6, 0.033, -3],
    [-1.6, 0.033, -3],
    [-2, 0.008, -3],
  ],
  walkingSpeed: 0.65,
  roads: cityRoads,
};

export const cameraConfig = {
  position: [16, 17, 19] as [number, number, number],
  target: [0, 0.8, -1] as [number, number, number],
  zoom: 85,
  minZoom: 12,
  maxZoom: 220,
  rotateSpeed: 1.6,
};
