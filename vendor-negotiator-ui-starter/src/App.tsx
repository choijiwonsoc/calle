import { useEffect, useRef, useState } from "react";
import { api } from "./api";
import type { Property, RequestStatusOut, Vendor } from "./types";
import { RequestForm } from "./components/RequestForm";
import { CallBoard } from "./components/CallBoard";

const POLL_INTERVAL_MS = 3000;
const TERMINAL_STATUSES = new Set(["booked", "failed"]);

export default function App() {
  const [properties, setProperties] = useState<Property[]>([]);
  const [vendors, setVendors] = useState<Vendor[]>([]);
  const [activeRequestIds, setActiveRequestIds] = useState<number[]>([]);
  const [requestData, setRequestData] = useState<Record<number, RequestStatusOut>>({});
  const pollRef = useRef<number | null>(null);

  useEffect(() => {
    // TODO: fetch the initial lists.
    //   api.listProperties().then(setProperties).catch(() => {});
    //   api.listVendors().then(setVendors).catch(() => {});
  }, []);

  useEffect(() => {
    // TODO: poll api.getRequest(id) for each id in activeRequestIds every
    // POLL_INTERVAL_MS, merging results into requestData. Something like:
    //
    //   async function poll() {
    //     const results = await Promise.all(
    //       activeRequestIds.map((id) => api.getRequest(id).catch(() => null))
    //     );
    //     setRequestData((prev) => {
    //       const next = { ...prev };
    //       results.forEach((r) => { if (r) next[r.id] = r; });
    //       return next;
    //     });
    //   }
    //
    // Call poll() once immediately, then window.setInterval(poll, POLL_INTERVAL_MS).
    // Store the interval id in pollRef and clear it in the effect's cleanup
    // function, and whenever activeRequestIds changes (this effect already
    // depends on it, so it'll naturally restart the interval).

    if (activeRequestIds.length === 0) return;
  }, [activeRequestIds]);

  // Stop polling a request once it reaches a terminal status.
  useEffect(() => {
    const stillActive = activeRequestIds.filter((id) => {
      const status = requestData[id]?.status;
      return !status || !TERMINAL_STATUSES.has(status);
    });
    if (stillActive.length !== activeRequestIds.length) {
      setActiveRequestIds(stillActive);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [requestData]);

  function handleCreated(requestId: number) {
    setActiveRequestIds((ids) => [requestId, ...ids]);
  }

  const boards = Object.values(requestData).sort((a, b) => b.id - a.id);

  return (
    <div className="mx-auto max-w-5xl px-6 py-10">
      <header className="mb-8">
        <div className="font-mono text-xs uppercase tracking-[0.2em] text-cyan">
          Dispatch console
        </div>
        <h1 className="mt-1 font-display text-2xl font-bold text-ink">
          Vendor Quote Negotiator
        </h1>
        <p className="mt-1 text-sm text-inkMuted">
          Every ticket below is a live CALL-E phone call, negotiating in real time.
        </p>
      </header>

      <div className="mb-8">
        <RequestForm properties={properties} onCreated={handleCreated} />
      </div>

      <div className="space-y-6">
        {boards.length === 0 && (
          <div className="rounded-md border border-dashed border-panelBorder p-8 text-center text-sm text-inkMuted">
            No work orders dispatched yet. Submit one above to watch the calls come in.
          </div>
        )}
        {boards.map((data) => (
          <CallBoard key={data.id} data={data} vendors={vendors} />
        ))}
      </div>
    </div>
  );
}
