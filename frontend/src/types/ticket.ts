// Mirrors backend/app/schemas
export type Department = "it" | "hr" | "finance" | "facilities";
export type Priority = "low" | "medium" | "high";
export type Status = "open" | "in_progress" | "resolved" | "needs_human";

export interface TicketCreate {
  title: string;
  description: string;
}

export interface ToolResult {
  tool: string;
  ok: boolean;
  message: string;
}

export interface TicketListItem {
  id: number;
  title: string;
  department: Department | null;
  priority: Priority | null;
  status: Status;
  created_at: string;
}

export interface TicketDetail extends TicketListItem {
  description: string;
  category: string | null;
  confidence: number | null;
  response: string | null;
  staff_reply: string | null;
  triage_source: "jev" | "fallback" | null;
  sources: string[];
  tool_result: ToolResult | null;
  updated_at: string;
}
