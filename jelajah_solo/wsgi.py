"""
WSGI config for jelajah_solo project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'jelajah_solo.settings')

application = get_wsgi_application()
