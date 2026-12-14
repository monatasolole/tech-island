"use client";

import dynamic from "next/dynamic";
import { useRef } from "react";
import { CharacterPopovers } from "./CharacterPopovers";
import { BuildingPopovers } from "./BuildingPopovers";
import { BuildingCategoryMenu } from "./BuildingCategoryMenu";
import { BuildingFocusPanel } from "./BuildingFocusPanel";
import { CharacterFollowPanel } from "./CharacterFollowPanel";
import { DoctorCustomizationPanel } from "./DoctorCustomizationPanel";
import { useIslandStore } from "@/stores/useIslandStore";
import { LoadingMessage } from "@/components/ui/LoadingMessage";

const IslandScene = dynamic(() => import("./IslandScene"), { ssr: false, loading: () => <LoadingMessage>Preparing your island…</LoadingMessage> });

const panelClasses = "rounded-[18px] border border-white bg-[#ffffffed] shadow-[0_8px_30px_#23494312]";
const buttonClasses = "cursor-pointer rounded-[11px] border-0 bg-[#edf5f2] p-2.5 text-[13px] leading-[normal] text-[#173d39] hover:bg-[#d7eae3] focus-visible:outline-3 focus-visible:outline-offset-4 focus-visible:outline-[#238d82] min-[601px]:px-4 min-[601px]:py-3 min-[601px]:text-base";

export function IslandExperience() {
  const labelRefs = useRef<Record<string, HTMLDivElement | null>>({});
  const buildingLabelRefs = useRef<Record<string, HTMLDivElement | null>>({});
  const isWalking = useIslandStore((state) => state.isWalking);
  const toggleWalking = useIslandStore((state) => state.toggleWalking);
  const resetCamera = useIslandStore((state) => state.resetCamera);
  const focusedBuildingId = useIslandStore((state) => state.focusedBuildingId);
  const followedCharacterId = useIslandStore((state) => state.followedCharacterId);
  const focusActive = Boolean(focusedBuildingId || followedCharacterId);
  return <main className="relative h-dvh w-full overflow-hidden">
    <div className="absolute inset-0" aria-label="Interactive 3D island"><IslandScene labelRefs={labelRefs} buildingLabelRefs={buildingLabelRefs} /></div>
    {!focusActive && <BuildingPopovers labelRefs={buildingLabelRefs} />}
    {!focusedBuildingId && <CharacterPopovers labelRefs={labelRefs} />}
    {focusedBuildingId && <BuildingFocusPanel />}
    {followedCharacterId && <CharacterFollowPanel />}
    {followedCharacterId === "doctor" && <DoctorCustomizationPanel />}
    <header className="pointer-events-none absolute inset-x-3 top-3 flex items-center justify-between gap-2 min-[601px]:inset-x-6 min-[601px]:top-6">
      <div className={`${panelClasses} p-3.5 text-[17px] leading-[normal] font-bold tracking-[-0.5px] min-[601px]:px-[22px] min-[601px]:py-4 min-[601px]:text-xl`}>tech<span className="text-[#328d7d]">island.</span></div>
      <nav className={`${panelClasses} pointer-events-auto flex gap-2 p-2`} aria-label="Island controls">
        <button className={buttonClasses} onClick={toggleWalking} aria-pressed={!isWalking}>{isWalking ? "Pause walk" : "Resume walk"}</button>
        {!focusActive && <button className={buttonClasses} onClick={resetCamera}>Reset view</button>}
      </nav>
    </header>
    {!focusActive && <BuildingCategoryMenu />}
    {!focusActive && <section className={`${panelClasses} pointer-events-none absolute inset-x-3 bottom-3 p-4 min-[601px]:inset-x-auto min-[601px]:bottom-6 min-[601px]:left-6 min-[601px]:max-w-[350px] min-[601px]:p-[22px]`}>
      <p className="mb-2 text-xs leading-[normal] font-bold tracking-[2px] text-[#328d7d] uppercase">Explore Tech Island</p>
      <h1 className="mb-2.5 text-[23px] leading-[normal] font-bold tracking-[-1px] min-[601px]:text-[28px]">Meet Boby, Duckey &amp; Doctor.</h1>
      <p className="m-0 text-sm leading-[1.6] text-[#536d68]">Drag to orbit · Right-drag to pan · Scroll to zoom. Click an explorer to follow from the front. Click again while focused to change their motion.</p>
    </section>}
  </main>;
}
