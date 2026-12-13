"use client";

import { useMemo } from "react";
import { useFrame } from "@react-three/fiber";
import { Vector3 } from "three";
import { buildings } from "@/config/buildings";
import type { BuildingLabelRefs } from "./BuildingPopovers";

export function BuildingLabelAnchors({ labelRefs }: { labelRefs: BuildingLabelRefs }) {
  const projected = useMemo(() => new Vector3(), []);

  useFrame(({ camera, size }) => {
    for (const building of buildings) {
      const label = labelRefs.current[building.id];
      // Filtered DOM elements are unmounted, so they cannot be revealed again
      // by this projection callback when the active category changes.
      if (!label) continue;
      projected.set(...building.position).project(camera);
      const visible = Math.abs(projected.x) <= 1 && Math.abs(projected.y) <= 1 && Math.abs(projected.z) <= 1;
      label.style.setProperty("visibility", visible ? "visible" : "hidden");
      if (visible) label.style.setProperty("transform", `translate3d(${(projected.x + 1) * size.width / 2}px,${(1 - projected.y) * size.height / 2}px,0)`);
    }
  });
  return null;
}
