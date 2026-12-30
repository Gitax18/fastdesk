import { DESTINATIONS, formatDate } from "../destinations";
import type { TicketListItem } from "../types/ticket";
import { StatusBadge } from "./StatusBadge";

const HEADINGS = ["Ticket", "Title", "Department", "Priority", "Status", "Sent"];

export function TicketTable({ tickets }: { tickets: TicketListItem[] }) {
  return (
    <div className="overflow-x-auto rounded-xl border border-line bg-white">
      <table className="w-full text-left">
        <thead className="text-sm text-quiet">
          <tr>
            {HEADINGS.map((heading) => (
              <th key={heading} scope="col" className="px-4 py-3 font-medium">
                {heading}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {tickets.map((ticket) => {
            const department = ticket.department && DESTINATIONS[ticket.department];
            return (
              // The link covers the whole row, so a click anywhere opens the ticket.
              <tr
                key={ticket.id}
                className="relative border-t border-line transition-colors hover:bg-ground"
              >
                <td className="px-4 py-3 text-quiet tabular-nums">{ticket.id}</td>
                <td className="min-w-48 px-4 py-3">
                  <a
                    href={`#/tickets/${ticket.id}`}
                    className="font-medium outline-none after:absolute after:inset-0 focus-visible:after:outline-2 focus-visible:after:-outline-offset-2 focus-visible:after:outline-ink"
                  >
                    {ticket.title}
                  </a>
                </td>
                <td className="px-4 py-3 whitespace-nowrap">
                  {department ? (
                    <span className="flex items-center gap-2">
                      <span className={`size-3 rounded-xs ${department.color}`} />
                      {department.name}
                    </span>
                  ) : (
                    "Not set"
                  )}
                </td>
                <td className="px-4 py-3 capitalize">{ticket.priority ?? "Not set"}</td>
                <td className="px-4 py-3">
                  <StatusBadge status={ticket.status} />
                </td>
                <td className="px-4 py-3 whitespace-nowrap tabular-nums">
                  {formatDate(ticket.created_at)}
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
