from django.urls import path
from . import views
from . import safe_views

urlpatterns = [
    path('categories', views.get_categories, name='get_categories'),
    
    # Listings paths (accepting with and without trailing slash safely)
    path('listings', views.listings_list, name='listings_list'),
    path('listings/', views.listings_list),
    
    path('listings/<str:slug>', views.listing_detail, name='listing_detail'),
    path('listings/<str:slug>/', views.listing_detail),
    
    path('category-listings/<str:slug>', views.category_listings, name='category_listings'),
    path('category-listings/<str:slug>/', views.category_listings),
    
    path('auth/login', views.login_view, name='login'),
    path('auth/login/', views.login_view),
    
    path('chats', safe_views.get_chats, name='get_chats'),
    path('chats/', safe_views.get_chats),
]
