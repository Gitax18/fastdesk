import type { Department, TicketListItem } from "./types/ticket";

export type Destination = Department | "person";

export const DESTINATIONS: Record<Destination, { name: string; handles: string; color: string }> = {
  it: { name: "IT Support", handles: "Laptops, VPN, email, passwords", color: "bg-it" },
  hr: { name: "Human Resources", handles: "Leave, payslips, benefits", color: "bg-hr" },
  finance: { name: "Finance", handles: "Expenses, invoices, salary", color: "bg-finance" },
  facilities: { name: "Facilities", handles: "Rooms, power, repairs", color: "bg-facilities" },
  person: { name: "A person", handles: "Anything FastDesk can't answer", color: "bg-person" },
};

export const destinationOf = (ticket: TicketListItem): Destination =>
  ticket.status === "needs_human" ? "person" : (ticket.department ?? "person");

export const formatDate = (iso: string) =>
  new Date(iso).toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" });
