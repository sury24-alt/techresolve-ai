import { createContext, use, useCallback, useEffect, useState, type ReactNode } from "react";
import { SlowServerNote } from "../components/SlowServerNote";
import { ApiError, api, setSessionEndHandler, token } from "../services/api";
import type { User } from "../types/api";

interface Auth {
  user: User | null;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<Auth | null>(null);

export function useAuth(): Auth {
  const auth = use(AuthContext);
  if (!auth) throw new Error("useAuth needs an AuthProvider above it");
  return auth;
}

/** For pages that only open after login. */
export function useUser(): User {
  const { user } = useAuth();
  if (!user) throw new Error("useUser needs a logged-in user");
  return user;
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [state, setState] = useState<"checking" | "ready" | "unreachable">(
    token.get() ? "checking" : "ready",
  );

  const logout = useCallback(() => {
    token.clear();
    setUser(null);
  }, []);

  useEffect(() => setSessionEndHandler(logout), [logout]);

  // Continue the earlier session after a page reload.
  useEffect(() => {
    if (state !== "checking") return;
    api.get<User>("/auth/me").then(
      (me) => {
        setUser(me);
        setState("ready");
      },
      (error) =>
        setState(error instanceof ApiError && error.status === 401 ? "ready" : "unreachable"),
    );
  }, [state]);

  async function login(email: string, password: string) {
    token.set((await api.login(email, password)).access_token);
    setUser(await api.get<User>("/auth/me"));
  }

  async function register(email: string, password: string) {
    await api.post("/auth/register", { email, password });
    await login(email, password);
  }

  if (state === "checking") {
    return (
      <div className="p-8 text-center text-slate-600">
        <p>Loading…</p>
        <SlowServerNote />
      </div>
    );
  }
  if (state === "unreachable") {
    return (
      <div className="p-8 text-center">
        <p>Cannot reach the server.</p>
        <button className="button mt-4" onClick={() => setState("checking")}>
          Try again
        </button>
      </div>
    );
  }
  return <AuthContext value={{ user, login, register, logout }}>{children}</AuthContext>;
}
