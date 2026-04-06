from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Count, Avg, Q
from django.utils import timezone
from datetime import timedelta

from users.models import User as CustomUser
from businesses.models import Business, Category
from reviews.models import Review


def is_admin(user):
    """Check if user is admin"""
    return user.is_authenticated and user.is_superuser


@login_required
@user_passes_test(is_admin, login_url='/login/')
def dashboard(request):
    """Dashboard view with statistics"""
    # Statistics
    total_users = CustomUser.objects.count()
    active_businesses = Business.objects.filter(is_active=True).count()
    total_reviews = Review.objects.count()
    pending_approvals = Business.objects.filter(is_active=False).count()
    
    context = {
        'total_users': total_users,
        'active_businesses': active_businesses,
        'total_reviews': total_reviews,
        'pending_approvals': pending_approvals,
    }
    
    return render(request, 'backend/dashboard.html', context)


@login_required
@user_passes_test(is_admin, login_url='/login/')
def users_list(request):
    """List all users with filters"""
    users = CustomUser.objects.all()
    
    # Search filter
    search = request.GET.get('search')
    if search:
        users = users.filter(
            Q(username__icontains=search) | 
            Q(email__icontains=search)
        )
    
    # Role filter
    role = request.GET.get('role')
    if role == 'business_owner':
        users = users.filter(is_business_owner=True)
    elif role == 'admin':
        users = users.filter(is_superuser=True)
    elif role == 'user':
        users = users.filter(is_business_owner=False, is_superuser=False)
    
    # Status filter
    status = request.GET.get('status')
    if status == 'active':
        users = users.filter(is_active=True)
    elif status == 'inactive':
        users = users.filter(is_active=False)
    
    # Date filter
    date_from = request.GET.get('date_from')
    if date_from:
        users = users.filter(date_joined__gte=date_from)
    
    context = {
        'users': users,
    }
    
    return render(request, 'backend/users.html', context)


@login_required
@user_passes_test(is_admin, login_url='/login/')
def user_create(request):
    """Create a new user"""
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        role = request.POST.get('role')
        is_active = request.POST.get('is_active') == 'true'
        phone_number = request.POST.get('phone_number')
        
        # Validation
        if password != confirm_password:
            messages.error(request, 'Passwords do not match')
            return render(request, 'backend/user_form.html')
        
        if CustomUser.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists')
            return render(request, 'backend/user_form.html')
        
        if CustomUser.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists')
            return render(request, 'backend/user_form.html')
        
        # Create user
        user = CustomUser.objects.create_user(
            username=username,
            email=email,
            password=password,
            is_active=is_active,
            is_business_owner=(role == 'business_owner'),
            is_superuser=(role == 'admin'),
            phone_number=phone_number
        )
        
        messages.success(request, f'User {username} created successfully')
        return redirect('backend:users')
    
    return render(request, 'backend/user_form.html')


@login_required
@user_passes_test(is_admin, login_url='/login/')
def user_edit(request, user_id):
    """Edit an existing user"""
    user = get_object_or_404(CustomUser, id=user_id)
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        role = request.POST.get('role')
        is_active = request.POST.get('is_active') == 'true'
        phone_number = request.POST.get('phone_number')
        
        # Update user
        user.username = username
        user.email = email
        user.is_active = is_active
        user.is_business_owner = (role == 'business_owner')
        user.is_superuser = (role == 'admin')
        user.phone_number = phone_number
        user.save()
        
        messages.success(request, f'User {username} updated successfully')
        return redirect('backend:users')
    
    context = {
        'user': user,
    }
    
    return render(request, 'backend/user_form.html', context)


@login_required
@user_passes_test(is_admin, login_url='/login/')
def user_delete(request, user_id):
    """Delete a user"""
    user = get_object_or_404(CustomUser, id=user_id)
    
    if user.is_superuser:
        messages.error(request, 'Cannot delete admin users')
        return redirect('backend:users')
    
    username = user.username
    user.delete()
    
    messages.success(request, f'User {username} deleted successfully')
    return redirect('backend:users')


@login_required
@user_passes_test(is_admin, login_url='/login/')
def businesses_list(request):
    """List all businesses with filters"""
    businesses = Business.objects.all()
    
    # Search filter
    search = request.GET.get('search')
    if search:
        businesses = businesses.filter(name__icontains=search)
    
    # Category filter
    category_id = request.GET.get('category')
    if category_id:
        businesses = businesses.filter(category_id=category_id)
    
    # Status filter
    status = request.GET.get('status')
    if status == 'active':
        businesses = businesses.filter(is_active=True)
    elif status == 'pending':
        businesses = businesses.filter(is_active=False)
    elif status == 'suspended':
        businesses = businesses.filter(is_suspended=True)
    
    context = {
        'businesses': businesses,
        'categories': Category.objects.all(),
    }
    
    return render(request, 'backend/businesses.html', context)


@login_required
@user_passes_test(is_admin, login_url='/login/')
def businesses_pending(request):
    """List pending businesses for approval"""
    businesses = Business.objects.filter(is_active=False)
    
    context = {
        'businesses': businesses,
    }
    
    return render(request, 'backend/businesses.html', context)


@login_required
@user_passes_test(is_admin, login_url='/login/')
def business_edit(request, business_id):
    """Edit a business"""
    business = get_object_or_404(Business, id=business_id)
    
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        address = request.POST.get('address')
        category_id = request.POST.get('category')
        
        business.name = name
        business.description = description
        business.address = address
        business.category_id = category_id
        business.save()
        
        messages.success(request, f'Business {name} updated successfully')
        return redirect('backend:businesses')
    
    context = {
        'business': business,
        'categories': Category.objects.all(),
    }
    
    return render(request, 'backend/business_form.html', context)


@login_required
@user_passes_test(is_admin, login_url='/login/')
def business_approve(request, business_id):
    """Approve a business"""
    business = get_object_or_404(Business, id=business_id)
    business.is_active = True
    business.save()
    
    messages.success(request, f'Business {business.name} approved successfully')
    return redirect('backend:businesses')


@login_required
@user_passes_test(is_admin, login_url='/login/')
def business_suspend(request, business_id):
    """Suspend a business"""
    business = get_object_or_404(Business, id=business_id)
    business.is_suspended = True
    business.is_active = False
    business.save()
    
    messages.success(request, f'Business {business.name} suspended successfully')
    return redirect('backend:businesses')


@login_required
@user_passes_test(is_admin, login_url='/login/')
def business_delete(request, business_id):
    """Delete a business"""
    business = get_object_or_404(Business, id=business_id)
    name = business.name
    business.delete()
    
    messages.success(request, f'Business {name} deleted successfully')
    return redirect('backend:businesses')


@login_required
@user_passes_test(is_admin, login_url='/login/')
def categories_list(request):
    """List all categories"""
    categories = Category.objects.all()
    
    context = {
        'categories': categories,
    }
    
    return render(request, 'backend/categories.html', context)


@login_required
@user_passes_test(is_admin, login_url='/login/')
def reviews_list(request):
    """List all reviews"""
    reviews = Review.objects.all()
    
    context = {
        'reviews': reviews,
    }
    
    return render(request, 'backend/reviews.html', context)


@login_required
@user_passes_test(is_admin, login_url='/login/')
def reviews_flagged(request):
    """List flagged reviews"""
    reviews = Review.objects.filter(is_flagged=True)
    
    context = {
        'reviews': reviews,
    }
    
    return render(request, 'backend/reviews.html', context)


@login_required
@user_passes_test(is_admin, login_url='/login/')
def review_approve(request, review_id):
    """Approve a review"""
    review = get_object_or_404(Review, id=review_id)
    review.is_flagged = False
    review.save()
    
    messages.success(request, 'Review approved successfully')
    return redirect('backend:reviews')


@login_required
@user_passes_test(is_admin, login_url='/login/')
def review_delete(request, review_id):
    """Delete a review"""
    review = get_object_or_404(Review, id=review_id)
    review.delete()
    
    messages.success(request, 'Review deleted successfully')
    return redirect('backend:reviews')


@login_required
@user_passes_test(is_admin, login_url='/login/')
def settings(request):
    """Platform settings"""
    if request.method == 'POST':
        # Handle settings update
        messages.success(request, 'Settings updated successfully')
        return redirect('backend:settings')
    
    context = {}
    
    return render(request, 'backend/settings.html', context)
