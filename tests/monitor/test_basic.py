import requests
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from django.core.management import call_command
from unittest.mock import patch, MagicMock
from monitor.models import Query

class CheckQueriesCommandTest(TestCase):

    def setUp(self):
        self.query = Query.objects.create(
            url="https://example.com",
            regex="found",
            is_active=True
        )

    @patch('requests.get')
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

    @patch('requests.get')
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

    @patch('requests.get')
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

    @patch('selenium.webdriver.Remote')
    def test_check_queries_with_selenium(self, mock_webdriver):
        # Mock the selenium webdriver
        mock_driver = MagicMock()
        mock_driver.page_source = "A string with the word found in it."
        mock_webdriver.return_value = mock_driver

        # Create a query that uses selenium
        self.query.use_selenium = True
        self.query.save()

        # Call the management command
        call_command('check_queries')

        # Refresh the query from the database
        self.query.refresh_from_db()

        # Assert that the last_result is True
        self.assertTrue(self.query.last_result)
        self.assertIsNotNone(self.query.last_checked)

class MonitorViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='password')
        self.query_list_url = reverse('monitor:query_list')

    def test_username_displayed_when_logged_in(self):
        self.client.login(username='testuser', password='password')
        response = self.client.get(self.query_list_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Hello, testuser')

    def test_logout_button_works_with_post(self):
        self.client.login(username='testuser', password='password')
        response = self.client.post(reverse('logout'), follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'Hello, testuser')
        self.assertContains(response, 'Login')

    def test_logout_get_request_not_allowed(self):
        self.client.login(username='testuser', password='password')
        response = self.client.get(reverse('logout'))
        self.assertEqual(response.status_code, 405)
