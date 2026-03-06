# Hostinger Passenger WSGI entry point
# Este arquivo é necessário para hospedar o app Flask no Hostinger (shared hosting).
# O Passenger usa "application" como objeto WSGI.

import sys
import os

# Adiciona o diretório do projeto ao path
sys.path.insert(0, os.path.dirname(__file__))

from app import app as application  # noqa: F401
