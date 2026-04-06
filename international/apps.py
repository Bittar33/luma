from django.apps import AppConfig

class InternationalConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'international'
    verbose_name = 'Internationalization & Localization'
    
    def ready(self):
        try:
            import international.signals
        except ImportError:
            pass
