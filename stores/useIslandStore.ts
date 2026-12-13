import { create } from "zustand";

type IslandState = {
  isWalking: boolean;
  cameraResetKey: number;
  staticPoses: Record<string, boolean>;
  togglePose: (id: string) => void;
  toggleWalking: () => void;
  resetCamera: () => void;
};

export const useIslandStore = create<IslandState>((set) => ({
  isWalking: true,
  cameraResetKey: 0,
  staticPoses: {},
  togglePose: (id) => set((state) => ({ staticPoses: { ...state.staticPoses, [id]: !state.staticPoses[id] } })),
  toggleWalking: () => set((state) => ({ isWalking: !state.isWalking })),
  resetCamera: () => set((state) => ({ cameraResetKey: state.cameraResetKey + 1 })),
}));
