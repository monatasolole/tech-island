import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Tech Island",
  description: "An interactive 3D island to explore.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en" className="scheme-light"><body className="m-0 bg-[#c6e6e9] text-[#173d39] [font-family:Arial,Helvetica,sans-serif]">{children}</body></html>;
}
