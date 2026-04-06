# Luma Internationalization & Localization Guide

## Overview

This guide covers the internationalization (i18n) and localization (l10n) features implemented in the Luma platform to support Chinese, Russian, and Japanese markets, following software engineering best practices.

## Architecture

### Core Components

1. **International App** (`international/`)
   - Models for multilingual content
   - Cultural preferences management
   - Regional settings configuration
   - Translation management system

2. **Language Support**
   - English (en) - Default
   - Chinese Simplified (zh_Hans)
   - Russian (ru)
   - Japanese (ja)

3. **Cultural Adaptations**
   - Market-specific UI preferences
   - Local payment methods
   - Regional compliance settings
   - Cultural color schemes

## Implementation Details

### 1. Multilingual Content Management

#### Models

```python
# Base translation model
class MultilingualContent(models.Model):
    language = models.CharField(max_length=10, choices=LANGUAGE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        abstract = True

# Business translations
class BusinessTranslation(MultilingualContent):
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name='translations')
    name = models.CharField(max_length=255)
    description = models.TextField()
    address = models.CharField(max_length=255, blank=True)
```

#### Features
- Automatic translation creation on business/category creation
- Fallback to original content when translation unavailable
- Admin interface for managing translations
- API endpoints for accessing translated content

### 2. Cultural Preferences System

#### Market-Specific Settings

```python
class CulturalPreference(models.Model):
    MARKET_CHOICES = [
        ('global', 'Global'),
        ('cn', 'China'),
        ('ru', 'Russia'),
        ('jp', 'Japan'),
        ('us', 'United States'),
    ]
    
    market = models.CharField(max_length=10, choices=MARKET_CHOICES, unique=True)
    primary_color = models.CharField(max_length=7, default='#3B82F6')
    secondary_color = models.CharField(max_length=7, default='#10B981')
    date_format = models.CharField(max_length=20, default='Y-m-d')
    time_format = models.CharField(max_length=10, default='24h')
    show_ratings = models.BooleanField(default=True)
    show_photos = models.BooleanField(default=True)
    require_phone_verification = models.BooleanField(default=False)
    allow_anonymous_reviews = models.BooleanField(default=False)
```

#### Cultural Adaptations by Market

**China (cn)**
- Colors: Red (#DC2626) and Amber (#F59E0B)
- Date format: Y年m月d日
- Phone verification required
- Payment methods: Alipay, WeChat Pay, UnionPay

**Russia (ru)**
- Colors: Blue (#1E40AF) and Red (#DC2626)
- Date format: d.m.Y
- Anonymous reviews allowed
- Payment methods: Credit Card, Cash, Yandex Pay

**Japan (jp)**
- Colors: Red (#DC2626) and Gray (#6B7280)
- Date format: Y年m月d日
- Phone verification required
- Payment methods: Credit Card, Cash, Konbini, Line Pay

**United States (us)**
- Colors: Blue (#3B82F6) and Green (#10B981)
- Date format: m/d/Y
- 12-hour time format
- Payment methods: Credit Card, Apple Pay, Google Pay

### 3. Regional Settings

```python
class RegionalSetting(models.Model):
    country_code = models.CharField(max_length=2, unique=True)
    country_name = models.CharField(max_length=100)
    currency_code = models.CharField(max_length=3)
    currency_symbol = models.CharField(max_length=5)
    timezone = models.CharField(max_length=50, default='UTC')
    gdpr_compliant = models.BooleanField(default=True)
    require_business_license = models.BooleanField(default=False)
```

### 4. Middleware Implementation

#### Cultural Preference Middleware
- Detects user's market from IP or session
- Loads appropriate cultural preferences
- Applies market-specific settings

#### Language Detection Middleware
- Detects language from Accept-Language header
- Maintains language preference in session
- Falls back to English if unsupported language

### 5. Template System

#### Base Template Features
- Dynamic language switcher
- Cultural color scheme application
- Market-specific font loading
- RTL language support (future)

#### Template Tags
```python
{% load international_tags %}

# Get cultural preferences
{% get_cultural_preference request as preferences %}

# Format localized date
{% format_localized_date business.created_at preferences %}

# Get currency symbol
{% get_currency_symbol regional_settings %}

# Check if ratings should be shown
{% should_show_ratings preferences %}
```

### 6. Translation Files

#### Structure
```
international/locale/
├── zh_Hans/LC_MESSAGES/
│   ├── django.po
│   └── django.mo
├── ru/LC_MESSAGES/
│   ├── django.po
│   └── django.mo
└── ja/LC_MESSAGES/
    ├── django.po
    └── django.mo
```

#### Usage in Templates
```html
{% load i18n %}
<h1>{% trans "Businesses" %}</h1>
<p>{% trans "Discover local businesses in your area" %}</p>
```

#### Usage in Python
```python
from django.utils.translation import gettext_lazy as _

class Business(models.Model):
    name = models.CharField(
        max_length=255,
        verbose_name=_('Business Name')
    )
```

## Deployment Guide

### 1. Setup Requirements

#### Dependencies
```bash
pip install django django-storages boto3 pillow
```

#### Settings Configuration
```python
# settings.py
INSTALLED_APPS = [
    # ... other apps
    'international',
]

MIDDLEWARE = [
    # ... other middleware
    'django.middleware.locale.LocaleMiddleware',
    'international.middleware.CulturalPreferenceMiddleware',
    'international.middleware.LanguageDetectionMiddleware',
]

LANGUAGES = [
    ('en', _('English')),
    ('zh_Hans', _('Chinese (Simplified)')),
    ('ru', _('Russian')),
    ('ja', _('Japanese')),
]

LOCALE_PATHS = [
    BASE_DIR / 'international' / 'locale',
]
```

### 2. Database Migration

```bash
python manage.py makemigrations international
python manage.py migrate
```

### 3. Initialize Cultural Preferences

```bash
python manage.py setup_i18n
```

### 4. Compile Translation Files

```bash
# For each language
django-admin compilemessages --locale=zh_Hans
django-admin compilemessages --locale=ru
django-admin compilemessages --locale=ja
```

### 5. Collect Static Files

```bash
python manage.py collectstatic
```

## API Endpoints

### Cultural Preferences
```
GET /api/international/preferences/?market=cn
```

### Translated Business
```
GET /api/international/business/123/translated/
```

### Set Language
```
POST /api/international/set-language/
Content-Type: application/x-www-form-urlencoded

language=zh_Hans
```

### Localized Businesses
```
GET /api/international/businesses/localized/
```

### Regional Settings
```
GET /api/international/regional-settings/?country=CN
```

## Best Practices

### 1. Content Translation
- Always provide fallback content in English
- Use descriptive translation keys
- Keep translations concise and culturally appropriate
- Test with native speakers

### 2. Cultural Adaptations
- Research local business practices
- Adapt payment methods to local preferences
- Consider local regulations and compliance
- Test color schemes for cultural appropriateness

### 3. Performance Optimization
- Use select_related and prefetch_related for database queries
- Cache translation lookups
- Implement lazy loading for large translation sets
- Use CDN for static assets

### 4. SEO Considerations
- Implement hreflang tags for multilingual SEO
- Use language-specific URLs
- Optimize meta descriptions for each language
- Submit sitemaps for each language version

## Testing

### 1. Unit Tests
```python
from django.test import TestCase
from django.utils.translation import activate
from international.models import CulturalPreference

class CulturalPreferenceTest(TestCase):
    def setUp(self):
        self.cn_preference = CulturalPreference.objects.create(
            market='cn',
            primary_color='#DC2626'
        )
    
    def test_chinese_market_preferences(self):
        activate('zh_Hans')
        preference = CulturalPreference.objects.get(market='cn')
        self.assertEqual(preference.primary_color, '#DC2626')
```

### 2. Integration Tests
- Test language switching functionality
- Verify cultural preference application
- Test translation fallback mechanisms
- Validate API endpoints

### 3. User Acceptance Testing
- Test with native speakers
- Verify cultural appropriateness
- Test payment methods in each market
- Validate compliance with local regulations

## Monitoring and Analytics

### 1. Key Metrics
- Language usage by region
- Translation coverage percentage
- Cultural preference adoption
- Market-specific conversion rates

### 2. Error Tracking
- Missing translation keys
- Cultural preference loading failures
- Language detection issues
- API endpoint errors

## Maintenance

### 1. Regular Tasks
- Update translation files with new content
- Review cultural preferences quarterly
- Monitor market-specific performance
- Update regional compliance settings

### 2. Content Updates
- Use translation management tools for large updates
- Implement translation workflow for new features
- Regular review by native speakers
- A/B test cultural adaptations

## Security Considerations

### 1. Data Protection
- GDPR compliance for EU users
- Local data storage requirements
- Secure handling of personal information
- Encryption of sensitive data

### 2. Access Control
- Role-based translation management
- Secure API endpoints
- Rate limiting for translation requests
- Audit logging for changes

## Future Enhancements

### 1. Additional Languages
- Arabic (RTL support)
- German
- French
- Spanish
- Korean

### 2. Advanced Features
- AI-powered translation suggestions
- Real-time translation updates
- Advanced cultural personalization
- Voice search in multiple languages

### 3. Analytics Improvements
- Market-specific user behavior tracking
- Translation quality metrics
- Cultural preference effectiveness
- Localization ROI measurement

## Support

For questions or issues related to internationalization:
- Check the Django i18n documentation
- Review the cultural preference models
- Consult the translation file structure
- Contact the development team

---

*This guide is maintained by the Luma development team and updated regularly to reflect best practices in internationalization and localization.*
