from django.contrib import admin
from unfold.admin import ModelAdmin, TabularInline
from .models import Category, Business
from international.models import CategoryTranslation, BusinessTranslation

class CategoryTranslationInline(TabularInline):
    model = CategoryTranslation
    extra = 1

class BusinessTranslationInline(TabularInline):
    model = BusinessTranslation
    extra = 1

@admin.register(Category)
class CategoryAdmin(ModelAdmin):
    list_display = ('name', 'slug', 'icon_name')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)
    inlines = [CategoryTranslationInline]

@admin.register(Business)
class BusinessAdmin(ModelAdmin):
    list_display = ('name', 'owner', 'category', 'created_at')
    list_filter = ('category', 'created_at')
    search_fields = ('name', 'description', 'owner__username', 'address')
    autocomplete_fields = ('owner', 'category')
    readonly_fields = ('created_at', 'updated_at')
    inlines = [BusinessTranslationInline]
