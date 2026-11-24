"""
Copies the pictures for the Tools & Frameworks pages:   python manage.py import_tools_images

It takes the pictures in front_page/files/tools_images/ (not on GitHub: see front_page/files/README.md)
and copies them into media/tools/, where the Tools & Frameworks pages show them.
The pages' text is written in their templates (templates/buttons/tools/). (The Environmental toolbox's list of
tools is in the database instead: load it with  python manage.py import_environmental_toolbox.)
Running it again simply copies the pictures again.
"""

import shutil

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

SOURCE = settings.BASE_DIR / 'front_page' / 'files' / 'tools_images'   # where the pictures are kept
TARGET = settings.MEDIA_ROOT / 'tools'                                     # where the website shows them from


class Command(BaseCommand):
    help = "Copy the Tools & Frameworks pictures from front_page/files/tools_images/ into media/tools/"

    def handle(self, *args, **options):
        if not SOURCE.exists():
            raise CommandError("The folder tools_images is missing. See front_page/files/README.md.")
        TARGET.mkdir(parents=True, exist_ok=True)      # make media/tools/ if it isn't there yet
        copied = 0
        for picture in SOURCE.iterdir():
            if picture.is_file():
                shutil.copy2(picture, TARGET / picture.name)
                copied += 1
        self.stdout.write(f"Copied {copied} pictures into media/tools/.")
