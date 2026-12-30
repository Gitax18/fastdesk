import type { TicketDetail, ToolResult } from "../types/ticket";

const TOOL_NAMES: Record<string, string> = {
  check_demo_service_status: "service check",
  get_demo_leave_balance: "leave balance",
  get_demo_reimbursement_status: "claim status",
  create_demo_maintenance_request: "repair request",
};

/** The user's problem, then every answer to it. A person's reply comes first. */
export function TicketAnswer({ ticket }: { ticket: TicketDetail }) {
  const { title, description, response, staff_reply: staffReply, tool_result: tool } = ticket;
  const automatic = staffReply || ticket.status === "needs_human";
  return (
    <>
      <section>
        <h2 className="text-2xl font-medium break-words">{title}</h2>
        <p className="mt-2 break-words whitespace-pre-wrap text-quiet">{description}</p>
      </section>
      {staffReply && <Answer heading="Reply from a person" text={staffReply} />}
      {response && (
        <Answer heading={automatic ? "Automatic reply" : "Suggested answer"} text={response} />
      )}
      {tool && <Simulated result={tool} />}
    </>
  );
}

function Answer({ heading, text }: { heading: string; text: string }) {
  return (
    <section>
      <h2 className="text-lg font-medium">{heading}</h2>
      <p className="mt-2 leading-7 break-words whitespace-pre-wrap">{text}</p>
    </section>
  );
}

function Simulated({ result }: { result: ToolResult }) {
  return (
    <section className="rounded-xl border border-dashed border-quiet p-4">
      <h2 className="font-medium">Simulated {TOOL_NAMES[result.tool] ?? "result"}</h2>
      <p className="mt-1 text-quiet">{result.message.replace("[DEMO] ", "")}</p>
    </section>
  );
}
