import { useState } from "react";

import { Disclaimer } from "./components/Disclaimer";
import { HistoryPage } from "./pages/HistoryPage";
import { SubmitPage } from "./pages/SubmitPage";

const TABS = { submit: "New ticket", history: "History" };
type Tab = keyof typeof TABS;

export default function App() {
  const [tab, setTab] = useState<Tab>("submit");
  return (
    <div className="flex min-h-screen flex-col bg-ground text-ink">
      <header className="border-b border-line bg-white">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-4">
          <span className="text-xl font-extrabold">FastDesk</span>
          <nav className="flex gap-6">
            {(Object.keys(TABS) as Tab[]).map((id) => (
              <button
                key={id}
                onClick={() => setTab(id)}
                aria-current={tab === id ? "page" : undefined}
                className="cursor-pointer border-b-4 border-transparent pt-4 pb-3 font-semibold text-quiet hover:text-ink focus-visible:outline-2 focus-visible:outline-ink aria-[current=page]:border-ink aria-[current=page]:text-ink"
              >
                {TABS[id]}
              </button>
            ))}
          </nav>
        </div>
      </header>
      <main className="mx-auto w-full max-w-5xl flex-1 px-4 py-10">
        {tab === "submit" ? <SubmitPage /> : <HistoryPage />}
      </main>
      <footer className="mx-auto w-full max-w-5xl px-4 pb-8">
        <Disclaimer />
      </footer>
    </div>
  );
}
