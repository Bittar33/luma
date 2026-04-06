from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.db.models import Q, Avg, Count
from django.utils.translation import gettext_lazy as _
from django.core.paginator import Paginator
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from .models import Business, Category
from reviews.models import Review
from international.models import BusinessTranslation, CategoryTranslation
import json

def home(request):
    """Home page view"""
    return render(request, 'home.html')

def business_list(request):
    """Display list of businesses with filtering and search"""
    businesses = Business.objects.select_related('category', 'owner').prefetch_related('reviews', 'translations')
    categories = Category.objects.all()
    
    # Get search query
    search_query = request.GET.get('search', '')
    category_id = request.GET.get('category', '')
    sort_by = request.GET.get('sort', 'name')
    
    # Apply filters
    if search_query:
        businesses = businesses.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(address__icontains=search_query)
        )
    
    if category_id:
        businesses = businesses.filter(category_id=category_id)
    
    # Apply sorting
    if sort_by == 'rating':
        businesses = businesses.annotate(
            avg_rating=Avg('reviews__rating')
        ).order_by('-avg_rating')
    elif sort_by == 'newest':
        businesses = businesses.order_by('-created_at')
    else:  # name
        businesses = businesses.order_by('name')
    
    # Pagination
    paginator = Paginator(businesses, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Add ratings to each business
    for business in page_obj:
        business.average_rating = business.reviews.aggregate(
            avg_rating=Avg('rating')
        )['avg_rating'] or 0
        business.review_count = business.reviews.count()
    
    context = {
        'businesses': page_obj,
        'categories': categories,
        'search_query': search_query,
        'selected_category': category_id,
        'sort_by': sort_by,
    }
    
    return render(request, 'businesses/business_list.html', context)

def business_detail(request, business_id):
    """Display detailed information about a business"""
    business = get_object_or_404(
        Business.objects.select_related('category', 'owner')
        .prefetch_related('reviews__user', 'reviews__images', 'translations'),
        id=business_id
    )
    
    # Get translated content if available
    try:
        translation = business.translations.get(language=request.LANGUAGE_CODE)
        business.name = translation.name
        business.description = translation.description
        business.address = translation.address
    except BusinessTranslation.DoesNotExist:
        pass
    
    # Get category translation
    if business.category:
        try:
            cat_translation = business.category.translations.get(language=request.LANGUAGE_CODE)
            business.category.name = cat_translation.name
        except CategoryTranslation.DoesNotExist:
            pass
    
    # Get reviews with pagination
    reviews = business.reviews.select_related('user').prefetch_related('images').order_by('-created_at')
    paginator = Paginator(reviews, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Calculate ratings breakdown
    ratings_breakdown = {}
    for i in range(1, 6):
        ratings_breakdown[i] = business.reviews.filter(rating=i).count()
    
    # Check if user can review
    can_review = False
    if request.user.is_authenticated:
        can_review = not business.reviews.filter(user=request.user).exists()
    
    context = {
        'business': business,
        'reviews': page_obj,
        'ratings_breakdown': ratings_breakdown,
        'can_review': can_review,
        'average_rating': business.reviews.aggregate(avg_rating=Avg('rating'))['avg_rating'] or 0,
        'total_reviews': business.reviews.count(),
    }
    
    return render(request, 'businesses/business_detail.html', context)

def category_list(request):
    """Display list of categories"""
    categories = Category.objects.prefetch_related('businesses', 'translations')
    
    # Add business counts and translations
    for category in categories:
        category.business_count = category.businesses.count()
        
        # Get translated name if available
        try:
            translation = category.translations.get(language=request.LANGUAGE_CODE)
            category.display_name = translation.name
        except CategoryTranslation.DoesNotExist:
            category.display_name = category.name
    
    context = {
        'categories': categories,
    }
    
    return render(request, 'businesses/category_list.html', context)

def category_detail(request, category_id):
    """Display businesses in a specific category"""
    category = get_object_or_404(Category, id=category_id)
    
    # Get translated category name
    try:
        translation = category.translations.get(language=request.LANGUAGE_CODE)
        category.display_name = translation.name
    except CategoryTranslation.DoesNotExist:
        category.display_name = category.name
    
    businesses = category.businesses.select_related('owner').prefetch_related('reviews', 'translations')
    
    # Add ratings
    for business in businesses:
        business.average_rating = business.reviews.aggregate(
            avg_rating=Avg('rating')
        )['avg_rating'] or 0
        business.review_count = business.reviews.count()
    
    context = {
        'category': category,
        'businesses': businesses,
    }
    
    return render(request, 'businesses/category_detail.html', context)

@require_http_methods(["GET"])
def search(request):
    """AJAX search endpoint"""
    query = request.GET.get('q', '')
    category_id = request.GET.get('category', '')
    
    businesses = Business.objects.select_related('category', 'owner').prefetch_related('reviews', 'translations')
    
    if query:
        businesses = businesses.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(address__icontains=query)
        )
    
    if category_id:
        businesses = businesses.filter(category_id=category_id)
    
    # Prepare response data
    results = []
    for business in businesses:
        # Get translation if available
        try:
            translation = business.translations.get(language=request.LANGUAGE_CODE)
            name = translation.name
            description = translation.description
        except BusinessTranslation.DoesNotExist:
            name = business.name
            description = business.description
        
        # Get category translation
        category_name = business.category.name if business.category else ''
        if business.category:
            try:
                cat_translation = business.category.translations.get(language=request.LANGUAGE_CODE)
                category_name = cat_translation.name
            except CategoryTranslation.DoesNotExist:
                pass
        
        results.append({
            'id': business.id,
            'name': name,
            'description': description[:100] + '...' if len(description) > 100 else description,
            'category': category_name,
            'address': business.address,
            'average_rating': business.reviews.aggregate(avg_rating=Avg('rating'))['avg_rating'] or 0,
            'review_count': business.reviews.count(),
            'cover_image': business.cover_image.url if business.cover_image else None,
        })
    
    return JsonResponse({
        'success': True,
        'results': results,
        'count': len(results),
    })

@login_required
@require_http_methods(["POST"])
def add_review(request, business_id):
    """Add a review for a business"""
    business = get_object_or_404(Business, id=business_id)
    
    # Check if user already reviewed
    if business.reviews.filter(user=request.user).exists():
        return JsonResponse({
            'success': False,
            'error': _('You have already reviewed this business')
        }, status=400)
    
    try:
        data = json.loads(request.body)
        rating = int(data.get('rating', 0))
        comment = data.get('comment', '')
        
        if not 1 <= rating <= 5:
            return JsonResponse({
                'success': False,
                'error': _('Rating must be between 1 and 5')
            }, status=400)
        
        # Create review
        review = Review.objects.create(
            user=request.user,
            business=business,
            rating=rating,
            comment=comment
        )
        
        return JsonResponse({
            'success': True,
            'review': {
                'id': review.id,
                'rating': review.rating,
                'comment': review.comment,
                'created_at': review.created_at.isoformat(),
                'user': {
                    'username': request.user.username,
                    'profile_picture': request.user.profile_picture.url if request.user.profile_picture else None,
                }
            }
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': _('Invalid request data')
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)
