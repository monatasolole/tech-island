"use client";

import { useAnimations, useGLTF } from "@react-three/drei";
import { useEffect, useMemo } from "react";
import { SkeletonUtils } from "three-stdlib";
import { LoopRepeat } from "three";
import type { ModelAsset } from "@/types/island";
import { applyMeshAppearance, type MeshAppearanceOverrides } from "@/lib/meshAppearance";

export type ModelProps = ModelAsset & { animationClip?: string; animationTimeScale?: number; paused?: boolean; meshAppearance?: MeshAppearanceOverrides };

export function Model({ url, position, rotation, scale = 1, animationClip, animationTimeScale = 1, paused = false, meshAppearance }: ModelProps) {
  const { scene, animations } = useGLTF(url);
  // Skeleton-aware cloning allows the same GLB to be reused independently.
  const instance = useMemo(() => SkeletonUtils.clone(scene), [scene]);
  const { actions, mixer } = useAnimations(animations, instance);

  useEffect(() => {
    if (meshAppearance) return applyMeshAppearance(instance, meshAppearance);
  }, [instance, meshAppearance]);

  useEffect(() => {
    if (!animationClip) {
      mixer.stopAllAction();
      instance.updateMatrixWorld(true);
      return;
    }
    const action = actions[animationClip];
    if (!action) {
      console.warn(`Animation "${animationClip}" not found in ${url}. Available: ${Object.keys(actions).join(", ")}`);
      return;
    }
    action.reset().setLoop(LoopRepeat, Infinity).play();
    // stop() restores the original property bindings (the exported static
    // pose). paused/timeScale=0 would freeze an arbitrary walking frame.
    return () => { action.stop(); };
  }, [actions, animationClip, instance, mixer, url]);

  useEffect(() => {
    const action = animationClip ? actions[animationClip] : null;
    action?.setEffectiveTimeScale(paused ? 0 : animationTimeScale);
  }, [actions, animationClip, animationTimeScale, paused]);

  return <primitive object={instance} position={position} rotation={rotation} scale={scale} dispose={null} />;
}
