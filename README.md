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
- ├─ screenshots/ 
- ├─ screenshots/ # screenshots of the completed task 
- ├─ README.md


## 🔧 Tools & Libraries
- Python 3.10+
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
1. Install dependencies:
     ```bash
       pip install -r requirements.txt

2. Or manually: 

       pip install requests pandas pyarrow sqlalchemy psycopg2)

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

## Example Output:
    Raw data → data/raw/2025-09-12/response.json
    Processed data → data/processed/2025-09-12/data.parquet
    Database → PostgreSQL table posts
    Report → reports/analytics_report.json

## Example report:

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
1. ![img.png](screenshots%2Fimg.png)

2. ![Знімок екрана 2025-09-13 195559.png](screenshots%2F%D0%97%D0%BD%D1%96%D0%BC%D0%BE%D0%BA%20%D0%B5%D0%BA%D1%80%D0%B0%D0%BD%D0%B0%202025-09-13%20195559.png)

3. ![img_1.png](screenshots%2Fimg_1.png)

## Report 
[analytics_report.json](reports%2Fanalytics_report.json)

## Own report
[own_report.md](reports%2Fown_report.md)
