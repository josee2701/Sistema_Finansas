from django.core.management.base import BaseCommand
from django.conf import settings
from auditoria.testing_agents import AgenteJefePruebas


class Command(BaseCommand):
    help = "Auditoría multi-agente: backend y frontend en paralelo con análisis IA"

    def add_arguments(self, parser):
        parser.add_argument(
            "--url",
            default="http://127.0.0.1:8000",
            help="URL base del servidor a auditar (default: http://127.0.0.1:8000)",
        )
        parser.add_argument(
            "--sin-ia",
            action="store_true",
            help="Ejecuta solo las pruebas locales, sin llamar a Groq",
        )

    def handle(self, *args, **options):
        url = options["url"].rstrip("/")
        con_ia = not options["sin_ia"]

        self.stdout.write(self.style.MIGRATE_HEADING(
            f"\n Iniciando auditoría multi-agente en {url}\n"
        ))

        jefe = AgenteJefePruebas(
            groq_api_key=settings.GROQ_API_KEY,
            base_url=url,
        )

        reporte = jefe.auditar(con_ia=con_ia)
        self.stdout.write(reporte)
