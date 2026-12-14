import { create } from "zustand";
import type { BuildingCategoryFilter } from "@/types/building";
import { defaultDoctorAppearance, type DoctorAppearance } from "../config/doctorAppearance";

type IslandState = {
  isWalking: boolean;
  cameraResetKey: number;
  staticPoses: Record<string, boolean>;
  characterMotionIndices: Record<string, number>;
  cycleCharacterMotion: (id: string, count: number) => void;
  setCharacterMotion: (id: string, index: number, count: number) => void;
  doctorAppearance: DoctorAppearance;
  updateDoctorAppearance: (changes: Partial<DoctorAppearance>) => void;
  resetDoctorAppearance: () => void;
  focusedBuildingId: string | null;
  followedCharacterId: string | null;
  characterPov: "front" | "back";
  toggleCharacterPov: () => void;
  followCharacter: (id: string | null) => void;
  focusBuilding: (id: string | null) => void;
  selectedBuildingCategory: BuildingCategoryFilter;
  selectBuildingCategory: (category: BuildingCategoryFilter) => void;
  togglePose: (id: string) => void;
  toggleWalking: () => void;
  resetCamera: () => void;
};

export const useIslandStore = create<IslandState>((set) => ({
  isWalking: true,
  cameraResetKey: 0,
  staticPoses: {},
  characterMotionIndices: {},
  doctorAppearance: { ...defaultDoctorAppearance },
  updateDoctorAppearance: (changes) => set((state) => ({ doctorAppearance: { ...state.doctorAppearance, ...changes } })),
  resetDoctorAppearance: () => set({ doctorAppearance: { ...defaultDoctorAppearance } }),
  setCharacterMotion: (id, index, count) => set((state) => Number.isInteger(index) && index >= 0 && index < count ? {
    characterMotionIndices: { ...state.characterMotionIndices, [id]: index },
  } : {}),
  cycleCharacterMotion: (id, count) => set((state) => count > 0 ? {
    characterMotionIndices: { ...state.characterMotionIndices, [id]: ((state.characterMotionIndices[id] ?? 0) + 1) % count },
  } : {}),
  focusedBuildingId: null,
  followedCharacterId: null,
  characterPov: "front",
  toggleCharacterPov: () => set((state) => state.followedCharacterId ? { characterPov: state.characterPov === "front" ? "back" : "front" } : {}),
  followCharacter: (id) => set({ followedCharacterId: id, focusedBuildingId: null, characterPov: "front" }),
  focusBuilding: (id) => set({ focusedBuildingId: id, followedCharacterId: null }),
  selectedBuildingCategory: "all",
  selectBuildingCategory: (category) => set({ selectedBuildingCategory: category }),
  togglePose: (id) => set((state) => ({ staticPoses: { ...state.staticPoses, [id]: !state.staticPoses[id] } })),
  toggleWalking: () => set((state) => ({ isWalking: !state.isWalking })),
  resetCamera: () => set((state) => ({ cameraResetKey: state.cameraResetKey + 1 })),
}));
