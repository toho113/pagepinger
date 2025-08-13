import re
import requests
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from monitor.models import Query, NotificationSetting
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

class Command(BaseCommand):
    help = 'Checks all active queries for regex matches.'

    def handle(self, *args, **options):
        active_queries = Query.objects.filter(is_active=True)
        self.stdout.write(f'Found {len(active_queries)} active queries to check.')

        for query in active_queries:
            self.stdout.write(f'Checking {query.url}...')
            try:
                if query.use_selenium:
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
                    content = driver.page_source
                    driver.quit()
                else:
                    response = requests.get(query.url, timeout=10)
                    response.raise_for_status()
                    content = response.text

                if re.search(query.regex, content):
                    query.last_result = True
                    self.stdout.write(self.style.SUCCESS(f'  -> Match found for regex: "{query.regex}"'))
                    self.send_notifications(query)
                else:
                    query.last_result = False
                    self.stdout.write(self.style.WARNING(f'  -> No match found for regex: "{query.regex}"'))

            except Exception as e:
                self.stderr.write(self.style.ERROR(f'  -> Error: {e}'))
                query.last_result = False

            query.last_checked = timezone.now()
            query.save()

        self.stdout.write(self.style.SUCCESS('Finished checking all queries.'))

    def send_notifications(self, query):
        self.stdout.write(f'  -> Sending notifications for {query.url}')
        notifications = query.notification_settings.filter(is_enabled=True)
        for notification in notifications:
            if notification.method == 'EMAIL':
                self.send_email_notification(notification, query)
            elif notification.method == 'WEBHOOK':
                self.send_webhook_notification(notification, query)

    def send_email_notification(self, notification, query):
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
            self.stdout.write(self.style.SUCCESS(f'    -> Email sent to {notification.target}'))
        except Exception as e:
            self.stderr.write(self.style.ERROR(f'    -> Failed to send email to {notification.target}: {e}'))

    def send_webhook_notification(self, notification, query):
        payload = {
            "text": f'Regex Match Found: A match for the regex "{query.regex}" was found at {query.url}.'
        }
        try:
            response = requests.post(notification.target, json=payload, timeout=5)
            response.raise_for_status()
            self.stdout.write(self.style.SUCCESS(f'    -> Webhook sent to {notification.target}'))
        except requests.exceptions.RequestException as e:
            self.stderr.write(self.style.ERROR(f'    -> Failed to send webhook to {notification.target}: {e}'))