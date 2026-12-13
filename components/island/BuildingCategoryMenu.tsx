"use client";

import { buildingCategories } from "@/config/buildingCategories";
import { useIslandStore } from "@/stores/useIslandStore";
import { useLayoutEffect, useRef } from "react";
import { gsap } from "gsap";
import { BuildingCategoryIcon } from "./BuildingCategoryIcon";

export function BuildingCategoryMenu() {
  const selectedCategory = useIslandStore((state) => state.selectedBuildingCategory);
  const selectCategory = useIslandStore((state) => state.selectBuildingCategory);
  const trackRef = useRef<HTMLDivElement>(null);
  const indicatorRef = useRef<HTMLDivElement>(null);
  const positioned = useRef(false);

  useLayoutEffect(() => {
    const track = trackRef.current;
    const indicator = indicatorRef.current;
    if (!track || !indicator) return;
    const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
    const update = (animate: boolean) => {
      const button = track.querySelector<HTMLButtonElement>(`[data-category="${selectedCategory}"]`);
      if (!button) return;
      gsap.killTweensOf(indicator);
      const target = { x: button.offsetLeft, width: button.offsetWidth, opacity: 1 };
      if (animate && positioned.current && !reducedMotion.matches) {
        gsap.to(indicator, { ...target, duration: 0.55, ease: "back.out(1.25)", overwrite: true });
      } else gsap.set(indicator, target);
      positioned.current = true;
    };
    update(true);
    // The first observer notification should not cancel the selection tween.
    let initialResize = true;
    const observer = new ResizeObserver(() => {
      if (initialResize) { initialResize = false; return; }
      update(false);
    });
    observer.observe(track);
    const onMotionPreferenceChange = () => update(false);
    reducedMotion.addEventListener("change", onMotionPreferenceChange);
    return () => {
      observer.disconnect();
      reducedMotion.removeEventListener("change", onMotionPreferenceChange);
      gsap.killTweensOf(indicator);
    };
  }, [selectedCategory]);

  return <nav
    aria-label="Building categories"
    className="absolute inset-x-3 top-[92px] z-10 w-fit max-w-[calc(100%_-_1.5rem)] overflow-x-auto rounded-[18px] border border-white bg-white/95 p-1.5 shadow-[0_8px_30px_#23494312] min-[601px]:inset-x-auto min-[601px]:top-[104px] min-[601px]:left-6 min-[601px]:max-w-[calc(100%_-_3rem)]"
  >
    <div ref={trackRef} className="relative flex w-max gap-1">
      <div ref={indicatorRef} aria-hidden="true" className="pointer-events-none absolute top-0 left-0 h-full w-0 rounded-xl bg-[#292d2c] opacity-0" />
      {buildingCategories.map((category) => {
        const selected = selectedCategory === category.id;
        return <button
          key={category.id}
          type="button"
          data-category={category.id}
          aria-pressed={selected}
          onClick={() => selectCategory(category.id)}
          className={`relative z-10 flex min-h-11 cursor-pointer items-center gap-2.5 rounded-xl bg-transparent px-3.5 py-3 text-sm font-medium whitespace-nowrap transition-colors duration-200 focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-[#238d82] motion-reduce:transition-none min-[601px]:px-5 min-[601px]:text-base ${selected ? "text-white" : "text-[#173d39] hover:text-[#328d7d]"}`}
        >
          <BuildingCategoryIcon category={category.id} />
          {category.label}
        </button>;
      })}
    </div>
  </nav>;
}
