import type { CallStatus, RequestStatus } from "../types";

const STATUS_COLOR: Record<string, string> = {
  pending: "bg-amber",
  quoting: "bg-amber",
  comparing: "bg-cyan",
  completed: "bg-green",
  booked: "bg-green",
  failed: "bg-red",
  no_answer: "bg-red",
};

const STATUS_LABEL: Record<string, string> = {
  pending: "dialing",
  quoting: "dialing",
  comparing: "comparing",
  completed: "quote received",
  booked: "confirmed",
  failed: "failed",
  no_answer: "no answer",
};

export function StatusLight({
  status,
  animate = true,
}: {
  status: CallStatus | RequestStatus;
  animate?: boolean;
}) {
  const color = STATUS_COLOR[status] ?? "bg-inkMuted";
  const label = STATUS_LABEL[status] ?? status;
  const isActive = status === "pending" || status === "quoting" || status === "comparing";

  return (
    <div className="flex items-center gap-2">
      <span
        className={`h-2.5 w-2.5 rounded-full ${color} ${
          animate && isActive ? "animate-pulse_light" : ""
        }`}
      />
      <span className="font-mono text-xs uppercase tracking-wider text-inkMuted">
        {label}
      </span>
    </div>
  );
}
