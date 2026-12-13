"use client";

import { Model } from "@/components/three/Model";
import type { ModelAsset, Vector3Tuple } from "@/types/island";
import { Line } from "@react-three/drei";

export function IslandMap({ asset, path }: { asset: ModelAsset | null; path: Vector3Tuple[] }) {
  if (asset) return <Model {...asset} />;
  return <group>
    <mesh position={[0, -0.3, 0]}><boxGeometry args={[12, 0.6, 10]} /><meshStandardMaterial color="#92bca0" roughness={1} /></mesh>
    <mesh position={[0, 0.012, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[11.7, 9.7]} /><meshStandardMaterial color="#c7dcc0" /></mesh>
    {path.length > 1 && <Line points={[...path, path[0]]} color="#778b87" lineWidth={16} />}
  </group>;
}
