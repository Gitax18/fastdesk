import { useState } from "react";

import { Layout } from "./components/Layout";
import { HistoryPage } from "./pages/HistoryPage";
import { NewTicketPage } from "./pages/NewTicketPage";
import { TicketPage } from "./pages/TicketPage";
import type { TicketCreate } from "./types/ticket";
import { useHash } from "./useHash";

const EMPTY: TicketCreate = { title: "", description: "" };
const LINKS = [
  { href: "#/", label: "New ticket" },
  { href: "#/tickets", label: "History" },
];

/** The site for people who send tickets. Staff have their own site, StaffApp. */
export default function App() {
  const hash = useHash();
  const [draft, setDraft] = useState(EMPTY);
  const ticketId = hash.match(/^#\/tickets\/(\d+)$/)?.[1];

  function sendAgain(ticket: TicketCreate) {
    setDraft({ title: ticket.title, description: ticket.description });
    location.hash = "#/";
  }

  const nav = (
    <nav className="flex gap-6">
      {LINKS.map(({ href, label }) => (
        <a
          key={href}
          href={href}
          aria-current={hash === href ? "page" : undefined}
          className="focus-ring border-y-4 border-transparent py-3 font-medium text-quiet transition-colors hover:text-ink aria-[current=page]:border-b-ink aria-[current=page]:text-ink"
        >
          {label}
        </a>
      ))}
    </nav>
  );

  return (
    <Layout name="FastDesk" width="max-w-5xl" nav={nav}>
      {ticketId ? (
        <TicketPage key={ticketId} id={Number(ticketId)} onSendAgain={sendAgain} />
      ) : hash === "#/tickets" ? (
        <HistoryPage />
      ) : (
        <NewTicketPage
          draft={draft}
          onChange={setDraft}
          onSent={(id) => {
            setDraft(EMPTY);
            location.hash = `#/tickets/${id}`;
          }}
        />
      )}
    </Layout>
  );
}
