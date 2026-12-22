# Smart-Campus Telemetry Federation & Facility Efficiency Analytics

**Project:** CC0406

Siloed building-management streams make it hard to identify energy waste and degraded indoor environmental quality. This project is a React frontend with a persistent browser-local telemetry provider and simulator, plus service boundaries for a future API. It presents buildings, sensor readings, analytics and alerts without storing personal occupancy identities.

## Implemented in this repository

- Responsive campus dashboard with seeded building/energy/environment/occupancy examples and current local sensor/alert metrics.
- LocalStorage-backed hierarchy seed, sensor status, timestamped telemetry, threshold settings and alert lifecycle.
- Simulator scenarios: normal, high energy, HVAC inefficiency, poor air, high occupancy, disconnected sensor and after-hours activity.
- Input checks, event-ID deduplication and rule-based energy/CO₂/temperature anomalies.
- Structured PDF and Word report downloads with campus, building, alert, sensor and recent telemetry tables.

## Current limits

No API server, real device connection, secure auth, server-side roles, audit log, scorecard calculation service or AWS adapter is included. Example charts and some building figures remain seed data. Browser storage is local to one browser profile and is not suitable for multi-user or production deployment.
