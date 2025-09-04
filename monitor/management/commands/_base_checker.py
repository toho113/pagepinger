import re
import requests
import logging
import logging.handlers
import os
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from monitor.models import Query

class BaseCheckerCommand(BaseCommand):
    help = 'Base command for checking queries.'

    def setup_logging(self):
        log_dir = '/app/logs'
        os.makedirs(log_dir, exist_ok=True)
        
        log_file = os.path.join(log_dir, f'check_queries_{self.__class__.__name__}.log')
        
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
        
        active_queries = self.get_queries()
        logger.info(f'Found {len(active_queries)} active queries to check in {self.__class__.__name__}.')

        for query in active_queries:
            logger.info(f'Checking {query.url}...')
            try:
                content = self.fetch_content(query, logger)

                if content is not None and re.search(query.regex, content):
                    query.last_result = True
                    logger.info(f'  -> Match found for regex: "{query.regex}"')
                    self.send_notifications(query, logger)
                else:
                    query.last_result = False
                    if content is not None:
                        logger.warning(f'  -> No match found for regex: "{query.regex}"')

            except Exception as e:
                logger.error(f'  -> Error: {e}')
                query.last_result = False

            query.last_checked = timezone.now()
            query.save()

        logger.info(f'Finished checking queries in {self.__class__.__name__}.')

    def get_queries(self):
        raise NotImplementedError('subclasses must implement get_queries()')

    def fetch_content(self, query, logger):
        raise NotImplementedError('subclasses must implement fetch_content()')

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
