import type { BuildingCategoryFilter } from "@/types/building";

export const buildingCategories: readonly {
  id: BuildingCategoryFilter;
  label: string;
}[] = [
  { id: "all", label: "All" },
  { id: "campus", label: "Campus" },
  { id: "public-service", label: "Public Service" },
  { id: "store", label: "Store" },
];
