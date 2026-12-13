import type { BuildingCategoryFilter } from "@/types/building";

export function BuildingCategoryIcon({ category }: { category: BuildingCategoryFilter }) {
  if (category === "all") return null;
  return <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.7} strokeLinecap="round" strokeLinejoin="round" className="size-5 shrink-0">
    {category === "campus" && <>
      <path d="m2 8 10-5 10 5-10 5L2 8Z" />
      <path d="M6 10v6c3 3 9 3 12 0v-6M22 8v7" />
    </>}
    {category === "public-service" && <>
      <path d="m3 7 9-4 9 4v2H3V7ZM3 21h18M5 18h14M6 9v9M10 9v9M14 9v9M18 9v9" />
    </>}
    {category === "store" && <>
      <path d="M4 10v11h16V10M3 3h18l1 7a3 3 0 0 1-5 2 3 3 0 0 1-5 0 3 3 0 0 1-5 0 3 3 0 0 1-5-2l1-7ZM9 21v-6h6v6M3 7h18" />
    </>}
  </svg>;
}
