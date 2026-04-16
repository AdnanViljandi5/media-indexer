# Architecture Overview

## Purpose

This repository implements a local prototype for indexing and reviewing employee-related media assets. The design favors clarity, low setup overhead, and clean replacement points for future enterprise integrations.

## Runtime Design

The current solution uses four main layers:

- Streamlit pages for user interaction
- service modules under `src/` for business logic
- SQLite for local structured data storage
- local filesystem storage for uploaded files

The UI layer is intentionally thin. Most workflow behavior is handled in service modules so that storage, lookup, and data-loading concerns can evolve independently.

## Application Flow

At startup, the application:

- initializes the SQLite database
- ensures synthetic employee seed data is available
- ensures synthetic demo asset data is available

During normal use, the main workflow is:

1. upload one or more files with source metadata
2. save file content through the storage service
3. create asset records in SQLite
4. create employee link records as needed
5. review or export linked assets by employee

## Repository Modules

Key modules in `src/`:

- `db.py`
Creates the database connection and schema.

- `employee_service.py`
Defines the employee lookup contract and the current CSV and SQLite-backed implementation.

- `storage_service.py`
Defines the storage contract and the current local filesystem implementation.

- `asset_service.py`
Handles asset creation, linking, retrieval, and filterable asset listing.

- `demo_data_service.py`
Loads synthetic demo asset data and associated employee links for evaluation.

- `service_registry.py`
Provides the active service implementations in one place.

- `page_shell.py`
Applies the shared Streamlit page setup and UI shell.

## Database Structure

The SQLite database is created in `data/employee_media_indexer.db`.

### `employees`

Purpose:

- stores employee records used for lookup and linking

Fields:

- `id`
- `full_name`
- `work_email`
- `department`

### `assets`

Purpose:

- stores uploaded asset metadata and storage details

Fields:

- `id`
- `file_name`
- `file_path`
- `media_type`
- `platform`
- `source_label`
- `uploader`
- `upload_date`
- `notes`
- `storage_provider`
- `storage_path`
- `external_file_id`
- `web_url`

### `asset_employee_links`

Purpose:

- stores many-to-many links between assets and employees

Fields:

- `id`
- `asset_id`
- `employee_id`

### Integrity Notes

- `employees.work_email` is unique to prevent duplicate seed inserts
- `(asset_id, employee_id)` is unique to prevent duplicate link rows
- `assets.external_file_id` is unique when present to support idempotent demo seeding

## Storage Abstraction

The storage layer is implemented in `src/storage_service.py`.

Current implementation:

- `StorageService` defines the contract
- `LocalStorageService` saves files into `uploads/`

Returned metadata:

- `file_path`
- `storage_provider`
- `storage_path`
- `external_file_id`
- `web_url`

This keeps file-handling concerns out of the UI and asset workflow code.

## Employee Directory Abstraction

The employee lookup layer is implemented in `src/employee_service.py`.

Current implementation:

- `EmployeeService` defines the contract
- `CsvSQLiteEmployeeService` loads synthetic employees from `data/employees_seed.csv`
- the same service supports search by name or work email

This keeps the rest of the application independent from any specific identity source.

## Extension Path

### Microsoft 365

Potential future integration points:

- Microsoft Entra ID or Microsoft Graph for employee lookup
- SharePoint or OneDrive for file storage
- Purview-aligned retention and governance controls

Typical production changes:

- tenant-aware authentication and authorization
- secure configuration and secret management
- stable external file identifiers and review URLs
- audit logging and operational monitoring

### Google Drive and Google Workspace

Potential future integration points:

- Google Drive for file storage
- Google Workspace directory or internal identity services for employee lookup

Typical production changes:

- API-backed upload implementation in the storage layer
- stable Drive file IDs and URLs stored in asset metadata
- permission handling aligned with the organization's workspace model

### Company Directory Integration

The current employee seed file can be replaced with:

- Microsoft Graph
- LDAP or Active Directory-backed services
- internal HR or identity APIs

This change should primarily affect the employee service implementation and related configuration.

### OneTrust or Privacy Workflow Integration

Future workflow integration could support:

- request or case identifiers
- review-session tracking
- controlled exports
- audit-ready evidence handling

That would require additional workflow and case-management models beyond the current schema.

## Summary

The current architecture is intentionally modest: local UI, local database, local storage, and clear seams for replacement. Its value is in demonstrating workflow direction while keeping the implementation understandable and adaptable.
