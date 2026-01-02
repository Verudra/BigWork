# -*- coding: utf-8 -*-
"""WSGI entrypoint for production servers (e.g., gunicorn).

Usage (CentOS/Linux):
  gunicorn -w 2 -b 0.0.0.0:5000 wsgi:app
"""

from app import app

