# ETL

Incremental SQLite warehouse with schema checks, quarantine, deduplication and replay validation.

## Run
`python -m pip install -r requirements.txt`

`python main.py`

## Limitations
Local SQLite only; no concurrent production loads.

## Your practice task
Add a third batch with older versions and prove that it cannot overwrite newer records.

## Disclosure
ChatGPT generated the starter implementation, documentation and initial execution. Personally rerun, review and modify before claiming as your own work. Record your changes and results.
