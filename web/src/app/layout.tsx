import type { Metadata } from "next";
import "./globals.css";
import Link from "next/link";

export const metadata: Metadata = { title: "AgentEval Lab" };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <nav className="border-b px-6 py-3 flex gap-6 text-sm font-medium">
          <Link href="/runs" className="hover:text-blue-600">Runs</Link>
          <Link href="/compare" className="hover:text-blue-600">Compare</Link>
        </nav>
        {children}
      </body>
    </html>
  );
}
