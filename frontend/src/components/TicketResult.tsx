import type { ReactNode } from "react";

import type { TicketDetail } from "../types/ticket";
import { DESTINATIONS } from "./DirectoryBoard";
import { StatusBadge } from "./StatusBadge";

const capitalize = (text: string) => text.charAt(0).toUpperCase() + text.slice(1);
const categoryName = (id: string) => capitalize(id.replaceAll("_", " ")).replace("Vpn", "VPN");

function Fact({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div>
      <dt className="text-sm text-quiet">{label}</dt>
      <dd className="font-semibold">{children}</dd>
    </div>
  );
}

export function TicketResult({ ticket }: { ticket: TicketDetail }) {
  const { department, category, priority, confidence, triage_source: source } = ticket;
  return (
    <div className="space-y-5">
      {ticket.response && <p className="text-lg whitespace-pre-wrap">{ticket.response}</p>}
      <dl className="grid grid-cols-2 gap-x-6 gap-y-4 sm:grid-cols-3">
        <Fact label="Status">
          <StatusBadge status={ticket.status} />
        </Fact>
        <Fact label="Department">{department ? DESTINATIONS[department].name : "Not set"}</Fact>
        <Fact label="Category">{category ? categoryName(category) : "Not set"}</Fact>
        <Fact label="Priority">{priority ? capitalize(priority) : "Not set"}</Fact>
        <Fact label="Confidence">
          {confidence === null ? "Not set" : `${Math.round(confidence * 100)}%`}
        </Fact>
        <Fact label="Sorted by">
          {source === "jev" ? "Jev" : source === "fallback" ? "Keyword match" : "Not sorted"}
        </Fact>
      </dl>
    </div>
  );
}
