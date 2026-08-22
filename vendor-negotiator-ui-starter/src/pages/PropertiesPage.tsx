import { useEffect, useState } from "react";
import { api } from "../api";
import type { Property } from "../types";
import { Modal } from "../components/Modal";

export default function PropertiesPage() {
  const [properties, setProperties] = useState<Property[]>([]);
  const [showModal, setShowModal] = useState(false);

  useEffect(() => {
    // TODO: api.listProperties().then(setProperties).catch(() => {});
    api
      .listProperties()
      .then(setProperties)
      .catch((err) => console.error(err));
  }, []);

  return (
    <div className="mx-auto max-w-5xl px-6 py-10">
      <div className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="font-display text-2xl font-bold text-ink">
            Properties
          </h1>
          <p className="mt-1 text-sm text-inkMuted">
            Unit details here feed the RAG layer directly — the more specific,
            the better CALL-E can brief a vendor on the call.
          </p>
        </div>
        <button
          onClick={() => setShowModal(true)}
          className="rounded bg-cyan px-4 py-2 font-display text-sm font-semibold text-bg transition hover:opacity-90"
        >
          + Add property
        </button>
      </div>

      <div className="space-y-3">
        {properties.length === 0 && (
          <div className="rounded-md border border-dashed border-panelBorder p-8 text-center text-sm text-inkMuted">
            No properties yet.
          </div>
        )}
        {properties.map((p) => (
          <div
            key={p.id}
            className="rounded-md border border-panelBorder bg-panel/60 p-4"
          >
            <div className="font-display text-sm font-semibold text-ink">
              {p.address}
            </div>
            {p.unit_details && (
              <p className="mt-1 text-sm text-inkMuted">{p.unit_details}</p>
            )}
          </div>
        ))}
      </div>

      {showModal && (
        <Modal title="Add property" onClose={() => setShowModal(false)}>
          <AddPropertyForm
            onDone={() => {
              // TODO: refetch after api.createProperty succeeds
              //   api.listProperties().then(setProperties);
              setShowModal(false);
            }}
          />
        </Modal>
      )}
    </div>
  );
}

function AddPropertyForm({ onDone }: { onDone: () => void }) {
  const [address, setAddress] = useState("");
  const [unitDetails, setUnitDetails] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const canSubmit =
    address.trim().length > 0 && unitDetails.trim().length > 0 && !submitting;

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!canSubmit) return;
    setSubmitting(true);
    setError(null);

    try {
      await api.createProperty(address, unitDetails);
      onDone();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong");
    } finally {
      setSubmitting(false);
    }

    setSubmitting(false);
  }

  return (
    <form onSubmit={handleSubmit}>
      <label className="block">
        <span className="font-mono text-[11px] uppercase tracking-wider text-inkMuted">
          Address
        </span>
        <input
          value={address}
          onChange={(e) => setAddress(e.target.value)}
          placeholder="45 Birch Rd, Unit 2B"
          className="mt-1 w-full rounded border border-panelBorder bg-bg px-3 py-2 text-sm text-ink outline-none placeholder:text-inkMuted/50 focus:border-cyan"
        />
      </label>

      <label className="mt-4 block">
        <span className="font-mono text-[11px] uppercase tracking-wider text-inkMuted">
          Unit details
        </span>
        <textarea
          value={unitDetails}
          onChange={(e) => setUnitDetails(e.target.value)}
          rows={4}
          placeholder="Appliance make/model, install date, access constraints, anything already tried..."
          className="mt-1 w-full resize-none rounded border border-panelBorder bg-bg px-3 py-2 text-sm text-ink outline-none placeholder:text-inkMuted/50 focus:border-cyan"
        />
      </label>

      <div className="mt-4 flex justify-end">
        <button
          type="submit"
          disabled={!canSubmit}
          className="rounded bg-cyan px-4 py-2 font-display text-sm font-semibold text-bg transition disabled:cursor-not-allowed disabled:opacity-40"
        >
          {submitting ? "Adding…" : "Add property"}
        </button>
      </div>

      {error && <p className="mt-3 text-xs text-red">{error}</p>}
    </form>
  );
}
