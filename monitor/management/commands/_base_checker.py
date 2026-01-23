import re
import logging
from django.core.management.base import BaseCommand
from django.utils import timezone
from monitor.models import Query
from monitor.notifications import send_notifications

logger = logging.getLogger('monitor.checker')

class BaseCheckerCommand(BaseCommand):
    help = 'Base command for checking queries.'

    def handle(self, *args, **options):
        active_queries = self.get_queries()
        logger.info(f'Found {len(active_queries)} active queries to check in {self.__class__.__name__}.')

        for query in active_queries:
            logger.info(f'Checking {query.url}...')
            try:
                content = self.fetch_content(query)

                if content is not None and re.search(query.regex, content):
                    query.last_result = True
                    logger.info(f'  -> Match found for regex: "{query.regex}"')
                    send_notifications(query)
                else:
                    query.last_result = False
                    if content is not None:
                        logger.info(f'  -> No match found for regex: "{query.regex}"')

            except Exception as e:
                logger.error(f'  -> Error: {e}')
                query.last_result = False

            query.last_checked = timezone.now()
            query.save()

        logger.info(f'Finished checking queries in {self.__class__.__name__}.')

    def get_queries(self):
        raise NotImplementedError('subclasses must implement get_queries()')

    def fetch_content(self, query):
        raise NotImplementedError('subclasses must implement fetch_content()')
