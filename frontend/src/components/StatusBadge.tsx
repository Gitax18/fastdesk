import type { Status } from "../types/ticket";

const STATUSES: Record<Status, { label: string; style: string }> = {
  open: { label: "Open", style: "bg-ink/10 text-ink" },
  in_progress: { label: "In progress", style: "bg-ink/10 text-quiet" },
  resolved: { label: "Resolved", style: "bg-ink text-white" },
  needs_human: { label: "Needs a person", style: "bg-person/10 text-person" },
};

export function StatusBadge({ status }: { status: Status }) {
  const { label, style } = STATUSES[status];
  return (
    <span className={`rounded px-2 py-0.5 text-sm font-semibold whitespace-nowrap ${style}`}>
      {label}
    </span>
  );
}
