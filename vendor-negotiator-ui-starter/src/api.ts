import type { Property, Vendor, RequestStatusOut } from "./types";

// ---------------------------------------------------------------------------
// TODO: fill in the fetch calls to your FastAPI backend.
//
// Endpoints available on the backend (see app/main.py):
//   GET  /properties
//   POST /properties                { address, unit_details }
//   GET  /vendors
//   POST /maintenance-requests       { property_id, issue_description, trade_needed, urgency }
//   POST /maintenance-requests/{id}/run
//   GET  /maintenance-requests/{id}
//
// The Vite dev server proxies /api/* -> http://localhost:8000 (see
// vite.config.ts), so fetch("/api/properties") reaches the backend without
// any CORS setup. Adjust the base path here if you change that proxy.
// ---------------------------------------------------------------------------

export const api = {
  listProperties: async (): Promise<Property[]> => {
    throw new Error("not implemented");
  },

  createProperty: async (
    address: string,
    unit_details: string
  ): Promise<{ id: number; address: string }> => {
    throw new Error("not implemented");
  },

  listVendors: async (): Promise<Vendor[]> => {
    throw new Error("not implemented");
  },

  createRequest: async (payload: {
    property_id: number;
    issue_description: string;
    trade_needed: string;
    urgency: string;
  }): Promise<{ id: number; status: string }> => {
    throw new Error("not implemented");
  },

  runRequest: async (
    id: number
  ): Promise<{ id: number; status: string; message: string }> => {
    throw new Error("not implemented");
  },

  getRequest: async (id: number): Promise<RequestStatusOut> => {
    throw new Error("not implemented");
  },
};
