export type Vector3Tuple = [number, number, number];

export type ModelAsset = {
  url: string;
  position?: Vector3Tuple;
  rotation?: Vector3Tuple;
  scale?: number;
};

export type CharacterAsset = ModelAsset & {
  walkClip?: string;
  animationTimeScale?: number;
  facingOffset?: number;
  hitArea?: { size: Vector3Tuple; position: Vector3Tuple };
  labelHeight?: number;
};

export type IslandConfig = {
  map: ModelAsset | null;
  characters: IslandCharacter[];
  path: Vector3Tuple[];
  roads?: RoadNetwork;
  walkingSpeed: number;
};

export type IslandCharacter = {
  id: string;
  name: string;
  asset: CharacterAsset;
  startNode?: string;
  speed?: number;
};

export type RoadNetwork = {
  nodes: Record<string, Vector3Tuple>;
  edges: [string, string][];
  start: string;
};
