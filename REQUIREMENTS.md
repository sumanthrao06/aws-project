# Requirements and implementation status

| Requirement | Status in current workspace |
|---|---|
| Campus → building → floor → room → sensor concepts | Seeded building/floor structure and sensor building reference; room-level normalized relational CRUD not implemented |
| Telemetry validation, timestamps, event dedupe | Implemented in `frontend/src/services/localCampus.js` |
| Sensor health monitoring | Local heartbeat thresholds distinguish Warning from Offline; repeated values, battery and calibration checks are represented |
| Sensor profile and history | Local profile, readings, heartbeat, failures and maintenance actions available; full edit/replacement form remains |
| Manual telemetry and approval | Manual form, CSV preview, numeric/range/time/floor validation, duplicate check, pending/approve/reject workflow, source retained as MANUAL |
| XLSX upload and attachments | Not implemented; CSV only, no attachment persistence |
| Provenance and source display | Source badges for SIMULATED and MANUAL; local telemetry carries source, timestamp, uploader and verification metadata |
| Data quality | Score and source distribution shown; formula in `SYSTEM_ARCHITECTURE.md`; missing data is an offline-sensor proxy |
| Maintenance and audit | Local ticket create/status and append-only-by-UI event records; neither is protected from browser tampering |
| Local configurable simulator | Implemented; browser-local only |
| Energy/environment/occupancy metrics | Dashboard live local counters plus seeded analytics; complete period comparisons not implemented |
| Configurable anomalies and deduplication | Energy, CO₂ and temperature thresholds; deduplicated open alert per category/location |
| Alert lifecycle | New → Acknowledged → Resolved stored locally |
| Role-based access and audit | Demo identity only; no secure role enforcement or audit backend |
| Exports | PDF and Word tables include source distribution, manual history and disclosure; CSV/XLSX exports and report source filters remain |
| DynamoDB/SNS/IAM/EC2 | Design and setup docs only; no adapters/resources created |
| Dotted globe | 2,600 point Canvas globe; reduced-motion support |

## Non-functional requirements

Use responsive layout, keyboard focus styles, reduced-motion behavior, validated telemetry and no individual occupancy identifiers. Production availability, security, retention and authorization require a backend and operational policy.
