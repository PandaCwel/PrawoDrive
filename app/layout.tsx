import type { Metadata, Viewport } from "next";
import "./globals.css";
import PWARegister from "@/components/pwa-register";

const basePath = process.env.NEXT_PUBLIC_BASE_PATH || "";
export const metadata: Metadata = {
  title: "PrawoDrive — ucz się mądrze, zdaj spokojnie",
  description: "Otwarta platforma do nauki teorii na prawo jazdy. Testy próbne, wyjaśnienia i statystyki także offline.",
  manifest: `${basePath}/manifest.webmanifest`,
  icons: { icon: `${basePath}/icon.svg`, apple: `${basePath}/icon.svg` },
  appleWebApp: { capable: true, statusBarStyle: "default", title: "PrawoDrive" }
};
export const viewport: Viewport = { width: "device-width", initialScale: 1, themeColor: "#0b1020" };
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="pl"><body>{children}<PWARegister /></body></html>;
}
