import { useState } from "react";
import { Link, useParams } from "react-router";
import { PriorityBadge, StatusBadge } from "../components/Badges";
import { ErrorNote } from "../components/ErrorNote";
import { MessageView } from "../components/MessageView";
import { formatDate, label } from "../components/text";
import { useApi } from "../hooks/useApi";
import { useUser } from "../hooks/useAuth";
import { api, messageOf } from "../services/api";
import {
  PRIORITIES,
  STATUSES,
  TEAMS,
  type Priority,
  type Ticket,
  type TicketEvent,
  type TicketStatus,
  type TicketUpdate,
} from "../types/api";

export function TicketPage() {
  const { id } = useParams();
  const user = useUser();
  const { data: ticket, error, loading, setData } = useApi<Ticket>(`/tickets/${id}`);

  if (!ticket) {
    return (
      <div className="p-6">
        {loading && <p className="text-slate-600">Loading…</p>}
        <ErrorNote message={error} />
      </div>
    );
  }

  return (
    <div className="h-full overflow-y-auto">
      <div className="mx-auto max-w-5xl px-4 py-6">
        <Link to="/tickets" className="link text-sm">
          All tickets
        </Link>
        <h1 className="mt-2 text-xl font-semibold break-words">{ticket.summary}</h1>
        <div className="mt-2 flex flex-wrap items-center gap-2 text-sm text-slate-700">
          <PriorityBadge priority={ticket.priority} />
          <StatusBadge status={ticket.status} />
          <span>
            #{ticket.id}, {ticket.team}
          </span>
        </div>

        <div className="mt-5 grid gap-5 lg:grid-cols-[1fr_20rem]">
          <div className="min-w-0 space-y-5 lg:order-2">
            <section className="panel p-4 text-sm">
              <h2 className="font-semibold">Details</h2>
              <dl className="mt-2 space-y-2">
                <Detail name="Why a person is needed" value={ticket.reason} />
                <Detail name="Reported by" value={ticket.created_by.email} />
                <Detail name="Assigned to" value={ticket.assigned_to?.email ?? "Nobody yet"} />
                <Detail name="Opened" value={formatDate(ticket.created_at)} />
              </dl>
              {ticket.created_by.id === user.id && ticket.status !== "resolved" && (
                <Link
                  to={`/conversations/${ticket.conversation_id}`}
                  className="link mt-3 inline-block"
                >
                  Add information in the chat
                </Link>
              )}
            </section>
            {user.role !== "employee" && (
              // The key resets the form to the saved values after each update.
              <UpdateForm key={ticket.events.length} ticket={ticket} onSaved={setData} />
            )}
            <section className="panel p-4 text-sm">
              <h2 className="font-semibold">History</h2>
              <ol className="mt-2 space-y-3">
                {ticket.events.map((event, index) => (
                  <li key={index}>
                    <p className="break-words">
                      <span className="font-medium">{event.actor?.email ?? "AI assistant"}</span>{" "}
                      {describe(event)}
                    </p>
                    {event.note && (
                      <p className="mt-1 rounded bg-slate-100 px-2 py-1 break-words whitespace-pre-wrap">
                        {event.note}
                      </p>
                    )}
                    <p className="text-xs text-slate-600">{formatDate(event.created_at)}</p>
                  </li>
                ))}
              </ol>
            </section>
          </div>
          <section className="min-w-0">
            <h2 className="font-semibold">Conversation with the assistant</h2>
            <div className="mt-3 space-y-4">
              {ticket.conversation.messages.map((message) => (
                <MessageView key={message.id} message={message} />
              ))}
            </div>
          </section>
        </div>
      </div>
    </div>
  );
}

function Detail({ name, value }: { name: string; value: string }) {
  return (
    <div>
      <dt className="text-slate-600">{name}</dt>
      <dd className="break-words">{value}</dd>
    </div>
  );
}

/** Writes a history entry as a phrase, for example "changed status from open to resolved". */
export function describe(event: TicketEvent): string {
  if (event.action === "created") return "opened the ticket";
  const changes = Object.entries(event.changes).map(([field, [from, to]]) => {
    if (field === "assigned_to_id") {
      if (to === null) return "removed the assignee";
      return to === event.actor?.id ? "took the ticket" : "changed the assignee";
    }
    if (field === "summary" || field === "reason") return `updated the ${field}`;
    return `changed ${field} from ${label(String(from))} to ${label(String(to))}`;
  });
  return changes.join(", ") || "added a note";
}

function UpdateForm({ ticket, onSaved }: { ticket: Ticket; onSaved: (ticket: Ticket) => void }) {
  const user = useUser();
  const [status, setStatus] = useState(ticket.status);
  const [team, setTeam] = useState(ticket.team);
  const [priority, setPriority] = useState(ticket.priority);
  const [note, setNote] = useState("");
  const [error, setError] = useState<string>();
  const [busy, setBusy] = useState(false);

  // Send only what this person changed, so that it cannot undo a colleague's change.
  const update: TicketUpdate = {};
  if (status !== ticket.status) update.status = status;
  if (team !== ticket.team) update.team = team;
  if (priority !== ticket.priority) update.priority = priority;
  if (note.trim()) update.note = note.trim();

  async function save(changes: TicketUpdate) {
    setBusy(true);
    setError(undefined);
    try {
      onSaved(await api.patch<Ticket>(`/tickets/${ticket.id}`, changes));
    } catch (failure) {
      setError(messageOf(failure));
    }
    setBusy(false);
  }

  const isMine = ticket.assigned_to?.id === user.id;
  return (
    <form
      className="panel space-y-3 p-4 text-sm"
      onSubmit={(event) => {
        event.preventDefault();
        void save(update);
      }}
    >
      <h2 className="font-semibold">Update</h2>
      <label className="block">
        Status
        <select
          className="field mt-1"
          value={status}
          onChange={(event) => setStatus(event.target.value as TicketStatus)}
        >
          {STATUSES.map((value) => (
            <option key={value} value={value}>
              {label(value)}
            </option>
          ))}
        </select>
      </label>
      <label className="block">
        Team
        <select
          className="field mt-1"
          value={team}
          onChange={(event) => setTeam(event.target.value)}
        >
          {TEAMS.map((value) => (
            <option key={value}>{value}</option>
          ))}
        </select>
      </label>
      <label className="block">
        Priority
        <select
          className="field mt-1"
          value={priority}
          onChange={(event) => setPriority(event.target.value as Priority)}
        >
          {PRIORITIES.map((value) => (
            <option key={value} value={value}>
              {label(value)}
            </option>
          ))}
        </select>
      </label>
      <label className="block">
        Note (the employee can read it)
        <textarea
          className="field mt-1"
          rows={3}
          maxLength={2000}
          value={note}
          onChange={(event) => setNote(event.target.value)}
        />
      </label>
      <ErrorNote message={error} />
      <div className="flex flex-wrap gap-2">
        <button className="button" disabled={busy || Object.keys(update).length === 0}>
          Save
        </button>
        <button
          type="button"
          className="button-quiet"
          disabled={busy}
          onClick={() => void save({ ...update, assigned_to_id: isMine ? null : user.id })}
        >
          {isMine ? "Unassign me" : "Assign to me"}
        </button>
      </div>
    </form>
  );
}
