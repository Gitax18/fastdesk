import { type FormEvent, useEffect, useState } from "react";

import { errorMessage, getTicket, replyToTicket } from "../api/client";
import type { TicketDetail } from "../types/ticket";
import { ErrorMessage } from "./ErrorMessage";
import { TicketAnswer } from "./TicketAnswer";
import { TicketFacts } from "./TicketFacts";

interface Props {
  id: number;
  onReplied: () => void;
  /** Called with the error, so the page can ask for the password again. */
  onError: (error: unknown) => void;
}

export function StaffTicket({ id, onReplied, onError }: Props) {
  const [ticket, setTicket] = useState<TicketDetail | null>(null);
  const [reply, setReply] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [sending, setSending] = useState(false);

  useEffect(() => {
    let current = true;
    getTicket(id)
      .then((loaded) => {
        if (!current) return;
        setTicket(loaded);
        setReply(loaded.staff_reply ?? "");
      })
      .catch((e) => current && setError(errorMessage(e)));
    return () => {
      current = false;
    };
  }, [id]);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setSending(true);
    setError(null);
    try {
      setTicket(await replyToTicket(id, reply));
      onReplied();
    } catch (e) {
      setError(errorMessage(e));
      onError(e);
    } finally {
      setSending(false);
    }
  }

  if (!ticket) return error ? <ErrorMessage>{error}</ErrorMessage> : <p>Loading ticket…</p>;

  const unchanged = reply.trim() === (ticket.staff_reply ?? "");
  return (
    <div className="grid gap-8 xl:grid-cols-[1fr_20rem]">
      <div className="max-w-[65ch] min-w-0 space-y-8">
        <TicketAnswer ticket={ticket} />
        <form onSubmit={handleSubmit} className="space-y-4">
          <label className="block text-lg font-medium">
            {ticket.staff_reply ? "Change your reply" : "Your reply"}
            <textarea
              className="field text-base"
              rows={6}
              maxLength={4000}
              value={reply}
              onChange={(e) => setReply(e.target.value)}
              disabled={sending}
            />
          </label>
          {error && <ErrorMessage>{error}</ErrorMessage>}
          <div className="flex flex-wrap items-center gap-4">
            <button
              disabled={reply.trim().length < 2 || unchanged || sending}
              className="button-primary"
            >
              {sending ? "Sending…" : ticket.staff_reply ? "Update reply" : "Send and resolve"}
            </button>
            <p role="status" className="text-quiet">
              {ticket.staff_reply && unchanged && "Reply sent. It is on the ticket’s page."}
            </p>
          </div>
        </form>
      </div>
      <TicketFacts ticket={ticket} />
    </div>
  );
}
