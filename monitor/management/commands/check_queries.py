import re
import requests
import logging
import logging.handlers
import os
from datetime import datetime
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from monitor.models import Query, NotificationSetting
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException

class Command(BaseCommand):
    help = 'Checks all active queries for regex matches.'

    def setup_logging(self):
        log_dir = '/app/logs'
        os.makedirs(log_dir, exist_ok=True)
        
        log_file = os.path.join(log_dir, f'check_queries.log')
        
        logger = logging.getLogger('check_queries')
        logger.setLevel(logging.INFO)
        
        if logger.hasHandlers():
            logger.handlers.clear()
            
        handler = logging.handlers.RotatingFileHandler(
            log_file, maxBytes=1024 * 1024 * 5, backupCount=5)  # 5 MB
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        
        return logger

    def handle(self, *args, **options):
        logger = self.setup_logging()
        
        active_queries = Query.objects.filter(is_active=True)
        logger.info(f'Found {len(active_queries)} active queries to check.')

        for query in active_queries:
            logger.info(f'Checking {query.url}...')
            try:
                if query.use_selenium:
                    logger.info('  -> Using Selenium for dynamic content loading.')
                    chrome_options = Options()
                    chrome_options.add_argument("--no-sandbox")
                    chrome_options.add_argument("--headless")
                    chrome_options.add_argument("--disable-gpu")
                    chrome_options.add_argument("--disable-dev-shm-usage")
                    driver = webdriver.Remote(
                        command_executor=settings.SELENIUM_URL,
                        options=chrome_options
                    )
                    driver.get(query.url)

                    try:
                        logger.debug("  -> Waiting for dynamic content to load...")
                        wait = WebDriverWait(driver, 10)
                        wait.until(EC.presence_of_element_located((By.CLASS_NAME, "status-link")))
                        logger.debug("  -> Dynamic content identified.")
                    except TimeoutException:
                        logger.warning("  -> Timed out waiting for dynamic content. Page might not be fully loaded.")

                    content = driver.page_source
                    driver.quit()
                else:
                    logger.debug('  -> Using requests for static content.')
                    response = requests.get(query.url, timeout=10)
                    response.raise_for_status()
                    content = response.text

                if re.search(query.regex, content):
                    query.last_result = True
                    logger.info(f'  -> Match found for regex: "{query.regex}"')
                    self.send_notifications(query, logger)
                else:
                    query.last_result = False
                    logger.warning(f'  -> No match found for regex: "{query.regex}"')

            except Exception as e:
                logger.error(f'  -> Error: {e}')
                query.last_result = False

            query.last_checked = timezone.now()
            query.save()

        logger.info('Finished checking all queries.')

    def send_notifications(self, query, logger):
        logger.info(f'  -> Sending notifications for {query.url}')
        notifications = query.notification_settings.filter(is_enabled=True)
        for notification in notifications:
            if notification.method == 'EMAIL':
                self.send_email_notification(notification, query, logger)
            elif notification.method == 'WEBHOOK':
                self.send_webhook_notification(notification, query, logger)

    def send_email_notification(self, notification, query, logger):
        subject = f'Regex Match Found: {query.url}'
        message = f'A match for the regex "{query.regex}" was found at {query.url}.'
        try:
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [notification.target],
                fail_silently=False,
            )
            logger.info(f'    -> Email sent to {notification.target}')
        except Exception as e:
            logger.error(f'    -> Failed to send email to {notification.target}: {e}')

    def send_webhook_notification(self, notification, query, logger):
        payload = {
            "text": f'Regex Match Found: A match for the regex "{query.regex}" was found at {query.url}.'
        }
        try:
            response = requests.post(notification.target, json=payload, timeout=5)
            response.raise_for_status()
            logger.info(f'    -> Webhook sent to {notification.target}')
        except requests.exceptions.RequestException as e:
            logger.error(f'    -> Failed to send webhook to {notification.target}: {e}')