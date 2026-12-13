import type { RoadNetwork, Vector3Tuple } from "@/types/island";

// Street centerlines measured from the GLB's Part215Mtl road meshes, after
// the map transform in island.ts. Every crossing is an explicit graph node.
const point = (x: number, z: number): Vector3Tuple => [x, 0.008, z];

export const cityRoads: RoadNetwork = {
  start: "west-junction",
  nodes: {
    "outer-nw": point(-7.60, -10.65),
    "outer-n": point(-0.39, -10.65),
    "outer-ne": point(7.63, -10.65),
    "outer-e": point(7.63, -3.07),
    "outer-se": point(7.63, 4.51),
    "outer-s": point(-0.39, 4.51),
    "outer-sw": point(-7.60, 4.51),
    "outer-w": point(-7.60, -3.07),
    "inner-nw": point(-5, -7.69),
    "inner-n": point(-0.39, -7.69),
    "inner-ne": point(4.22, -7.69),
    "east-junction": point(4.22, -3.07),
    "inner-se": point(4.22, 1.54),
    "inner-s": point(-0.39, 1.54),
    "inner-sw": point(-5, 1.54),
    "west-junction": point(-5, -3.07),
    "park-nw": point(-2.04, -4.72),
    "park-n": point(-0.39, -4.72),
    "park-ne": point(1.25, -4.72),
    "park-e": point(1.25, -3.07),
    "park-se": point(1.25, -1.42),
    "park-s": point(-0.39, -1.42),
    "park-sw": point(-2.04, -1.42),
    "park-w": point(-2.04, -3.07),
  },
  edges: [
    ["outer-nw", "outer-n"], ["outer-n", "outer-ne"],
    ["outer-ne", "outer-e"], ["outer-e", "outer-se"],
    ["outer-se", "outer-s"], ["outer-s", "outer-sw"],
    ["outer-sw", "outer-w"], ["outer-w", "outer-nw"],
    ["inner-nw", "inner-n"], ["inner-n", "inner-ne"],
    ["inner-ne", "east-junction"], ["east-junction", "inner-se"],
    ["inner-se", "inner-s"], ["inner-s", "inner-sw"],
    ["inner-sw", "west-junction"], ["west-junction", "inner-nw"],
    ["park-nw", "park-n"], ["park-n", "park-ne"],
    ["park-ne", "park-e"], ["park-e", "park-se"],
    ["park-se", "park-s"], ["park-s", "park-sw"],
    ["park-sw", "park-w"], ["park-w", "park-nw"],
    ["outer-n", "inner-n"], ["inner-n", "park-n"],
    ["outer-e", "east-junction"], ["east-junction", "park-e"],
    ["outer-s", "inner-s"], ["inner-s", "park-s"],
    ["outer-w", "west-junction"], ["west-junction", "park-w"],
  ],
};
