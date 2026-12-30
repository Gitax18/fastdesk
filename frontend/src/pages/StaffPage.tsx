import { useCallback, useEffect, useState } from "react";

import { errorMessage, isSignedIn, listStaffTickets, signOut } from "../api/client";
import { ErrorMessage } from "../components/ErrorMessage";
import { StaffLogin } from "../components/StaffLogin";
import { StaffTicket } from "../components/StaffTicket";
import { DESTINATIONS, formatDate } from "../destinations";
import type { Department, Status, TicketListItem } from "../types/ticket";

const REFRESH_MS = 15_000;
const VIEWS: { status: Status | ""; label: string; empty: string }[] = [
  { status: "needs_human", label: "Waiting", empty: "No tickets are waiting for a person." },
  { status: "resolved", label: "Resolved", empty: "No resolved tickets here yet." },
  { status: "", label: "All", empty: "No tickets here yet." },
];
const DEPARTMENTS: Department[] = ["it", "hr", "finance", "facilities"];

export function StaffPage({ ticketId }: { ticketId: number | null }) {
  const [signedIn, setSignedIn] = useState(isSignedIn);
  const [notice, setNotice] = useState<string | null>(null);

  if (!signedIn) {
    return (
      <StaffLogin
        notice={notice}
        onSignedIn={() => {
          setNotice(null);
          setSignedIn(true);
        }}
      />
    );
  }
  return (
    <Dashboard
      ticketId={ticketId}
      onSignedOut={(message) => {
        setNotice(message);
        setSignedIn(false);
      }}
    />
  );
}

interface DashboardProps {
  ticketId: number | null;
  onSignedOut: (message: string | null) => void;
}

function Dashboard({ ticketId, onSignedOut }: DashboardProps) {
  const [view, setView] = useState(VIEWS[0]);
  const [department, setDepartment] = useState<Department | "">("");
  const [tickets, setTickets] = useState<TicketListItem[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [replies, setReplies] = useState(0); // changes after a reply, to reload the list

  const checkSession = useCallback(
    (e: unknown) => {
      if (!isSignedIn()) onSignedOut("Your session ended. Sign in again.");
      else setError(errorMessage(e));
    },
    [onSignedOut],
  );

  useEffect(() => {
    let current = true; // ignore replies for a filter that has changed
    const refresh = () =>
      listStaffTickets(view.status, department)
        .then((loaded) => {
          if (!current) return;
          setTickets(loaded);
          setError(null);
        })
        .catch((e) => current && checkSession(e));
    void refresh();
    const timer = setInterval(refresh, REFRESH_MS);
    return () => {
      current = false;
      clearInterval(timer);
    };
  }, [view, department, replies, checkSession]);

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <h1 className="text-3xl font-medium">Staff desk</h1>
        <button
          onClick={() => signOut().then(() => onSignedOut(null))}
          className="button-secondary"
        >
          Sign out
        </button>
      </div>
      {error && <ErrorMessage>{error}</ErrorMessage>}
      <div className="grid gap-8 lg:grid-cols-[22rem_1fr]">
        <section aria-label="Tickets" className={ticketId ? "hidden lg:block" : ""}>
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex gap-1">
              {VIEWS.map((option) => (
                <button
                  key={option.label}
                  aria-pressed={option === view}
                  onClick={() => setView(option)}
                  className="focus-ring h-10 cursor-pointer rounded-lg px-3 font-medium text-quiet transition-colors hover:text-ink aria-pressed:bg-ink aria-pressed:text-white"
                >
                  {option.label}
                </button>
              ))}
            </div>
            <select
              aria-label="Department"
              value={department}
              onChange={(e) => setDepartment(e.target.value as Department | "")}
              className="focus-ring h-10 rounded-lg border border-quiet bg-white px-2"
            >
              <option value="">All teams</option>
              {DEPARTMENTS.map((id) => (
                <option key={id} value={id}>
                  {DESTINATIONS[id].name}
                </option>
              ))}
            </select>
          </div>
          {tickets?.length === 0 && <p className="mt-6">{view.empty}</p>}
          {tickets && tickets.length > 0 && (
            <ul className="mt-4 overflow-hidden rounded-xl border border-line bg-white">
              {tickets.map((ticket) => (
                <QueueRow key={ticket.id} ticket={ticket} selected={ticket.id === ticketId} />
              ))}
            </ul>
          )}
        </section>
        <section aria-label="Selected ticket" className={ticketId ? "min-w-0" : "hidden lg:block"}>
          {ticketId ? (
            <>
              <a
                href="#/"
                className="focus-ring mb-6 inline-block font-medium underline underline-offset-4 lg:hidden"
              >
                Back to tickets
              </a>
              <StaffTicket
                key={ticketId}
                id={ticketId}
                onReplied={() => setReplies((n) => n + 1)}
                onError={(e) => {
                  if (!isSignedIn()) checkSession(e);
                }}
              />
            </>
          ) : (
            <p className="text-quiet">Choose a ticket to read it and reply.</p>
          )}
        </section>
      </div>
    </div>
  );
}

function QueueRow({ ticket, selected }: { ticket: TicketListItem; selected: boolean }) {
  const department = ticket.department && DESTINATIONS[ticket.department];
  return (
    <li className="border-t border-line first:border-t-0">
      <a
        href={`#/${ticket.id}`}
        aria-current={selected || undefined}
        className="flex outline-none transition-colors hover:bg-ground focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-ink aria-[current=true]:bg-ground"
      >
        <span className={`w-2 shrink-0 ${department ? department.color : "bg-quiet"}`} />
        <span className="min-w-0 flex-1 px-4 py-3">
          <span className="flex items-baseline justify-between gap-3">
            <span className="truncate font-medium">{ticket.title}</span>
            {ticket.priority === "high" && (
              <span className="shrink-0 text-sm font-medium text-person">High priority</span>
            )}
          </span>
          <span className="mt-1 flex justify-between gap-3 text-sm text-quiet">
            <span>{department ? department.name : "Not set"}</span>
            <span className="tabular-nums">{formatDate(ticket.created_at)}</span>
          </span>
        </span>
      </a>
    </li>
  );
}
