import { useCallback, useEffect, useState } from "react";

import { errorMessage, listTickets } from "../api/client";
import { ErrorMessage } from "../components/ErrorMessage";
import { TicketTable } from "../components/TicketTable";
import type { TicketListItem } from "../types/ticket";

export function HistoryPage() {
  const [tickets, setTickets] = useState<TicketListItem[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setError(null);
    try {
      setTickets(await listTickets());
    } catch (e) {
      setError(errorMessage(e));
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between gap-4">
        <h1 className="text-3xl font-medium">Ticket history</h1>
        <button
          onClick={load}
          className="button-secondary"
        >
          Refresh
        </button>
      </div>
      {error && <ErrorMessage>{error}</ErrorMessage>}
      {!tickets && !error && <p className="text-quiet">Loading tickets…</p>}
      {tickets?.length === 0 && (
        <p>
          No tickets yet.{" "}
          <a href="#/" className="focus-ring font-medium underline underline-offset-4">
            Send the first one
          </a>
        </p>
      )}
      {tickets && tickets.length > 0 && <TicketTable tickets={tickets} />}
    </div>
  );
}
