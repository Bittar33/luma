from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from businesses.models import Business
from .models import Review, ReviewImage

def add_review(request, business_id):
    """Add a review for a business"""
    business = get_object_or_404(Business, id=business_id)
    
    if request.method == 'POST':
        rating = request.POST.get('rating')
        comment = request.POST.get('comment')
        
        if rating and 1 <= int(rating) <= 5:
            review = Review.objects.create(
                user=request.user,
                business=business,
                rating=int(rating),
                comment=comment
            )
            
            # Handle uploaded images
            for image_file in request.FILES.getlist('images'):
                ReviewImage.objects.create(review=review, image=image_file)
            
            messages.success(request, _('Review added successfully'))
            return redirect('businesses:detail', business_id=business_id)
        else:
            messages.error(request, _('Invalid rating'))
    
    return render(request, 'reviews/add_review.html', {'business': business})

def review_detail(request, review_id):
    """View review details"""
    review = get_object_or_404(Review.objects.select_related('user', 'business'), id=review_id)
    return render(request, 'reviews/review_detail.html', {'review': review})
