import { NavLink, Outlet, useLocation } from "react-router";
import { useAuth, useUser } from "../hooks/useAuth";

function navStyle({ isActive }: { isActive: boolean }) {
  return `rounded px-2 py-1 text-sm font-medium sm:px-3 ${
    isActive ? "bg-teal-950 text-white" : "text-teal-50 hover:bg-teal-900"
  }`;
}

export function Layout() {
  const user = useUser();
  const { logout } = useAuth();
  const isChat = !/^\/(tickets|people)/.test(useLocation().pathname);

  return (
    <div className="flex h-dvh flex-col">
      <header className="flex items-center gap-1 bg-teal-800 px-3 py-2 text-white sm:gap-2 sm:px-6">
        <span className="mr-1 font-semibold sm:mr-4">TechResolve</span>
        <nav className="flex gap-1">
          <NavLink to="/" className={navStyle({ isActive: isChat })}>
            Chat
          </NavLink>
          <NavLink to="/tickets" className={navStyle}>
            Tickets
          </NavLink>
          {user.role === "admin" && (
            <NavLink to="/people" className={navStyle}>
              People
            </NavLink>
          )}
        </nav>
        <span className="ml-auto hidden truncate text-sm text-teal-50 sm:block">{user.email}</span>
        <button
          className="ml-auto shrink-0 rounded px-2 py-1 text-sm text-teal-50 hover:bg-teal-900 sm:ml-2"
          onClick={logout}
        >
          Log out
        </button>
      </header>
      <main className="min-h-0 flex-1">
        <Outlet />
      </main>
    </div>
  );
}
