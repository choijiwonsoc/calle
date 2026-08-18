import type { Quote, Vendor } from "../types";
import { StatusLight } from "./StatusLight";

export function VendorTicket({ quote, vendor }: { quote: Quote; vendor: Vendor | undefined }) {
  return (
    <div className="ticket rounded-r-md rounded-l-sm border border-panelBorder bg-panel pl-5 pr-4 py-4">
      <div className="flex items-start justify-between gap-3">
        <div>
          <div className="font-display text-sm font-semibold text-ink">
            {vendor?.name ?? `Vendor #${quote.vendor_id}`}
          </div>
          <div className="mt-0.5 font-mono text-[11px] text-inkMuted">
            TICKET #{String(quote.id).padStart(4, "0")}
            {vendor?.trade ? ` · ${vendor.trade}` : ""}
          </div>
        </div>
        <StatusLight status={quote.call_status} />
      </div>

      <div className="mt-4 grid grid-cols-2 gap-3 border-t border-dashed border-panelBorder pt-3">
        <div>
          <div className="font-mono text-[10px] uppercase tracking-wider text-inkMuted">
            Quoted price
          </div>
          <div className="mt-0.5 font-mono text-base text-ink">
            {quote.quoted_price != null ? `$${quote.quoted_price.toFixed(0)}` : "—"}
          </div>
        </div>
        <div>
          <div className="font-mono text-[10px] uppercase tracking-wider text-inkMuted">
            Availability
          </div>
          <div className="mt-0.5 text-sm text-ink">{quote.availability_window ?? "—"}</div>
        </div>
      </div>

      {quote.notes && (
        <p className="mt-3 text-xs leading-relaxed text-inkMuted">{quote.notes}</p>
      )}
    </div>
  );
}
