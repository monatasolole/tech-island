import type { BuildingDefinition } from "@/types/building";

// Names/categories follow the annotated reference. Roof centers are measured
// from the current GLB; update these anchors if the map transform changes.
export const buildings: readonly BuildingDefinition[] = [
  { id: "pallapa-university", name: "Pallapa University", category: "campus", position: [-1.78, 4.18, -0.07], roofMesh: "Part3986_Part205Mtl_0" },
  { id: "monata-university", name: "Monata University", category: "campus", position: [1.03, 4.18, -0.07], roofMesh: "Part5018_Part205Mtl_0" },
  { id: "adella-university", name: "Adella University", category: "campus", position: [2.65, 1.45, -4.30], roofMesh: "Part1327_Part205Mtl_0" },
  { id: "kantor-imigrasi", name: "Immigration Office", category: "public-service", position: [1.41, 1.45, 2.73], roofMesh: "Part2792_Part205Mtl_0" },
  { id: "kantor-kependudukan", name: "Population Registry Office", category: "public-service", position: [-3.57, 1.45, -6.40], roofMesh: "Part985_Part205Mtl_0" },
  { id: "electronic-store", name: "Electronic Store", category: "store", position: [-3, 0.95, -4.34], roofMesh: "Part5890_Part205Mtl_0" },
  { id: "audio-store", name: "Audio Store", category: "store", position: [-3.67, 0.95, -9.21], roofMesh: "Part7878_Part205Mtl_0" },
  { id: "furniture-store", name: "Furniture Store", category: "store", position: [5.62, 0.85, -9.11], roofMesh: "Part3168_Part205Mtl_0" },
  { id: "shoes-store", name: "Shoes Store", category: "store", position: [5.91, 0.85, 2.47], roofMesh: "Part7807_Part205Mtl_0" },
];
