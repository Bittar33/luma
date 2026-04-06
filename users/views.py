from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from .forms import StyledAuthenticationForm, StyledUserCreationForm

@login_required
def profile(request):
    """User profile view"""
    return render(request, 'users/profile.html')

def login_view(request):
    """Login view with AuthenticationForm for security"""
    if request.method == 'POST':
        form = StyledAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, _('Login successful'))
            return redirect('businesses:home')
        else:
            messages.error(request, _('Invalid username or password'))
    else:
        form = StyledAuthenticationForm()
    
    return render(request, 'users/login.html', {'form': form})

def logout_view(request):
    """Logout view"""
    logout(request)
    messages.info(request, _('You have been logged out'))
    return redirect('businesses:home')

def register(request):
    """User registration view"""
    if request.method == 'POST':
        form = StyledUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, _('Registration successful'))
            return redirect('businesses:home')
    else:
        form = StyledUserCreationForm()
    
    return render(request, 'users/register.html', {'form': form})
