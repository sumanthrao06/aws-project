# User guide

Run the app locally, sign in using the demo form, and use the sidebar to browse campus pages. The login is a visual demo and accepts any valid email plus a password of six or more characters; it is not secure authentication.

Open **Settings → Sensor simulator** to select a scenario, start or stop continuous readings, or generate one batch. Configure interval and threshold values, then save. The dashboard counters refresh from local storage. Generated high energy, CO₂ and temperature conditions can create alerts. In **Alerts**, acknowledge a new item or resolve it; resolving removes the deduplication lock so a later event may create a new alert. Use **PDF** or **Word** on the dashboard to download a formatted report with campus summary, building performance, alert history, sensor inventory and recent telemetry tables.

Local records persist in the current browser profile. Clearing site storage removes them. Occupancy values are aggregate counts only.

## Sensor health and manual readings

Open **Sensors** for heartbeat age, latest reading, battery/calibration information and the sensor profile. The Settings page has separate suspected and confirmed offline delays. A late heartbeat becomes **Warning** first; after the offline threshold it becomes **Offline** and creates a deduplicated sensor alert. Use **Ticket** beside a device or open **Maintenance** to create a local work ticket. In a sensor profile, use **Online** after a recovered device resumes valid telemetry; its outage event remains in history.

Open **Manual data** to enter an individual metric or select a CSV with headers `buildingId,floorId,roomId,metricType,value,unit,recordedAt,reason,notes`. Review the preview and validation messages before submitting valid rows. Each accepted row is marked MANUAL and PENDING. The demo Admin can approve or reject; a rejection requires a reason, and approval never changes the MANUAL source. XLSX files and attachments are not supported in this local version.

**Data quality** explains source mix and the operational score. The missing-data percentage currently uses offline sensor share because the demo has no sampling schedule per device. It is not a guarantee of measurement accuracy. User roles are only demo UI state; the absent API cannot enforce authorization.
