"use client";

import { Component, Suspense, useCallback, useEffect, useState, type ReactNode } from "react";
import { Canvas } from "@react-three/fiber";
import { cameraConfig } from "@/config/island";
import { LoadingMessage } from "@/components/ui/LoadingMessage";

class SceneErrorBoundary extends Component<{ children: ReactNode }, { failed: boolean }> {
  state = { failed: false };
  static getDerivedStateFromError() { return { failed: true }; }
  render() {
    if (this.state.failed) return <LoadingMessage role="alert">Unable to load the island. Check the asset paths and reload.</LoadingMessage>;
    return this.props.children;
  }
}

// Notify the DOM root after the suspended scene has committed. No nested DOM
// roots or Html portals are mounted/unmounted by the R3F reconciler.
function SceneReady({ onReady }: { onReady: () => void }) {
  useEffect(() => {
    let cancelled = false;
    queueMicrotask(() => { if (!cancelled) onReady(); });
    return () => { cancelled = true; };
  }, [onReady]);
  return null;
}

export function SceneCanvas({ children }: { children: ReactNode }) {
  const [ready, setReady] = useState(false);
  const onReady = useCallback(() => setReady(true), []);

  return <SceneErrorBoundary><div className="relative h-full w-full">
    <Canvas orthographic dpr={[1, 1.75]} camera={{ position: cameraConfig.position, zoom: cameraConfig.zoom, near: 0.1, far: 200 }} fallback={<LoadingMessage>This experience requires WebGL.</LoadingMessage>}>
    <color attach="background" args={["#c6e6e9"]} />
    <ambientLight intensity={1.4} />
    <directionalLight position={[8, 14, 6]} intensity={2.5} />
    <Suspense fallback={null}>
      {children}
      <SceneReady onReady={onReady} />
    </Suspense>
    </Canvas>
    {!ready && <div className="pointer-events-none absolute inset-0 grid place-items-center" role="status" aria-live="polite"><div className="rounded-xl bg-[#ffffffed] px-5 py-3.5 text-sm leading-[normal] whitespace-nowrap text-[#173d39]">Preparing your island…</div></div>}
  </div></SceneErrorBoundary>;
}
