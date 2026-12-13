"use client";

import { useEffect, useRef } from "react";
import { buildings } from "@/config/buildings";
import { buildingDescriptions } from "@/config/buildingDetails";
import { buildingCategories } from "@/config/buildingCategories";
import { useIslandStore } from "@/stores/useIslandStore";
import { BuildingCategoryIcon } from "./BuildingCategoryIcon";

export function BuildingFocusPanel() {
  const id = useIslandStore((state) => state.focusedBuildingId);
  const focusBuilding = useIslandStore((state) => state.focusBuilding);
  const backRef = useRef<HTMLButtonElement>(null);
  const building = buildings.find((item) => item.id === id);

  useEffect(() => {
    backRef.current?.focus();
    const escape = (event: KeyboardEvent) => { if (event.key === "Escape") focusBuilding(null); };
    window.addEventListener("keydown", escape);
    return () => window.removeEventListener("keydown", escape);
  }, [focusBuilding]);

  if (!building) return null;
  return <>
    <div aria-hidden="true" className="pointer-events-none absolute inset-0 bg-[linear-gradient(90deg,rgba(3,12,11,0.52)_0%,rgba(3,12,11,0)_25%,rgba(3,12,11,0)_55%,rgba(3,12,11,0.68)_100%)]" />
    <button ref={backRef} type="button" onClick={() => focusBuilding(null)} className="absolute top-[100px] left-3 z-20 cursor-pointer rounded-xl border border-white/30 bg-white/95 px-5 py-3 text-sm font-semibold text-[#173d39] shadow-lg hover:bg-white focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-[#238d82] min-[601px]:left-6">Back to island</button>
    <aside aria-labelledby="building-focus-title" className="absolute inset-x-3 bottom-3 z-20 max-h-[38dvh] overflow-y-auto rounded-3xl border border-white/30 bg-white/95 p-6 shadow-2xl backdrop-blur-md min-[801px]:inset-x-auto min-[801px]:top-1/2 min-[801px]:right-6 min-[801px]:bottom-auto min-[801px]:w-[340px] min-[801px]:max-w-[32vw] min-[801px]:max-h-[70dvh] min-[801px]:-translate-y-1/2 min-[801px]:p-7">
      <div className="mb-5 flex items-center gap-2 text-sm font-semibold text-[#328d7d]"><BuildingCategoryIcon category={building.category} />{buildingCategories.find((item) => item.id === building.category)?.label}</div>
      <h2 id="building-focus-title" className="mb-4 text-3xl leading-tight font-bold tracking-tight text-[#173d39]">{building.name}</h2>
      <p className="text-base leading-relaxed text-[#536d68]">{buildingDescriptions[building.id]}</p>
      <div className="mt-6 border-t border-[#173d39]/10 pt-4 text-xs leading-relaxed text-[#536d68]">Sample description for this Tech Island prototype.</div>
    </aside>
  </>;
}
