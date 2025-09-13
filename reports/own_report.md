## Implementation Steps

### 1. Project Structure & Sensitive Data Separation
- The project is organized as a Python package with clear separation of concerns:
DE_Test_Task_Pre_Internship/ 
- ├─ pipeline/ 
- │├─ init.py 
- │├─ main.py 
- │├─ pipeline.py        # main ETL logic 
- │├─ config.py          # sensitive data & constants 
- ├─ data/ 
- │├─ raw/ 
- │├─ processed/ 
- ├─ reports/ 
- ├─ screenshots/ 
- ├─ README.md 
- ├─ requirements.txt

- All sensitive data (database credentials, API URL, table name, report name, directory paths) are stored in `config.py` and **excluded from version control** via `.gitignore`.
- This allows safe sharing of the code without exposing secrets.

### 2. Logging
- Configured Python's built-in `logging` module at the top of `pipeline.py`.
- Logs include timestamps, log levels, and messages for each step.
- Logging is used instead of `print()` for better control and easier debugging.

### 3. Command-Line Arguments
- Implemented with `argparse` to allow running:
- the full pipeline (`--step full`)
- or individual steps: `extract`, `transform`, `load`, `analytics`.
- This makes the pipeline flexible for testing and debugging.

### 4. Data Acquisition (Extract)
- **What**: Fetches data from `API_URL` (in `config.py`).
- **How**: Uses `requests` to GET JSON data.
- **Output**: Saves raw JSON to `/data/raw/yyyy-mm-dd/response.json`.
- **Why**: Keeping raw data ensures reproducibility and debugging capability.

### 5. Data Processing (Transform)
- **What**: Reads raw JSON, validates schema, renames columns, keeps only required fields, adds `word_count`.
- **How**: Uses `pandas` for transformation, `pyarrow` for saving as Parquet.
- **Output**: `/data/processed/yyyy-mm-dd/data.parquet`.
- **Why**: Parquet is efficient for storage and analytics.

### 6. Database Integration (Load)
- **What**: Loads processed data into PostgreSQL.
- **How**:
- Checks if the database exists; creates it if not (`psycopg2`).
- Uses `SQLAlchemy` to connect and `DataFrame.to_sql()` to load data.
- **Output**: Table `TABLE_NAME` in `DB_CONFIG["db_name"]`.
- **Why**: PostgreSQL is robust for relational data and SQL analytics.

### 7. Analytics
- **What**: Runs 3 SQL queries:
1. Average word count per post.
2. Count of unique users.
3. Top 5 users by average word count.
- **How**: Executes queries via `pandas.read_sql_query()`.
- **Output**: Python dictionary with results.

### 8. Report Generation
- **What**: Saves analytics results to JSON.
- **How**: Writes to `/reports/REPORT_NAME` (path from `config.py`).
- **Why**: JSON is portable and easy to integrate with other systems.

### 9. Local & Database Verification
- **Local files**: Verified that raw and processed files are saved in correct date-based directories.
- **Database**: Verified table creation and data insertion via DBeaver CE.

### 10. Deliverables
- **Code**: `pipeline/` package with ETL logic.
- **Data**: `/data/raw/` and `/data/processed/` directories.
- **Report**: `/reports/analytics_report.json`.
- **Screenshots**: in `/screenshots/` showing:
- Database table and query results.
- Local file directories.
- Report file.
- **README.md**: Contains implementation steps, usage instructions, and screenshots.
