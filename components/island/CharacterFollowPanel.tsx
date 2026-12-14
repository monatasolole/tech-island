"use client";

import { useEffect, useRef } from "react";
import { islandConfig } from "@/config/island";
import { useIslandStore } from "@/stores/useIslandStore";

export function CharacterFollowPanel() {
  const id = useIslandStore((state) => state.followedCharacterId);
  const followCharacter = useIslandStore((state) => state.followCharacter);
  const pov = useIslandStore((state) => state.characterPov);
  const staticPose = useIslandStore((state) => id ? state.staticPoses[id] ?? false : false);
  const motionIndex = useIslandStore((state) => id ? state.characterMotionIndices[id] ?? 0 : 0);
  const button = useRef<HTMLButtonElement>(null);
  const character = islandConfig.characters.find((item) => item.id === id);
  useEffect(() => {
    button.current?.focus();
    const escape = (event: KeyboardEvent) => { if (event.key === "Escape") followCharacter(null); };
    window.addEventListener("keydown", escape);
    return () => window.removeEventListener("keydown", escape);
  }, [followCharacter]);
  if (!character) return null;
  return <>
    <button ref={button} type="button" onClick={() => followCharacter(null)} className="absolute top-[100px] left-3 z-20 cursor-pointer rounded-xl border border-white bg-white/95 px-5 py-3 text-sm font-semibold text-[#173d39] shadow-lg hover:bg-white focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-[#238d82] min-[601px]:left-6">Back to island</button>
    {id !== "doctor" && <section aria-label="Following character" className="pointer-events-none absolute bottom-6 left-1/2 -translate-x-1/2 rounded-2xl border border-white bg-white/95 px-6 py-4 text-center shadow-lg">
      <h2 className="text-lg font-bold text-[#173d39]">Following {character.name}</h2>
      <p className="mt-1 text-sm text-[#328d7d]">{character.asset.motions?.[motionIndex]?.label ?? (staticPose ? "Static" : "Walking")} · {pov === "front" ? "Front" : "Back"} view</p>
    </section>}
  </>;
}
