from django.apps import AppConfig


class AssignmentConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "assignment"

    def ready(self):
        # Register signal receivers when Django starts.
        from . import signals  # noqa: F401
