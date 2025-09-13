# Mini Data Pipeline Project

## 📌 Overview
This project implements a mini ETL (Extract, Transform, Load) pipeline in Python.  
It fetches data from a public REST API, stores raw JSON locally, processes and enriches the data, saves it into a PostgreSQL database, runs basic analytical SQL queries, and finally exports the results into a JSON report.

## 📂 Project Structure

- DE_Test_Task_Pre_Internship/
- ├─ pipeline/ 
- │ ├─ init.py # package marker 
- │ ├─ main.py # entry point for python -m pipeline 
- │ ├─ pipeline.py # main pipeline logic (ETL)
- │ ├─ config.py # database and API config 
- ├─ data/ 
- │ ├─ raw/ # raw API responses 
- │ ├─ processed/ # cleaned & transformed data (parquet)
- ├─ reports/ # analytics and my reports 
- ├─ docker-compose.yml         # Docker configuration for PostgreSQL
- ├─ Makefile                     # Automation script for common tasks
- ├─ prefect_flow.py              # Orchestration with Prefect
- ├─ screenshots/ 
- ├─ screenshots/ # screenshots of the completed task 
- ├─ README.md


## 🔧 Tools & Libraries
- Python 3.10+
- Docker Compose (for isolated PostgreSQL database)
- Prefect (for pipeline orchestration)
- Makefile (for automation)
- `requests` (API integration)
- `pandas` (data processing)
- `pyarrow` (Parquet support)
- `sqlalchemy` + `psycopg2` (PostgreSQL integration)
- `json` / `os` / `datetime`

## 📡 Data Flow
1. **Extract** → fetch data from `https://jsonplaceholder.typicode.com/posts`  
   Save raw data to `/data/raw/yyyy-mm-dd/response.json`  
2. **Transform** → select fields, rename, clean, add `word_count`  
   Save processed data to `/data/processed/yyyy-mm-dd/data.parquet`  
3. **Load** → insert processed data into PostgreSQL (`posts` table)  
4. **Analytics** → run SQL queries:  
   - Average word count per post  
   - Count of unique users  
   - Top 5 users by average word count  
5. **Export** → save analytics results into `/reports/analytics_report.json`  

## ▶️ How to Run
1. Configure Database: Edit pipeline/config.py with your database credentials.

2. Install Dependencies: Ensure you have Python and docker-compose installed. Then, install the required libraries:

pip install -r requirements.txt

3. Run with Makefile: Use the Makefile to easily manage the project:

- Start the full cycle: Runs the database, executes the pipeline, and stops the database afterward.
  ```bash
   make all

- Run the pipeline: Executes the Prefect flow.
  ```bash
    make run


- Start the database container:
  ```bash
   make docker-up

- Stop the database container:
  ```bash
   make docker-down

- Clean generated files:
  ```bash
   make clean


4. Run with Prefect:

You can also run the flow directly with the Prefect CLI:
  ```bash
    prefect flow run ./prefect_flow.py

  ```
## Configure your database in pipeline/config.py:
    
            DB_CONFIG = {
                "dbname": "data_pipeline_db",
                "user": "postgres",
                "password": "your_password",
                "host": "localhost",
                "port": 5432
            }
            
            API_URL = "https://jsonplaceholder.typicode.com/posts"
            
            API_URL = "https://jsonplaceholder.typicode.com/posts"
            
            
            API_URL = "https://jsonplaceholder.typicode.com/posts"
## Run the pipeline:
1.
   ```bash
        python -m pipeline
        
2. Or run individual steps:
     ```bash
        python -m pipeline --step extract
        python -m pipeline --step transform
        python -m pipeline --step load
        python -m pipeline --step analytics
        python -m pipeline --step report

### Example Output:
    Raw data → data/raw/2025-09-12/response.json
    Processed data → data/processed/2025-09-12/data.parquet
    Database → PostgreSQL table posts
    Report → reports/analytics_report.json

### Example report:

1.    ```Json 
        {
          "average_word_count": 21.4,
          "unique_user_count": 10,
          "top_5_users_by_avg_word_count": [
            {"user_id": 3, "avg_words": 25.1},
            {"user_id": 7, "avg_words": 24.7}
          ]
        }

## Screenshots
1. ![img_1.png](screenshots%2Fimg_1.png)

2. ![img_2.png](screenshots%2Fimg_2.png)

3. ![img_3.png](screenshots%2Fimg_3.png)

## Report 
[analytics_report.json](reports%2Fanalytics_report.json)

## Own report
[own_report.md](reports%2Fown_report.md)
