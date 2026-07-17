# CleanSheet

A full-stack CSV and Excel data cleaning application built with React, TypeScript, FastAPI, pandas, and openpyxl.

## Overview

CleanSheet lets users:

- upload CSV and XLSX files;
- analyze spreadsheet structure and data quality;
- identify missing cells, invalid emails, and duplicate rows;
- select deterministic cleaning rules;
- preview cleaned data before downloading;
- download the cleaned spreadsheet;
- download a separate CSV cleaning report.

## Screenshot

![CleanSheet dashboard](docs/cleansheet-dashboard.png)

## Features

- drag-and-drop CSV and XLSX upload;
- 10 MB upload limit;
- file analysis and first-ten-row preview;
- empty-cell detection;
- email-column detection and invalid-email reporting;
- exact duplicate detection;
- whitespace normalization;
- name normalization;
- email normalization;
- phone-number normalization;
- exact and normalized duplicate removal;
- fully empty row removal;
- before-and-after cleaning preview;
- cleaned CSV and XLSX downloads;
- CSV cleaning report download;
- responsive interface;
- in-memory file processing;
- automated backend tests.

## Cleaning Rules

The cleaning rules are deterministic and apply only when the matching option is enabled.

- Trim whitespace: removes surrounding whitespace and collapses internal whitespace in string values.
- Normalize names: title-cases values in columns whose names look like name fields.
- Normalize emails: lowercases values in columns whose names look like email fields.
- Normalize phones: removes spaces, parentheses, and dashes from phone-like values.
- Remove exact duplicates: drops repeated rows and keeps the first occurrence.
- Remove normalized duplicates: compares normalized row values, drops later matches, and keeps the first occurrence.
- Remove fully empty rows: drops rows that are blank across all columns.

CleanSheet reports invalid emails, but it does not invent or automatically repair them. Phone country codes are not inferred. Original column names and order are preserved.

## Technology Stack

Frontend:

- React
- TypeScript
- Vite
- Oxlint
- plain CSS

Backend:

- Python
- FastAPI
- pandas
- openpyxl
- Pydantic
- pytest
- Ruff

## Architecture

React frontend
-> FastAPI REST API
-> pandas/openpyxl in-memory processing
-> cleaned file or report download

The project does not require:

- a database;
- authentication;
- an external AI API;
- permanent server-side file storage.

## API Endpoints

- `GET /api/health` - health check for the backend service.
- `POST /api/files/analyze` - analyze an uploaded CSV or XLSX file and return file metadata, structure, and quality findings.
- `POST /api/files/clean-preview` - apply the selected cleaning rules and return a preview of the cleaned data.
- `POST /api/files/clean-download` - return the cleaned spreadsheet as an in-memory CSV or XLSX download.
- `POST /api/files/report-download` - return an in-memory CSV report summarizing the cleaning run.

## Local Development

Clone the repository:

```bash
git clone <repo-url> cleansheet
cd cleansheet
```

Backend:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Frontend:

```bash
cd frontend
pnpm install
pnpm dev
```

Open the local frontend:

```text
http://localhost:5173
```

Open the FastAPI Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

## Testing

Backend:

```bash
cd backend
source .venv/bin/activate
python -m ruff check .
python -m pytest
python -m compileall app
```

Frontend:

```bash
cd frontend
pnpm lint
pnpm build
```

Current backend test count: 25.

## Project Structure

```text
.
├── README.md
├── .gitignore
├── backend/
│   ├── app/
│   ├── requirements.txt
│   └── tests/
├── demo-data/
│   └── messy_customers.csv
└── frontend/
    ├── public/
    ├── src/
    ├── package.json
    └── pnpm-lock.yaml
```

## Limitations

- only CSV and XLSX are supported;
- maximum upload size is 10 MB;
- only the first XLSX worksheet is processed;
- cleaning rules are deterministic rather than AI-based;
- files are processed for the current request and are not permanently stored.
