# CC0406 Enhancement Plan

## Existing application assessment

This workspace contains a React 19 / Vite frontend only. It includes a responsive dashboard, sample buildings and sensors, Motion transitions, Recharts views, Axios service modules intended for a future FastAPI API, a browser-local simulator, alerts, and PDF/Word report export. No backend source, database schema, API server, authorization middleware or AWS adapters are present. Existing local state uses browser `localStorage`; demo login is not authentication. See `PROJECT_AUDIT.md` for the initial repository inventory.

## Implementation plan and status

| Phase | Planned work | Status |
|---|---|---|
| 1. Reliability and provenance | Sensor heartbeat/freshness, offline thresholds, repeated readings and invalid input tracking, health details, manual reading intake, CSV preview, verification workflow, source labels | Local demo flows implemented; XLSX, attachments and server authorization remain |
| 2. Data quality and analytics | Explicit source distribution, missing/freshness metrics, documented confidence calculation, source filters and report disclosure | Local quality page/score and report disclosure implemented; time-window analytics and source filters remain |
| 3. Facility management | Maintenance ticket workflow, calibration reminders, sensor replacement/retirement history, audit events | Local ticket lifecycle, sensor status changes and browser audit entries implemented; technician assignment, comments UI and server audit immutability remain |
| 4. Intelligence | Rule-based anomalies, savings recommendations, energy what-if, environment and occupancy comparisons | Planned |
| 5. Advanced reporting and integrations | CSV/XLSX exports, carbon/weather estimates, DynamoDB/SNS adapter designs | Planned; cloud resources remain unprovisioned |
| 6. Verification and polish | Provider tests, build/lint, browser workflow checks, responsive/accessibility review, documentation | In progress |

## Architecture decisions

- Preserve React/Vite, the current UI and existing Axios service interfaces. No framework migration is needed.
- Deliver offline-capable demonstration behavior through a local provider while keeping source provenance explicit.
- Never describe browser-local authorization as secure. Backend enforcement, multi-user persistence and immutable audit storage need the absent backend.
- Do not fabricate telemetry when data is missing. Simulated, manual and automated readings remain distinct.
- Do not create or connect AWS resources without separate explicit authorization.

## Progress log

- Audited source tree and confirmed the repository has no backend or database implementation.
- Added structured landscape PDF and Word report exports in the prior enhancement step.
- Implemented browser-local sensor health, manual reading validation and CSV preview, admin review, data-source retention, data-quality scoring, maintenance ticket status changes, and separate source-aware PDF/Word report tables.
- Automated sensor detection runs when dashboard, sensor, alert or quality data is read; the warning/offline minutes are configurable in Settings.
- Validation: production build and lint pass. Provider scenario checks cover stale sensor alerting, manual submission/approval, rejected out-of-range data, ticket updates, source composition and invalid telemetry tracking.
- Remaining: no FastAPI backend exists. XLSX upload, backend-enforced roles, full maintenance capabilities, source-aware analytics filters, charts and broader phases remain incomplete.
