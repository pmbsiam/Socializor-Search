import type { Metadata } from 'next';
import './globals.css';
export const metadata: Metadata = { title: 'Socializor Search', description: 'Explore the web with Socializor Search.' };
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) { return <html lang="en"><body>{children}</body></html>; }
