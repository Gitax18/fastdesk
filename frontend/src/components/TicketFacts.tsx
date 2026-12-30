import type { ReactNode } from "react";

import { DESTINATIONS, formatDate } from "../destinations";
import type { TicketDetail } from "../types/ticket";
import { StatusBadge } from "./StatusBadge";

const capitalize = (text: string) => text.charAt(0).toUpperCase() + text.slice(1);
const categoryName = (id: string) => capitalize(id.replaceAll("_", " ")).replace("Vpn", "VPN");
const SORTED_BY = { jev: "Jev", fallback: "Keyword match" };

export function TicketFacts({ ticket }: { ticket: TicketDetail }) {
  const { department, category, priority, confidence, triage_source: source, sources } = ticket;
  const facts: Record<string, ReactNode> = {
    Status: <StatusBadge status={ticket.status} />,
    Department: department && DESTINATIONS[department].name,
    Category: category && categoryName(category),
    Priority: priority && capitalize(priority),
    Confidence: confidence !== null && `${Math.round(confidence * 100)}%`,
    "Sorted by": source && SORTED_BY[source],
    Sent: formatDate(ticket.created_at),
  };
  return (
    <section
      aria-labelledby="facts-heading"
      className="self-start rounded-xl border border-line bg-white p-6"
    >
      <h2 id="facts-heading" className="text-lg font-medium">
        Details
      </h2>
      <dl className="mt-4 space-y-3">
        {Object.entries(facts).map(([label, value]) => (
          <div key={label} className="flex items-baseline justify-between gap-4">
            <dt className="text-quiet">{label}</dt>
            <dd className="text-right tabular-nums">{value || "Not set"}</dd>
          </div>
        ))}
      </dl>
      {sources.length > 0 && (
        <>
          <h3 className="mt-6 text-quiet">Documents used</h3>
          <ul className="mt-2 space-y-1">
            {sources.map((name) => (
              <li key={name} className="break-words">
                {name}
              </li>
            ))}
          </ul>
        </>
      )}
    </section>
  );
}
