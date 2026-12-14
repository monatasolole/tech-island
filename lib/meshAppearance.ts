import { Mesh, MeshStandardMaterial, type Object3D } from "three";

export type MeshAppearanceOverrides = Record<string, { visible?: boolean; color?: string }>;

// Override only an instance. Cached GLB geometry, textures and materials remain
// untouched; cleanup also makes this safe across React Strict Mode remounts.
export function applyMeshAppearance(root: Object3D, overrides: MeshAppearanceOverrides) {
  const restore: (() => void)[] = [];
  root.traverse((object) => {
    if (!(object instanceof Mesh)) return;
    const override = overrides[object.name];
    if (!override) return;
    const originalVisible = object.visible;
    const originalMaterial = object.material;
    if (override.visible !== undefined) object.visible = override.visible;
    const cloned: MeshStandardMaterial[] = [];
    if (override.color) {
      const materials = (Array.isArray(originalMaterial) ? originalMaterial : [originalMaterial]).map((material) => {
        if (!(material instanceof MeshStandardMaterial)) return material;
        const copy = material.clone();
        // Doctor uses one swatch atlas for all parts. Replacing its base-color
        // map on this part gives the requested color instead of tinting a swatch.
        copy.map = null;
        copy.color.set(override.color!);
        cloned.push(copy);
        return copy;
      });
      object.material = Array.isArray(originalMaterial) ? materials : materials[0];
    }
    restore.push(() => {
      object.visible = originalVisible;
      object.material = originalMaterial;
      for (const material of cloned) material.dispose();
    });
  });
  return () => { for (const reset of restore) reset(); };
}
