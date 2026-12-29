import { useState } from "react";

import { createTicket, errorMessage } from "../api/client";
import { DESTINATIONS, DirectoryBoard } from "../components/DirectoryBoard";
import { ErrorMessage } from "../components/ErrorMessage";
import { TicketForm } from "../components/TicketForm";
import { TicketResult } from "../components/TicketResult";
import type { TicketCreate, TicketDetail } from "../types/ticket";

export function SubmitPage() {
  const [ticket, setTicket] = useState<TicketDetail | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(data: TicketCreate) {
    setLoading(true);
    setError(null);
    setTicket(null);
    try {
      const created = await createTicket(data);
      setTicket(created);
      // Keep the text when a person is needed, so the user can add detail and send it again.
      return created.status !== "needs_human";
    } catch (e) {
      setError(errorMessage(e));
      return false;
    } finally {
      setLoading(false);
    }
  }

  const destination =
    ticket?.status === "needs_human" ? "person" : (ticket?.department ?? undefined);

  return (
    <div className="mx-auto max-w-2xl space-y-8">
      <h1 className="text-3xl font-bold">What do you need help with?</h1>
      <TicketForm loading={loading} onSubmit={handleSubmit} />
      {error && <ErrorMessage>{error}</ErrorMessage>}
      <section className="space-y-4">
        <h2 aria-live="polite" className="text-xl font-bold">
          {ticket && destination
            ? `Ticket ${ticket.id} goes to ${destination === "person" ? "a person" : DESTINATIONS[destination].name}`
            : "Where your ticket can go"}
        </h2>
        <DirectoryBoard chosen={destination} />
        {ticket && <TicketResult ticket={ticket} />}
      </section>
    </div>
  );
}
