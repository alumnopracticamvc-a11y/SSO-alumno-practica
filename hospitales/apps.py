from django.apps import AppConfig


class HospitalesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'hospitales'

    def ready(self):
        # import signal handlers
        try:
            import hospitales.signals  # noqa: F401
        except Exception:
            pass
