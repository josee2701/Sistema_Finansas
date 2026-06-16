"""
Punto de entrada WSGI para el servidor web.
Usado por 'python manage.py runserver' y servidores de producción.
"""
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'finanzas.settings')
application = get_wsgi_application()
