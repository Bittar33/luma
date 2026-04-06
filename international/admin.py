from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import CulturalPreference, RegionalSetting, CategoryTranslation, BusinessTranslation

@admin.register(CulturalPreference)
class CulturalPreferenceAdmin(ModelAdmin):
    list_display = ('market', 'primary_color', 'secondary_color', 'show_ratings', 'show_photos')
    list_filter = ('market', 'show_ratings', 'show_photos')
    search_fields = ('market',)

@admin.register(RegionalSetting)
class RegionalSettingAdmin(ModelAdmin):
    list_display = ('country_name', 'country_code', 'currency_code', 'timezone')
    list_filter = ('country_code', 'currency_code')
    search_fields = ('country_name', 'country_code')

@admin.register(CategoryTranslation)
class CategoryTranslationAdmin(ModelAdmin):
    list_display = ('category', 'language', 'name')
    list_filter = ('language',)
    search_fields = ('name', 'category__name')

@admin.register(BusinessTranslation)
class BusinessTranslationAdmin(ModelAdmin):
    list_display = ('business', 'language', 'name')
    list_filter = ('language',)
    search_fields = ('name', 'business__name', 'description')
