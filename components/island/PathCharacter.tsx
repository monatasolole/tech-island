"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { useFrame } from "@react-three/fiber";
import { useCursor } from "@react-three/drei";
import { Group, Vector3 } from "three";
import { Model } from "@/components/three/Model";
import { DoctorModel } from "@/components/three/DoctorModel";
import { useIslandStore } from "@/stores/useIslandStore";
import type { CharacterAsset, Vector3Tuple, RoadNetwork } from "@/types/island";
import { buildRoadGraph, chooseNextRoad, roadKey } from "@/lib/roadNavigation";
import type { CharacterLabelRefs } from "./CharacterPopovers";
import { characterTracking } from "@/lib/characterTracking";

// Piecewise linear path: constant world-space speed and no corner overshoot.
export function PathCharacter({ id, labelRefs, asset, path, roads, startNode, speed }: { id: string; labelRefs?: CharacterLabelRefs; asset: CharacterAsset | null; path: Vector3Tuple[]; roads?: RoadNetwork; startNode?: string; speed: number }) {
  const CharacterModel = id === "doctor" ? DoctorModel : Model;
  const root = useRef<Group>(null);
  const distance = useRef(0);
  const isWalking = useIslandStore((state) => state.isWalking);
  // Pose playback is independent of movement along the road network.
  const staticPose = useIslandStore((state) => state.staticPoses[id] ?? false);
  const motionIndex = useIslandStore((state) => state.characterMotionIndices[id] ?? 0);
  const cycleMotion = useIslandStore((state) => state.cycleCharacterMotion);
  const motion = asset?.motions?.[motionIndex];
  const movementSpeed = speed * (motion?.speedMultiplier ?? 1);
  const togglePose = useIslandStore((state) => state.togglePose);
  const followCharacter = useIslandStore((state) => state.followCharacter);
  useEffect(() => {
    const object = root.current;
    if (!object) return;
    characterTracking.set(id, { object, facingOffset: asset?.facingOffset ?? 0 });
    return () => { if (characterTracking.get(id)?.object === object) characterTracking.delete(id); };
  }, [id, asset?.facingOffset]);
  const [hovered, setHovered] = useState(false);
  useCursor(hovered);
  const graph = useMemo(() => roads ? buildRoadGraph(roads) : null, [roads]);
  const journey = useRef<{ network: RoadNetwork; current: string; previous: string | null; next: string | null; travelled: number; visits: Map<string, number> } | null>(null);
  const fromPoint = useMemo(() => new Vector3(), []);
  const toPoint = useMemo(() => new Vector3(), []);
  const labelPoint = useMemo(() => new Vector3(), []);
  const route = useMemo(() => {
    const points = path.map((point) => new Vector3(...point));
    const segments = points.map((from, index) => {
      const to = points[(index + 1) % points.length];
      return { from, to, length: from.distanceTo(to) };
    }).filter((segment) => segment.length > 0);
    return { segments, length: segments.reduce((total, segment) => total + segment.length, 0) };
  }, [path]);

  useFrame((_, delta) => {
    if (!root.current) return;
    if (roads && graph) {
      if (journey.current?.network !== roads) {
        journey.current = { network: roads, current: startNode ?? roads.start, previous: null, next: null, travelled: 0, visits: new Map() };
      }
      const walker = journey.current;
      let budget = isWalking ? Math.max(0, movementSpeed) * Math.min(delta, 0.05) : 0;
      // Carry remaining movement across junctions without teleporting.
      for (let step = 0; step < 32; step++) {
        walker.next ??= chooseNextRoad(graph, walker.current, walker.previous, walker.visits);
        if (!walker.next || !roads.nodes[walker.current]) return;
        fromPoint.set(...roads.nodes[walker.current]);
        toPoint.set(...roads.nodes[walker.next]);
        const length = fromPoint.distanceTo(toPoint);
        const movement = Math.min(budget, length - walker.travelled);
        walker.travelled += movement;
        budget -= movement;
        root.current.position.lerpVectors(fromPoint, toPoint, walker.travelled / length);
        const heading = Math.atan2(toPoint.x - fromPoint.x, toPoint.z - fromPoint.z) + (asset?.facingOffset ?? 0);
        const difference = Math.atan2(Math.sin(heading - root.current.rotation.y), Math.cos(heading - root.current.rotation.y));
        if (isWalking && movementSpeed > 0) root.current.rotation.y += difference * (1 - Math.exp(-10 * delta));
        if (walker.travelled < length) break;
        const key = roadKey(walker.current, walker.next);
        walker.visits.set(key, (walker.visits.get(key) ?? 0) + 1);
        walker.previous = walker.current;
        walker.current = walker.next;
        walker.next = null;
        walker.travelled = 0;
        if (budget <= 0) break;
      }
      return;
    }
    if (route.length === 0) return;
    if (isWalking) distance.current = (distance.current + Math.max(0, movementSpeed) * Math.min(delta, 0.05)) % route.length;
    let remaining = distance.current % route.length;
    for (const segment of route.segments) {
      if (remaining <= segment.length) {
        root.current.position.lerpVectors(segment.from, segment.to, remaining / segment.length);
        root.current.rotation.y = Math.atan2(segment.to.x - segment.from.x, segment.to.z - segment.from.z) + (asset?.facingOffset ?? 0);
        break;
      }
      remaining -= segment.length;
    }
  }, -0.75);

  // Runs after the movement callback, and projects the anchor into the DOM
  // overlay. Only screen coordinates are updated per frame, not React state.
  useFrame(({ camera, size }) => {
    const element = labelRefs?.current[id];
    if (!root.current || !element) return;
    root.current.getWorldPosition(labelPoint);
    labelPoint.setY(labelPoint.y + (asset?.labelHeight ?? 0.8));
    labelPoint.project(camera);
    const visible = root.current.visible && Math.abs(labelPoint.x) <= 1 && Math.abs(labelPoint.y) <= 1 && Math.abs(labelPoint.z) <= 1;
    element.style.setProperty("visibility", visible ? "visible" : "hidden");
    if (visible) element.style.setProperty("transform", `translate3d(${(labelPoint.x + 1) * size.width / 2}px,${(1 - labelPoint.y) * size.height / 2}px,0)`);
  });

  return <group
    ref={root}
    visible={roads ? Boolean(roads.nodes[startNode ?? roads.start]) : route.length > 0}
    onClick={(event) => {
      event.stopPropagation();
      // Dragging the camera across Boby must not change his pose.
      if (event.delta > 4) return;
      if (useIslandStore.getState().followedCharacterId === id) {
        if (asset?.motions?.length) cycleMotion(id, asset.motions.length);
        else togglePose(id);
      }
      else followCharacter(id);
    }}
    onPointerOver={(event) => { event.stopPropagation(); setHovered(true); }}
    onPointerOut={() => setHovered(false)}
  >
    {asset?.hitArea && <mesh position={asset.hitArea.position}>
      <boxGeometry args={asset.hitArea.size} />
      <meshBasicMaterial transparent opacity={0} depthWrite={false} colorWrite={false} />
    </mesh>}
    {asset ? <CharacterModel {...asset} animationClip={motion?.clip ?? (staticPose ? undefined : asset.walkClip)} animationTimeScale={asset.animationTimeScale} paused={!isWalking} /> : <group position={[0, 0.3, 0]}>
      <mesh><capsuleGeometry args={[0.13, 0.28, 4, 8]} /><meshStandardMaterial color="#ed8e5c" /></mesh>
      <mesh position={[0, 0.36, 0]}><sphereGeometry args={[0.13, 12, 8]} /><meshStandardMaterial color="#fff3db" /></mesh>
    </group>}
  </group>;
}
