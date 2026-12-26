import { cleanup, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router";
import { App } from "./App";
import { AuthProvider } from "./hooks/useAuth";
import type { Message, Role } from "./types/api";

type Handler = (body: unknown) => { status?: number; body?: unknown };

/** Answers API calls from a table such as { "GET /tickets/1": () => ({ body: ... }) }. */
function fakeApi(routes: Record<string, Handler>) {
  routes = { "GET /live": () => ({ body: {} }), ...routes };
  const calls: { route: string; body: unknown; headers: Headers }[] = [];
  vi.stubGlobal("fetch", async (url: string, init: RequestInit) => {
    const route = `${init.method} ${url.replace(/^\/api/, "")}`;
    const isJson = typeof init.body === "string";
    const body = isJson ? JSON.parse(init.body as string) : init.body;
    calls.push({ route, body, headers: init.headers as Headers });
    const handler = routes[route] ?? routes[route.split("?")[0]!];
    if (!handler) throw new Error(`No fake answer for ${route}`);
    const answer = handler(body);
    return new Response(answer.status === 204 ? null : JSON.stringify(answer.body), {
      status: answer.status ?? 200,
    });
  });
  return calls;
}

function open(path = "/") {
  render(
    <MemoryRouter initialEntries={[path]}>
      <AuthProvider>
        <App />
      </AuthProvider>
    </MemoryRouter>,
  );
}

function loggedInAs(role: Role): Record<string, Handler> {
  localStorage.setItem("techresolve-token", "saved-token");
  return {
    "GET /auth/me": () => ({ body: { id: 1, email: "me@corp.com", role } }),
    "GET /conversations": () => ({ body: [] }),
  };
}

const question: Message = {
  id: 1,
  role: "user",
  content: "slow laptop",
  reply: null,
  helpful: null,
  created_at: "2026-12-26T10:00:00Z",
};
const answer: Message = {
  ...question,
  id: 2,
  role: "assistant",
  content: "Try these steps:\n1. Restart the laptop.",
  reply: {
    outcome: "answer",
    message: "Try these steps:",
    steps: [{ text: "Restart the laptop.", document_id: "KB-HRD-001" }],
    sources: [{ document_id: "KB-HRD-001", title: "Laptop is running slowly" }],
  },
};
const ticket = {
  id: 7,
  conversation_id: 5,
  status: "open",
  team: "Hardware",
  priority: "medium",
  summary: "The laptop is slow",
  reason: "The steps did not help",
  created_by: { id: 2, email: "ana@corp.com", role: "employee" },
  assigned_to: null,
  created_at: "2026-12-26T10:00:00Z",
  updated_at: "2026-12-26T10:00:00Z",
  conversation: { id: 5, title: "slow laptop", messages: [question, answer] },
  events: [
    { actor: null, action: "created", changes: {}, note: null, created_at: "2026-12-26T10:00:00Z" },
  ],
};

beforeAll(() => {
  // jsdom does not have these browser features. New browsers return a promise when scrolling.
  Element.prototype.scrollIntoView = () => Promise.resolve() as unknown as void;
  HTMLDialogElement.prototype.showModal ??= function (this: HTMLDialogElement) {
    this.open = true;
  };
});

afterEach(() => {
  cleanup();
  localStorage.clear();
  vi.unstubAllGlobals();
});

test("logs in and sends the token with later requests", async () => {
  const routes = { ...loggedInAs("employee") };
  localStorage.clear();
  const calls = fakeApi({
    ...routes,
    "POST /auth/login": () => ({ body: { access_token: "new-token" } }),
  });
  open();

  await userEvent.type(screen.getByLabelText("Work email"), "me@corp.com");
  await userEvent.type(screen.getByLabelText("Password"), "correct horse battery");
  await userEvent.click(screen.getByRole("button", { name: "Log in" }));

  await screen.findByRole("heading", { name: "What is not working?" });
  const me = calls.find((call) => call.route === "GET /auth/me");
  expect(me?.headers.get("Authorization")).toBe("Bearer new-token");
});

test("shows why a login failed", async () => {
  fakeApi({
    "POST /auth/login": () => ({ status: 401, body: { detail: "Wrong email or password" } }),
  });
  open();

  await userEvent.type(screen.getByLabelText("Work email"), "me@corp.com");
  await userEvent.type(screen.getByLabelText("Password"), "wrong");
  await userEvent.click(screen.getByRole("button", { name: "Log in" }));

  expect((await screen.findByRole("alert")).textContent).toBe("Wrong email or password");
});

test("returns to the login page when the session has expired", async () => {
  localStorage.setItem("techresolve-token", "old-token");
  fakeApi({ "GET /auth/me": () => ({ status: 401, body: { detail: "Log in again" } }) });
  open("/tickets");

  await screen.findByRole("heading", { name: "Log in" });
  expect(localStorage.getItem("techresolve-token")).toBeNull();
});

test("a new question opens a conversation with steps, sources and the ticket", async () => {
  const calls = fakeApi({
    ...loggedInAs("employee"),
    "POST /chat": () => ({ body: { conversation_id: 5, message_id: 2, ticket_id: 7 } }),
    "GET /conversations/5": () => ({
      body: { id: 5, title: "slow laptop", messages: [question, answer], open_ticket_id: 7 },
    }),
    "GET /documents/KB-HRD-001": () => ({
      body: {
        id: "KB-HRD-001",
        title: "Laptop is running slowly",
        category: "hardware",
        sections: [{ heading: "Symptoms", content: "- The fan is loud." }],
      },
    }),
    "PUT /messages/2/feedback": () => ({ status: 204 }),
  });
  open();

  await userEvent.type(await screen.findByLabelText("Your message"), "slow laptop{Enter}");

  await screen.findByRole("checkbox", { name: /Restart the laptop/ });
  expect(calls.find((call) => call.route === "POST /chat")?.body).toEqual({
    message: "slow laptop",
    conversation_id: null,
  });
  expect(screen.getByRole("link", { name: "Follow ticket 7" }).getAttribute("href")).toBe(
    "/tickets/7",
  );

  await userEvent.click(screen.getByRole("button", { name: "Laptop is running slowly" }));
  await screen.findByText("The fan is loud.");

  await userEvent.click(screen.getByRole("button", { name: "No", hidden: true }));
  await waitFor(() =>
    expect(calls.find((call) => call.route.startsWith("PUT"))?.body).toEqual({ helpful: false }),
  );
});

test("keeps the typed text when the AI is unavailable", async () => {
  fakeApi({
    ...loggedInAs("employee"),
    "POST /chat": () => ({ status: 503, body: { detail: "The AI service is unavailable." } }),
  });
  open();

  const box = await screen.findByLabelText<HTMLTextAreaElement>("Your message");
  await userEvent.type(box, "slow laptop{Enter}");

  expect((await screen.findByRole("alert")).textContent).toBe("The AI service is unavailable.");
  expect(box.value).toBe("slow laptop");
});

test("support sends only the changed fields", async () => {
  const saved = {
    ...ticket,
    status: "resolved",
    events: [
      ...ticket.events,
      {
        actor: { id: 1, email: "me@corp.com", role: "support" },
        action: "updated",
        changes: { status: ["open", "resolved"], assigned_to_id: [null, 1] },
        note: "Replaced the disk",
        created_at: "2026-12-26T11:00:00Z",
      },
    ],
  };
  const calls = fakeApi({
    ...loggedInAs("support"),
    "GET /tickets/7": () => ({ body: ticket }),
    "PATCH /tickets/7": () => ({ body: saved }),
  });
  open("/tickets/7");

  await userEvent.selectOptions(await screen.findByLabelText("Status"), "resolved");
  await userEvent.type(screen.getByLabelText(/^Note/), "Replaced the disk");
  await userEvent.click(screen.getByRole("button", { name: "Save" }));

  await screen.findByText(/changed status from Open to Resolved, took the ticket/);
  expect(calls.find((call) => call.route.startsWith("PATCH"))?.body).toEqual({
    status: "resolved",
    note: "Replaced the disk",
  });
});

test("employees cannot open the update form or the people page", async () => {
  fakeApi({ ...loggedInAs("employee"), "GET /tickets/7": () => ({ body: ticket }) });
  open("/tickets/7");

  await screen.findByRole("heading", { name: "The laptop is slow" });
  expect(screen.queryByRole("button", { name: "Save" })).toBeNull();
  expect(screen.queryByRole("link", { name: "People" })).toBeNull();
});
