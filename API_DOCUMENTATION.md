# API documentation

The repository has frontend Axios clients only; no server endpoints are implemented here. Base URL defaults to `http://localhost:8000/api/v1` (`VITE_API_BASE_URL`). Current client assumptions:

| Method | Path | Client |
|---|---|---|
| POST | `/auth/login` | authService |
| GET | `/auth/me` | authService |
| GET, POST | `/buildings`, `/buildings/{id}` | buildingService |
| GET | `/sensors`, `/sensors/{id}` | sensorService |
| GET | `/telemetry`, `/sensors/{id}/readings` | telemetryService |
| GET, PATCH | `/alerts`, `/alerts/{id}/acknowledge`, `/alerts/{id}/resolve` | alertService |
| GET | `/analytics/dashboard`, `/analytics/energy`, `/analytics/environment`, `/analytics/occupancy` | analyticsService |
| GET | `/reports`, `/reports/{id}/download` | reportService |

These are unverified integration assumptions, not a claim of working backend routes. Local mode calls `localCampus` for dashboard, building, sensor and alert reads. In production, define request/response schemas, pagination, UTC time range parameters, role checks, idempotency and consistent error payloads before enabling `VITE_USE_MOCKS=false`.

## Browser-local service operations

The current local provider exposes `getSensors`/`checkSensorHealth`, `ingest`, `validateManualReading`, `submitManualReadings`, `verifyManualReading`, `setSensorLifecycle`, `getDataQuality`, and maintenance ticket create/update methods. The manual-upload page currently parses CSV text only. These operations persist to localStorage and do not represent API endpoints or a security boundary. Admin review buttons are therefore demo behavior; a real API must enforce manager submission and reviewer authorization independently.
