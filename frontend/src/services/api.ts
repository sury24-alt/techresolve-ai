// The only file that talks to the backend.

const TOKEN_KEY = "techresolve-token";

export class ApiError extends Error {
  constructor(
    readonly status: number,
    message: string,
  ) {
    super(message);
  }
}

let onSessionEnd = () => {};

/** Sets what happens when the server rejects the saved login, for example after it expires. */
export function setSessionEndHandler(handler: () => void) {
  onSessionEnd = handler;
}

export const token = {
  get: () => localStorage.getItem(TOKEN_KEY),
  set: (value: string) => localStorage.setItem(TOKEN_KEY, value),
  clear: () => localStorage.removeItem(TOKEN_KEY),
};

async function request<T>(method: string, path: string, body?: BodyInit, json = true): Promise<T> {
  const headers = new Headers();
  const savedToken = token.get();
  if (savedToken) headers.set("Authorization", `Bearer ${savedToken}`);
  if (body && json) headers.set("Content-Type", "application/json");

  let response: Response;
  try {
    response = await fetch(`/api${path}`, { method, headers, body });
  } catch {
    throw new ApiError(0, "Cannot reach the server. Check your connection and try again.");
  }

  if (!response.ok) {
    if (response.status === 401 && savedToken) onSessionEnd();
    throw new ApiError(response.status, await errorMessage(response));
  }
  return (response.status === 204 ? undefined : await response.json()) as T;
}

async function errorMessage(response: Response): Promise<string> {
  const detail: unknown = await response.json().then(
    (body) => body?.detail,
    () => undefined,
  );
  if (typeof detail === "string") return detail;
  // FastAPI describes invalid input as a list with one entry for each wrong field.
  if (Array.isArray(detail) && detail[0]?.msg) return detail[0].msg;
  return "Something went wrong on the server. Try again in a minute.";
}

export const api = {
  get: <T>(path: string) => request<T>("GET", path),
  post: <T>(path: string, body: unknown) => request<T>("POST", path, JSON.stringify(body)),
  put: (path: string, body: unknown) => request<void>("PUT", path, JSON.stringify(body)),
  patch: <T>(path: string, body: unknown) => request<T>("PATCH", path, JSON.stringify(body)),
  /** The login endpoint takes a form, not JSON, because the OAuth2 standard says so. */
  login: (email: string, password: string) =>
    request<{ access_token: string }>(
      "POST",
      "/auth/login",
      new URLSearchParams({ username: email, password }),
      false,
    ),
};

export function messageOf(error: unknown): string {
  return error instanceof ApiError ? error.message : "Something went wrong. Try again.";
}
