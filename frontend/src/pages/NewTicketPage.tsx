import { type FormEvent, useState } from "react";

import { createTicket, errorMessage } from "../api/client";
import { DirectoryBoard } from "../components/DirectoryBoard";
import { ErrorMessage } from "../components/ErrorMessage";
import type { TicketCreate } from "../types/ticket";

interface Props {
  draft: TicketCreate;
  onChange: (draft: TicketCreate) => void;
  onSent: (id: number) => void;
}

export function NewTicketPage({ draft, onChange, onSent }: Props) {
  const [error, setError] = useState<string | null>(null);
  const [sending, setSending] = useState(false);
  const { title, description } = draft;
  const valid = title.trim().length >= 3 && description.trim().length >= 10;

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setSending(true);
    setError(null);
    try {
      onSent((await createTicket(draft)).id);
    } catch (e) {
      setError(errorMessage(e));
      setSending(false);
    }
  }

  return (
    <div className="grid gap-12 lg:grid-cols-[1fr_22rem] lg:gap-16">
      <div>
        <h1 className="text-3xl font-medium">What do you need help with?</h1>
        <form onSubmit={handleSubmit} className="mt-8 space-y-6">
          <label className="block font-medium">
            Title
            <input
              className="field"
              value={title}
              onChange={(e) => onChange({ ...draft, title: e.target.value })}
              maxLength={200}
              disabled={sending}
            />
          </label>
          <div>
            <label className="block font-medium">
              What problem are you facing?
              <textarea
                className="field"
                rows={7}
                value={description}
                onChange={(e) => onChange({ ...draft, description: e.target.value })}
                maxLength={4000}
                disabled={sending}
                aria-describedby="description-hint"
              />
            </label>
            <p id="description-hint" className="mt-2 text-sm text-quiet">
              Write at least 10 characters. Leave out passwords and personal details.
            </p>
          </div>
          {error && <ErrorMessage>{error}</ErrorMessage>}
          <button
            disabled={!valid || sending}
            className="button-primary"
          >
            {sending ? "Finding the right team…" : "Send ticket"}
          </button>
        </form>
      </div>
      <DirectoryBoard />
    </div>
  );
}
