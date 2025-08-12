import re
import requests
from django.core.management.base import BaseCommand
from django.utils import timezone
from monitor.models import Query

class Command(BaseCommand):
    help = 'Checks all active queries for regex matches.'

    def handle(self, *args, **options):
        active_queries = Query.objects.filter(is_active=True)
        self.stdout.write(f'Found {len(active_queries)} active queries to check.')

        for query in active_queries:
            self.stdout.write(f'Checking {query.url}...')
            try:
                response = requests.get(query.url, timeout=10)
                response.raise_for_status()  # Raise an exception for bad status codes
                
                content = response.text
                
                # Check for regex match
                if re.search(query.regex, content):
                    query.last_result = True
                    self.stdout.write(self.style.SUCCESS(f'  -> Match found for regex: "{query.regex}"'))
                    # TODO: Trigger notification (Phase 5)
                else:
                    query.last_result = False
                    self.stdout.write(self.style.WARNING(f'  -> No match found for regex: "{query.regex}"'))

            except requests.exceptions.RequestException as e:
                self.stderr.write(self.style.ERROR(f'  -> Error fetching URL: {e}'))
                query.last_result = False # Or maybe null to indicate an error
            
            query.last_checked = timezone.now()
            query.save()

        self.stdout.write(self.style.SUCCESS('Finished checking all queries.'))
