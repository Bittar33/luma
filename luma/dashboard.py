from django.contrib.auth import get_user_model
from businesses.models import Business, Category
from reviews.models import Review

def dashboard_callback(request, context):
    """
    Callback for Django Unfold dashboard to provide statistics.
    """
    User = get_user_model()
    
    context.update({
        "stats": {
            "users_count": User.objects.count(),
            "businesses_count": Business.objects.count(),
            "reviews_count": Review.objects.count(),
            "categories_count": Category.objects.count(),
        },
    })
    return context
