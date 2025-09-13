import unittest
from unittest.mock import patch, mock_open, MagicMock
import os
import json
import pandas as pd
import pyarrow.parquet as pq
import sys

# Add the project root to the sys.path to resolve the ModuleNotFoundError
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import the functions to be tested
from DE_Test_Task_Pre_Internship.pipeline.pipeline import (
    extract_data,
    transform_data,
    load_to_db,
    run_analytics,
    export_report
)


class TestPipeline(unittest.TestCase):
    # Mock API data for testing
    MOCK_API_DATA = [
        {"id": 1, "userId": 101, "title": "Test Title 1", "body": "This is a simple test body with a few words."},
        {"id": 2, "userId": 102, "title": "Test Title 2",
         "body": "Another body for testing, with more words to count."},
    ]

    def setUp(self):
        """Set up a mock directory and file path for testing."""
        self.mock_file_path = "mock/test_data.json"
        self.mock_processed_path = "mock/processed_data.parquet"
        self.mock_report_path = "mock/report.json"
        self.mock_api_url = "http://test-api.com"

    @patch('requests.get')
    def test_extract_data(self, mock_get):
        """Test if data extraction from API works correctly."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = self.MOCK_API_DATA
        mock_get.return_value = mock_response

        with patch("builtins.open", mock_open()) as mocked_file:
            result = extract_data(self.mock_api_url, self.mock_file_path)

            # Check if the function returns the correct file path
            self.assertEqual(result, self.mock_file_path)

            # Check if open() was called with the correct arguments
            mocked_file.assert_called_once_with(self.mock_file_path, 'w', encoding='utf-8')

            # Use the mock's call list to join all write calls and compare to expected JSON
            written_data = "".join(call.args[0] for call in mocked_file().write.call_args_list)
            expected_data = json.dumps(self.MOCK_API_DATA, ensure_ascii=False, indent=4)
            self.assertEqual(written_data, expected_data)

    def test_transform_data(self):
        """Test if data processing and enrichment work correctly."""
        # Create a mock raw file with the test data
        raw_df = pd.DataFrame(self.MOCK_API_DATA)
        mock_raw_path = 'mock_raw.json'
        raw_df.to_json(mock_raw_path, orient='records', indent=4)

        with patch('pyarrow.parquet.write_table') as mock_write_table:
            result = transform_data(mock_raw_path, self.mock_processed_path)

            # Check if the function returns the correct processed file path
            self.assertEqual(result, self.mock_processed_path)

            # Check if the parquet writer was called
            self.assertTrue(mock_write_table.called)

        # Clean up the mock raw file
        os.remove(mock_raw_path)

    @patch('sqlalchemy.create_engine')
    @patch('pyarrow.parquet.read_table')
    @patch('os.path.exists', return_value=True)  # Mock the file existence check
    @patch('pipeline.pipeline.DB_CONFIG',
           new={"db_name": "test_db", "user": "test_user", "password": "test_password", "host": "localhost",
                "port": 5432})  # Patch the DB_CONFIG directly
    @patch('pandas.DataFrame.to_sql')  # Patch the to_sql method directly
    def test_load_to_db(self, mock_to_sql, mock_exists, mock_read_table, mock_create_engine):
        """Test if data loading to the database works correctly."""
        # Mock engine
        mock_engine = MagicMock()
        mock_create_engine.return_value = mock_engine

        # Mock data read from parquet
        mock_table = MagicMock()
        mock_df = pd.DataFrame(self.MOCK_API_DATA)
        mock_table.to_pandas.return_value = mock_df
        mock_read_table.return_value = mock_table

        # Set the mock `to_sql` method to return None (successful operation)
        mock_to_sql.return_value = None

        # Call the function
        result = load_to_db(self.mock_processed_path)

        # Check if the function returns True on success
        self.assertTrue(result)

        # Check if to_sql was called with the correct arguments
        mock_to_sql.assert_called_once()

    @patch('pandas.read_sql_query')
    @patch('sqlalchemy.create_engine')
    @patch('pipeline.pipeline.DB_CONFIG',
           new={"db_name": "test_db", "user": "test_user", "password": "test_password", "host": "localhost",
                "port": 5432})  # Patch the DB_CONFIG directly
    def test_run_analytics(self, mock_create_engine, mock_read_sql_query):
        """Test if analytical queries work correctly."""
        # Mock the engine
        mock_engine = MagicMock()
        mock_create_engine.return_value = mock_engine

        # Mock the results for each query
        mock_read_sql_query.side_effect = [
            pd.DataFrame([{'avg': 21.4}]),
            pd.DataFrame([{'count': 10}]),
            pd.DataFrame([{'user_id': 3, 'avg_words': 25.1}, {'user_id': 7, 'avg_words': 24.7}]),
        ]

        # Expected results
        expected_results = {
            'average_word_count': 21.4,
            'unique_user_count': 10,
            'top_5_users_by_avg_word_count': [
                {'user_id': 3, 'avg_words': 25.1},
                {'user_id': 7, 'avg_words': 24.7}
            ]
        }

        # Run the function and check the results
        results = run_analytics()
        self.assertEqual(results, expected_results)
        self.assertEqual(mock_read_sql_query.call_count, 3)

    def test_export_report(self):
        """Test if the report is exported correctly to a file."""
        mock_analytics_results = {"key": "value"}

        with patch("builtins.open", mock_open()) as mocked_file:
            result = export_report(mock_analytics_results, self.mock_report_path)

            # Check if open() was called with the correct arguments
            mocked_file.assert_called_once_with(self.mock_report_path, 'w', encoding='utf-8')

            # Use the mock's call list to join all write calls and compare to expected JSON
            written_data = "".join(call.args[0] for call in mocked_file().write.call_args_list)
            expected_data = json.dumps(mock_analytics_results, ensure_ascii=False, indent=4)
            self.assertEqual(written_data, expected_data)


if __name__ == '__main__':
    unittest.main()
