# COOLOPS — MASTER BUILD PROMPT

## Role
Act as a senior full-stack engineer, data engineer, ML engineer, UI/UX designer, QA engineer, and research-oriented software architect. Build CoolOps as a complete, reproducible application—not a mockup or a collection of disconnected screens.

## 1. Mandatory project location
Create and work only in:

`C:\Piuushuhh\Evs_Project`

The target folder has already been checked and is writable by this session. It is currently empty. Do not create the project under the user profile, Desktop, Documents, another drive, or a temporary directory. Keep all project source, processed data, model artifacts, tests, documentation, and generated reports under this root. Use a system temp directory only for transient downloads/extraction when absolutely necessary, then move verified project assets into the project root.

Do not change Windows ACLs, disable Windows security, request administrator privileges unnecessarily, or attempt to bypass a managed sandbox restriction. If network access is unavailable, report the exact error and stop the dataset/dependency phase; do not pretend downloads or installs succeeded and do not silently switch to fabricated data.

## 2. Execution order — do not skip
1. Recheck working directory, filesystem write access, Python, Node, npm, Git, disk space, and network access.
2. Acquire the real primary dataset and required documentation.
3. Install and verify prerequisites and project dependencies.
4. Audit and preprocess the downloaded data.
5. Design and implement the backend, ML pipeline, database, and APIs.
6. Implement the frontend and connect it to real backend data.
7. Integrate the end-to-end workflows.
8. Run tests, fix defects, and verify the application.
9. Finish documentation, reproducibility instructions, and handoff report.

Provide factual milestone updates. Never claim a phase is complete without evidence such as downloaded files, command output, test output, or a successful build.

## 3. Phase 0 — environment audit
The machine has previously reported Python 3.12.10, Node.js 24.21.0, npm 11.19.0, and Git 2.56.1. Recheck these values rather than assuming they are unchanged. Reuse working installations. Check available disk space before downloading the primary energy file (approximately 561.93 MB on the official record, before extraction).

Use PowerShell commands appropriate for Windows. Create the project virtual environment at `.venv`. Keep the project portable and document exact versions in lock/requirements files.

## 4. Primary dataset — I-BLEND
Use the official I-BLEND collection as the primary data source:

Collection DOI: https://doi.org/10.6084/m9.figshare.c.3893581
Collection landing page: https://springernature.figshare.com/collections/I-BLEND_a_campus_scale_commercial_and_residential_buildings_electrical_energy_dataset/3893581

The collection describes seven buildings at IIIT-Delhi and includes electricity consumption, occupancy, and an institute calendar. The associated records are:

| Asset | Official record | Direct Figshare file URL | Listed size |
|---|---|---|---:|
| Energy dataset of IIITD | https://doi.org/10.6084/m9.figshare.6007637 | https://springernature.figshare.com/ndownloader/files/10797959 | 561.93 MB |
| Occupancy dataset of IIITD | https://doi.org/10.6084/m9.figshare.6007652 | https://springernature.figshare.com/ndownloader/files/10797971 | 4.16 MB |
| IIITD semester calendar | https://doi.org/10.6084/m9.figshare.6007634 | https://springernature.figshare.com/ndownloader/files/10797956 | 8.01 kB |
| Weather data at IIITD and Delhi IGIA airport | https://doi.org/10.6084/m9.figshare.6007649 | https://springernature.figshare.com/ndownloader/files/12470675 | 46.74 kB |

The four item pages currently identify the licence as CC0. Verify the licence and metadata on the live item pages at download time and preserve the attribution/citation regardless.

### Dataset acquisition requirements
- Prefer the official Figshare API/collection metadata to enumerate files and verify the official records.
- The direct official file URLs above may be used as a fallback.
- Download the energy, occupancy, calendar, and weather records. The energy file is large; check free disk space first.
- Save originals under `data/raw/iblend/` with source filenames unchanged.
- Record the retrieval timestamp, DOI, source URL, original filename, byte size, SHA-256 checksum, licence, and download status in `data/metadata/iblend_manifest.json`.
- Verify that archive files open and extract correctly. Do not trust HTTP success alone.
- Preserve original README files and data dictionaries. Read the data documentation before inferring units, timestamps, sampling rates, building mappings, or meanings of occupancy fields.
- Do not claim that all channels have identical time coverage or frequency; determine coverage from the data.
- If network is blocked, stop here and report the exact blocked host/error plus the manual download links above. Do not continue to later phases until the real files are available, unless the user explicitly approves a code-only scaffold without data.

Suggested folders:

```text
data/
  raw/iblend/
  processed/
  external/cea/
  metadata/
```

## 5. Secondary dataset — optional ASHRAE benchmark
Optional only; the project must not depend on it:
https://www.kaggle.com/competitions/ashrae-energy-prediction/data

Check whether Kaggle CLI is installed and authenticated, and whether competition terms have been accepted. Do not request, print, or commit API tokens. Do not bypass Kaggle access controls. ASHRAE should be used for a separate energy-forecasting benchmark only; do not claim it contains I-BLEND-style occupancy labels.

## 6. Official carbon-factor source
Official CEA CO2 Baseline Database page:
https://cea.nic.in/cdm-co2-baseline-view?lang=en&mappingId=234

The page has listed Version 22.0 at the time this specification was prepared. Download the latest available workbook and its official user guide into `data/external/cea/`. Verify version, fiscal year, units, methodology, and applicability from the actual documents. Do not hardcode an arbitrary grid factor or apply a current factor automatically to all historical periods. Store factor, unit, year, version, source file, and calculation assumptions in the database and report.

If a suitable factor cannot be verified, let the user configure one and mark the CO2 result as an estimate. Make units explicit.

## 7. Software prerequisites and stack

### Backend
- Python 3.12 (reuse the available compatible Python)
- FastAPI
- Uvicorn
- Pandas
- NumPy
- SciPy only if needed
- Scikit-learn
- Joblib
- Pydantic and Pydantic Settings
- python-multipart
- python-dotenv
- OpenPyXL
- Pytest
- HTTPX
- PyArrow only if Parquet support is used

Create `backend/requirements.txt` and, if useful, a root requirements file. Pin compatible versions after successful installation. Do not install PyTorch or TensorFlow; they are unnecessary for the planned classical ML baseline.

### Frontend
- React
- TypeScript
- Vite
- Tailwind CSS
- Recharts
- Lucide React
- React Router
- Vitest and React Testing Library for useful tests

Use npm and commit the package lockfile. Avoid unnecessary dependencies and avoid adding paid APIs.

## 8. Product identity and research focus

Product: **COOLOPS**  
Tagline: **Waste less energy. Stay cool. Save more.**

Description: an occupancy-aware building energy intelligence platform for colleges, hostels, and facilities teams. It analyzes electricity and occupancy patterns to identify unusual energy consumption during verified unoccupied periods, explain the evidence, suggest checks, and track subsequent energy changes.

### Main USP
**Occupancy-aware energy-waste detection.**

Example: a building has occupancy recorded as zero while electricity use is repeatedly much higher than the expected level for comparable nighttime periods. CoolOps flags the pattern and suggests investigating schedules, HVAC operation, lighting, or standby loads. The system must not claim to know the exact appliance or cause unless the dataset provides evidence for it.

### Research question
“Does incorporating occupancy and academic-calendar information into building energy analysis reduce false-positive after-hours energy-waste alerts compared with consumption-only analysis?”

Keep the feature scope limited to the five capabilities below. Do not build authentication, billing, IoT controls, chatbot agents, or unnecessary integrations.

## 9. Five core capabilities

### Feature 1 — Smart energy data import
- Support the preprocessed I-BLEND data and standard user CSV uploads.
- Provide CSV upload, building selection, timestamp/energy column mapping, unit selection, preview, validation, and import summary.
- Detect malformed timestamps, duplicates, missing intervals, negative/invalid readings, and incompatible units.
- Clearly show warnings and rows accepted/rejected.
- Never silently discard records or assume unknown units.

### Feature 2 — Building energy dashboard
- Building selector and date-range filters.
- Total energy, average daily energy, hourly/daily trends, and building comparisons.
- Occupied versus unoccupied energy views when occupancy data is valid.
- Comparisons across selected time windows.
- All metrics must come from the real backend dataset or user imports. No fake production metrics or fabricated dashboard numbers.

### Feature 3 — Occupancy-aware energy-waste detection (main USP)
Build two comparable approaches:

**Model A: consumption-only** — historical energy, lagged energy, hour, weekday, weekend, and available calendar features.

**Model B: occupancy-aware** — Model A features plus validated occupancy count/occupied indicator and relevant calendar context.

Use a sensible expected-consumption baseline, such as RandomForestRegressor or HistGradientBoostingRegressor. Derive deviations/residuals and apply a transparent threshold and/or Isolation Forest where useful. Avoid adding multiple models without justification.

Each alert must expose building, timestamp/window, actual consumption, expected consumption, excess estimate, occupancy evidence/status, anomaly severity/score, reason, and recommended investigation. A model score is not proof of energy waste. Do not infer that missing occupancy means zero occupancy. If occupancy is unavailable, label the result as consumption-only and do not call it occupancy-aware.

### Feature 4 — Explainable recommendations and intervention tracking
Use transparent, versioned if/then rules. Examples:
- Verified zero occupancy plus elevated consumption: inspect HVAC schedules and standby loads.
- Repeated nighttime elevation: review overnight operating schedules.
- Repeated weekend elevation: review weekend operating schedules.

Every recommendation must show its trigger evidence and source readings. Allow a user to record an intervention with status `proposed`, `in_progress`, `completed`, or `not_applicable`, date, note, building, and linked alert/recommendation. Persist the history.

Do not say an intervention caused savings just because consumption later changed.

### Feature 5 — Energy savings and CO2 impact
- Compare a post-intervention period with an expected baseline.
- Account for comparable time periods, weekday/weekend patterns, occupancy, and weather where reliable and available.
- Show baseline expected energy, actual energy, estimated difference in kWh, percentage difference, uncertainty/caveats, and estimated CO2 impact.
- Distinguish potential, estimated, and verified savings. Only use “verified” where the evaluation design and real intervention evidence justify it.
- Use the documented, configurable CEA factor and expose the source/version/year/units.

## 10. Optional forecasting — secondary priority
Only implement after the five core capabilities work. Build a simple short-term building-level forecast using temporal features and available contextual variables. Report MAE, RMSE, and WAPE where valid. Use chronological splits; never randomly shuffle time series or leak future observations. If data coverage is insufficient, omit forecasting rather than inventing results.

## 11. Data engineering and preprocessing
Before ML development, inspect actual files and create `docs/DATA_AUDIT.md` and `docs/DATA_DICTIONARY.md`.

Audit:
- formats, filenames, schemas, datatypes, timestamp timezone/epoch interpretation, units, sampling intervals, building identifiers, measurement coverage, missingness, duplicates, invalid readings, occupancy coverage, calendar coverage, and weather coverage.
- preserve original raw data as read-only inputs.
- create repeatable scripts `scripts/download_dataset.py`, `scripts/audit_dataset.py`, and `scripts/preprocess_dataset.py`.
- use a canonical internal schema with only fields supported by the raw files: timestamp, building_id, power_w, interval_seconds, energy_kwh, occupancy_count, occupied_flag, hour, weekday, weekend, month, calendar_status, weather_features, and data_quality_flags.
- never populate unsupported fields with fabricated values.
- use `Asia/Kolkata` for display if appropriate, but determine the source timezone and timestamp semantics from documentation/data before converting. Store timezone-aware timestamps consistently.
- derive interval energy correctly. If power is average watts over interval duration Δt seconds, `energy_kwh = power_w * Δt / 3_600_000`. Account for irregular sampling and gaps; do not assume all samples are one minute apart unless confirmed.
- align occupancy data only after confirming its semantics and timestamps. Aggregate/join time-aware. Missing occupancy must stay unknown, not be converted to zero.
- avoid interpolating long gaps as if they were measured facts. Add data-quality flags.
- save analytics-ready data in Parquet if appropriate, plus a processing manifest with input/output hashes and transformation parameters.
- keep large raw data out of Git. Keep scripts, schemas, manifests, and provenance in Git.

## 12. Research methodology and evaluation
Implement reproducible experiments comparing:
1. Simple historical/time-of-week baseline.
2. Consumption-only model.
3. Occupancy-aware model.

For forecasting (if implemented): MAE, RMSE, WAPE.

For anomaly evaluation: precision, recall, F1, false-positive rate, and detection workload where meaningful.

Important limitation: I-BLEND does not automatically provide ground-truth labels for actual energy-waste incidents. Do not label every statistical anomaly as a confirmed waste event. For controlled model testing, create a separate synthetic anomaly-injection experiment with explicit labels and keep it separate from real observational findings. Never modify the original raw dataset. Clearly report synthetic results as synthetic; do not present them as real-world verified performance.

Use chronological train/validation/test splits. Where feasible, evaluate on a held-out building to assess generalization. Save configs, random seeds, metrics, plots, model cards, and split definitions in `research/`. Do not fabricate accuracy, emissions reductions, or savings figures.

## 13. Backend architecture
Use FastAPI + SQLite for metadata and transactional records. Keep large time-series data in Parquet or another appropriate analytical format; do not insert millions of raw samples into SQLite without performance analysis.

Suggested structure:

```text
backend/
  app/
    main.py
    config.py
    database.py
    api/
      health.py
      buildings.py
      uploads.py
      analytics.py
      anomalies.py
      recommendations.py
      interventions.py
      impact.py
      reports.py
    services/
      ingestion.py
      validation.py
      energy_analytics.py
      occupancy_analysis.py
      anomaly_detection.py
      recommendation_engine.py
      impact_calculator.py
      reporting.py
    ml/
      features.py
      baseline.py
      train.py
      predict.py
      evaluate.py
    models/
      database_models.py
      schemas.py
  tests/
  requirements.txt
```

Expose working, typed, documented endpoints. At minimum:
- `GET /api/health`
- `GET /api/buildings`
- `GET /api/dashboard`
- `POST /api/uploads`
- `GET /api/anomalies`
- `GET /api/recommendations`
- `POST /api/interventions`
- `GET /api/impact`
- `GET /api/reports`

Adapt routes if needed, but do not leave placeholder handlers. Include validation, logging, error handling, safe CSV processing, and persisted records.

## 14. Database design
Create tables or equivalent persistent entities for:
- buildings
- dataset_imports
- anomalies
- recommendations
- interventions
- emission_factors
- analysis_jobs
- model_runs/evaluation_results

For large readings, maintain references to partitioned Parquet files or an analytical store. Use repeatable schema initialization or migrations. Handle timestamps consistently.

## 15. Frontend and visual design
Use React + TypeScript + Vite + Tailwind + Recharts + Lucide React + React Router.

Visual direction: premium, restrained energy-intelligence SaaS. Use deep charcoal/dark navy, refined green accents, neutral high-contrast typography, clean data cards, readable charts, consistent spacing, responsive layouts, and meaningful loading/empty/error states. Avoid generic college-project styling, oversized headings, meaningless gradients/glows, excessive animations, decorative 3D, crowded layouts, fake metrics, and inert buttons.

Required pages:
1. **Overview** — building/date filters, energy summary, occupancy-aware insights, recent alerts, trends, savings overview.
2. **Energy Explorer** — real energy charts, occupied/unoccupied comparisons, building comparison, date filtering.
3. **Alert Center** — active anomalies, filters, building, actual vs expected energy, occupancy evidence, explanation, suggested investigation.
4. **Recommendations & Interventions** — recommendation evidence, action status, intervention history, before/after comparison.
5. **Impact Report** — estimated saved energy, CO2 estimate, period, emission-factor provenance, export.

Use reusable components, mobile-responsive layouts, accessible controls, and clear no-data states. All screens must use real backend APIs. Never seed fake numbers into the production UI. Synthetic fixtures may be used only in tests and must be labelled.

## 16. Complete repository layout
Create a clean structure along these lines:

```text
Evs_Project/
  backend/
  frontend/
  data/
    raw/iblend/
    processed/
    external/cea/
    metadata/
  models/
    trained/
    evaluation/
  scripts/
  research/
    experiments/
    results/
    figures/
  docs/
    ARCHITECTURE.md
    DATA_AUDIT.md
    DATA_DICTIONARY.md
    API_DOCUMENTATION.md
    ML_METHODOLOGY.md
    RESEARCH_METHODOLOGY.md
    LIMITATIONS.md
  tests/
  .env.example
  .gitignore
  README.md
  start-dev.ps1
```

Adjust the layout sensibly, but preserve clear separation between raw data, processed data, code, experiments, and artifacts.

## 17. Testing and quality assurance
Backend tests:
- data schema and parser tests
- timestamp/timezone tests
- energy conversion and irregular interval tests
- missing data and duplicate handling
- occupancy alignment and unknown-occupancy tests
- model feature and train/test leakage tests
- anomaly and recommendation tests
- CEA factor/unit calculation tests
- API integration tests

Frontend checks:
- TypeScript checks
- ESLint
- Vitest/component tests for essential workflows
- production build
- API integration checks

End-to-end verification using real processed I-BLEND data:
1. start backend and frontend
2. confirm health and API connectivity
3. view dashboard metrics derived from real data
4. upload a CSV and inspect validation summary
5. run analytics and detect candidate anomalies
6. inspect alert evidence and explanation
7. create a recommendation/action record
8. record/retrieve an intervention
9. calculate estimated impact with provenance
10. verify error states and logs

Fix failures. Report exact test commands and pass/fail totals. Do not claim unrun tests passed.

## 18. Windows developer experience
Create `start-dev.ps1` to launch backend and frontend in separate PowerShell processes or windows, with clear logs and shutdown instructions. Do not hardcode user-specific paths other than locating the project root from the script. Add clear instructions for activating `.venv`, installing dependencies, preprocessing, training, evaluating, and starting the app.

## 19. Security and repository hygiene
- create `.env.example`; never create, print, or commit secrets
- `.gitignore` must exclude `.venv/`, `node_modules/`, `__pycache__/`, `.env`, local DBs where appropriate, raw large dataset files, archives, model binaries where large, temp files, and build artifacts
- do not expose API keys or private credentials
- do not bypass network or sandbox restrictions
- do not use administrator privileges unless a specific verified requirement exists
- do not delete existing work without a backup (even though the folder was initially empty, recheck before destructive changes)

## 20. Documentation
Complete:
- `README.md` — project, USP, features, screenshots, setup, run, data acquisition, training, evaluation, tests, limitations
- `docs/ARCHITECTURE.md`
- `docs/DATA_AUDIT.md`
- `docs/DATA_DICTIONARY.md`
- `docs/API_DOCUMENTATION.md`
- `docs/ML_METHODOLOGY.md`
- `docs/RESEARCH_METHODOLOGY.md`
- `docs/LIMITATIONS.md`
- `data/README.md` — provenance, licence, citations, source files, retrieval date, checksums
- `research/model_comparison.md` — experimental results and interpretation

Include source citations for I-BLEND: Rashid, H., Singh, P., & Singh, A. (2019). “I-BLEND, a campus scale commercial and residential buildings electrical energy dataset.” Scientific Data. Dataset collection DOI: `10.6084/m9.figshare.c.3893581`.

## 21. Acceptance criteria
The project is complete only when these are verified:
- [ ] Root is exactly `C:\Piuushuhh\Evs_Project`.
- [ ] Python/Node prerequisites and dependencies are verified.
- [ ] Official I-BLEND energy, occupancy, calendar, and weather assets are acquired, checksummed, and audited—or an exact network/access blocker is documented and data-dependent work remains clearly blocked.
- [ ] Actual electricity data is preprocessed.
- [ ] Occupancy is aligned only where evidence supports it; unknown occupancy remains unknown.
- [ ] Backend starts and endpoints work.
- [ ] Frontend starts and production build passes.
- [ ] Dashboard uses actual dataset-derived values.
- [ ] CSV import/validation works.
- [ ] Occupancy-aware analysis and consumption-only comparison work.
- [ ] Alert explanations show actual evidence.
- [ ] Recommendations and intervention tracking persist.
- [ ] Impact calculations expose assumptions and CEA provenance.
- [ ] Research comparisons are reproducible and avoid leakage.
- [ ] Tests are executed and results reported.
- [ ] README, methodology, dataset audit, limitations, and startup script are complete.

## 22. Final handoff report
At completion, report:
1. Exact project path.
2. Repository tree.
3. Prerequisites and versions.
4. Dataset items downloaded, sizes, checksums, licence, and audit findings.
5. Features actually implemented.
6. Models trained and artifacts produced.
7. Actual evaluation metrics and split methodology.
8. Test commands and results.
9. Backend/frontend startup commands.
10. Known limitations and incomplete items.

Clearly separate implemented, partially implemented, and blocked work. Never mark an acceptance criterion complete without verification.

## START
Begin by rechecking the working directory, folder contents, toolchain, disk space, and network connectivity. Then download and verify the official I-BLEND files before installing project dependencies or starting feature development. Follow the order above strictly.
