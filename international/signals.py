from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.contenttypes.models import ContentType
from businesses.models import Category, Business
from .models import CategoryTranslation, BusinessTranslation, CulturalPreference, RegionalSetting

@receiver(post_save, sender=Category)
def create_category_translations(sender, instance, created, **kwargs):
    """Create translation entries for new categories"""
    if created:
        # Auto-create English translation as base
        CategoryTranslation.objects.get_or_create(
            category=instance,
            language='en',
            defaults={'name': instance.name, 'description': ''}
        )

@receiver(post_save, sender=Business)
def create_business_translations(sender, instance, created, **kwargs):
    """Create translation entries for new businesses"""
    if created:
        # Auto-create English translation as base
        BusinessTranslation.objects.get_or_create(
            business=instance,
            language='en',
            defaults={
                'name': instance.name,
                'description': instance.description,
                'address': instance.address
            }
        )

def create_default_cultural_preferences():
    """Create default cultural preferences for all markets"""
    defaults = [
        {
            'market': 'global',
            'primary_color': '#3B82F6',
            'secondary_color': '#10B981',
            'date_format': 'Y-m-d',
            'time_format': '24h',
            'show_ratings': True,
            'show_photos': True,
            'require_phone_verification': False,
            'allow_anonymous_reviews': False,
        },
        {
            'market': 'cn',
            'primary_color': '#DC2626',  # Red for China
            'secondary_color': '#F59E0B',  # Amber
            'date_format': 'Y年m月d日',
            'time_format': '24h',
            'show_ratings': True,
            'show_photos': True,
            'require_phone_verification': True,
            'allow_anonymous_reviews': False,
        },
        {
            'market': 'ru',
            'primary_color': '#1E40AF',  # Blue for Russia
            'secondary_color': '#DC2626',  # Red
            'date_format': 'd.m.Y',
            'time_format': '24h',
            'show_ratings': True,
            'show_photos': True,
            'require_phone_verification': False,
            'allow_anonymous_reviews': True,
        },
        {
            'market': 'jp',
            'primary_color': '#DC2626',  # Red for Japan
            'secondary_color': '#6B7280',  # Gray
            'date_format': 'Y年m月d日',
            'time_format': '24h',
            'show_ratings': True,
            'show_photos': True,
            'require_phone_verification': True,
            'allow_anonymous_reviews': False,
        },
        {
            'market': 'us',
            'primary_color': '#3B82F6',  # Blue for US
            'secondary_color': '#10B981',  # Green
            'date_format': 'm/d/Y',
            'time_format': '12h',
            'show_ratings': True,
            'show_photos': True,
            'require_phone_verification': False,
            'allow_anonymous_reviews': False,
        },
    ]
    
    for default in defaults:
        CulturalPreference.objects.get_or_create(
            market=default['market'],
            defaults=default
        )

def create_default_regional_settings():
    """Create default regional settings"""
    defaults = [
        {
            'country_code': 'CN',
            'country_name': 'China',
            'currency_code': 'CNY',
            'currency_symbol': '¥',
            'timezone': 'Asia/Shanghai',
            'gdpr_compliant': False,
            'require_business_license': True,
        },
        {
            'country_code': 'RU',
            'country_name': 'Russia',
            'currency_code': 'RUB',
            'currency_symbol': '₽',
            'timezone': 'Europe/Moscow',
            'gdpr_compliant': False,
            'require_business_license': True,
        },
        {
            'country_code': 'JP',
            'country_name': 'Japan',
            'currency_code': 'JPY',
            'currency_symbol': '¥',
            'timezone': 'Asia/Tokyo',
            'gdpr_compliant': False,
            'require_business_license': True,
        },
        {
            'country_code': 'US',
            'country_name': 'United States',
            'currency_code': 'USD',
            'currency_symbol': '$',
            'timezone': 'America/New_York',
            'gdpr_compliant': True,
            'require_business_license': False,
        },
    ]
    
    for default in defaults:
        RegionalSetting.objects.get_or_create(
            country_code=default['country_code'],
            defaults=default
        )
