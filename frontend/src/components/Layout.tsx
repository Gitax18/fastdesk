import type { ReactNode } from "react";

import { Disclaimer } from "./Disclaimer";

interface Props {
  name: string;
  width: "max-w-5xl" | "max-w-7xl";
  /** Links on the right of the header. */
  nav?: ReactNode;
  children: ReactNode;
}

export function Layout({ name, width, nav, children }: Props) {
  return (
    <div className="flex min-h-screen flex-col bg-ground text-ink">
      <header className="border-b border-line bg-white">
        <div
          className={`mx-auto flex h-14 items-center justify-between px-4 sm:px-6 ${width}`}
        >
          <a href="#/" className="focus-ring text-lg font-semibold">
            {name}
          </a>
          {nav}
        </div>
      </header>
      <main className={`mx-auto w-full flex-1 px-4 py-8 sm:px-6 sm:py-12 ${width}`}>
        {children}
      </main>
      <footer className={`mx-auto w-full px-4 pb-8 sm:px-6 ${width}`}>
        <Disclaimer />
      </footer>
    </div>
  );
}
