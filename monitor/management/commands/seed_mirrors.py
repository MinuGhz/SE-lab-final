from django.core.management.base import BaseCommand

from monitor.services.seed_data import seed_database


class Command(BaseCommand):
    help = "Seed known Iranian mirror endpoints."

    def handle(self, *args, **options):
        created = seed_database()
        self.stdout.write(self.style.SUCCESS(f"Seed complete: {created}"))
