import { useState } from "react";
import { ErrorNote } from "../components/ErrorNote";
import { label } from "../components/text";
import { useApi } from "../hooks/useApi";
import { useUser } from "../hooks/useAuth";
import { api, messageOf } from "../services/api";
import { ROLES, type Role, type User } from "../types/api";

const PAGE_SIZE = 50;

/** Lets an admin change roles. */
export function PeoplePage() {
  const me = useUser();
  const [offset, setOffset] = useState(0);
  const {
    data: people,
    error,
    loading,
    reload,
  } = useApi<User[]>(`/users?limit=${PAGE_SIZE}&offset=${offset}`);
  const [saveError, setSaveError] = useState<string>();

  async function changeRole(person: User, role: Role) {
    setSaveError(undefined);
    try {
      await api.patch(`/users/${person.id}/role`, { role });
    } catch (failure) {
      setSaveError(messageOf(failure));
    }
    reload();
  }

  return (
    <div className="h-full overflow-y-auto">
      <div className="mx-auto max-w-3xl space-y-4 px-4 py-6">
        <h1 className="text-xl font-semibold">People</h1>
        <ErrorNote message={error ?? saveError} />
        {loading && <p className="text-slate-600">Loading…</p>}
        {people && (
          <ul className="panel divide-y divide-slate-200">
            {people.map((person) => (
              <li key={person.id} className="flex items-center gap-3 px-4 py-2.5">
                <span className="min-w-0 flex-1 truncate">{person.email}</span>
                {person.id === me.id ? (
                  <span className="text-sm text-slate-600">{label(person.role)} (you)</span>
                ) : (
                  <select
                    aria-label={`Role of ${person.email}`}
                    className="field w-auto"
                    value={person.role}
                    onChange={(event) => void changeRole(person, event.target.value as Role)}
                  >
                    {ROLES.map((role) => (
                      <option key={role} value={role}>
                        {label(role)}
                      </option>
                    ))}
                  </select>
                )}
              </li>
            ))}
          </ul>
        )}
        <div className="flex gap-2">
          {offset > 0 && (
            <button className="button-quiet" onClick={() => setOffset(offset - PAGE_SIZE)}>
              Previous
            </button>
          )}
          {people?.length === PAGE_SIZE && (
            <button className="button-quiet" onClick={() => setOffset(offset + PAGE_SIZE)}>
              Next
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
