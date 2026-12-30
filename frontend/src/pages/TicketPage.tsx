import { useEffect, useState } from "react";

import { errorMessage, getTicket } from "../api/client";
import { ErrorMessage } from "../components/ErrorMessage";
import { TicketAnswer } from "../components/TicketAnswer";
import { TicketFacts } from "../components/TicketFacts";
import { DESTINATIONS, destinationOf } from "../destinations";
import type { TicketDetail } from "../types/ticket";

const focusHeading = (heading: HTMLElement | null) => heading?.focus({ preventScroll: true });

interface Props {
  id: number;
  onSendAgain: (ticket: TicketDetail) => void;
}

export function TicketPage({ id, onSendAgain }: Props) {
  const [ticket, setTicket] = useState<TicketDetail | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let current = true; // ignore a reply that arrives after leaving the page
    getTicket(id)
      .then((loaded) => current && setTicket(loaded))
      .catch((e) => current && setError(errorMessage(e)));
    return () => {
      current = false;
    };
  }, [id]);

  if (error) return <ErrorMessage>{error}</ErrorMessage>;
  if (!ticket) return <p className="text-quiet">Loading ticket…</p>;

  const { name, handles, color } = DESTINATIONS[destinationOf(ticket)];
  const needsPerson = ticket.status === "needs_human";
  return (
    <div className="animate-arrive">
      <div className={`rounded-xl px-6 py-8 text-white sm:px-8 sm:py-10 ${color}`}>
        {/* Focus moves here so screen readers announce where the ticket went. */}
        <h1 ref={focusHeading} tabIndex={-1} className="outline-none">
          <span className="block text-lg">Ticket {ticket.id} goes to </span>
          <span className="mt-1 block text-4xl font-semibold sm:text-5xl">{name}</span>
        </h1>
        {!needsPerson && <p className="mt-3">{handles}</p>}
      </div>

      <div className="mt-10 grid gap-10 lg:grid-cols-[1fr_20rem] lg:gap-12">
        <div className="max-w-[65ch] space-y-10">
          <TicketAnswer ticket={ticket} />
          {needsPerson && (
            <button
              onClick={() => onSendAgain(ticket)}
              className="focus-ring h-12 cursor-pointer rounded-lg border border-quiet bg-white px-6 font-medium transition-colors hover:border-ink"
            >
              Edit and send as a new ticket
            </button>
          )}
        </div>
        <TicketFacts ticket={ticket} />
      </div>
    </div>
  );
}
