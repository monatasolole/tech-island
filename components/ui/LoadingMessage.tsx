import type { ReactNode } from "react";

export function LoadingMessage({ children, role = "status" }: { children: ReactNode; role?: "status" | "alert" }) {
  return <div className="grid h-full place-items-center bg-[#c6e6e9] text-[#173d39]" role={role}>{children}</div>;
}
