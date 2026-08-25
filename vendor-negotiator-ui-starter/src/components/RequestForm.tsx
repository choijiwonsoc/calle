import { useState } from "react";
import type { Property } from "../types";
import { api } from "../api";
import { MaintenanceRequest } from "../types";

const TRADES = ["plumbing", "electrical", "hvac", "general"];

export function RequestForm({
  properties,
  onCreated,
}: {
  properties: Property[];
  onCreated: (newRequest: MaintenanceRequest) => void;
}) {
  const [propertyId, setPropertyId] = useState<number | "">("");
  const [issue, setIssue] = useState("");
  const [trade, setTrade] = useState(TRADES[0]);
  const [urgency, setUrgency] = useState("normal");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const canSubmit = propertyId !== "" && issue.trim().length > 0 && !submitting;

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!canSubmit) return;
    setSubmitting(true);
    setError(null);

    try {
      const created = await api.createRequest({
        property_id: propertyId as number,
        issue_description: issue,
        trade_needed: trade,
        urgency,
      });
      onCreated({
        id: created.id,
        status: "pending",
        property_id: propertyId as number,
        issue_description: issue,
        trade_needed: trade,
        urgency,
        quotes: [],
        booking_vendor_id: null,
        booking_confirmed_time: null,
      });
      setIssue("");
    } catch (err) {
      throw new Error(
        err instanceof Error ? err.message : "Error creating req",
      );
    } finally {
      setSubmitting(false);
    }

    setSubmitting(false);
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="rounded-md border border-panelBorder bg-panel p-5"
    >
      <div className="font-display text-sm font-semibold uppercase tracking-wider text-inkMuted">
        New work order
      </div>

      <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-2">
        <label className="block">
          <span className="font-mono text-[11px] uppercase tracking-wider text-inkMuted">
            Property
          </span>
          <select
            value={propertyId}
            onChange={(e) =>
              setPropertyId(e.target.value ? Number(e.target.value) : "")
            }
            className="mt-1 w-full rounded border border-panelBorder bg-bg px-3 py-2 text-sm text-ink outline-none focus:border-cyan"
          >
            <option value="">Select a property…</option>
            {properties.map((p) => (
              <option key={p.id} value={p.id}>
                {p.address}
              </option>
            ))}
          </select>
        </label>

        <label className="block">
          <span className="font-mono text-[11px] uppercase tracking-wider text-inkMuted">
            Trade needed
          </span>
          <select
            value={trade}
            onChange={(e) => setTrade(e.target.value)}
            className="mt-1 w-full rounded border border-panelBorder bg-bg px-3 py-2 text-sm text-ink outline-none focus:border-cyan"
          >
            {TRADES.map((t) => (
              <option key={t} value={t}>
                {t}
              </option>
            ))}
          </select>
        </label>
      </div>

      <label className="mt-4 block">
        <span className="font-mono text-[11px] uppercase tracking-wider text-inkMuted">
          Issue description
        </span>
        <textarea
          value={issue}
          onChange={(e) => setIssue(e.target.value)}
          rows={3}
          placeholder="e.g. Water heater leaking from the bottom, tenant reports water on the floor"
          className="mt-1 w-full resize-none rounded border border-panelBorder bg-bg px-3 py-2 text-sm text-ink outline-none placeholder:text-inkMuted/50 focus:border-cyan"
        />
      </label>

      <div className="mt-4 flex items-center justify-between">
        <label className="flex items-center gap-2">
          <span className="font-mono text-[11px] uppercase tracking-wider text-inkMuted">
            Urgency
          </span>
          <select
            value={urgency}
            onChange={(e) => setUrgency(e.target.value)}
            className="rounded border border-panelBorder bg-bg px-2 py-1 text-sm text-ink outline-none focus:border-cyan"
          >
            <option value="low">low</option>
            <option value="normal">normal</option>
            <option value="high">high</option>
          </select>
        </label>

        <button
          type="submit"
          disabled={!canSubmit}
          className="rounded bg-cyan px-4 py-2 font-display text-sm font-semibold text-bg transition disabled:cursor-not-allowed disabled:opacity-40"
        >
          {submitting ? "Dispatching…" : "Dispatch calls"}
        </button>
      </div>

      {error && <p className="mt-3 text-xs text-red">{error}</p>}
    </form>
  );
}
