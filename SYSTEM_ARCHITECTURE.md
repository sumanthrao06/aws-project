# System architecture

## Present implementation

```text
React 19 / Vite UI
  ├─ React Router, Motion, Recharts
  ├─ localCampus provider ── browser localStorage (CC0406 development data)
  └─ dataProvider / Axios service modules ── future FastAPI API (not present)
```

`localCampus` owns local buildings, sensors, readings, settings and alerts. `ingest` validates known sensor, non-negative finite value and timestamp, rejects duplicate event IDs, normalizes an ISO timestamp and evaluates configured rules. Alert keys deduplicate an ongoing category/location condition; resolving allows a later event to create a new alert.

## Local health and manual-data behavior

Sensor heartbeat age is compared with configurable `sensorWarningMinutes` and `sensorOfflineMinutes`. The warning state means failure is suspected; the offline state and deduplicated alert are applied only after the confirmed threshold. A valid sensor event updates communication time and records recovery separately. Consecutive identical values can move a sensor to Warning and then Malfunctioning. Battery under 20% and expired calibration produce warnings. These are local polling checks and are not a server-side scheduler.

Manual submissions are stored separately from sensor telemetry with `sourceType: MANUAL`, uploader, recorded/upload timestamps and PENDING/APPROVED/REJECTED status. Review updates verification metadata without changing source. CSV rows are previewed before valid rows are submitted. XLSX parsing and attachment storage are not included.

## Data-quality calculation in local mode

The displayed score is an operational index: `35% × source score + 30% × freshness + 20% × sensor availability + 15% × manual verification`. Source factors are automated 1.00, manual 0.70, estimated 0.55 and simulated 0.40. Freshness per sensor is `max(0, 1 − heartbeat age / 60 minutes)` and is zero for offline sensors. Availability is online plus warning sensors divided by all sensors. Verification is approved manual readings divided by manual readings, or 100% where there are no manual records. Missing data is only an offline-sensor availability proxy because the current app has no declared per-sensor sampling contract. This score is not a measurement accuracy guarantee.

## Target cloud boundary (not implemented)

FastAPI service interfaces should sit between the UI and persistence/notifications. A DynamoDB telemetry adapter and SNS publisher can then be added behind provider interfaces. Never let browser code hold AWS credentials. Application roles must be checked by the API and remain separate from the EC2 instance IAM role.

## Metrics and units

- Building energy values in current sample data are shown as kWh, but the source sample has no explicit period. Total is the sum of sample building values; it must not be labeled daily until the source interval is defined.
- The displayed building efficiency score is a supplied seed value, not derived locally. Do not treat it as a calibrated engineering KPI.
- CO₂ is ppm; temperature is °C; humidity and utilization are percent; occupancy is an aggregate count.
- A future scorecard should define normalized energy intensity (kWh/m² and interval), HVAC share (HVAC kWh / total kWh), after-hours use (off-hours kWh / total kWh), utilization (occupied room capacity / available capacity), and environmental score with documented ranges and weights.

The current reports disclose local source composition, manual verification, offline sensors, rejected invalid readings and duplicates. Seed values are marked SIMULATED. Manual and sensor readings appear in separate report sections.
