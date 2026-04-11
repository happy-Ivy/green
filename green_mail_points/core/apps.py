from django.apps import AppConfig


class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'green_mail_points.core'

    def ready(self):
        try:
            import green_mail_points.core.signals  # noqa
        except ImportError:
            pass