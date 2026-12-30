import { type FormEvent, useState } from "react";

import { errorMessage, signIn } from "../api/client";
import { ErrorMessage } from "./ErrorMessage";

interface Props {
  /** Why the sign-in form is showing, if a session just ended. */
  notice: string | null;
  onSignedIn: () => void;
}

export function StaffLogin({ notice, onSignedIn }: Props) {
  const [password, setPassword] = useState("");
  const [error, setError] = useState(notice);
  const [busy, setBusy] = useState(false);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await signIn(password);
      onSignedIn();
    } catch (e) {
      setError(errorMessage(e));
      setPassword("");
      setBusy(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="mx-auto max-w-sm space-y-6">
      <div>
        <h1 className="text-3xl font-medium">Staff sign in</h1>
        <p className="mt-2 text-quiet">For the people who answer tickets.</p>
      </div>
      <label className="block font-medium">
        Password
        <input
          type="password"
          autoComplete="current-password"
          autoFocus
          className="field"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />
      </label>
      {error && <ErrorMessage>{error}</ErrorMessage>}
      <button disabled={!password || busy} className="button-primary">
        {busy ? "Signing in…" : "Sign in"}
      </button>
    </form>
  );
}
