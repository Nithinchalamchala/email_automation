import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-sans",
});

export const metadata: Metadata = {
  title: "HERMES | Gmail-Integrated AI Email Assistant",
  description: "Learn your authentic communication style from sent emails and generate safe, personalized drafts in Gmail automatically.",
  icons: {
    icon: "/favicon.ico",
  }
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className={`${inter.variable} h-full dark`}>
      <body className="min-h-full bg-zinc-950 text-zinc-50 antialiased selection:bg-violet-500/30 selection:text-violet-200">
        {/* Dynamic Glowing Background Orbs */}
        <div className="orb orb-violet" />
        <div className="orb orb-indigo" />
        <div className="orb orb-pink" />
        
        {/* Page Content */}
        <main className="relative z-10 min-h-screen flex flex-col justify-between">
          {children}
        </main>
      </body>
    </html>
  );
}
