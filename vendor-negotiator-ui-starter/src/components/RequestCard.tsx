import { useState } from "react";
import type { MaintenanceRequest } from "../types";
import { StatusLight } from "./StatusLight";

export function RequestCard({
  data,
  propertyAddress,
  onRun,
}: {
  data: MaintenanceRequest;
  propertyAddress?: string;
  onRun: (requestId: number) => void | Promise<void>;
}) {
  const [running, setRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleRun() {
    setRunning(true);
    setError(null);

    try {
      await onRun(data.id);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Failed to start."
      );
    } finally {
      setRunning(false);
    }
  }

  return (
    <div className="flex items-center justify-between rounded-md border border-panelBorder bg-panel/60 p-4">
      <div className="min-w-0">
        <div className="flex items-center gap-2 font-display text-sm font-semibold uppercase tracking-wider text-inkMuted">
          Work order #{String(data.id).padStart(4, "0")}

          {propertyAddress && (
            <span className="normal-case text-inkMuted/70">
              · {propertyAddress}
            </span>
          )}
        </div>

        <p className="mt-1 truncate text-sm text-ink">
          {data.issue_description}
        </p>

        {error && (
          <p className="mt-1 text-xs text-red">
            {error}
          </p>
        )}
      </div>

      <div className="ml-4 flex shrink-0 items-center gap-4">
        <StatusLight
          status={data.status}
          animate={false}
          labelOverride="not started"
        />

        <button
          onClick={handleRun}
          disabled={running}
          className="rounded bg-cyan px-3 py-1.5 font-display text-xs font-semibold text-bg transition disabled:cursor-not-allowed disabled:opacity-40"
        >
          {running ? "Starting…" : "Run"}
        </button>
      </div>
    </div>
  );
}