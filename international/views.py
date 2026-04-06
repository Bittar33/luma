from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.utils import translation
from django.conf import settings
from businesses.models import Business, Category
from reviews.models import Review
from .models import CulturalPreference, RegionalSetting, BusinessTranslation, CategoryTranslation
from django.contrib.auth.decorators import login_required

def get_cultural_preferences(request):
    """Get cultural preferences based on user's location or language"""
    # Get market from user preference or IP-based detection
    market = request.GET.get('market', 'global')
    
    try:
        preferences = CulturalPreference.objects.get(market=market)
        return JsonResponse({
            'success': True,
            'preferences': {
                'primary_color': preferences.primary_color,
                'secondary_color': preferences.secondary_color,
                'date_format': preferences.date_format,
                'time_format': preferences.time_format,
                'show_ratings': preferences.show_ratings,
                'show_photos': preferences.show_photos,
                'require_phone_verification': preferences.require_phone_verification,
                'allow_anonymous_reviews': preferences.allow_anonymous_reviews,
            }
        })
    except CulturalPreference.DoesNotExist:
        # Return global defaults
        return JsonResponse({
            'success': True,
            'preferences': {
                'primary_color': '#3B82F6',
                'secondary_color': '#10B981',
                'date_format': 'Y-m-d',
                'time_format': '24h',
                'show_ratings': True,
                'show_photos': True,
                'require_phone_verification': False,
                'allow_anonymous_reviews': False,
            }
        })

def get_translated_business(request, business_id):
    """Get business with translations based on current language"""
    business = get_object_or_404(Business, id=business_id)
    current_language = translation.get_language()
    
    # Try to get translation for current language
    try:
        translation_obj = business.translations.get(language=current_language)
        response_data = {
            'id': business.id,
            'name': translation_obj.name,
            'description': translation_obj.description,
            'address': translation_obj.address,
            'original_name': business.name,
            'original_description': business.description,
            'original_address': business.address,
            'category': business.category.name if business.category else None,
            'latitude': float(business.latitude) if business.latitude else None,
            'longitude': float(business.longitude) if business.longitude else None,
            'phone': business.phone,
            'website': business.website,
            'cover_image': business.cover_image.url if business.cover_image else None,
            'created_at': business.created_at.isoformat(),
            'updated_at': business.updated_at.isoformat(),
        }
    except BusinessTranslation.DoesNotExist:
        # Fallback to original content
        response_data = {
            'id': business.id,
            'name': business.name,
            'description': business.description,
            'address': business.address,
            'category': business.category.name if business.category else None,
            'latitude': float(business.latitude) if business.latitude else None,
            'longitude': float(business.longitude) if business.longitude else None,
            'phone': business.phone,
            'website': business.website,
            'cover_image': business.cover_image.url if business.cover_image else None,
            'created_at': business.created_at.isoformat(),
            'updated_at': business.updated_at.isoformat(),
        }
    
    return JsonResponse(response_data)

def get_translated_category(request, category_id):
    """Get category with translations based on current language"""
    category = get_object_or_404(Category, id=category_id)
    current_language = translation.get_language()
    
    try:
        translation_obj = category.translations.get(language=current_language)
        response_data = {
            'id': category.id,
            'name': translation_obj.name,
            'description': translation_obj.description,
            'original_name': category.name,
            'icon_name': category.icon_name,
        }
    except CategoryTranslation.DoesNotExist:
        response_data = {
            'id': category.id,
            'name': category.name,
            'description': '',
            'icon_name': category.icon_name,
        }
    
    return JsonResponse(response_data)

@require_http_methods(["POST"])
def set_language_preference(request):
    """Set user's language preference"""
    language_code = request.POST.get('language', 'en')
    
    # Validate language code
    valid_languages = [lang[0] for lang in settings.LANGUAGES]
    if language_code not in valid_languages:
        return JsonResponse({'success': False, 'error': 'Invalid language code'})
    
    # Activate language
    translation.activate(language_code)
    request.session[translation.LANGUAGE_SESSION_KEY] = language_code
    
    # Set cultural preference based on language
    market_mapping = {
        'zh_Hans': 'cn',
        'ru': 'ru',
        'ja': 'jp',
        'en': 'us',
    }
    
    market = market_mapping.get(language_code, 'global')
    request.session['market'] = market
    
    return JsonResponse({
        'success': True,
        'language': language_code,
        'market': market
    })

def get_localized_businesses(request):
    """Get businesses with localization support"""
    current_language = translation.get_language()
    businesses = Business.objects.select_related('category', 'owner').prefetch_related('translations')
    
    businesses_data = []
    for business in businesses:
        # Try to get translation
        try:
            translation_obj = business.translations.get(language=current_language)
            name = translation_obj.name
            description = translation_obj.description
            address = translation_obj.address
        except BusinessTranslation.DoesNotExist:
            name = business.name
            description = business.description
            address = business.address
        
        # Get category translation
        category_name = business.category.name if business.category else None
        if business.category:
            try:
                cat_translation = business.category.translations.get(language=current_language)
                category_name = cat_translation.name
            except CategoryTranslation.DoesNotExist:
                pass
        
        # Get average rating
        avg_rating = business.reviews.aggregate(models.Avg('rating'))['rating__avg'] or 0
        
        businesses_data.append({
            'id': business.id,
            'name': name,
            'description': description,
            'address': address,
            'category': category_name,
            'latitude': float(business.latitude) if business.latitude else None,
            'longitude': float(business.longitude) if business.longitude else None,
            'phone': business.phone,
            'website': business.website,
            'cover_image': business.cover_image.url if business.cover_image else None,
            'average_rating': round(avg_rating, 1),
            'review_count': business.reviews.count(),
            'created_at': business.created_at.isoformat(),
        })
    
    return JsonResponse({'businesses': businesses_data})

@login_required
def get_user_regional_settings(request):
    """Get regional settings based on user's location"""
    # This would typically use IP geolocation or user profile
    country_code = request.GET.get('country', 'US')
    
    try:
        settings_obj = RegionalSetting.objects.get(country_code=country_code)
        return JsonResponse({
            'success': True,
            'settings': {
                'country_name': settings_obj.country_name,
                'currency_code': settings_obj.currency_code,
                'currency_symbol': settings_obj.currency_symbol,
                'timezone': settings_obj.timezone,
                'gdpr_compliant': settings_obj.gdpr_compliant,
                'require_business_license': settings_obj.require_business_license,
            }
        })
    except RegionalSetting.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Regional settings not found'
        })
