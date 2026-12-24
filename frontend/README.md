# Northstar Smart Campus — CC0406

Existing React/Vite application enhanced with a browser-local telemetry simulator and campus analytics. It uses React 19, Motion for React, Recharts, React Router, TanStack Query and Tailwind CSS 4. The repository currently contains no backend or database server.

## Run locally

```sh
npm install
npm run dev
```

From the repository root, the same app can be started with `npm --prefix frontend install` followed by `npm run dev`.

No AWS credentials are needed. Demo login accepts a valid email and password of at least six characters and does not provide secure authentication. Settings includes simulator scenarios and configurable thresholds. Local data is persisted in browser localStorage. Use the dashboard PDF and Word buttons for formatted table reports.

## Build and lint

```sh
npm run build
npm run lint
```

## API and cloud boundary

The existing Axios services target future FastAPI routes at `VITE_API_BASE_URL` (default `http://localhost:8000/api/v1`). Set `VITE_USE_MOCKS=false` only when that API is running and its contract matches. DynamoDB/SNS adapters and server-enforced roles are not implemented. See the root `AWS_DYNAMODB_DESIGN.md` and `AWS_SETUP_GUIDE.md` for plans, not deployed configuration.

See root `PROJECT_AUDIT.md`, `PROJECT_OVERVIEW.md`, `REQUIREMENTS.md`, `SYSTEM_ARCHITECTURE.md`, `DATABASE_DESIGN.md`, `API_DOCUMENTATION.md`, `USER_GUIDE.md`, `LOCAL_SETUP_GUIDE.md` and `TESTING_REPORT.md` for implementation status and limits.
