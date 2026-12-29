import type { TicketCreate, TicketDetail, TicketListItem } from "../types/ticket";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

export class ApiError extends Error {}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${API_URL}${path}`, init);
  } catch {
    throw new ApiError(`Can't reach the FastDesk API at ${API_URL}. Check that it is running.`);
  }
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    // FastAPI sends a string for most errors and a list for validation errors.
    const detail = Array.isArray(body?.detail) ? body.detail[0]?.msg : body?.detail;
    throw new ApiError(detail ?? `The API returned an error (${response.status}). Try again.`);
  }
  return response.json();
}

export const createTicket = (ticket: TicketCreate) =>
  request<TicketDetail>("/tickets", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(ticket),
  });

export const listTickets = () => request<TicketListItem[]>("/tickets?limit=50");

export const getTicket = (id: number) => request<TicketDetail>(`/tickets/${id}`);

export const errorMessage = (error: unknown) =>
  error instanceof ApiError ? error.message : "Something went wrong. Try again.";
