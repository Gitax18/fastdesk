import type { Department, Status, TicketCreate, TicketDetail, TicketListItem } from "../types/ticket";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

export class ApiError extends Error {
  constructor(
    message: string,
    readonly status = 0,
  ) {
    super(message);
  }
}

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
    throw new ApiError(
      detail ?? `The API returned an error (${response.status}). Try again.`,
      response.status,
    );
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

// The token stays in this browser tab and is gone when the tab closes.
const TOKEN = "fastdesk-staff-token";
export const isSignedIn = () => sessionStorage.getItem(TOKEN) !== null;

async function staffRequest<T>(path: string, body?: unknown): Promise<T> {
  try {
    return await request<T>(`/staff${path}`, {
      method: body ? "POST" : "GET",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${sessionStorage.getItem(TOKEN)}`,
      },
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch (error) {
    if (error instanceof ApiError && error.status === 401) sessionStorage.removeItem(TOKEN);
    throw error;
  }
}

export async function signIn(password: string) {
  const { token } = await staffRequest<{ token: string }>("/login", { password });
  sessionStorage.setItem(TOKEN, token);
}

export async function signOut() {
  await staffRequest("/logout", {}).catch(() => null); // sign out here even if the API is down
  sessionStorage.removeItem(TOKEN);
}

export function listStaffTickets(status: Status | "", department: Department | "") {
  const query = new URLSearchParams();
  if (status) query.set("status", status);
  if (department) query.set("department", department);
  return staffRequest<TicketListItem[]>(`/tickets?${query}`);
}

export const replyToTicket = (id: number, reply: string) =>
  staffRequest<TicketDetail>(`/tickets/${id}/reply`, { reply });

export const errorMessage = (error: unknown) =>
  error instanceof ApiError ? error.message : "Something went wrong. Try again.";
