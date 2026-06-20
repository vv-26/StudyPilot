import { NavLink, useNavigate } from "react-router-dom";
import { GraduationCap, UploadCloud, MessageSquareText, FileQuestion, BarChart3, CalendarDays, LogOut } from "lucide-react";
import { useAuthStore } from "../../stores/useAuthStore";

const NAV_ITEMS = [
  { to: ".", label: "Upload", icon: UploadCloud },
  { to: "chat", label: "Doubt Solving", icon: MessageSquareText },
  { to: "questions", label: "Question Bank", icon: FileQuestion },
  { to: "weightage", label: "Weightage", icon: BarChart3 },
  { to: "plan", label: "Study Plan", icon: CalendarDays },
];

export function Sidebar() {
  const navigate = useNavigate();
  const { user, logout } = useAuthStore();

  function handleLogout() {
    logout();
    navigate("/login", { replace: true });
  }

  return (
    <aside className="flex h-full w-64 flex-col border-r border-slate-200 bg-white">
      <div className="flex items-center gap-2 px-5 py-5">
        <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-brand-600 text-white">
          <GraduationCap size={20} />
        </div>
        <div>
          <p className="font-display text-base font-bold text-slate-900">StudyPilot</p>
          <p className="text-xs text-slate-500">Academic Intelligence</p>
        </div>
      </div>

      <nav className="flex-1 space-y-1 px-3">
        {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              `flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-colors ${
                isActive
                  ? "bg-brand-50 text-brand-700"
                  : "text-slate-600 hover:bg-slate-50 hover:text-slate-900"
              }`
            }
          >
            <Icon size={18} />
            {label}
          </NavLink>
        ))}
      </nav>

      <div className="border-t border-slate-200 px-3 py-4">
        <div className="mb-2 flex items-center gap-2.5 px-3">
          <div className="flex h-8 w-8 items-center justify-center rounded-full bg-slate-200 text-sm font-semibold text-slate-600">
            {user?.name?.charAt(0).toUpperCase() ?? "?"}
          </div>
          <div className="overflow-hidden">
            <p className="truncate text-sm font-medium text-slate-800">{user?.name}</p>
            <p className="truncate text-xs text-slate-500">{user?.email}</p>
          </div>
        </div>
        <button
          onClick={handleLogout}
          className="flex w-full items-center gap-3 rounded-xl px-3 py-2 text-sm font-medium text-slate-500 transition-colors hover:bg-slate-50 hover:text-red-600"
        >
          <LogOut size={16} /> Log out
        </button>
      </div>
    </aside>
  );
}
