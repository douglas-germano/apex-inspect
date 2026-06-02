import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Apex Inspect",
  description: "Gestão de inspeções técnicas e conformidade normativa"
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="pt-BR" suppressHydrationWarning>
      <body suppressHydrationWarning>{children}</body>
    </html>
  );
}
