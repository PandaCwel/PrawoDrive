import type { Metadata, Viewport } from "next";
import "./globals.css";
export const metadata: Metadata = { title: "PrawoDrive — ucz się mądrze, zdaj spokojnie", description: "Otwarta platforma do nauki teorii na prawo jazdy. Testy próbne, wyjaśnienia i statystyki." };
export const viewport: Viewport = { width: "device-width", initialScale: 1, themeColor: "#0b1020" };
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) { return <html lang="pl"><body>{children}</body></html>; }