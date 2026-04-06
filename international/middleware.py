from django.utils import translation
from django.utils.deprecation import MiddlewareMixin
from django.http import HttpResponse
from .models import CulturalPreference, RegionalSetting
import geoip2.database
import geoip2.errors

class CulturalPreferenceMiddleware(MiddlewareMixin):
    """
    Middleware to detect user's location and apply cultural preferences
    """
    
    def process_request(self, request):
        # Try to get market from session first
        market = request.session.get('market')
        
        if not market:
            # Try to detect from IP
            market = self.detect_market_from_ip(request)
            if market:
                request.session['market'] = market
        
        # Apply cultural preferences
        if market:
            try:
                preferences = CulturalPreference.objects.get(market=market)
                request.cultural_preferences = preferences
            except CulturalPreference.DoesNotExist:
                # Fallback to global preferences
                try:
                    preferences = CulturalPreference.objects.get(market='global')
                    request.cultural_preferences = preferences
                except CulturalPreference.DoesNotExist:
                    request.cultural_preferences = None
        else:
            request.cultural_preferences = None
        
        # Set regional settings
        country_code = request.session.get('country_code')
        if country_code:
            try:
                regional_settings = RegionalSetting.objects.get(country_code=country_code)
                request.regional_settings = regional_settings
            except RegionalSetting.DoesNotExist:
                request.regional_settings = None
        else:
            request.regional_settings = None
    
    def detect_market_from_ip(self, request):
        """Detect market from user's IP address"""
        # Get user's IP address
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        
        # Skip localhost
        if ip in ['127.0.0.1', 'localhost', '::1']:
            return None
        
        try:
            # Try to use GeoIP2 database (you'll need to download this)
            # This is a placeholder - you'll need to configure the actual GeoIP database
            # with geoip2.database.Reader('path/to/GeoLite2-Country.mmdb') as reader:
            #     response = reader.country(ip)
            #     country_code = response.country.iso_code
            #     return self.country_to_market(country_code)
            pass
        except (geoip2.errors.AddressNotFoundError, FileNotFoundError):
            pass
        
        return None
    
    def country_to_market(self, country_code):
        """Convert country code to market"""
        mapping = {
            'CN': 'cn',
            'RU': 'ru',
            'JP': 'jp',
            'US': 'us',
        }
        return mapping.get(country_code, 'global')

class LanguageDetectionMiddleware(MiddlewareMixin):
    """
    Middleware to detect and set user's language preference
    """
    
    def process_request(self, request):
        # Check if language is explicitly set
        if 'language' in request.session:
            language = request.session.get('language')
            translation.activate(language)
            request.LANGUAGE_CODE = language
            return
        
        # Try to detect from Accept-Language header
        accept_language = request.META.get('HTTP_ACCEPT_LANGUAGE', '')
        if accept_language:
            # Parse Accept-Language header
            languages = [lang.split(';')[0].strip() for lang in accept_language.split(',')]
            
            # Map common language codes to our supported languages
            language_mapping = {
                'zh': 'zh_Hans',
                'zh-cn': 'zh_Hans',
                'zh-hans': 'zh_Hans',
                'ru': 'ru',
                'ja': 'ja',
                'en': 'en',
                'en-us': 'en',
            }
            
            for lang in languages:
                if lang.lower() in language_mapping:
                    language = language_mapping[lang.lower()]
                    translation.activate(language)
                    request.LANGUAGE_CODE = language
                    request.session['language'] = language
                    return
        
        # Fallback to default language
        language = translation.get_language()
        translation.activate(language)
        request.LANGUAGE_CODE = language
