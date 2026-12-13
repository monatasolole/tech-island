"use client";

import type { RefObject } from "react";
import { islandConfig } from "@/config/island";
import { useIslandStore } from "@/stores/useIslandStore";

export type CharacterLabelRefs = RefObject<Record<string, HTMLDivElement | null>>;

// Ordinary DOM in the main React root. No Html/createRoot inside the Canvas.
export function CharacterPopovers({ labelRefs }: { labelRefs: CharacterLabelRefs }) {
  const staticPoses = useIslandStore((state) => state.staticPoses);
  return <div className="pointer-events-none absolute inset-0 overflow-hidden" aria-label="Character poses">
    {islandConfig.characters.map((character) => <div
      key={character.id}
      ref={(element) => { labelRefs.current[character.id] = element; }}
      className="invisible absolute top-0 left-0 will-change-transform"
    >
      <div className="relative -translate-x-1/2 -translate-y-full rounded-xl border border-white bg-white/95 px-3 py-2 text-center shadow-lg">
        <p className="m-0 text-sm leading-tight font-bold text-[#173d39]">{character.name}</p>
        <p className="m-0 mt-1 text-xs leading-tight text-[#328d7d]">{staticPoses[character.id] ? "Static" : "Walking"}</p>
        <span aria-hidden="true" className="absolute -bottom-1 left-1/2 size-2 -translate-x-1/2 rotate-45 bg-white" />
      </div>
    </div>)}
  </div>;
}
