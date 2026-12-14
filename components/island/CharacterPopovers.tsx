"use client";

import type { RefObject } from "react";
import { islandConfig } from "@/config/island";
import { useIslandStore } from "@/stores/useIslandStore";

export type CharacterLabelRefs = RefObject<Record<string, HTMLDivElement | null>>;

// Ordinary DOM in the main React root. No Html/createRoot inside the Canvas.
export function CharacterPopovers({ labelRefs }: { labelRefs: CharacterLabelRefs }) {
  const staticPoses = useIslandStore((state) => state.staticPoses);
  const motionIndices = useIslandStore((state) => state.characterMotionIndices);
  const followedId = useIslandStore((state) => state.followedCharacterId);
  const pov = useIslandStore((state) => state.characterPov);
  const togglePov = useIslandStore((state) => state.toggleCharacterPov);
  return <div className="pointer-events-none absolute inset-0 overflow-hidden" aria-label="Character poses">
    {islandConfig.characters.filter((character) => !followedId || character.id === followedId).map((character) => <div
      key={character.id}
      ref={(element) => { labelRefs.current[character.id] = element; }}
      className="invisible absolute top-0 left-0 will-change-transform"
    >
      <div className="relative -translate-x-1/2 -translate-y-full rounded-xl border border-white bg-white/95 px-3 py-2 text-center shadow-lg">
        {!followedId && <>
          <p className="m-0 text-sm leading-tight font-bold text-[#173d39]">{character.name}</p>
          <p className="m-0 mt-1 text-xs leading-tight text-[#328d7d]">{character.asset.motions?.[motionIndices[character.id] ?? 0]?.label ?? (staticPoses[character.id] ? "Static" : "Walking")}</p>
        </>}
        {followedId === character.id && <button
          type="button"
          onClick={(event) => { event.stopPropagation(); togglePov(); }}
          aria-label={`Switch to ${pov === "front" ? "back" : "front"} view of ${character.name}`}
          className="pointer-events-auto cursor-pointer rounded-lg bg-[#edf5f2] px-3 py-2 text-xs font-semibold whitespace-nowrap text-[#173d39] transition-colors hover:bg-[#d7eae3] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#238d82]"
        >Switch to {pov === "front" ? "back" : "front"} view ↻</button>}
        <span aria-hidden="true" className="absolute -bottom-1 left-1/2 size-2 -translate-x-1/2 rotate-45 bg-white" />
      </div>
    </div>)}
  </div>;
}
