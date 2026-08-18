import { useEffect, useState } from "react";
import { api } from "../api";
import type { Property, RequestStatusOut, Vendor } from "../types";
import { RequestForm } from "../components/RequestForm";
import { RequestCard } from "../components/RequestCard";
import { CallBoard } from "../components/CallBoard";
import { Modal } from "../components/Modal";

const POLL_INTERVAL_MS = 3000;
const ACTIVE_STATUSES = new Set(["quoting", "comparing"]);

export default function DashboardPage() {
  const [properties, setProperties] = useState<Property[]>([]);
  const [vendors, setVendors] = useState<Vendor[]>([]);
  const [requests, setRequests] = useState<RequestStatusOut[]>([]);
  const [showModal, setShowModal] = useState(false);

  const propertyAddress = (id: number) =>
    properties.find((p) => p.id === id)?.address;

  // --- initial data load ---------------------------------------------
  useEffect(() => {
    // TODO:
    //   api.listProperties().then(setProperties).catch(() => {});
    //   api.listVendors().then(setVendors).catch(() => {});
    //   api.listRequests().then(setRequests).catch(() => {});
  }, []);

  // --- poll requests that are actively being worked (quoting/comparing) ---
  useEffect(() => {
    const activeIds = requests
      .filter((r) => ACTIVE_STATUSES.has(r.status))
      .map((r) => r.id);
    if (activeIds.length === 0) return;

    // TODO:
    //   async function poll() {
    //     const updates = await Promise.all(
    //       activeIds.map((id) => api.getRequest(id).catch(() => null))
    //     );
    //     setRequests((prev) =>
    //       prev.map((r) => updates.find((u) => u && u.id === r.id) ?? r)
    //     );
    //   }
    //   const interval = window.setInterval(poll, POLL_INTERVAL_MS);
    //   return () => window.clearInterval(interval);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [requests]);

  async function handleRun(requestId: number) {
    // TODO:
    //   await api.runRequest(requestId);
    //   const updated = await api.getRequest(requestId);
    //   setRequests((prev) => prev.map((r) => (r.id === requestId ? updated : r)));
  }

  async function handleCreated() {
    // TODO: after RequestForm successfully creates + runs a request,
    // refetch the list (or prepend the new one) and close the modal.
    //   const updated = await api.listRequests();
    //   setRequests(updated);
    setShowModal(false);
  }

  const pending = requests.filter((r) => r.status === "pending");
  const inProgress = requests.filter((r) => r.status !== "pending");

  return (
    <div className="mx-auto max-w-5xl px-6 py-10">
      <div className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="font-display text-2xl font-bold text-ink">
            Maintenance requests
          </h1>
          <p className="mt-1 text-sm text-inkMuted">
            Every ticket below is a live CALL-E phone call, negotiating in real time.
          </p>
        </div>
        <button
          onClick={() => setShowModal(true)}
          className="rounded bg-cyan px-4 py-2 font-display text-sm font-semibold text-bg transition hover:opacity-90"
        >
          + New work order
        </button>
      </div>

      <div className="space-y-4">
        {requests.length === 0 && (
          <div className="rounded-md border border-dashed border-panelBorder p-8 text-center text-sm text-inkMuted">
            No work orders yet. Create one to watch the calls come in.
          </div>
        )}

        {pending.map((r) => (
          <RequestCard
            key={r.id}
            data={r}
            propertyAddress={propertyAddress(r.property_id)}
            onRun={handleRun}
          />
        ))}

        {inProgress.map((r) => (
          <CallBoard
            key={r.id}
            data={r}
            vendors={vendors}
            propertyAddress={propertyAddress(r.property_id)}
          />
        ))}
      </div>

      {showModal && (
        <Modal title="New work order" onClose={() => setShowModal(false)}>
          <RequestForm properties={properties} onCreated={handleCreated} />
        </Modal>
      )}
    </div>
  );
}
