import type { MaintenanceRequest, Vendor } from "../types";
import { StatusLight } from "./StatusLight";
import { VendorTicket } from "./VendorTicket";
import { Pipeline } from "./Pipeline";

export function CallBoard({
  data,
  vendors,
  propertyAddress,
}: {
  data: MaintenanceRequest;
  vendors: Vendor[];
  propertyAddress?: string;
}) {
  const vendorById = new Map(
    vendors.map((v) => [v.id, v])
  );

  const winningVendor = data.booking_vendor_id
    ? vendorById.get(data.booking_vendor_id)
    : undefined;

  return (
    <div className="rounded-md border border-panelBorder bg-panel/60 p-5">

      <div className="flex items-center justify-between">
        <div>
          <div className="font-display text-sm font-semibold uppercase tracking-wider text-inkMuted">
            Work order #{String(data.id).padStart(4, "0")}
          </div>

          <p className="mt-1 max-w-xl text-sm text-ink">
            {data.issue_description}
          </p>

          {propertyAddress && (
            <p className="mt-1 text-xs text-inkMuted">
              {propertyAddress}
            </p>
          )}
        </div>

        <Pipeline status={data.status} />
      </div>

      {/* Vendor quotes */}
      {data.quotes.length > 0 && (
        <div className="mt-5 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {data.quotes.map((q) => (
            <VendorTicket
              key={q.id}
              quote={q}
              vendor={vendorById.get(q.vendor_id)}
            />
          ))}
        </div>
      )}

      {/* Booked */}
      {data.status === "booked" && winningVendor && (
        <div className="mt-5 rounded-md border border-dashed border-green/60 bg-green/10 p-4">
          <div className="font-mono text-[11px] uppercase tracking-wider text-green">
            Booked
          </div>

          <div className="mt-1 font-display text-sm font-semibold text-ink">
            {winningVendor.name} —{" "}
            {data.booking_confirmed_time ??
              "time to be confirmed"}
          </div>
        </div>
      )}

      {/* Failed */}
      {data.status === "failed" && (
        <div className="mt-5 rounded-md border border-dashed border-red/60 bg-red/10 p-4 text-sm text-red">
          No vendor could be booked for this request.
          Check quote statuses above.
        </div>
      )}
    </div>
  );
}