import { useEffect, useState } from "react";
import { api } from "../api";
import type { Vendor } from "../types";

const TRADE_COLOR: Record<string, string> = {
  plumbing: "text-cyan",
  electrical: "text-amber",
  hvac: "text-green",
  general: "text-inkMuted",
};

export default function VendorsPage() {
  const [vendors, setVendors] = useState<Vendor[]>([]);

  useEffect(() => {
    api.listVendors().then(setVendors).catch((err)=>console.error(err));
  }, []);

  const byTrade = vendors.reduce<Record<string, Vendor[]>>((acc, v) => {
    (acc[v.trade] ??= []).push(v);
    return acc;
  }, {});

  return (
    <div className="mx-auto max-w-5xl px-6 py-10">
      <div className="mb-6">
        <h1 className="font-display text-2xl font-bold text-ink">Vendor pool</h1>
        <p className="mt-1 text-sm text-inkMuted">
          These profiles are what the RAG layer searches to select which vendors get
          called for a given issue — not a hardcoded trade filter.
        </p>
      </div>

      {vendors.length === 0 && (
        <div className="rounded-md border border-dashed border-panelBorder p-8 text-center text-sm text-inkMuted">
          No vendors loaded.
        </div>
      )}

      <div className="space-y-8">
        {Object.entries(byTrade).map(([trade, list]) => (
          <div key={trade}>
            <div
              className={`font-mono text-xs uppercase tracking-[0.2em] ${
                TRADE_COLOR[trade] ?? "text-inkMuted"
              }`}
            >
              {trade}
            </div>
            <div className="mt-3 space-y-3">
              {list.map((v) => (
                <div
                  key={v.id}
                  className="rounded-md border border-panelBorder bg-panel/60 p-4"
                >
                  <div className="flex items-center justify-between">
                    <div className="font-display text-sm font-semibold text-ink">
                      {v.name}
                    </div>
                    <div className="font-mono text-xs text-inkMuted">
                      {v.phone_number}
                    </div>
                  </div>
                  {v.service_area && (
                    <div className="mt-0.5 font-mono text-[11px] uppercase tracking-wider text-inkMuted">
                      {v.service_area}
                    </div>
                  )}
                  {v.profile && (
                    <p className="mt-2 text-sm leading-relaxed text-inkMuted">
                      {v.profile}
                    </p>
                  )}
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
