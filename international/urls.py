from django.urls import path
from . import views

app_name = 'international'

urlpatterns = [
    path('preferences/', views.get_cultural_preferences, name='cultural_preferences'),
    path('business/<int:business_id>/translated/', views.get_translated_business, name='translated_business'),
    path('category/<int:category_id>/translated/', views.get_translated_category, name='translated_category'),
    path('set-language/', views.set_language_preference, name='set_language'),
    path('businesses/localized/', views.get_localized_businesses, name='localized_businesses'),
    path('regional-settings/', views.get_user_regional_settings, name='regional_settings'),
]
