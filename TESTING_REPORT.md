# Testing report

## Verification performed

- `npm run lint` completed without warnings.
- `npm run build` completed successfully with Vite 8.4.5. The build reports a large main chunk (about 944 kB minified, 283 kB gzip).
- Provider scenario checks passed: stale sensor becomes Offline and creates a deduplicated alert; manual reading is pending and retains MANUAL after approval; out-of-range manual input is rejected; ticket status changes persist; source percentages and bounded score calculate; invalid telemetry is rejected and counted.
- Report export checks passed for landscape PDF structure/source tables and Word HTML tables. An earlier report PDF download completed in Chrome; current report structure is checked programmatically.

## Not verified

No backend exists in this workspace, so secure auth, server permissions, API CRUD, database durability, SNS and EC2 deployment cannot be tested. XLSX import, attachment storage, responsive browser coverage and Word opening in Microsoft Word have not been exercised. No automated test suite is present. The provider checks were run as a Node scenario script, not committed as automated test files. Do not interpret compilation as proof of untested flows.

## Required follow-up verification

Add provider unit tests for validation/deduplication/thresholds, API contract tests once FastAPI is available, and browser tests for simulator, alert lifecycle, exports, reduced motion, responsive breakpoints and authorization. Establish expected telemetry ranges and score formulas with the facility owner before treating sample values as operational guidance.
