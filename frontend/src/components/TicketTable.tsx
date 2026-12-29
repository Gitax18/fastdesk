import { Fragment, type ReactNode } from "react";

import type { TicketListItem } from "../types/ticket";
import { DESTINATIONS } from "./DirectoryBoard";
import { StatusBadge } from "./StatusBadge";

interface Props {
  tickets: TicketListItem[];
  selectedId: number | null;
  onSelect: (id: number) => void;
  /** Shown directly under the selected row. */
  detail: ReactNode;
}

const formatDate = (iso: string) =>
  new Date(iso).toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" });

export function TicketTable({ tickets, selectedId, onSelect, detail }: Props) {
  return (
    <div className="overflow-x-auto rounded-md border border-line bg-white">
      <table className="w-full text-left">
        <thead className="border-b border-line text-sm text-quiet">
          <tr>
            {["ID", "Title", "Department", "Priority", "Status", "Created"].map((heading) => (
              <th key={heading} scope="col" className="px-4 py-2 font-semibold">
                {heading}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {tickets.map((ticket) => {
            const selected = ticket.id === selectedId;
            return (
              <Fragment key={ticket.id}>
                {/* The button makes the row usable from the keyboard; its click reaches the row. */}
                <tr
                  onClick={() => onSelect(ticket.id)}
                  className={`cursor-pointer border-t border-line hover:bg-ground ${selected ? "bg-ground" : ""}`}
                >
                  <td className="px-4 py-3 tabular-nums">{ticket.id}</td>
                  <td className="min-w-48 px-4 py-3">
                    <button
                      aria-expanded={selected}
                      className="cursor-pointer text-left font-semibold underline decoration-line underline-offset-4 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-ink"
                    >
                      {ticket.title}
                    </button>
                  </td>
                  <td className="px-4 py-3 whitespace-nowrap">
                    {ticket.department ? DESTINATIONS[ticket.department].name : "Not set"}
                  </td>
                  <td className="px-4 py-3 capitalize">{ticket.priority ?? "Not set"}</td>
                  <td className="px-4 py-3">
                    <StatusBadge status={ticket.status} />
                  </td>
                  <td className="px-4 py-3 whitespace-nowrap">{formatDate(ticket.created_at)}</td>
                </tr>
                {selected && (
                  <tr>
                    <td colSpan={6} className="border-t border-line px-4 py-5">
                      {detail}
                    </td>
                  </tr>
                )}
              </Fragment>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
