from django.core.management.base import BaseCommand
from django.core.management import call_command

class Command(BaseCommand):
    help = 'Checks all active queries for regex matches by calling requests and selenium checkers.'

    def handle(self, *args, **options):
        self.stdout.write('Checking queries using requests...')
        call_command('check_queries_requests')
        self.stdout.write('Finished checking requests queries.')
        
        self.stdout.write('Checking queries using selenium...')
        call_command('check_queries_selenium')
        self.stdout.write('Finished checking selenium queries.')
