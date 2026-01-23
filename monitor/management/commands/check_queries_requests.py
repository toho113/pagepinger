import requests
from monitor.models import Query
from ._base_checker import BaseCheckerCommand

class Command(BaseCheckerCommand):
    help = 'Checks all active queries for regex matches using requests.'

    def get_queries(self):
        return Query.objects.filter(is_active=True, use_selenium=False)

    def fetch_content(self, query):
        from monitor.management.commands._base_checker import logger
        logger.debug('  -> Using requests for static content.')
        try:
            response = requests.get(query.url, timeout=10)
            response.raise_for_status()
            return response.text
        except requests.exceptions.RequestException as e:
            logger.error(f'  -> Error fetching with requests: {e}')
            return None
