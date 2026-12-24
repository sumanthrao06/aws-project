# Smart-Campus Telemetry Federation & Facility Efficiency Analytics

Local-mode demonstration (`AWS_ENABLED=False`, `LocalJsonStore`) for **CAMPUS-01** (`BLD-01`–`BLD-04`). Provisioned AWS resources in `ap-south-1` (Account `334156771413`) remain untouched for future activation once AWS Organization / SCP restrictions are lifted.

## Manual Upload Provenance
CSV uploads via `POST /api/v1/ingestion/manual-csv` are tagged **Manually Uploaded** and unverified (`sourceType: MANUAL_UPLOAD`, `verificationStatus: UNVERIFIED`).

## Run Backend & Tests
1. `.\.venv\Scripts\Activate.ps1`
2. `python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 5000`
3. `python -m pytest .\backend\tests -v`
