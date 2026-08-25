import { useEffect, useState, useRef } from "react";
import { api } from "../api";
import type { MaintenanceRequest, Property, Vendor } from "../types";
import { RequestForm } from "../components/RequestForm";
import { RequestCard } from "../components/RequestCard";
import { CallBoard } from "../components/CallBoard";
import { Modal } from "../components/Modal";

type Tab = "pending" | "booked" | "failed";
const TABS: { key: Tab; label: string }[] = [
  { key: "pending", label: "Pending" },
  { key: "booked", label: "Booked" },
  { key: "failed", label: "Failed" },
];
const POLL_INTERVAL_MS = 3000;

export default function DashboardPage() {
  const [properties, setProperties] = useState<Property[]>([]);
  const [vendors, setVendors] = useState<Vendor[]>([]);
  const [requests, setRequests] = useState<MaintenanceRequest[]>([]);
  const [showModal, setShowModal] = useState(false);
  const [activeTab, setActiveTab] = useState<Tab>("pending");

  const requestsRef = useRef<MaintenanceRequest[]>([]);
  useEffect(() => {
    requestsRef.current = requests;
  }, [requests]);

  const propertyAddress = (id: number) =>
    properties.find((p) => p.id === id)?.address;

  // --------------------------------------------------
  // Initial data load
  // --------------------------------------------------
  useEffect(() => {
    api.listProperties().then(setProperties).catch(console.error);

    api.listVendors().then(setVendors).catch(console.error);

    api.listRequests().then(setRequests).catch(console.error);
  }, []);

  // --------------------------------------------------
  // Poll requests that are currently being processed
  // --------------------------------------------------
  useEffect(() => {
    const interval = window.setInterval(async () => {
      const activeIds = requestsRef.current
        .filter((r) => r.status === "quoting" || r.status === "comparing")
        .map((r) => r.id);

      if (activeIds.length === 0) return;

      const updates = await Promise.all(
        activeIds.map((id) => api.getRequest(id).catch(() => null))
      );
      const newlyBooked = updates.some((u) => u && u.status === "booked");

      setRequests((previous) =>
        previous.map(
          (r) => updates.find((u) => u && u.id === r.id) ?? r
        )
      );
      if (newlyBooked) {
        setActiveTab((current) => (current === "pending" ? "booked" : current));
      }
    }, POLL_INTERVAL_MS);

    return () => window.clearInterval(interval);
  }, []);
  // --------------------------------------------------
  // Run a pending request
  // --------------------------------------------------
 async function handleRun(requestId: number) {
    const result = await api.runRequest(requestId);
    setRequests((previous) =>
      previous.map((request) =>
        request.id === requestId
          ? { ...request, status: result.status as MaintenanceRequest["status"] }
          : request
      )
    );
    setActiveTab("pending");
  }

  // --------------------------------------------------
  // Request created
  // --------------------------------------------------
  async function handleCreated(newRequest: MaintenanceRequest) {
   // const updated = await api.listRequests();
    setRequests((previous) => [newRequest, ...previous]);
    setShowModal(false);
  }

  // --------------------------------------------------
  // Filter requests according to selected tab
  // --------------------------------------------------
  const visibleRequests = requests.filter((request) => {
    if (activeTab === "pending") {
      // Pending includes requests currently being processed
      return (
        request.status === "pending" ||
        request.status === "quoting" ||
        request.status === "comparing"
      );
    }
    if (activeTab === "failed") {
      // Pending includes requests currently being processed
      return request.status === "failed";
    }

    // Booked tab
    return request.status === "booked";
  });

  return (
    <div className="mx-auto max-w-5xl px-6 py-10">
      {/* Header */}
      <div className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="font-display text-2xl font-bold text-ink">
            Maintenance requests
          </h1>

          <p className="mt-1 text-sm text-inkMuted">
            Every ticket below is a live CALL-E phone call, negotiating in real
            time.
          </p>
        </div>

        <button
          onClick={() => setShowModal(true)}
          className="rounded bg-cyan px-4 py-2 font-display text-sm font-semibold text-bg transition hover:opacity-90"
        >
          + New work order
        </button>
      </div>

      {/* Tabs */}
      <div className="mb-6 flex border-b border-panelBorder">
        {TABS.map((tab) => {
          const count = requests.filter((request) => {
            if (tab.key === "pending") {
              return (
                request.status === "pending" ||
                request.status === "quoting" ||
                request.status === "comparing"
              );
            }

            if (tab.key === "failed") {
              return request.status === "failed";
            }

            return request.status === "booked";
          }).length;

          const isActive = activeTab === tab.key;

          return (
            <button
              key={tab.key}
              onClick={() => setActiveTab(tab.key)}
              className={`
                px-5 py-3
                text-sm font-semibold
                border-b-2
                transition
                ${
                  isActive
                    ? "border-cyan text-cyan"
                    : "border-transparent text-inkMuted hover:text-ink"
                }
              `}
            >
              {tab.label}

              <span className="ml-2 rounded-full bg-panel px-2 py-0.5 text-xs">
                {count}
              </span>
            </button>
          );
        })}
      </div>

      {/* Requests */}
      <div className="space-y-4">
        {visibleRequests.length === 0 && (
          <div className="rounded-md border border-dashed border-panelBorder p-8 text-center text-sm text-inkMuted">
            No {activeTab} requests.
          </div>
        )}

        {visibleRequests.map((request) => {
          // Pending request
          if (request.status === "pending") {
            return (
              <RequestCard
                key={request.id}
                data={request}
                propertyAddress={propertyAddress(request.property_id)}
                onRun={handleRun}
              />
            );
          }

          // Quoting / comparing / booked
          return (
            <CallBoard
              key={request.id}
              data={request}
              vendors={vendors}
              propertyAddress={propertyAddress(request.property_id)}
            />
          );
        })}
      </div>

      {/* New work order modal */}
      {showModal && (
        <Modal title="New work order" onClose={() => setShowModal(false)}>
          <RequestForm properties={properties} onCreated={handleCreated} />
        </Modal>
      )}
    </div>
  );
}
