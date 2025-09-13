from prefect import flow, task
from datetime import datetime
import os

from pipeline.pipeline import (
    extract_data,
    transform_data,
    load_to_db,
    run_analytics,
    export_report,
)
from pipeline.config import (
    API_URL,
    RAW_DIR,
    PROCESSED_DIR,
    REPORT_NAME,
)

# Convert each function to a Prefect task
@task
def extract_task(api_url: str, file_path: str):
    return extract_data(api_url, file_path)

@task
def transform_task(raw_file_path: str, processed_file_path: str):
    return transform_data(raw_file_path, processed_file_path)

@task
def load_task(parquet_file_path: str):
    return load_to_db(parquet_file_path)

@task
def analytics_task():
    return run_analytics()

@task
def export_report_task(analytics_results: dict, report_file_path: str):
    return export_report(analytics_results, report_file_path)

# Combine tasks into a flow
@flow(name="ETL Pipeline")
def etl_pipeline_flow():
    """
    The main flow of the ETL pipeline that orchestrates all the steps.
    """
    today_str = datetime.now().strftime('%Y-%m-%d')

    # Form full paths to files here, in the stream.
    raw_file_path = os.path.join(RAW_DIR, today_str, 'response.json')
    processed_file_path = os.path.join(PROCESSED_DIR, today_str, 'data.parquet')
    report_dir = "reports"
    report_file_path = os.path.join(report_dir, REPORT_NAME)

    # Guarantee the availability of directories.
    os.makedirs(os.path.dirname(raw_file_path), exist_ok=True)
    os.makedirs(os.path.dirname(processed_file_path), exist_ok=True)
    os.makedirs(report_dir, exist_ok=True)

    # Call tasks, passing them full paths.
    raw_file = extract_task(API_URL, raw_file_path)
    processed_file = transform_task(raw_file.result(), processed_file_path)
    load_success = load_task(processed_file.result())

    # Dependency: analytics_task and export_report_task will only run after a successful upload.
    if load_success.result():
        analytics_results = analytics_task()
        export_report_task(analytics_results.result(), report_file_path)

if __name__ == "__main__":
    etl_pipeline_flow()
