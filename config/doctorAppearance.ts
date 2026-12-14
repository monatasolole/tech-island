import type { MeshAppearanceOverrides } from "../lib/meshAppearance";

export const hairColors = [
  { value: "original", label: "Original" },
  { value: "espresso", label: "Espresso", color: "#513526" },
  { value: "black", label: "Soft black", color: "#292526" },
  { value: "chestnut", label: "Chestnut", color: "#895337" },
  { value: "blonde", label: "Blonde", color: "#c49b60" },
  { value: "silver", label: "Silver", color: "#b3b5b8" },
] as const;
export const coatColors = [
  { value: "original", label: "Original" },
  { value: "ivory", label: "Ivory", color: "#eee7db" },
  { value: "sea-green", label: "Sea green", color: "#55968d" },
  { value: "navy", label: "Navy", color: "#31485e" },
  { value: "lavender", label: "Lavender", color: "#aaa0c5" },
] as const;
export const shirtColors = [
  { value: "original", label: "Original" },
  { value: "powder-blue", label: "Powder blue", color: "#a6c2d2" },
  { value: "rose", label: "Rose", color: "#b97e87" },
  { value: "cream", label: "Cream", color: "#e7d8b8" },
  { value: "sage", label: "Sage", color: "#93aa8b" },
] as const;

export type DoctorAppearance = {
  hairstyle: "side-part" | "bald";
  hairColor: typeof hairColors[number]["value"];
  coatColor: typeof coatColors[number]["value"];
  shirtColor: typeof shirtColors[number]["value"];
  wearTie: boolean;
  wearStethoscope: boolean;
  wearBadge: boolean;
};

export const defaultDoctorAppearance: DoctorAppearance = {
  hairstyle: "side-part", hairColor: "original", coatColor: "original",
  shirtColor: "original", wearTie: true, wearStethoscope: true, wearBadge: true,
};

// GLTFLoader sanitizes spaces/dots in exported node names. These are the names
// inspected on the loaded Doctor scene, rather than guessed material names.
export const doctorParts = {
  hair: ["Hair_•_side_part"],
  coat: ["Lab_coat_•_open_front", "Lapels_and_welts", "SleeveL", "SleeveR"],
  shirt: ["Shirt_•_powder_blue"],
  tie: ["Tie_•_navy"], stethoscope: ["Stethoscope"], badge: ["ID_•_medical_staff"],
} as const;

export function doctorMeshAppearance(appearance: DoctorAppearance): MeshAppearanceOverrides {
  const color = (options: readonly { value: string; color?: string }[], value: string) => options.find((option) => option.value === value)?.color;
  const overrides: MeshAppearanceOverrides = {};
  for (const name of doctorParts.hair) overrides[name] = { visible: appearance.hairstyle !== "bald", color: color(hairColors, appearance.hairColor) };
  for (const name of doctorParts.coat) overrides[name] = { color: color(coatColors, appearance.coatColor) };
  for (const name of doctorParts.shirt) overrides[name] = { color: color(shirtColors, appearance.shirtColor) };
  for (const name of doctorParts.tie) overrides[name] = { visible: appearance.wearTie };
  for (const name of doctorParts.stethoscope) overrides[name] = { visible: appearance.wearStethoscope };
  for (const name of doctorParts.badge) overrides[name] = { visible: appearance.wearBadge };
  return overrides;
}
