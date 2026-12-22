# AWS DynamoDB design (manual setup only)

No AWS resources are created by this project. Use on-demand capacity initially and enable encryption, point-in-time recovery, alarms and retention controls before production.

| Table | Partition key | Sort key | Important attributes / access |
|---|---|---|---|
| CampusBuildings | `campusId` | `buildingId` | name, location, floors, category, hours, status; query campus directory |
| CampusRooms | `buildingId` | `roomId` | floorId, type, capacity; GSI `floorId` + `roomId` for floor room listing |
| CampusSensors | `buildingId` | `sensorId` | roomId, type, unit, status, lastSeen; GSI `roomId` + `sensorId` |
| TelemetryReadings | `sensorId` | `timestampEventId` | buildingId, roomId, type, value, unit, eventId (conditional put on eventId); GSI `buildingId` + `timestampEventId` for building range queries |
| CampusAlerts | `campusId` | `detectedAtAlertId` | category, severity, location IDs, status, value, threshold, recommendation; sparse GSI `status` + `detectedAtAlertId` |
| FacilityScorecards | `buildingId` | `periodTypePeriodStart` | formulaVersion, metrics, recommendations; query building periods |
| ApplicationAuditLogs | `actorId` | `timestampEventId` | action, resource, outcome, requestId; GSI `resourceId` + `timestampEventId` |

Use ISO-8601 UTC timestamps and stable IDs. Avoid PII. Add TTL only to telemetry/audit after retention policy approval. Ensure idempotency via conditional writes and write alert transitions as updates with condition expressions.

## Example items

```json
{"campusId":"CAMPUS-01","buildingId":"BLD-01","name":"Science Hall","location":"Westlake","status":"Online"}
{"sensorId":"SNS-2048","timestampEventId":"2026-12-22T10:00:00Z#evt-1","buildingId":"BLD-01","type":"co2","value":612,"unit":"ppm","eventId":"evt-1"}
```

## AWS Console procedure

For each table, open DynamoDB → Create table, enter the listed primary keys, then configure GSIs from the table above under Indexes. Use on-demand billing and encryption at rest. Add TTL only when a retention attribute and approved retention duration exist. Populate a non-production sample manually, then test campus/building, time-range, alert-state and report period query patterns. Do not scan telemetry tables for dashboard reads; use the listed keys/indexes and bounded time ranges.
