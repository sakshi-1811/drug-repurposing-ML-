import { NavLink } from "react-router-dom";
import { Activity, LayoutDashboard, MessageCircle, Search, Pill } from "lucide-react";
import { cn } from "@/lib/utils";
import { EcgDivider } from "./EcgDivider";

const NAV_ITEMS = [
  { to: "/", label: "Search", icon: Search, end: true },
  { to: "/drug-finder", label: "Drug \u2192 Disease Finder", icon: Pill },
  { to: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { to: "/chat", label: "Doctor Chat", icon: MessageCircle },
];

export function Header({ subtitle }: { subtitle: string }) {
  return (
    <header className="relative mb-2 overflow-hidden rounded-2xl bg-gradient-to-br from-ink to-teal px-8 py-8 text-white shadow-header">
      <div
        className="pointer-events-none absolute -right-10 -top-16 h-64 w-64 rounded-full opacity-25"
        style={{ background: "radial-gradient(circle, #67e8f9 0%, transparent 70%)" }}
      />
      <div className="relative flex flex-wrap items-center justify-between gap-6">
        <div className="flex items-center gap-4">
          <div className="flex h-14 w-14 flex-shrink-0 items-center justify-center rounded-2xl border border-white/20 bg-white/10">
            <Activity className="h-7 w-7 text-teal-light" strokeWidth={2.4} />
          </div>
          <div>
            <div className="font-display text-2xl font-extrabold tracking-tight sm:text-[27px]">
              Drug Repurposing
            </div>
            <div className="text-[13px] font-medium text-teal-light">
              Drug Repurposing — Clinical Drug AI Assistant
            </div>
          </div>
        </div>

        <nav className="flex items-center gap-1 rounded-xl bg-white/10 p-1">
          {NAV_ITEMS.map(({ to, label, icon: Icon, end }) => (
            <NavLink
              key={to}
              to={to}
              end={end}
              className={({ isActive }) =>
                cn(
                  "flex items-center gap-1.5 rounded-lg px-3 py-2 text-[13px] font-semibold transition-colors",
                  isActive ? "bg-white text-ink" : "text-white/85 hover:bg-white/10"
                )
              }
            >
              <Icon className="h-3.5 w-3.5" />
              {label}
            </NavLink>
          ))}
        </nav>
      </div>

      <div className="relative mt-6">
        <EcgDivider tone="white" />
      </div>

      <p className="relative mt-2 max-w-2xl text-[13.5px] font-medium text-white/75">{subtitle}</p>
    </header>
  );
}
