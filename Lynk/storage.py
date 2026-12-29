import os

from django.contrib.staticfiles import finders
from django.contrib.staticfiles.storage import StaticFilesStorage


class VersionedStaticFilesStorage(StaticFilesStorage):
    """Add ?v=<last modified> to static URLs.

    The address changes whenever the file does, so browsers never pair a new
    page with an old saved stylesheet.
    """

    def url(self, name):
        url = super().url(name)
        path = finders.find(name) if name else None
        return f'{url}?v={int(os.path.getmtime(path))}' if path else url
