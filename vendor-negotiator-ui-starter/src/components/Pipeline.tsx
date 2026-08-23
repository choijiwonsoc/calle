import type { RequestStatus } from "../types";

const STEPS: { key: RequestStatus; label: string }[] = [
  { key: "pending", label: "Queued" },
  { key: "quoting", label: "Calling vendors" },
  { key: "comparing", label: "Comparing quotes" },
  { key: "booked", label: "Booked" },
];

export function Pipeline({ status }: { status: RequestStatus }) {
  if (status === "failed") {
    return (
      <div className="flex items-center gap-2 font-mono text-xs uppercase tracking-wider text-red">
        <span className="h-2 w-2 rounded-full bg-red" />
        Failed
      </div>
    );
  }

  const currentIndex = STEPS.findIndex((s) => s.key === status);

  return (
    <div className="flex items-center">
      {STEPS.map((step, i) => {
        const done = i < currentIndex;
        const active = i === currentIndex;
        return (
          <div key={step.key} className="flex items-center">
            <div className="flex items-center gap-1.5">
              <span
                className={`h-2 w-2 rounded-full ${
                  done
                    ? "bg-green"
                    : active
                    ? "bg-cyan animate-pulse_light"
                    : "bg-panelBorder"
                }`}
              />
              <span
                className={`font-mono text-[10px] uppercase tracking-wider ${
                  active ? "text-cyan" : done ? "text-green" : "text-inkMuted/50"
                }`}
              >
                {step.label}
              </span>
            </div>
            {i < STEPS.length - 1 && (
              <span className={`mx-2 h-px w-5 ${done ? "bg-green" : "bg-panelBorder"}`} />
            )}
          </div>
        );
      })}
    </div>
  );
}