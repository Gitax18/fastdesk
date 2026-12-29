import { useCallback, useEffect, useRef, useState } from "react";

import { errorMessage, getTicket, listTickets } from "../api/client";
import { ErrorMessage } from "../components/ErrorMessage";
import { TicketResult } from "../components/TicketResult";
import { TicketTable } from "../components/TicketTable";
import type { TicketDetail, TicketListItem } from "../types/ticket";

export function HistoryPage() {
  const [tickets, setTickets] = useState<TicketListItem[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [detail, setDetail] = useState<TicketDetail | null>(null);
  const latestId = useRef<number | null>(null);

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

  async function select(id: number) {
    const next = id === selectedId ? null : id;
    latestId.current = next;
    setSelectedId(next);
    setDetail(null);
    setError(null);
    if (next === null) return;
    try {
      const ticket = await getTicket(next);
      if (latestId.current === next) setDetail(ticket); // ignore replies for older clicks
    } catch (e) {
      if (latestId.current === next) {
        setSelectedId(null);
        setError(errorMessage(e));
      }
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between gap-4">
        <h1 className="text-3xl font-bold">Ticket history</h1>
        <button
          onClick={load}
          className="cursor-pointer rounded-md border border-quiet bg-white px-4 py-2 font-semibold hover:border-ink focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ink"
        >
          Refresh
        </button>
      </div>
      {error && <ErrorMessage>{error}</ErrorMessage>}
      {!tickets && !error && <p className="text-quiet">Loading tickets…</p>}
      {tickets?.length === 0 && <p>No tickets yet. Send one from the New ticket tab.</p>}
      {tickets && tickets.length > 0 && (
        <TicketTable
          tickets={tickets}
          selectedId={selectedId}
          onSelect={select}
          detail={
            detail ? (
              <div className="max-w-2xl space-y-5">
                <p className="whitespace-pre-wrap text-quiet">{detail.description}</p>
                <TicketResult ticket={detail} />
              </div>
            ) : (
              "Loading ticket…"
            )
          }
        />
      )}
    </div>
  );
}
