# Vendor Negotiator — Dispatch Console (frontend starter)

React + TypeScript + Vite + Tailwind. **The UI layer is fully built; the
API/data wiring is left for you to fill in.**

## Setup

```bash
npm install
npm run dev
```

## What's built vs. what's stubbed

**Built (don't need to touch):**
- All styling, layout, and components: `StatusLight.tsx`, `VendorTicket.tsx`,
  `CallBoard.tsx` are pure presentational components, fully wired to props.
- `types.ts` — shared types matching the FastAPI response schemas.
- Vite dev proxy (`vite.config.ts`) — `/api/*` already forwards to
  `http://localhost:8000`, so `fetch("/api/...")` reaches your backend with
  no CORS setup.

**Stubbed — look for `// TODO` comments:**
- `src/api.ts` — every function throws `not implemented`. Fill in the
  `fetch` calls; the endpoint list and expected payloads are documented in
  the comment at the top of the file.
- `src/components/RequestForm.tsx` — `handleSubmit` has the TODO steps
  commented out (create request → run it → notify parent → clear form).
  The form state, validation, and JSX are already done.
- `src/App.tsx` — two `useEffect` blocks are stubbed: one for the initial
  `listProperties`/`listVendors` fetch, one for polling
  `GET /maintenance-requests/{id}` while a request is active. The
  "stop polling once terminal" effect below them is already implemented and
  will just work once you fill in the polling effect above it.

## Design concept

Dark dispatch-console aesthetic: colored status lights per call state
(dialing/amber, comparing/cyan, confirmed/green, failed/red), each vendor
call rendered as a perforated paper ticket stub. See `tailwind.config.ts`
for the full color/font token system if you want to extend it.

## Structure

```
src/
  api.ts                 STUB — fetch wrapper for the backend
  types.ts                shared types matching the FastAPI response schemas
  App.tsx                  STUB (partial) — polling + layout
  components/
    RequestForm.tsx          STUB (partial) — new work order form
    CallBoard.tsx              per-request board: tickets + booking stamp
    VendorTicket.tsx             one vendor's call, ticket-stub styled
    StatusLight.tsx               the recurring status indicator
```

