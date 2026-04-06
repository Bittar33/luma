from django.urls import path
from . import views

app_name = 'businesses'

urlpatterns = [
    path('', views.home, name='home'),
    path('businesses/', views.business_list, name='list'),
    path('business/<int:business_id>/', views.business_detail, name='detail'),
    path('categories/', views.category_list, name='categories'),
    path('category/<int:category_id>/', views.category_detail, name='category_detail'),
    path('search/', views.search, name='search'),
]
