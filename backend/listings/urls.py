from django.urls import path
from . import views
from . import safe_views
from . import admin_views

urlpatterns = [
    # الصور وإحصائيات الإدارة
    path('listings/images/<int:image_id>/delete/', views.delete_listing_image, name='listing-image-delete'),
    path('admin/stats/', views.admin_system_stats, name='admin-system-stats'),

    # نظام الإشعارات (Notifications)
    path('notifications/', views.user_notifications, name='user-notifications'),
    path('notifications/<int:notification_id>/read/', views.mark_notification_as_read, name='mark-notification-read'),
    path('notifications/read-all/', views.mark_all_notifications_as_read, name='mark-all-notifications-read'),

    # المصادقة واستعادة الحساب
    path('auth/login/', views.login_view, name='login'),
    path('auth/login', views.login_view),
    path('auth/register/', views.register_view, name='auth-register'),
    path('auth/verify-email/', views.verify_email_view, name='auth-verify-email'),
    path('auth/resend-code/', views.resend_verification_code, name='auth-resend-code'),
    path('auth/password-reset-request/', views.password_reset_request, name='password-reset-request'),
    path('auth/password-reset-confirm/', views.password_reset_confirm, name='password-reset-confirm'),
    path('auth/profile/update/', views.update_profile, name='profile-update'),

    # إدارة حالة وتعديل وحذف الإعلانات
    path('listings/<int:pk>/status/', views.update_listing_status, name='update-listing-status'),
    path('listings/<int:listing_id>/update/', views.update_listing, name='listing-update'),
    path('listings/<int:listing_id>/bump/', views.bump_listing, name='listing-bump'),
    path('listings/<int:listing_id>/delete/', views.delete_listing, name='listing-delete-alt'),
    path('<int:listing_id>/delete/', views.delete_listing, name='delete-listing'),
    path('listings/<int:listing_id>/', views.listing_detail_by_id, name='listing-detail-by-id'),

    # إعلاناتي والمفضلة
    path('my-listings/', views.my_listings, name='my-listings'),
    path('listings/my-listings/', views.my_listings, name='listings-my-listings'),
    path('listings/favorites/toggle/<int:listing_id>/', views.toggle_favorite, name='listing-favorite-toggle'),
    path('listings/favorites/my/', views.my_favorites, name='listing-my-favorites'),
    path('favorites/toggle/<int:listing_id>/', views.toggle_favorite, name='favorite-toggle'),
    path('favorites/my/', views.my_favorites, name='my-favorites'),

    # صفحات البائعين
    path('listings/seller/<int:seller_id>/', views.seller_public_profile, name='listings-seller-profile'),
    path('listings/seller/<int:seller_id>/review/', views.add_seller_review, name='listings-seller-review'),
    path('seller/<int:seller_id>/', views.seller_public_profile, name='seller-profile-singular'),
    path('seller/<int:seller_id>/review/', views.add_seller_review, name='seller-review-singular'),
    path('sellers/<int:seller_id>/', views.seller_public_profile, name='seller-profile'),
    path('sellers/<int:seller_id>/review/', views.add_seller_review, name='seller-review'),

    # الأقسام والقوائم والبحث
    path('categories/', views.get_categories, name='get_categories'),
    path('categories', views.get_categories),
    path('listings/', views.listings_list, name='listings_list'),
    path('listings', views.listings_list),
    path('search/', views.search_listings, name='search_listings'),
    path('search', views.search_listings),

    # تفاصيل الإعلانات والتصنيفات عبر الـ Slug
    path('listings/<str:slug>/', views.listing_detail, name='listing_detail'),
    path('listings/<str:slug>', views.listing_detail),
    path('category-listings/<str:slug>/', views.category_listings, name='category_listings'),
    path('category-listings/<str:slug>', views.category_listings),

    # الدردشة
    path('chats/', safe_views.get_chats, name='get_chats'),
    path('chats', safe_views.get_chats),

    # لوحة الإدارة الشاملة (Admin Management)
    path('admin/categories/create/', admin_views.admin_create_category, name='admin-category-create'),
    path('admin/categories/<int:category_id>/update/', admin_views.admin_update_category, name='admin-category-update'),
    path('admin/categories/<int:category_id>/delete/', admin_views.admin_delete_category, name='admin-category-delete'),
    path('admin/listings/', admin_views.admin_get_listings, name='admin-listings'),
    path('admin/listings/<int:listing_id>/status/', admin_views.admin_update_listing_status, name='admin-listing-status'),
    path('admin/listings/<int:listing_id>/delete/', admin_views.admin_delete_listing, name='admin-listing-delete'),
    path('admin/users/', admin_views.admin_get_users, name='admin-users'),
    path('admin/users/create/', admin_views.admin_create_user, name='admin-user-create'),
    path('listings/<int:listing_id>/report/', admin_views.create_listing_report, name='listing-report-create'),
    path('admin/reports/', admin_views.admin_get_reports, name='admin-reports'),
    path('admin/reports/<int:report_id>/dismiss/', admin_views.admin_dismiss_report, name='admin-report-dismiss'),
    path('admin/reports/<int:report_id>/action/', admin_views.admin_take_report_action, name='admin-report-action'),
    path('admin/users/<int:user_id>/toggle-status/', admin_views.admin_toggle_user_status, name='admin-user-toggle-status'),
]