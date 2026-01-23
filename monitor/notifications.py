import requests
import logging
from django.core.mail import send_mail
from django.conf import settings

logger = logging.getLogger('monitor.checker')

def send_notifications(query):
    logger.info(f'  -> Sending notifications for {query.url}')
    notifications = query.notification_settings.filter(is_enabled=True)
    for notification in notifications:
        if notification.method == 'EMAIL':
            send_email_notification(notification, query)
        elif notification.method == 'WEBHOOK':
            send_webhook_notification(notification, query)

def send_email_notification(notification, query):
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

def send_webhook_notification(notification, query):
    payload = {
        "text": f'Regex Match Found: A match for the regex "{query.regex}" was found at {query.url}.'
    }
    try:
        response = requests.post(notification.target, json=payload, timeout=5)
        response.raise_for_status()
        logger.info(f'    -> Webhook sent to {notification.target}')
    except requests.exceptions.RequestException as e:
        logger.error(f'    -> Failed to send webhook to {notification.target}: {e}')
