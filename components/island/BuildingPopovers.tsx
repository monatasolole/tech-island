"use client";

import type { RefObject } from "react";
import { buildings } from "@/config/buildings";
import { buildingCategories } from "@/config/buildingCategories";
import { useIslandStore } from "@/stores/useIslandStore";

export type BuildingLabelRefs = RefObject<Record<string, HTMLDivElement | null>>;

// Keep labels in the existing DOM root, just like character popovers.
export function BuildingPopovers({ labelRefs }: { labelRefs: BuildingLabelRefs }) {
  const category = useIslandStore((state) => state.selectedBuildingCategory);
  const focusBuilding = useIslandStore((state) => state.focusBuilding);
  const visibleBuildings = buildings.filter((building) => category === "all" || building.category === category);

  return <div className="pointer-events-none absolute inset-0 overflow-hidden" aria-label="Building names">
    {visibleBuildings.map((building) => <div
      key={building.id}
      ref={(element) => { labelRefs.current[building.id] = element; }}
      className="invisible absolute top-0 left-0 will-change-transform"
    >
      <button type="button" onClick={() => focusBuilding(building.id)} aria-label={`Explore ${building.name}`} className="pointer-events-auto relative max-w-56 -translate-x-1/2 -translate-y-full cursor-pointer rounded-xl bg-[#171b1a]/95 px-4 py-2.5 text-center text-white shadow-lg transition-colors hover:bg-[#328d7d] focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-[#328d7d]">
        <p className="m-0 text-sm leading-tight font-semibold whitespace-nowrap">{building.name}</p>
        <p className="m-0 mt-1 text-xs leading-tight text-white/75">{buildingCategories.find((item) => item.id === building.category)?.label}</p>
        <span aria-hidden="true" className="absolute -bottom-1 left-1/2 size-2 -translate-x-1/2 rotate-45 bg-[#171b1a]" />
      </button>
    </div>)}
  </div>;
}
