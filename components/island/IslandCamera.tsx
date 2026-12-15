"use client";

import { OrbitControls } from "@react-three/drei";
import { useFrame, useThree } from "@react-three/fiber";
import { useEffect, useRef, useState } from "react";
import type { OrbitControls as OrbitControlsImpl } from "three-stdlib";
import { cameraConfig } from "@/config/island";
import { useIslandStore } from "@/stores/useIslandStore";
import { Vector3, OrthographicCamera, PerspectiveCamera, Box3 } from "three";
import { gsap } from "gsap";
import { buildings } from "@/config/buildings";
import { chooseBuildingView, getVisibilityIndex } from "@/lib/buildingVisibility";
import { characterTracking } from "@/lib/characterTracking";
import { safeFollowPosition } from "@/lib/followCameraCollision";

export function IslandCamera() {
  const controls = useRef<OrbitControlsImpl>(null);
  const get = useThree((state) => state.get);
  const [overviewControlsCamera] = useState(() => get().camera);
  const overviewCamera = useRef(overviewControlsCamera);
  const followCamera = useRef(new PerspectiveCamera(55, 1, 0.02, 120));
  const followObstacles = useRef<readonly Box3[]>([]);
  const followEntry = useRef({ progress: 1, position: new Vector3(), target: new Vector3(), lift: 0 });
  const entryTarget = useRef(new Vector3());
  const [isPressed, setIsPressed] = useState(false);
  const manualView = useRef(false);
  const resetKey = useIslandStore((state) => state.cameraResetKey);
  const focusedId = useIslandStore((state) => state.focusedBuildingId);
  const followedId = useIslandStore((state) => state.followedCharacterId);
  const characterPov = useIslandStore((state) => state.characterPov);
  const followAngle = useRef({ value: 0 });
  const followComposition = useRef({ x: 0, y: 0 });
  const focusActive = Boolean(focusedId || followedId);
  const followPosition = useRef(new Vector3());
  const followTarget = useRef(new Vector3());
  const characterPosition = useRef(new Vector3());
  const reducedMotion = useRef(false);
  const savedView = useRef<{ position: Vector3; target: Vector3; zoom: number } | null>(null);
  const transitioning = useRef(false);

  useEffect(() => {
    const preference = window.matchMedia("(prefers-reduced-motion: reduce)");
    const update = () => { reducedMotion.current = preference.matches; };
    update();
    preference.addEventListener("change", update);
    return () => preference.removeEventListener("change", update);
  }, []);

  useEffect(() => {
    if (!followedId) { followAngle.current.value = 0; return; }
    const tween = gsap.to(followAngle.current, {
      value: characterPov === "back" ? Math.PI : 0,
      duration: reducedMotion.current ? 0 : 1.25,
      ease: "power3.inOut",
    });
    return () => { tween.kill(); };
  }, [characterPov, followedId]);

  useEffect(() => {
    const control = controls.current;
    const camera = overviewCamera.current;
    if (!control || !(camera instanceof OrthographicCamera)) return;
    let tween: gsap.core.Tween | undefined;
    const animate = (position: Vector3, target: Vector3, zoom: number) => {
      tween?.kill();
      transitioning.current = true;
      control.autoRotate = false;
      control.enableDamping = false;
      control.maxPolarAngle = Math.PI / 2 - 0.03;
      control.maxZoom = Math.max(cameraConfig.maxZoom, 600);
      const values = { px: camera.position.x, py: camera.position.y, pz: camera.position.z, tx: control.target.x, ty: control.target.y, tz: control.target.z, zoom: camera.zoom };
      tween = gsap.to(values, {
        px: position.x, py: position.y, pz: position.z,
        tx: target.x, ty: target.y, tz: target.z, zoom,
        duration: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? 0 : 1.25,
        ease: "power3.inOut",
        onUpdate: () => {
          const liveCamera = get().camera;
          if (!(liveCamera instanceof OrthographicCamera)) return;
          liveCamera.position.set(values.px, values.py, values.pz);
          liveCamera.zoom = values.zoom;
          liveCamera.updateProjectionMatrix();
          controls.current?.target.set(values.tx, values.ty, values.tz);
          controls.current?.update();
        },
        onComplete: () => { transitioning.current = false; },
      });
    };
    if (followedId) {
      savedView.current ??= { position: camera.position.clone(), target: control.target.clone(), zoom: camera.zoom };
      control.autoRotate = false;
      control.enableDamping = false;
      return;
    }
    if (focusedId) {
      const building = buildings.find((item) => item.id === focusedId);
      if (!building) return;
      savedView.current ??= { position: camera.position.clone(), target: control.target.clone(), zoom: camera.zoom };
      const focus = () => {
        const { width, height } = get().size;
        const desktop = width > 800;
        const buildingHeight = Math.max(0.6, building.position[1] - 0.25);
        const zoom = Math.max(30, Math.min(360, height * (desktop ? 0.86 : 0.52) / (buildingHeight + 0.7), width * (desktop ? 0.58 : 0.85) / 2.6));
        let offset = savedView.current!.position.clone().sub(savedView.current!.target);
        const scene = get().scene;
        let mapRoot = scene.getObjectByName(building.roofMesh);
        if (mapRoot) {
          while (mapRoot.parent && mapRoot.parent !== scene) mapRoot = mapRoot.parent;
          offset = chooseBuildingView(getVisibilityIndex(mapRoot), building, offset).offset;
        }
        const center = new Vector3(building.position[0], buildingHeight / 2, building.position[2]);
        // Recompute the composition axes from the chosen angle, not the old
        // camera matrix, so the building stays left of the details panel.
        const forward = offset.clone().normalize();
        const right = new Vector3().crossVectors(camera.up, forward).normalize();
        const up = new Vector3().crossVectors(forward, right).normalize();
        if (desktop) center.addScaledVector(right, width * 0.17 / zoom);
        else center.addScaledVector(up, -height * 0.13 / zoom);
        animate(center.clone().add(offset), center, zoom);
      };
      focus();
      window.addEventListener("resize", focus);
      return () => { tween?.kill(); window.removeEventListener("resize", focus); transitioning.current = false; };
    }
    if (savedView.current) {
      const previous = savedView.current;
      if (get().camera === followCamera.current) {
        // Restore the hidden overview first; the perspective exit tween below
        // approaches this view before handing rendering back to it.
        camera.position.copy(previous.position);
        camera.zoom = previous.zoom;
        camera.updateProjectionMatrix();
        control.target.copy(previous.target);
        control.update();
      } else animate(previous.position, previous.target, previous.zoom);
      savedView.current = null;
    }
    return () => { tween?.kill(); transitioning.current = false; };
  }, [focusedId, followedId, get]);

  useEffect(() => {
    if (!followedId) {
      if (get().camera !== followCamera.current) return;
      const camera = followCamera.current;
      const overview = overviewCamera.current;
      const startPosition = camera.position.clone();
      const startTarget = entryTarget.current.clone();
      const target = controls.current?.target.clone() ?? new Vector3(...cameraConfig.target);
      const destination = overview.position.clone();
      if (overview instanceof OrthographicCamera) {
        const visibleHeight = (overview.top - overview.bottom) / overview.zoom;
        const distance = visibleHeight / (2 * Math.tan(camera.fov * Math.PI / 360));
        destination.sub(target).normalize().multiplyScalar(distance).add(target);
      }
      const progress = { value: 0 };
      const lookTarget = new Vector3();
      transitioning.current = true;
      const tween = gsap.to(progress, {
        value: 1,
        duration: reducedMotion.current ? 0 : 1.25,
        ease: "power3.inOut",
        onUpdate: () => {
          camera.position.lerpVectors(startPosition, destination, progress.value);
          lookTarget.lerpVectors(startTarget, target, progress.value);
          entryTarget.current.copy(lookTarget);
          camera.aspect = get().size.width / get().size.height;
          camera.lookAt(lookTarget);
          camera.updateProjectionMatrix();
        },
        onComplete: () => {
          get().set({ camera: overview });
          transitioning.current = false;
        },
      });
      return () => { tween.kill(); transitioning.current = false; };
    }
    const scene = get().scene;
    let mapRoot = scene.getObjectByName(buildings[0].roofMesh);
    if (mapRoot) {
      while (mapRoot.parent && mapRoot.parent !== scene) mapRoot = mapRoot.parent;
      followObstacles.current = getVisibilityIndex(mapRoot).boxes;
    } else followObstacles.current = [];
    const previousCamera = overviewCamera.current;
    const entry = followEntry.current;
    const continuingFollow = get().camera === followCamera.current;
    const target = continuingFollow ? entryTarget.current : controls.current?.target ?? new Vector3(...cameraConfig.target);
    entry.target.copy(target);
    entry.position.copy(continuingFollow ? followCamera.current.position : previousCamera.position);
    // Match the overview's visible height at its target plane before dollying
    // into the moving character. Keep the perspective lens constant throughout.
    if (!continuingFollow && previousCamera instanceof OrthographicCamera) {
      const visibleHeight = (previousCamera.top - previousCamera.bottom) / previousCamera.zoom;
      const distance = visibleHeight / (2 * Math.tan(followCamera.current.fov * Math.PI / 360));
      entry.position.sub(target).normalize().multiplyScalar(distance).add(target);
    }
    entry.lift = entry.position.distanceTo(target) * 0.15;
    entry.progress = reducedMotion.current ? 1 : 0;
    followCamera.current.position.copy(entry.position);
    followCamera.current.aspect = get().size.width / get().size.height;
    followCamera.current.lookAt(target);
    followCamera.current.updateProjectionMatrix();
    get().set({ camera: followCamera.current });
    const tween = gsap.to(entry, {
      progress: 1,
      duration: reducedMotion.current ? 0 : 1.25,
      ease: "power3.inOut",
    });
    return () => { tween.kill(); };
  }, [followedId, get]);

  useEffect(() => () => {
    // Also restore the default camera when the whole experience unmounts.
    if (get().camera === followCamera.current) get().set({ camera: overviewCamera.current });
  }, [get]);

  useEffect(() => {
    const canvas = get().gl.domElement;
    const pointers = new Map<number, { x: number; y: number }>();
    const press = (event: PointerEvent) => {
      pointers.set(event.pointerId, { x: event.clientX, y: event.clientY });
      setIsPressed(true);
      if (controls.current) controls.current.autoRotate = false;
    };
    const move = (event: PointerEvent) => {
      const start = pointers.get(event.pointerId);
      if (!start || (start.x === event.clientX && start.y === event.clientY)) return;
      // Latch before OrbitControls handles the drag: releasing the pointer must
      // not restart the automatic orbit and shift the user's final framing.
      manualView.current = true;
      if (controls.current) controls.current.autoRotate = false;
    };
    const release = (event: PointerEvent) => {
      pointers.delete(event.pointerId);
      setIsPressed(pointers.size > 0);
      const state = useIslandStore.getState();
      if (controls.current) controls.current.autoRotate = !manualView.current && pointers.size === 0 && !state.focusedBuildingId && !state.followedCharacterId && !transitioning.current;
    };
    const reset = () => {
      pointers.clear();
      setIsPressed(false);
      const state = useIslandStore.getState();
      if (controls.current) controls.current.autoRotate = !manualView.current && !state.focusedBuildingId && !state.followedCharacterId && !transitioning.current;
    };
    // Capture also handles presses on characters that stop R3F propagation.
    canvas.addEventListener("pointerdown", press, true);
    window.addEventListener("pointermove", move, true);
    window.addEventListener("pointerup", release, true);
    window.addEventListener("pointercancel", release, true);
    window.addEventListener("blur", reset);
    return () => {
      canvas.removeEventListener("pointerdown", press, true);
      window.removeEventListener("pointermove", move, true);
      window.removeEventListener("pointerup", release, true);
      window.removeEventListener("pointercancel", release, true);
      window.removeEventListener("blur", reset);
    };
  }, [get]);

  useFrame((_, delta) => {
    if (!controls.current) return;
    controls.current.autoRotate = !manualView.current && !focusActive && !isPressed && !transitioning.current;
    controls.current.enabled = !focusActive && !transitioning.current;
    // Manual drag stops immediately; do not retain rotational inertia.
    controls.current.enableDamping = false;
    // Front-follow needs an almost horizontal view. Keep that range while
    // returning too, so OrbitControls does not snap back to the map tilt.
    controls.current.maxPolarAngle = followedId || transitioning.current ? Math.PI / 2 - 0.03 : Math.PI / 2.5;
    controls.current.maxZoom = followedId || transitioning.current ? Math.max(cameraConfig.maxZoom, 600) : focusedId ? Math.max(cameraConfig.maxZoom, 360) : cameraConfig.maxZoom;
    // three-stdlib OrbitControls uses a fixed 60 Hz auto-rotation step.
    // Compensate for frame rate; negative speed orbits to the right.
    controls.current.autoRotateSpeed = -0.22 * Math.min(delta, 0.05) * 60;
  }, -2);

  // Leave room for Doctor's DOM panel using an off-axis projection.
  // It changes composition rather than rotating the camera away from Doctor.
  useFrame(({ camera, size }, delta) => {
    if (camera !== followCamera.current) return;
    const desktop = size.width > 900;
    const doctor = followedId === "doctor";
    const composition = followComposition.current;
    const blend = reducedMotion.current ? 1 : 1 - Math.exp(-6 * Math.min(delta, 0.05));
    composition.x += ((doctor && desktop ? 184 : 0) - composition.x) * blend;
    composition.y += ((doctor && !desktop ? size.height * 0.19 : 0) - composition.y) * blend;
    if (Math.abs(composition.x) + Math.abs(composition.y) < 0.01) followCamera.current.clearViewOffset();
    else followCamera.current.setViewOffset(size.width, size.height, composition.x, composition.y, size.width, size.height);
  }, -0.55);

  // Road movement runs at -0.75, then tracking at -0.5, then DOM labels at 0.
  useFrame(({ camera, size }, delta) => {
    if (!followedId || camera !== followCamera.current) return;
    const tracked = characterTracking.get(followedId);
    if (!tracked) return;
    tracked.object.getWorldPosition(characterPosition.current);
    const yaw = tracked.object.rotation.y - tracked.facingOffset + followAngle.current.value;
    followTarget.current.copy(characterPosition.current).setY(characterPosition.current.y + 0.38);
    // Orbit to the chosen side while continuing to follow road movement.
    followPosition.current.set(characterPosition.current.x + Math.sin(yaw) * 1.6, characterPosition.current.y + 0.65, characterPosition.current.z + Math.cos(yaw) * 1.6);
    safeFollowPosition(followTarget.current, followPosition.current, followObstacles.current, followPosition.current);
    const entry = followEntry.current;
    if (entry.progress < 1 && !reducedMotion.current) {
      // The destination tracks live movement, so walking continues during entry.
      camera.position.lerpVectors(entry.position, followPosition.current, entry.progress);
      camera.position.y += Math.sin(Math.PI * entry.progress) * entry.lift;
      entryTarget.current.lerpVectors(entry.target, followTarget.current, entry.progress);
    } else {
      const blend = reducedMotion.current ? 1 : 1 - Math.exp(-5 * Math.min(delta, 0.05));
      camera.position.lerp(followPosition.current, blend);
      // Recheck after smoothing so turns do not sweep the camera through walls.
      safeFollowPosition(followTarget.current, camera.position, followObstacles.current, camera.position);
      entryTarget.current.copy(followTarget.current);
    }
    followCamera.current.aspect = size.width / size.height;
    camera.lookAt(entryTarget.current);
    camera.updateProjectionMatrix();
  }, -0.5);

  useEffect(() => {
    manualView.current = false;
    const camera = overviewCamera.current;
    camera.position.set(...cameraConfig.position);
    if ("zoom" in camera) camera.zoom = cameraConfig.zoom;
    camera.updateProjectionMatrix();
    controls.current?.target.set(...cameraConfig.target);
    controls.current?.update();
  }, [get, resetKey]);

  // The frame callback owns autoRotate so React rerenders cannot re-enable it
  // between pointer release and the next frame after a manual drag.
  return <OrbitControls ref={controls} camera={overviewControlsCamera} makeDefault enabled={!focusActive} autoRotate={false} autoRotateSpeed={-0.22} enableDamping={false} rotateSpeed={cameraConfig.rotateSpeed} target={cameraConfig.target} minZoom={cameraConfig.minZoom} maxZoom={cameraConfig.maxZoom} minPolarAngle={Math.PI / 5} maxPolarAngle={followedId ? Math.PI / 2 - 0.03 : Math.PI / 2.5} />;
}
