from django.apps import AppConfig


class GestionConfig(AppConfig):
    name = 'gestion'

    def ready(self):
        # Registra las señales de login / logout para el log de consola
        from . import signals  # noqa: F401
