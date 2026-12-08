# API

The interactive OpenAPI specification is at `/docs`. Endpoints: `GET /api/health`, `/api/buildings`, `/api/dashboard?building=&start=&end=`, `/api/anomalies`, `/api/recommendations`, `/api/interventions`, `/api/impact`, `/api/reports`; `POST /api/uploads` accepts CSV file plus timestamp/value column, unit and building form fields; `POST /api/interventions` accepts building, recommendation, status, action and optional effective date. Status is Proposed, In progress, Completed or Not applicable.

Dashboard responses include `occupancy_provenance_counts` and hourly occupancy value, status, provenance, source file, latest source timestamp, alignment method, contributing observation count and quality flags. Unknown occupancy is never interpreted as zero. Upload summaries return valid hourly rows and data-quality warning counts.

`PATCH /api/interventions/{id}` accepts `{"status":"Proposed|In progress|Completed|Not applicable"}` and returns the updated intervention. An invalid status returns 422; an unknown id returns 404.
