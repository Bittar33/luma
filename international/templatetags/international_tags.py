from django import template
from django.utils import translation
from django.utils.formats import date_format, time_format
from django.utils.timezone import localtime
from ..models import CulturalPreference, RegionalSetting

register = template.Library()

@register.simple_tag
def get_cultural_preference(request):
    """Get cultural preferences for the current request"""
    return getattr(request, 'cultural_preferences', None)

@register.simple_tag
def get_regional_settings(request):
    """Get regional settings for the current request"""
    return getattr(request, 'regional_settings', None)

@register.simple_tag
def format_localized_date(value, preference=None):
    """Format date according to cultural preferences"""
    if not value:
        return ''
    
    if preference and hasattr(preference, 'date_format'):
        date_format_str = preference.date_format
    else:
        date_format_str = 'Y-m-d'
    
    try:
        return date_format(localtime(value), date_format_str)
    except (ValueError, TypeError):
        return str(value)

@register.simple_tag
def format_localized_time(value, preference=None):
    """Format time according to cultural preferences"""
    if not value:
        return ''
    
    if preference and hasattr(preference, 'time_format'):
        time_format_str = 'H:i' if preference.time_format == '24h' else 'g:i A'
    else:
        time_format_str = 'H:i'
    
    try:
        return time_format(localtime(value), time_format_str)
    except (ValueError, TypeError):
        return str(value)

@register.simple_tag
def get_currency_symbol(regional_settings=None):
    """Get currency symbol based on regional settings"""
    if regional_settings and hasattr(regional_settings, 'currency_symbol'):
        return regional_settings.currency_symbol
    return '$'

@register.simple_tag
def should_show_ratings(preference=None):
    """Check if ratings should be shown based on cultural preferences"""
    if preference and hasattr(preference, 'show_ratings'):
        return preference.show_ratings
    return True

@register.simple_tag
def should_show_photos(preference=None):
    """Check if photos should be shown based on cultural preferences"""
    if preference and hasattr(preference, 'show_photos'):
        return preference.show_photos
    return True

@register.simple_tag
def get_primary_color(preference=None):
    """Get primary color from cultural preferences"""
    if preference and hasattr(preference, 'primary_color'):
        return preference.primary_color
    return '#3B82F6'

@register.simple_tag
def get_secondary_color(preference=None):
    """Get secondary color from cultural preferences"""
    if preference and hasattr(preference, 'secondary_color'):
        return preference.secondary_color
    return '#10B981'

@register.simple_tag
def get_market_language_code(market):
    """Get language code for a specific market"""
    market_mapping = {
        'cn': 'zh_Hans',
        'ru': 'ru',
        'jp': 'ja',
        'us': 'en',
        'global': 'en',
    }
    return market_mapping.get(market, 'en')

@register.filter
def truncatechars_smart(value, arg):
    """
    Truncate string after a certain number of characters,
    but try not to cut words in half
    """
    try:
        length = int(arg)
    except ValueError:
        return value
    
    if len(value) <= length:
        return value
    
    # Find the last space before the limit
    truncated = value[:length]
    last_space = truncated.rfind(' ')
    
    if last_space > length * 0.8:  # If we can keep most of the content
        return truncated[:last_space] + '...'
    else:
        return truncated + '...'

@register.simple_tag
def get_language_name(language_code):
    """Get full language name from language code"""
    languages = {
        'en': 'English',
        'zh_Hans': '中文 (简体)',
        'ru': 'Русский',
        'ja': '日本語',
    }
    return languages.get(language_code, language_code)

@register.simple_tag
def is_rtl_language(language_code):
    """Check if language is right-to-left"""
    rtl_languages = ['ar', 'he', 'fa', 'ur']
    return language_code in rtl_languages

@register.inclusion_tag('international/language_switcher.html')
def language_switcher(current_language=None):
    """Render language switcher dropdown"""
    if not current_language:
        current_language = translation.get_language()
    
    languages = [
        ('en', 'English', '🇺🇸'),
        ('zh_Hans', '中文', '🇨🇳'),
        ('ru', 'Русский', '🇷🇺'),
        ('ja', '日本語', '🇯🇵'),
    ]
    
    return {
        'current_language': current_language,
        'languages': languages,
    }

@register.simple_tag
def get_market_flag(market):
    """Get flag emoji for market"""
    flags = {
        'cn': '🇨🇳',
        'ru': '🇷🇺',
        'jp': '🇯🇵',
        'us': '🇺🇸',
        'global': '🌍',
    }
    return flags.get(market, '🌍')

@register.filter
def rating_stars(rating):
    """Convert rating number to star display"""
    try:
        rating = float(rating)
    except (ValueError, TypeError):
        return ''
    
    full_stars = int(rating)
    half_star = 1 if rating % 1 >= 0.5 else 0
    empty_stars = 5 - full_stars - half_star
    
    stars = '★' * full_stars
    if half_star:
        stars += '☆'
    stars += '☆' * empty_stars
    
    return stars

@register.simple_tag
def get_payment_methods_for_market(market):
    """Get preferred payment methods for a market"""
    payment_methods = {
        'cn': ['Alipay', 'WeChat Pay', 'UnionPay', 'Credit Card'],
        'ru': ['Credit Card', 'Cash', 'Yandex Pay', 'Qiwi'],
        'jp': ['Credit Card', 'Cash', 'Konbini', 'Line Pay'],
        'us': ['Credit Card', 'Cash', 'Apple Pay', 'Google Pay'],
        'global': ['Credit Card', 'Cash', 'Mobile Payment'],
    }
    return payment_methods.get(market, payment_methods['global'])
