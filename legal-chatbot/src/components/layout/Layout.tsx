import React from 'react';
import { Sidebar } from './Sidebar';

export function Layout({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex h-screen w-full bg-slate-50 text-slate-900 overflow-hidden font-sans antialiased">
      <Sidebar className="w-64 flex-shrink-0 z-20" />
      <main className="flex-1 flex flex-col h-full relative overflow-hidden bg-white shadow-[-10px_0_30px_-15px_rgba(0,0,0,0.1)]">
        {children}
      </main>
    </div>
  );
}
