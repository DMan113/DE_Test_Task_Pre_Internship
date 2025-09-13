import requests
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
from sqlalchemy import create_engine
import os
from datetime import datetime
import json
import psycopg2
import argparse
import logging

try:
    from DE_Test_Task_Pre_Internship.pipeline.config import (
        DB_CONFIG, API_URL, TABLE_NAME, REPORT_NAME, RAW_DIR, PROCESSED_DIR
    )
except ImportError:
    print("Error: config.py file not found.")
    print("Please create a config.py file and fill it with the data from the example in the README.")
    exit(1)

# --- Logging setup ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


# --- 1. Data Acquisition (Extract) ---

def extract_data(api_url, file_path):
    """
    Fetches data from a REST API and saves it in a raw JSON file.
    """
    logger.info("Step 1: Retrieving data from the API...")
    try:
        response = requests.get(api_url)
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.RequestException as e:
        logger.error(f"Error loading data from API: {e}")
        return None

    # The path provided as an argument instead of creating it
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

    logger.info(f"Data successfully saved to {file_path}")
    return file_path


# --- 2. Data Processing (Transform) ---

def transform_data(raw_file_path, processed_file_path):
    """
    Reads the raw data, processes it, and saves it as a Parquet file.
    """
    logger.info("Step 2: Data processing and enrichment...")
    if not raw_file_path or not os.path.exists(raw_file_path):
        logger.error("No file found to process. Ending.")
        return None

    with open(raw_file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    df = pd.DataFrame(data)

    # Validate schema
    expected_cols = {"id", "userId", "title", "body"}
    if not expected_cols.issubset(df.columns):
        logger.error("Unexpected data format in API response")
        return None

    # Keep only necessary fields and rename them
    df = df.rename(columns={'id': 'post_id', 'userId': 'user_id'})
    df = df[['post_id', 'user_id', 'title', 'body']]

    # Add a calculated field: word count of the body
    df['word_count'] = df['body'].apply(lambda x: len(str(x).split()))

    # The path provided as an argument
    table = pa.Table.from_pandas(df)
    pq.write_table(table, processed_file_path)

    logger.info(f"The processed data is saved in {processed_file_path}")
    return processed_file_path


# --- 3. Save to Database (Load) ---
def create_database_if_not_exists(db_name, user, password, host, port):
    """
    Creates a PostgreSQL database if it does not exist.
    """
    logger.info("Database verification and creation...")
    conn_string = f"dbname=postgres user={user} password={password} host={host} port={port}"
    try:
        conn = psycopg2.connect(conn_string)
        conn.autocommit = True
        cursor = conn.cursor()

        cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s;", (db_name,))
        exists = cursor.fetchone()

        if not exists:
            cursor.execute(f'CREATE DATABASE "{db_name}";')
            logger.info(f"Database '{db_name}' successfully created.")
        else:
            logger.info(f"Database '{db_name}' already exists.")

        cursor.close()
        conn.close()
    except Exception as e:
        logger.error(f"Error creating database: {e}")
        raise


def load_to_db(parquet_file_path):
    """
    Loads data from a Parquet file into a PostgreSQL database.
    """
    logger.info("Step 3: Loading data into the PostgreSQL database...")
    if not parquet_file_path or not os.path.exists(parquet_file_path):
        logger.error("No file found to upload to the database. Completion.")
        return None

    db_name = DB_CONFIG["db_name"]
    db_user = DB_CONFIG["user"]
    db_password = DB_CONFIG["password"]
    db_host = DB_CONFIG["host"]
    db_port = DB_CONFIG["port"]

    try:
        create_database_if_not_exists(db_name, db_user, db_password, db_host, db_port)

        db_url = f'postgresql+psycopg2://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}'
        engine = create_engine(db_url)

        table = pq.read_table(parquet_file_path)
        df = table.to_pandas()

        df.to_sql(TABLE_NAME, engine, if_exists='replace', index=False)
        logger.info(f"Data successfully loaded into the '{TABLE_NAME}' table in the PostgreSQL database")

        engine.dispose()
        return True
    except Exception as e:
        logger.error(f"Error while loading data into the database: {e}")
        return False


# --- 4. Analytics / SQL Queries ---
def run_analytics():
    """
    Executes a few SQL queries and returns the results.
    """
    logger.info("Step 4: Run analytical queries...")
    db_url = f'postgresql+psycopg2://{DB_CONFIG["user"]}:{DB_CONFIG["password"]}@{DB_CONFIG["host"]}:{DB_CONFIG["port"]}/{DB_CONFIG["db_name"]}'

    try:
        engine = create_engine(db_url)
        results = {}

        # Query 1: Average word count
        query_1 = "SELECT AVG(word_count) FROM posts;"
        df_avg_word_count = pd.read_sql_query(query_1, con=engine)
        results['average_word_count'] = float(df_avg_word_count.iloc[0, 0])

        # Query 2: Count of unique users
        query_2 = "SELECT COUNT(DISTINCT user_id) FROM posts;"
        df_unique_users = pd.read_sql_query(query_2, con=engine)
        results['unique_user_count'] = int(df_unique_users.iloc[0, 0])

        # Query 3: Top 5 users by average word count
        query_3 = """
        SELECT user_id, AVG(word_count) as avg_words
        FROM posts
        GROUP BY user_id
        ORDER BY avg_words DESC
        LIMIT 5;
        """
        df_top_users = pd.read_sql_query(query_3, con=engine)
        results['top_5_users_by_avg_word_count'] = df_top_users.to_dict('records')

        logger.info("Analytical queries executed.")
        engine.dispose()
        return results
    except Exception as e:
        logger.error(f"Database connection error: {e}")
        return {}


# --- 5. Export Report ---
def export_report(analytics_results, report_file_path):
    """
    Saves the analytics results to a JSON file.
    """
    # The path provided as an argument
    logger.info("Step 5: Report generation...")
    with open(report_file_path, 'w', encoding='utf-8') as f:
        json.dump(analytics_results, f, ensure_ascii=False, indent=4)

    logger.info(f"Report successfully saved to {report_file_path}")


# --- Main Pipeline Execution ---
def main():
    parser = argparse.ArgumentParser(description="ETL pipeline")
    parser.add_argument("--step", choices=["extract", "transform", "load", "analytics", "full"], default="full")
    args = parser.parse_args()

    # Create file paths here so that the main function is
    # responsible for managing the file system.
    today_str = datetime.now().strftime('%Y-%m-%d')
    raw_dir = os.path.join(RAW_DIR, today_str)
    processed_dir = os.path.join(PROCESSED_DIR, today_str)
    reports_dir = 'reports'

    os.makedirs(raw_dir, exist_ok=True)
    os.makedirs(processed_dir, exist_ok=True)
    os.makedirs(reports_dir, exist_ok=True)

    raw_file = os.path.join(raw_dir, 'response.json')
    processed_file = os.path.join(processed_dir, 'data.parquet')
    report_file = os.path.join(reports_dir, REPORT_NAME)

    load_success = False

    if args.step in ["extract", "full"]:
        raw_file = extract_data(API_URL, raw_file)

    if args.step in ["transform", "full"]:
        processed_file = transform_data(raw_file, processed_file)

    if args.step in ["load", "full"]:
        if processed_file:
            load_success = load_to_db(processed_file)

    if args.step in ["analytics", "full"] and load_success:
        analytics_results = run_analytics()
        export_report(analytics_results, report_file_path=report_file)


if __name__ == "__main__":
    main()
