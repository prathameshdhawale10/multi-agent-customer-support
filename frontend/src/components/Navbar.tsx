import { Link, useLocation } from "react-router-dom";
import { MessageSquare, ShieldCheck, Database } from "lucide-react";

const links = [
  { to: "/", label: "Chat", icon: MessageSquare },
  { to: "/review", label: "Review Queue", icon: ShieldCheck },
  { to: "/knowledge", label: "Knowledge Base", icon: Database },
];

export default function Navbar() {
  const { pathname } = useLocation();

  return (
    <header className="flex items-center justify-between border-b border-gray-200 bg-white px-6 py-3 shadow-sm">
      <div className="flex items-center gap-2">
        <span className="text-xl font-bold tracking-tight text-indigo-600">
          AgentSupport
        </span>
        <span className="rounded-full bg-indigo-100 px-2 py-0.5 text-xs font-medium text-indigo-700">
          Multi-Agent
        </span>
      </div>

      <nav className="flex gap-1">
        {links.map(({ to, label, icon: Icon }) => {
          const active = pathname === to;
          return (
            <Link
              key={to}
              to={to}
              className={`flex items-center gap-1.5 rounded-lg px-3 py-2 text-sm font-medium transition-colors ${
                active
                  ? "bg-indigo-50 text-indigo-700"
                  : "text-gray-600 hover:bg-gray-100 hover:text-gray-900"
              }`}
            >
              <Icon size={16} />
              {label}
            </Link>
          );
        })}
      </nav>
    </header>
  );
}
