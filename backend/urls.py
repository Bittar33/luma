from django.urls import path
from . import views

app_name = 'backend'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('users/', views.users_list, name='users'),
    path('users/create/', views.user_create, name='user_create'),
    path('users/<int:user_id>/edit/', views.user_edit, name='user_edit'),
    path('users/<int:user_id>/delete/', views.user_delete, name='user_delete'),
    path('businesses/', views.businesses_list, name='businesses'),
    path('businesses/pending/', views.businesses_pending, name='business_pending'),
    path('businesses/<int:business_id>/edit/', views.business_edit, name='business_edit'),
    path('businesses/<int:business_id>/delete/', views.business_delete, name='business_delete'),
    path('businesses/<int:business_id>/approve/', views.business_approve, name='business_approve'),
    path('businesses/<int:business_id>/suspend/', views.business_suspend, name='business_suspend'),
    path('categories/', views.categories_list, name='categories'),
    path('reviews/', views.reviews_list, name='reviews'),
    path('reviews/flagged/', views.reviews_flagged, name='reviews_flagged'),
    path('reviews/<int:review_id>/approve/', views.review_approve, name='review_approve'),
    path('reviews/<int:review_id>/delete/', views.review_delete, name='review_delete'),
    path('settings/', views.settings, name='settings'),
]
