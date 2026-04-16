# Employee Media Indexer

Employee Media Indexer is a local Streamlit prototype for capturing, linking, reviewing, and exporting employee-related media records. The project is intended as an evaluation and handoff baseline for internal privacy, compliance, records, and IT stakeholders.

## Overview

The prototype demonstrates a simple end-to-end workflow:

- upload one or more files
- capture basic source metadata
- link assets to one or more employees
- review linked assets by employee
- browse the full asset library
- inspect the underlying prototype dataset

The current codebase is intentionally lightweight, local, and modular so it can be reviewed quickly and extended in a controlled way.

## Intended Audience

This repository is suitable for:

- internal IT teams evaluating implementation direction
- privacy and compliance teams reviewing workflow fit
- managers and sponsors assessing prototype scope and next steps

## Current Scope

The prototype currently includes:

- Streamlit multipage interface
- automatic local SQLite database initialization
- synthetic employee seed data loaded from CSV
- synthetic demo asset seed data for realistic walkthroughs
- employee lookup abstraction layer
- storage abstraction layer with a local filesystem implementation
- upload flow for one or more files
- automatic media type classification by file extension
- many-to-many employee and asset linking
- employee-based review with CSV export
- asset browser with practical filters
- read-only admin and diagnostic views

## Local Setup

Recommended environment:

- Python 3.11 or later
- isolated virtual environment

Install dependencies from the project root:

```bash
pip install -r requirements.txt
```

## Run

Start the application from the repository root:

```bash
streamlit run app.py
```

On startup, the application will:

- create the local SQLite database if it does not exist
- load synthetic employee seed data
- load synthetic demo asset data for evaluation

## Evaluation Guide

The main pages support a simple review flow:

1. `Upload Asset`
Use this page to add new asset records and link them to one or more employees.

2. `Search By Employee`
Use this page to review linked assets for a selected employee and export the result as CSV.

3. `Asset Browser`
Use this page to inspect the broader asset library with simple operational filters.

4. `Admin View`
Use this page to inspect row counts, summary breakdowns, and the underlying prototype tables.

## Repository Structure

```text
employee-media-indexer/
|-- app.py
|-- requirements.txt
|-- README.md
|-- .gitignore
|-- data/
|   |-- employees_seed.csv
|   `-- assets_seed.csv
|-- docs/
|   |-- architecture.md
|   `-- handover_notes.md
|-- pages/
|   |-- Upload Asset.py
|   |-- Search By Employee.py
|   |-- Asset Browser.py
|   `-- Admin View.py
|-- src/
|   |-- db.py
|   |-- employee_service.py
|   |-- storage_service.py
|   |-- asset_service.py
|   |-- demo_data_service.py
|   |-- service_registry.py
|   `-- ui.py
`-- uploads/
```

## Prototype Limitations

The current implementation is intentionally limited:

- local-only storage in the `uploads/` folder
- local SQLite database rather than managed infrastructure
- synthetic employee and asset data rather than live enterprise systems
- no authentication, authorization, or audit trail
- no malware scanning, background processing, or large-file workflow handling
- no retention, legal hold, or formal case-management workflow support
- no deployment packaging, monitoring, backup, or operational support model

## Suggested Production Enhancements

Likely next steps for a production implementation include:

- integrate with a live directory source such as Microsoft Graph or LDAP
- replace local file storage with an approved enterprise storage platform
- add SSO, role-based access control, and audit logging
- introduce privacy, records, and legal workflow handling
- add stronger validation, error handling, and operational safeguards
- add deployment automation, observability, and automated tests

## Additional Documentation

- `docs/architecture.md` explains the current design and extension points.
- `docs/handover_notes.md` summarizes production considerations and recommended next steps.
