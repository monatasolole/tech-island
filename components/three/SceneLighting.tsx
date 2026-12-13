"use client";

import { useMemo, useRef } from "react";
import { useFrame } from "@react-three/fiber";
import { AmbientLight, DirectionalLight, Object3D, SpotLight, MathUtils } from "three";
import { buildings } from "@/config/buildings";
import { useIslandStore } from "@/stores/useIslandStore";

export function SceneLighting() {
  const id = useIslandStore((state) => state.focusedBuildingId);
  const building = buildings.find((item) => item.id === id);
  const ambient = useRef<AmbientLight>(null);
  const directional = useRef<DirectionalLight>(null);
  const spotlight = useRef<SpotLight>(null);
  const target = useMemo(() => {
    const object = new Object3D();
    if (building) object.position.set(building.position[0], building.position[1] / 2, building.position[2]);
    return object;
  }, [building]);

  useFrame((_, delta) => {
    const blend = 1 - Math.exp(-4 * delta);
    if (ambient.current) ambient.current.intensity = MathUtils.lerp(ambient.current.intensity, building ? 0.6 : 1.4, blend);
    if (directional.current) directional.current.intensity = MathUtils.lerp(directional.current.intensity, building ? 1.2 : 2.5, blend);
    if (spotlight.current) spotlight.current.intensity = MathUtils.lerp(spotlight.current.intensity, building ? 65 : 0, blend);
  });
  return <>
    <ambientLight ref={ambient} intensity={1.4} />
    <directionalLight ref={directional} position={[8, 14, 6]} intensity={2.5} />
    <primitive object={target} />
    <spotLight ref={spotlight} target={target} position={building ? [building.position[0] + 1, building.position[1] + 6, building.position[2] + 2] : [0, 10, 0]} color="#fff5e6" intensity={0} angle={0.55} penumbra={0.85} distance={25} decay={1} />
  </>;
}
