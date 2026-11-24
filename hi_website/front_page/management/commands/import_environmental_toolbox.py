"""
Loads the GenAI Environmental Toolbox into the database:   python manage.py import_environmental_toolbox

It reads front_page/files/environmental_toolbox.json (from hi-infinity.ai/environmental-toolbox; not on GitHub:
see front_page/files/README.md). The file has three lists: "tools" (27), "guides" (21) and "reading" (7).
The file uses short names for its fields (e.g. "n" = name, "d" = description); below they are given their real names.
Running it again REPLACES all tools and documents with the ones in the file, so after the first import,
add and edit them in the admin site instead (http://127.0.0.1:8001/admin/ -> Environmental tools).
"""

import json

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from front_page.models import EnvironmentalTool, ToolboxDocument

DATA_FILE = settings.BASE_DIR / 'front_page' / 'files' / 'environmental_toolbox.json'


class Command(BaseCommand):
    help = "Load the Environmental toolbox from front_page/files/environmental_toolbox.json (replaces the current one)"

    def handle(self, *args, **options):
        if not DATA_FILE.exists():
            raise CommandError("environmental_toolbox.json is missing. See front_page/files/README.md.")
        data = json.loads(DATA_FILE.read_text(encoding='utf-8'))

        with transaction.atomic():                     # all or nothing
            EnvironmentalTool.objects.all().delete()
            ToolboxDocument.objects.all().delete()

            for number, item in enumerate(data['tools'], start=1):
                status, venue, _link = item['pub']     # e.g. ["peer", "NeurIPS 2025", "https://..."]
                EnvironmentalTool.objects.create(
                    name=item['n'], kind=item['c'], year=item['y'], made_by=item['by'],
                    for_whom=item['f'], audiences=' '.join(item['a']), measures=item['m'], phase=item['p'],
                    description=item['d'], strength=item['s'], weakness=item['w'], note=item['note'],
                    url=item['u'], publication='' if status == 'none' else status, publication_venue=venue,
                    order=number,
                )

            for number, item in enumerate(data['guides'], start=1):
                ToolboxDocument.objects.create(
                    kind='guideline', title=item['t'], year=item['y'], made_by=item['by'], publisher=item['pub'],
                    document_type=item['kind'], for_whom=item['f'], description=item['d'], note=item['note'],
                    url=item['u'], order=number,
                )

            for number, item in enumerate(data['reading'], start=1):
                ToolboxDocument.objects.create(
                    kind='reading', title=item['t'], year=item['y'], made_by=item['by'],
                    document_type=item['kind'], description=item['d'], url=item['u'], order=100 + number,
                )

        self.stdout.write(f"Loaded {EnvironmentalTool.objects.count()} tools and "
                          f"{ToolboxDocument.objects.count()} guidelines and readings.")
