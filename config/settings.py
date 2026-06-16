"""
Configuración de Django para el Sistema de Gestión Financiera Personal.

Carga todas las variables sensibles desde el archivo .env (usa .env.example como plantilla).
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Directorio raíz del proyecto (donde está manage.py)
BASE_DIR = Path(__file__).resolve().parent.parent

# Carga las variables del archivo .env
load_dotenv(BASE_DIR / '.env')

# ========================
# SEGURIDAD
# ========================
SECRET_KEY = os.getenv('SECRET_KEY', 'django-insecure-clave-temporal-CAMBIA-EN-PRODUCCION')
DEBUG = os.getenv('DEBUG', 'True') == 'True'
ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')

# ========================
# APLICACIONES INSTALADAS
# ========================
INSTALLED_APPS = [
    'django.contrib.admin',        # Panel de administración (/admin)
    'django.contrib.auth',         # Sistema de autenticación
    'django.contrib.contenttypes', # Framework de tipos de contenido
    'django.contrib.sessions',     # Manejo de sesiones
    'django.contrib.messages',     # Sistema de mensajes flash
    'django.contrib.staticfiles',  # Archivos estáticos
    'django.contrib.humanize',     # Filtros humanize para números
    # Apps de dominio
    'ingresos',
    'gastos',
    'deudas',
    'cuentas_cobrar',
    'ahorro',
    'inversiones',
    # Apps transversales
    'tablero',
    'usuarios',
    'comun',
    'importador',
    'auditoria',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        # APP_DIRS=True le dice a Django que busque templates en <app>/templates/
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

# ========================
# BASE DE DATOS
# ========================
# SQLite: un único archivo .db en la raíz del proyecto
# No requiere instalación de ningún servidor de base de datos
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# ========================
# VALIDACIÓN DE CONTRASEÑAS
# ========================
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# ========================
# INTERNACIONALIZACIÓN
# ========================
LANGUAGE_CODE = 'es-co'  # Español de Colombia
TIME_ZONE = 'America/Bogota'
USE_I18N = True
USE_TZ = True

# ========================
# ARCHIVOS ESTÁTICOS
# ========================
STATIC_URL = 'static/'

# ========================
# CONFIG PROPIA DEL PROYECTO
# ========================
# API Key de Groq (gratuita) para el sistema multi-agente — https://console.groq.com/
GROQ_API_KEY = os.getenv('GROQ_API_KEY', '')

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ========================
# AUTENTICACIÓN
# ========================
LOGIN_URL = '/login/'
LOGIN_REDIRECT_URL = '/'
LOGOUT_REDIRECT_URL = '/login/'
