import { setupServer } from "msw/node";

// MSW is for unit tests only: the running app talks to the real API stub (make up-app).
// Handlers are derived from the examples in openapi/openapi.yaml as endpoints are used.
export const server = setupServer();
