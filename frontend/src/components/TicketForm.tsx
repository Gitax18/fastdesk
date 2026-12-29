import { type FormEvent, useState } from "react";

import type { TicketCreate } from "../types/ticket";

interface Props {
  loading: boolean;
  /** Resolves to true when the form should be cleared. */
  onSubmit: (ticket: TicketCreate) => Promise<boolean>;
}

const FIELD =
  "mt-1 block w-full rounded-md border border-quiet bg-white px-3 py-2 focus:outline-2 focus:outline-offset-1 focus:outline-ink";

export function TicketForm({ loading, onSubmit }: Props) {
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const valid = title.trim().length >= 3 && description.trim().length >= 10;

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    if (await onSubmit({ title, description })) {
      setTitle("");
      setDescription("");
    }
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <label className="block font-semibold">
        Title
        <input
          className={`${FIELD} font-normal`}
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          maxLength={200}
          disabled={loading}
        />
      </label>
      <label className="block font-semibold">
        What is happening?
        <textarea
          className={`${FIELD} font-normal`}
          rows={4}
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          maxLength={4000}
          disabled={loading}
          aria-describedby="description-hint"
        />
      </label>
      <p id="description-hint" className="text-sm text-quiet">
        Write at least 10 characters. Leave out passwords and personal details.
      </p>
      <button
        disabled={!valid || loading}
        className="cursor-pointer rounded-md bg-ink px-5 py-2.5 font-semibold text-white hover:bg-ink/85 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ink disabled:cursor-not-allowed disabled:bg-quiet"
      >
        {loading ? "Analyzing…" : "Send ticket"}
      </button>
    </form>
  );
}
