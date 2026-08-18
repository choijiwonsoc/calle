import { NavLink } from "react-router-dom";

const NAV_ITEMS = [
  { to: "/", label: "Dashboard", end: true },
  { to: "/properties", label: "Properties", end: false },
  { to: "/vendors", label: "Vendors", end: false },
];

export function AppBar() {
  return (
    <div className="sticky top-0 z-10 border-b border-panelBorder bg-bg/85 backdrop-blur">
      <div className="mx-auto flex max-w-5xl items-center justify-between px-6 py-4">
        <div className="flex items-center gap-2.5">
          <PulseMark />
          <div>
            <div className="font-display text-sm font-bold leading-none text-ink">
              Dispatch
            </div>
            <div className="mt-0.5 font-mono text-[10px] uppercase tracking-[0.2em] text-inkMuted">
              Vendor Negotiator
            </div>
          </div>
        </div>

        <nav className="flex items-center gap-1">
          {NAV_ITEMS.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              className={({ isActive }) =>
                `rounded px-3 py-1.5 font-mono text-xs uppercase tracking-wider transition ${
                  isActive
                    ? "bg-panel text-cyan"
                    : "text-inkMuted hover:text-ink"
                }`
              }
            >
              {item.label}
            </NavLink>
          ))}
        </nav>
      </div>
    </div>
  );
}

function PulseMark() {
  return (
    <svg width="22" height="22" viewBox="0 0 22 22" fill="none" aria-hidden="true">
      <circle cx="11" cy="11" r="9" stroke="#4FB8C4" strokeWidth="1.5" opacity="0.4" />
      <path
        d="M4 11h3l1.5-4L12 15l1.5-4H18"
        stroke="#4FB8C4"
        strokeWidth="1.5"
        strokeLinecap="round"
        strokeLinejoin="round"
        fill="none"
      />
    </svg>
  );
}
