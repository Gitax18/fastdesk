import type { Department } from "../types/ticket";

export type Destination = Department | "person";

export const DESTINATIONS: Record<Destination, { name: string; handles: string; color: string }> = {
  it: { name: "IT Support", handles: "Laptops, VPN, email, passwords", color: "bg-it" },
  hr: { name: "Human Resources", handles: "Leave, payslips, benefits", color: "bg-hr" },
  finance: { name: "Finance", handles: "Expenses, invoices, salary", color: "bg-finance" },
  facilities: { name: "Facilities", handles: "Rooms, power, repairs", color: "bg-facilities" },
  person: { name: "A person", handles: "Anything FastDesk can't answer", color: "bg-person" },
};

/** Lists where tickets go and lights up the chosen destination. */
export function DirectoryBoard({ chosen }: { chosen?: Destination }) {
  return (
    <ul className="overflow-hidden rounded-md bg-ink text-white">
      {(Object.keys(DESTINATIONS) as Destination[]).map((id) => {
        const { name, handles, color } = DESTINATIONS[id];
        const isChosen = id === chosen;
        return (
          <li
            key={id}
            aria-current={isChosen || undefined}
            className={`flex flex-col justify-between gap-x-6 px-5 sm:flex-row sm:items-baseline transition-all duration-300 motion-reduce:transition-none ${
              isChosen ? `${color} py-5` : "py-2.5"
            } ${chosen && !isChosen ? "text-white/65" : ""}`}
          >
            <span className={isChosen ? "text-2xl font-bold" : "text-lg font-semibold"}>{name}</span>
            <span className="text-sm">{handles}</span>
          </li>
        );
      })}
    </ul>
  );
}
