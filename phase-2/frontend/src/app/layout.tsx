import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Todo List Manager — Phase II",
  description: "Full-stack multi-user task workspace built with Next.js, FastAPI, and SQLModel",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body>{children}</body>
    </html>
  );
}
