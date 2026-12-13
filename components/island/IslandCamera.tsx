"use client";

import { OrbitControls } from "@react-three/drei";
import { useFrame, useThree } from "@react-three/fiber";
import { useEffect, useRef, useState } from "react";
import type { OrbitControls as OrbitControlsImpl } from "three-stdlib";
import { cameraConfig } from "@/config/island";
import { useIslandStore } from "@/stores/useIslandStore";

export function IslandCamera() {
  const controls = useRef<OrbitControlsImpl>(null);
  const get = useThree((state) => state.get);
  const [isPressed, setIsPressed] = useState(false);
  const resetKey = useIslandStore((state) => state.cameraResetKey);

  useEffect(() => {
    const canvas = get().gl.domElement;
    const pointers = new Set<number>();
    const press = (event: PointerEvent) => {
      pointers.add(event.pointerId);
      setIsPressed(true);
      if (controls.current) controls.current.autoRotate = false;
    };
    const release = (event: PointerEvent) => {
      pointers.delete(event.pointerId);
      setIsPressed(pointers.size > 0);
      if (controls.current) controls.current.autoRotate = pointers.size === 0;
    };
    const reset = () => {
      pointers.clear();
      setIsPressed(false);
      if (controls.current) controls.current.autoRotate = true;
    };
    // Capture also handles presses on characters that stop R3F propagation.
    canvas.addEventListener("pointerdown", press, true);
    window.addEventListener("pointerup", release, true);
    window.addEventListener("pointercancel", release, true);
    window.addEventListener("blur", reset);
    return () => {
      canvas.removeEventListener("pointerdown", press, true);
      window.removeEventListener("pointerup", release, true);
      window.removeEventListener("pointercancel", release, true);
      window.removeEventListener("blur", reset);
    };
  }, [get]);

  useFrame((_, delta) => {
    if (!controls.current) return;
    // three-stdlib OrbitControls uses a fixed 60 Hz auto-rotation step.
    // Compensate for frame rate; negative speed orbits to the right.
    controls.current.autoRotateSpeed = -0.22 * Math.min(delta, 0.05) * 60;
  }, -2);

  useEffect(() => {
    const camera = get().camera;
    camera.position.set(...cameraConfig.position);
    if ("zoom" in camera) camera.zoom = cameraConfig.zoom;
    camera.updateProjectionMatrix();
    controls.current?.target.set(...cameraConfig.target);
    controls.current?.update();
  }, [get, resetKey]);

  return <OrbitControls ref={controls} makeDefault autoRotate={!isPressed} autoRotateSpeed={-0.22} enableDamping dampingFactor={0.08} target={cameraConfig.target} minZoom={cameraConfig.minZoom} maxZoom={cameraConfig.maxZoom} minPolarAngle={Math.PI / 5} maxPolarAngle={Math.PI / 2.5} />;
}
