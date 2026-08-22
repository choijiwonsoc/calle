export interface Property {
  id: number;
  address: string;
  unit_details: string | null;
}

export interface Vendor {
  id: number;
  name: string;
  trade: string;
  phone_number: string;
  service_area: string | null;
  profile: string | null;
}

export type CallStatus = "pending" | "completed" | "failed" | "no_answer";

export interface Quote {
  id: number;
  vendor_id: number;
  quoted_price: number | null;
  availability_window: string | null;
  notes: string | null;
  call_status: CallStatus;
}

export type RequestStatus = "pending" | "quoting" | "comparing" | "booked" | "failed";


export interface MaintenanceRequest {
  id: number;
  property_id: number;
  issue_description: string;
  trade_needed:string;
  urgency: string;
  status: RequestStatus;
  quotes: Quote[];
  booking_vendor_id: number | null;
  booking_confirmed_time: string | null;
}