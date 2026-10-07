from django.urls import path
from . import views
from . import safe_views

urlpatterns = [
    path('listings/images/<int:image_id>/delete/', views.delete_listing_image, name='listing-image-delete'),

    path('admin/stats/', views.admin_system_stats, name='admin-system-stats'),

    path('auth/password-reset-request/', views.password_reset_request, name='password-reset-request'),
    path('auth/password-reset-confirm/', views.password_reset_confirm, name='password-reset-confirm'),

    path('listings/<int:listing_id>/', views.listing_detail_by_id, name='listing-detail-by-id'),
    path('listings/<int:listing_id>/update/', views.update_listing, name='listing-update'),
    path('listings/<int:listing_id>/delete/', views.delete_listing, name='listing-delete-alt'),

    path('listings/favorites/toggle/<int:listing_id>/', views.toggle_favorite, name='listing-favorite-toggle'),
    path('listings/favorites/my/', views.my_favorites, name='listing-my-favorites'),
    path('favorites/toggle/<int:listing_id>/', views.toggle_favorite, name='favorite-toggle'),
    path('favorites/my/', views.my_favorites, name='my-favorites'),

    path('auth/profile/update/', views.update_profile, name='profile-update'),
    path('favorites/toggle/<int:listing_id>/', views.toggle_favorite, name='favorite-toggle'),
    path('favorites/my/', views.my_favorites, name='my-favorites'),
    path('my-listings/', views.my_listings, name='my-listings'),
    path('listings/my-listings/', views.my_listings, name='listings-my-listings'),
    path('<int:listing_id>/delete/', views.delete_listing, name='delete-listing'),
    path('seller/<int:seller_id>/', views.seller_public_profile, name='seller-profile-singular'),
    path('seller/<int:seller_id>/review/', views.add_seller_review, name='seller-review-singular'),
    path('sellers/<int:seller_id>/', views.seller_public_profile, name='seller-profile'),
    path('sellers/<int:seller_id>/review/', views.add_seller_review, name='seller-review'),

    path('categories', views.get_categories, name='get_categories'),
    path('categories/', views.get_categories),
    
    path('listings', views.listings_list, name='listings_list'),
    path('listings/', views.listings_list),
    
    path('search', views.search_listings, name='search_listings'),
    path('search/', views.search_listings),
    
    path('listings/<str:slug>', views.listing_detail, name='listing_detail'),
    path('listings/<str:slug>/', views.listing_detail),
    
    path('category-listings/<str:slug>', views.category_listings, name='category_listings'),
    path('category-listings/<str:slug>/', views.category_listings),
    
    path('auth/login', views.login_view, name='login'),
    path('auth/login/', views.login_view),
    path('auth/register/', views.register_view, name='auth-register'),
    path('auth/verify-email/', views.verify_email_view, name='auth-verify-email'),
    path('auth/resend-code/', views.resend_verification_code, name='auth-resend-code'),
    
    path('chats', safe_views.get_chats, name='get_chats'),
    path('chats/', safe_views.get_chats),
]
