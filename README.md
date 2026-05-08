# LineageIQ — Phase 3

AI-Powered Data Lineage & Impact Intelligence Platform.

## Features (Phase 3 - AI Intelligence & Reporting)
- **AI Impact Reports**: Generate human-readable reports using Claude AI.
- **Natural Language Explanations**: Explain data flows in plain English.
- **Severity Engine**: Weighted impact scoring based on graph blast radius.
- **Root Cause Analysis**: Trace data origins and reconstruction of lineage paths.
- **Recommendation Engine**: Actionable mitigation steps for data changes.
- **Export System**: Export impact reports to PDF and Markdown.
- **Interactive Reporting UI**: Dedicated dashboard for deep-dive analysis.

## Features (Phase 1 & 2 Completed)
- SQL Upload System (.sql files)
- DDL Parsing (Schema Registry)
- Raw SQL Paste Input
- Multi-dialect SQL Support (Postgres, MySQL, Snowflake, BigQuery, Redshift, etc.)
- Table and Column Dependency Extraction
- Structured Metadata Storage (PostgreSQL)
- REST APIs for Lineage Retrieval

## Tech Stack
- **Backend**: FastAPI, Python 3.12+
- **SQL Parsing**: SQLGlot
- **Database**: PostgreSQL with SQLAlchemy
- **Containerization**: Docker & Docker Compose

## Getting Started

### Prerequisites
- Docker and Docker Compose

### Option 1: Using Docker (Recommended if Docker is installed)
1. **Setup environment variables**:
   ```bash
   cp .env.example .env
   ```
2. **Build and start the services**:
   ```bash
   docker compose up --build
   ```

### Option 2: Running Locally (No Docker)
1. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```
2. **Install dependencies**:
   ```bash
   pip install -r backend/requirements.txt
   ```
3. **Initialize the database**:
   By default, it will use a local SQLite database (`lineageiq.db`).
   ```bash
   cd backend
   python -m app.init_db
   ```
4. **Start the server**:
   ```bash
   uvicorn app.main:app --reload
   ```

### API Documentation
Once the server is running, visit:
- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

## API Endpoints

### 1. Upload SQL
`POST /api/upload/sql`
- Accept multiple `.sql` files.

### 2. Upload DDL
`POST /api/upload/ddl`
- Accept schema definitions.

### 3. Paste SQL
`POST /api/parser/paste`
- Payload: `{"sql": "SELECT * FROM orders", "dialect": "postgres"}`

### 4. Parse Upload
`POST /api/parser/parse/{upload_id}`
- Triggers the parsing engine for a specific upload.

### 5. Get Dependencies
`GET /api/lineage/dependencies/{table_name}`
- Returns upstream and downstream dependencies for a table.

## Project Structure
```text
backend/
├── app/
│   ├── api/          # Routes and endpoints
│   ├── core/         # Config and database setup
│   ├── models/       # SQLAlchemy models
│   ├── schemas/      # Pydantic schemas
│   ├── services/     # Business logic
│   ├── parsers/      # SQLGlot parsing logic
│   └── main.py       # FastAPI entrypoint
```
