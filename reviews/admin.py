from django.contrib import admin
from unfold.admin import ModelAdmin, TabularInline
from .models import Review, ReviewImage

class ReviewImageInline(TabularInline):
    model = ReviewImage
    extra = 1

@admin.register(Review)
class ReviewAdmin(ModelAdmin):
    list_display = ('user', 'business', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('user__username', 'business__name', 'comment')
    autocomplete_fields = ('user', 'business')
    inlines = [ReviewImageInline]

@admin.register(ReviewImage)
class ReviewImageAdmin(ModelAdmin):
    list_display = ('review', 'uploaded_at')
    readonly_fields = ('uploaded_at',)
