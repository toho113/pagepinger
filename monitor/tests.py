import requests
from django.test import TestCase
from django.core.management import call_command
from unittest.mock import patch, MagicMock
from .models import Query

class CheckQueriesCommandTest(TestCase):

    def setUp(self):
        self.query = Query.objects.create(
            url="https://example.com",
            regex="found",
            is_active=True
        )

    @patch('monitor.management.commands.check_queries.requests.get')
    def test_check_queries_match_found(self, mock_get):
        # Mock the response from requests.get
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = "A string with the word found in it."
        def raise_for_status():
            pass
        mock_response.raise_for_status = raise_for_status
        mock_get.return_value = mock_response

        # Call the management command
        call_command('check_queries')

        # Refresh the query from the database
        self.query.refresh_from_db()

        # Assert that the last_result is True
        self.assertTrue(self.query.last_result)
        self.assertIsNotNone(self.query.last_checked)

    @patch('monitor.management.commands.check_queries.requests.get')
    def test_check_queries_no_match(self, mock_get):
        # Mock the response from requests.get
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = "A string without the magic word."
        def raise_for_status():
            pass
        mock_response.raise_for_status = raise_for_status
        mock_get.return_value = mock_response

        # Call the management command
        call_command('check_queries')

        # Refresh the query from the database
        self.query.refresh_from_db()

        # Assert that the last_result is False
        self.assertFalse(self.query.last_result)
        self.assertIsNotNone(self.query.last_checked)

    @patch('monitor.management.commands.check_queries.requests.get')
    def test_check_queries_request_error(self, mock_get):
        # Mock a request exception
        mock_get.side_effect = requests.exceptions.RequestException("Connection error")

        # Call the management command
        call_command('check_queries')

        # Refresh the query from the database
        self.query.refresh_from_db()

        # Assert that the last_result is False
        self.assertFalse(self.query.last_result)
        self.assertIsNotNone(self.query.last_checked)