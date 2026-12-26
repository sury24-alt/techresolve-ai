import { Link, useSearchParams } from "react-router";
import { PriorityBadge, StatusBadge } from "../components/Badges";
import { ErrorNote } from "../components/ErrorNote";
import { formatDate, label } from "../components/text";
import { useApi } from "../hooks/useApi";
import { useUser } from "../hooks/useAuth";
import { STATUSES, TEAMS, type TicketSummary } from "../types/api";

const PAGE_SIZE = 25;

export function TicketsPage() {
  const isStaff = useUser().role !== "employee";
  // The filters are in the address, so they survive opening a ticket and going back.
  const [params, setParams] = useSearchParams();
  const status = params.get("status") ?? "";
  const team = params.get("team") ?? "";
  const offset = Math.max(0, Number(params.get("offset")) || 0);

  const query = new URLSearchParams({ limit: String(PAGE_SIZE), offset: String(offset) });
  if (status) query.set("status", status);
  if (team) query.set("team", team);
  const { data: tickets, error, loading } = useApi<TicketSummary[]>(`/tickets?${query}`);

  function change(name: string, value: string) {
    const next = new URLSearchParams(params);
    if (name !== "offset") next.delete("offset");
    if (value) next.set(name, value);
    else next.delete(name);
    setParams(next);
  }

  return (
    <div className="h-full overflow-y-auto">
      <div className="mx-auto max-w-5xl px-4 py-6">
        <div className="flex flex-wrap items-end gap-3">
          <h1 className="mr-auto text-xl font-semibold">
            {isStaff ? "All tickets" : "Your tickets"}
          </h1>
          <label className="text-sm">
            Status
            <select
              className="field mt-1"
              value={status}
              onChange={(event) => change("status", event.target.value)}
            >
              <option value="">All</option>
              {STATUSES.map((value) => (
                <option key={value} value={value}>
                  {label(value)}
                </option>
              ))}
            </select>
          </label>
          {isStaff && (
            <label className="text-sm">
              Team
              <select
                className="field mt-1"
                value={team}
                onChange={(event) => change("team", event.target.value)}
              >
                <option value="">All</option>
                {TEAMS.map((value) => (
                  <option key={value}>{value}</option>
                ))}
              </select>
            </label>
          )}
        </div>

        <div className="mt-4">
          <ErrorNote message={error} />
          {loading && <p className="text-slate-600">Loading…</p>}
          {tickets?.length === 0 && (
            <p className="panel p-6 text-slate-700">
              {status || team || offset
                ? "No tickets match these filters."
                : "No tickets yet. One opens by itself when a chat needs a support engineer."}
            </p>
          )}
          <ul className="space-y-2">
            {tickets?.map((ticket) => (
              <li key={ticket.id}>
                <Link
                  to={`/tickets/${ticket.id}`}
                  className="panel block px-4 py-3 hover:border-teal-700"
                >
                  <div className="flex flex-wrap items-center gap-2">
                    <PriorityBadge priority={ticket.priority} />
                    <StatusBadge status={ticket.status} />
                    <span className="text-sm text-slate-600">
                      #{ticket.id}, {ticket.team}
                    </span>
                  </div>
                  <p className="mt-1.5 font-medium break-words">{ticket.summary}</p>
                  <p className="mt-0.5 text-sm break-words text-slate-600">
                    {isStaff && `${ticket.created_by.email}, `}
                    {formatDate(ticket.created_at)}
                    {ticket.assigned_to
                      ? `. Assigned to ${ticket.assigned_to.email}`
                      : ". Not assigned"}
                  </p>
                </Link>
              </li>
            ))}
          </ul>
          <div className="mt-4 flex gap-2">
            {offset > 0 && (
              <button
                className="button-quiet"
                onClick={() => change("offset", String(Math.max(0, offset - PAGE_SIZE) || ""))}
              >
                Newer
              </button>
            )}
            {tickets?.length === PAGE_SIZE && (
              <button
                className="button-quiet"
                onClick={() => change("offset", String(offset + PAGE_SIZE))}
              >
                Older
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
