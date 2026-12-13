"use client";

import { SceneCanvas } from "@/components/three/SceneCanvas";
import { islandConfig } from "@/config/island";
import { IslandCamera } from "./IslandCamera";
import { IslandMap } from "./IslandMap";
import { PathCharacter } from "./PathCharacter";
import type { CharacterLabelRefs } from "./CharacterPopovers";
import type { BuildingLabelRefs } from "./BuildingPopovers";
import { BuildingLabelAnchors } from "./BuildingLabelAnchors";

export default function IslandScene({ labelRefs, buildingLabelRefs }: { labelRefs: CharacterLabelRefs; buildingLabelRefs: BuildingLabelRefs }) {
  return <SceneCanvas>
    <IslandCamera />
    <IslandMap asset={islandConfig.map} path={islandConfig.path} />
    <BuildingLabelAnchors labelRefs={buildingLabelRefs} />
    {islandConfig.characters.map((character) => <PathCharacter
      key={character.id}
      id={character.id}
      labelRefs={labelRefs}
      asset={character.asset}
      path={islandConfig.path}
      roads={islandConfig.roads}
      startNode={character.startNode}
      speed={character.speed ?? islandConfig.walkingSpeed}
    />)}
  </SceneCanvas>;
}
