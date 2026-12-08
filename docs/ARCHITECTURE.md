# Architecture

The data pipeline reads immutable I-BLEND ZIP extractions and writes hourly Parquet. FastAPI reads Parquet for analytical queries and SQLite for alerts, interventions, imports and emission factors. React fetches the API through Vite's development proxy. Model artifacts are joblib files under `models/trained`.

The processed Parquet file carries occupancy provenance and source metadata. Charts load as a separate frontend chunk on the dashboard and explorer pages.
