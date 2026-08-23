import type { Property, Vendor, MaintenanceRequest } from "./types";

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
const API_BASE_URL = "http://localhost:8000";

export const api = {
  listProperties: async (): Promise<Property[]> => {
    const res = await fetch(`${API_BASE_URL}/properties/get`);
    if(!res.ok){
      throw new Error("unable to fetch properties");
    }
    return res.json();
  },

  createProperty: async (
    address: string,
    unit_details: string
  ): Promise<{ id: number; address: string }> => {
    const res = await fetch(`${API_BASE_URL}/properties`, {
      method: "POST",
      headers:{
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        address, unit_details
      }),
    });
    if(!res.ok){
      throw new Error("Failed to create property")
    }
    return res.json();
  },

  listVendors: async (): Promise<Vendor[]> => {
    const res = await fetch(`${API_BASE_URL}/vendors`);
    if(!res.ok){
      throw new Error("unable to fetch vendors");
    }
    return res.json();
  },

  createRequest: async (payload: {
    property_id: number;
    issue_description: string;
    trade_needed: string;
    urgency: string;
  }): Promise<{ id: number; status: string }> => {
    const res = await fetch(`${API_BASE_URL}/maintenance-requests`, {
      method: "POST",
      headers:{
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    });
    if(!res.ok){
      throw new Error("Failed to create maintenance request")
    }
    return res.json();
  },

  runRequest: async (
    id: number
  ): Promise<{ id: number; status: string; message: string }> => {
    const res = await fetch(`${API_BASE_URL}/maintenance-requests/${id}/run`, {
      method:"POST",
      headers:{
        "Content-Type": "application/json"
      }
    });
    if(!res.ok){
      throw new Error(`Error in starting workflow for ${id}`);
    }
    const data = await res.json();
    console.log(data);
    return data;
  },

  getRequest: async (id: number): Promise<MaintenanceRequest> => {
    const res = await fetch(`${API_BASE_URL}/maintenance-requests/${id}`);
    if(!res.ok){
      throw new Error(`Unable to get request ${id}`);
    }
    return res.json();
  },

  listRequests: async (): Promise<MaintenanceRequest[]> => {
    const res = await fetch(`${API_BASE_URL}/maintenance-requests/get`);
    console.log(res);
    if(!res.ok){
      throw new Error(`Unable to get requests`);
    }
    return res.json();
  },
};
