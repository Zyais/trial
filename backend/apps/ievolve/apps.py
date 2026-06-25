# ievolve/apps.py
from django.apps import AppConfig


class IevolveConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'ievolve'

    # def ready(self):
    #     """Import signals when app is ready"""
    #     import ievolve.signals  # noqa: F401