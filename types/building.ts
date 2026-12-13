// "all" is a menu option, not a category assigned to an individual building.
export type BuildingCategory = "campus" | "public-service" | "store";
export type BuildingCategoryFilter = "all" | BuildingCategory;

export type BuildingDefinition = {
  id: string;
  name: string;
  category: BuildingCategory;
  // World-space anchor above the roof, after the configured map transform.
  position: [number, number, number];
  roofMesh: string;
};
