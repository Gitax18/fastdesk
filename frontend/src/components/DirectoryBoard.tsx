import { DESTINATIONS } from "../destinations";

/** Lists where tickets can go, like the directory in a lobby. */
export function DirectoryBoard() {
  return (
    <section aria-labelledby="board-heading">
      <h2 id="board-heading" className="text-lg font-medium">
        Where your ticket can go
      </h2>
      <ul className="mt-4 overflow-hidden rounded-xl bg-ink text-white">
        {Object.values(DESTINATIONS).map(({ name, handles, color }) => (
          <li key={name} className="flex">
            <span className={`w-3 shrink-0 ${color}`} />
            <div className="px-4 py-3">
              <p className="text-lg font-medium">{name}</p>
              <p className="text-sm text-white/75">{handles}</p>
            </div>
          </li>
        ))}
      </ul>
    </section>
  );
}
