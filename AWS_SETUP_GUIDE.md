# AWS setup and security notes

This repository has no AWS SDK adapter, SNS publisher, deployment files or created resources. Do not enable cloud mode until adapters are implemented and verified. `AWS_DYNAMODB_DESIGN.md` is a manual schema plan.

## Least privilege

Use an EC2 instance profile with only required table `GetItem`, `Query`, `PutItem`, `UpdateItem` and `ConditionCheckItem` actions on the named table and index ARNs. Grant `sns:Publish` only to the specific notification topic ARN. Grant no IAM administration, table creation/deletion, wildcard resources or long-lived access keys. Keep application roles (Admin, Facility Manager, Viewer) enforced by the API; AWS IAM authorizes the service process, not campus users.

## SNS

Create topic/subscriptions manually after approval. Publish critical HVAC, energy wastage, poor-air, sensor failure and critical occupancy events with alert ID, severity, location and recommendation only. Add dedupe and retry policy in the server adapter.

## EC2 deployment outline

1. Create a supported Linux EC2 instance in a private subnet where possible; allow inbound HTTPS only through an approved load balancer or restricted ingress.
2. Install the documented runtime and application dependencies; deploy an immutable release artifact.
3. Attach the least-privilege instance profile. Never put AWS keys in source, browser variables or AMIs.
4. Configure server-side environment: `APP_ENV=production`, `TELEMETRY_BACKEND=dynamodb`, `NOTIFICATION_BACKEND=sns`, table/topic names, region and API settings. These flags are future design targets, not functional adapters today.
5. Run the backend under a process manager, terminate TLS at the approved endpoint, restrict security group egress, ship logs and health checks, and verify backups/alarms.

No deployment or AWS resource changes have been performed.
