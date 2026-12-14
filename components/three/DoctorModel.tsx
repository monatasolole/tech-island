"use client";

import { useMemo } from "react";
import { Model, type ModelProps } from "./Model";
import { useIslandStore } from "@/stores/useIslandStore";
import { doctorMeshAppearance } from "@/config/doctorAppearance";

export function DoctorModel(props: ModelProps) {
  const appearance = useIslandStore((state) => state.doctorAppearance);
  const overrides = useMemo(() => doctorMeshAppearance(appearance), [appearance]);
  return <Model {...props} meshAppearance={overrides} />;
}
