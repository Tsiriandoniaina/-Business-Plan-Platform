import { NavLink, Outlet } from "react-router-dom";
import { useAuthStore } from "../../store/authStore";
import { useLogout } from "../../hooks/useAuth";
import { cn } from "../../lib/utils";
import { ROLE_LABELS } from "../../lib/utils";

interface NavItem {
  to: string;
  label: string;
  end?: boolean;
}

function navForRole(role: string | undefined): NavItem[] {
  if (role === "DIRECTION") {
    return [
      { to: "/", label: "Tableau de bord", end: true },
      { to: "/projects", label: "Dossiers" },
      { to: "/validation-queue", label: "File de validation" },
      { to: "/users", label: "Utilisateurs" },
    ];
  }
  if (role === "CONSULTANT") {
    return [
      { to: "/", label: "Tableau de bord", end: true },
      { to: "/projects", label: "Mes dossiers" },
    ];
  }
  return [
    { to: "/", label: "Tableau de bord", end: true },
    { to: "/projects", label: "Mon dossier" },
  ];
}

export function AppLayout() {
  const user = useAuthStore((s) => s.user);
  const logout = useLogout();
  const items = navForRole(user?.role);

  return (
    <div className="flex min-h-screen bg-slate-50">
      <aside className="hidden w-64 shrink-0 flex-col border-r border-slate-200 bg-white md:flex">
        <div className="flex h-16 items-center gap-2 border-b border-slate-100 px-5">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary-700 text-sm font-bold text-white">
            A
          </div>
          <span className="text-lg font-semibold text-slate-900">ALTIORA</span>
        </div>
        <nav className="flex-1 space-y-1 px-3 py-4">
          {items.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              className={({ isActive }) =>
                cn(
                  "block rounded-lg px-3 py-2 text-sm font-medium transition-colors",
                  isActive
                    ? "bg-primary-50 text-primary-700"
                    : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                )
              }
            >
              {item.label}
            </NavLink>
          ))}
        </nav>
        <div className="border-t border-slate-100 p-4">
          <p className="truncate text-sm font-medium text-slate-800">{user?.full_name}</p>
          <p className="text-xs text-slate-500">{ROLE_LABELS[user?.role || ""] || user?.role}</p>
          <button
            onClick={logout}
            className="mt-3 w-full rounded-lg border border-slate-200 px-3 py-1.5 text-sm text-slate-600 hover:bg-slate-100"
          >
            Se déconnecter
          </button>
        </div>
      </aside>

      <div className="flex min-h-screen flex-1 flex-col">
        <header className="flex h-16 items-center justify-between border-b border-slate-200 bg-white px-4 md:hidden">
          <span className="text-lg font-semibold text-slate-900">ALTIORA</span>
          <button onClick={logout} className="text-sm text-slate-600">
            Déconnexion
          </button>
        </header>
        <main className="flex-1 px-4 py-6 md:px-8 md:py-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
