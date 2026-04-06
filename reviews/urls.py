from django.urls import path
from . import views

app_name = 'reviews'

urlpatterns = [
    path('add/<int:business_id>/', views.add_review, name='add'),
    path('review/<int:review_id>/', views.review_detail, name='detail'),
]
