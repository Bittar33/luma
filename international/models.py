from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _

class MultilingualContent(models.Model):
    """Base model for multilingual content"""
    LANGUAGE_CHOICES = [
        ('en', _('English')),
        ('zh_Hans', _('Chinese (Simplified)')),
        ('ru', _('Russian')),
        ('ja', _('Japanese')),
    ]
    
    language = models.CharField(
        max_length=10,
        choices=LANGUAGE_CHOICES,
        default='en',
        help_text=_("Content language")
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

class CategoryTranslation(MultilingualContent):
    """Translations for business categories"""
    category = models.ForeignKey(
        'businesses.Category',
        on_delete=models.CASCADE,
        related_name='translations'
    )
    name = models.CharField(max_length=100, help_text=_("Translated category name"))
    description = models.TextField(blank=True, help_text=_("Translated category description"))

    class Meta:
        unique_together = ('category', 'language')
        verbose_name = _("Category Translation")
        verbose_name_plural = _("Category Translations")

    def __str__(self):
        return f"{self.category.name} ({self.get_language_display()})"

class BusinessTranslation(MultilingualContent):
    """Translations for business listings"""
    business = models.ForeignKey(
        'businesses.Business',
        on_delete=models.CASCADE,
        related_name='translations'
    )
    name = models.CharField(max_length=255, help_text=_("Translated business name"))
    description = models.TextField(help_text=_("Translated business description"))
    address = models.CharField(max_length=255, blank=True, help_text=_("Translated address"))
    
    class Meta:
        unique_together = ('business', 'language')
        verbose_name = _("Business Translation")
        verbose_name_plural = _("Business Translations")

    def __str__(self):
        return f"{self.business.name} ({self.get_language_display()})"

class CulturalPreference(models.Model):
    """Cultural preferences and adaptations for different markets"""
    MARKET_CHOICES = [
        ('global', _('Global')),
        ('cn', _('China')),
        ('ru', _('Russia')),
        ('jp', _('Japan')),
        ('us', _('United States')),
    ]
    
    market = models.CharField(
        max_length=10,
        choices=MARKET_CHOICES,
        unique=True,
        help_text=_("Target market")
    )
    
    # UI Preferences
    primary_color = models.CharField(max_length=7, default='#3B82F6', help_text=_("Primary color (hex)"))
    secondary_color = models.CharField(max_length=7, default='#10B981', help_text=_("Secondary color (hex)"))
    
    # Cultural adaptations
    date_format = models.CharField(max_length=20, default='Y-m-d', help_text=_("Date format"))
    time_format = models.CharField(max_length=10, default='24h', choices=[('12h', '12-hour'), ('24h', '24-hour')])
    
    # Content preferences
    show_ratings = models.BooleanField(default=True, help_text=_("Show star ratings"))
    show_photos = models.BooleanField(default=True, help_text=_("Show business photos"))
    
    # Business logic preferences
    require_phone_verification = models.BooleanField(default=False, help_text=_("Require phone verification"))
    allow_anonymous_reviews = models.BooleanField(default=False, help_text=_("Allow anonymous reviews"))
    
    class Meta:
        verbose_name = _("Cultural Preference")
        verbose_name_plural = _("Cultural Preferences")

    def __str__(self):
        return self.get_market_display()

class RegionalSetting(models.Model):
    """Regional settings and configurations"""
    country_code = models.CharField(max_length=2, unique=True, help_text=_("ISO country code"))
    country_name = models.CharField(max_length=100, help_text=_("Country name"))
    currency_code = models.CharField(max_length=3, help_text=_("ISO currency code"))
    currency_symbol = models.CharField(max_length=5, help_text=_("Currency symbol"))
    timezone = models.CharField(max_length=50, default='UTC', help_text=_("Default timezone"))
    
    # Local regulations
    gdpr_compliant = models.BooleanField(default=True, help_text=_("GDPR compliant"))
    require_business_license = models.BooleanField(default=False, help_text=_("Require business license verification"))
    
    class Meta:
        verbose_name = _("Regional Setting")
        verbose_name_plural = _("Regional Settings")

    def __str__(self):
        return f"{self.country_name} ({self.country_code})"
