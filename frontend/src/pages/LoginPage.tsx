import { useState, type FormEvent } from "react";
import { ErrorNote } from "../components/ErrorNote";
import { SlowServerNote } from "../components/SlowServerNote";
import { useAuth } from "../hooks/useAuth";
import { useApi } from "../hooks/useApi";
import { messageOf } from "../services/api";

export function LoginPage() {
  const { login, register } = useAuth();
  // Wakes a sleeping server while the person is still typing.
  const { loading: isStarting } = useApi("/live");
  const [isNew, setIsNew] = useState(false);
  const [error, setError] = useState<string>();
  const [busy, setBusy] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    setBusy(true);
    setError(undefined);
    try {
      await (isNew ? register : login)(String(form.get("email")), String(form.get("password")));
    } catch (failure) {
      setError(messageOf(failure));
      setBusy(false);
    }
  }

  return (
    <main className="mx-auto flex min-h-dvh max-w-sm flex-col justify-center px-4 py-8">
      <h1 className="text-2xl font-semibold text-teal-900">TechResolve</h1>
      <p className="mt-1 text-slate-700">
        Tell us what is not working. You get steps from the company's IT documents, or a support
        engineer takes over.
      </p>
      <form onSubmit={submit} className="panel mt-6 space-y-4 p-5">
        <h2 className="font-semibold">{isNew ? "Create an account" : "Log in"}</h2>
        <label className="block text-sm font-medium">
          Work email
          <input name="email" type="email" required autoComplete="email" className="field mt-1" />
        </label>
        <label className="block text-sm font-medium">
          Password
          <input
            name="password"
            type="password"
            required
            minLength={isNew ? 12 : undefined}
            maxLength={128}
            autoComplete={isNew ? "new-password" : "current-password"}
            className="field mt-1"
          />
          {isNew && (
            <span className="mt-1 block font-normal text-slate-600">At least 12 characters</span>
          )}
        </label>
        <ErrorNote message={error} />
        {isStarting && <SlowServerNote />}
        <button className="button w-full" disabled={busy}>
          {isNew ? "Create account" : "Log in"}
        </button>
      </form>
      <p className="mt-4 text-center text-sm text-slate-700">
        {isNew ? "Already have an account?" : "New here?"}{" "}
        <button
          className="link"
          onClick={() => {
            setIsNew(!isNew);
            setError(undefined);
          }}
        >
          {isNew ? "Log in" : "Create an account"}
        </button>
      </p>
    </main>
  );
}
