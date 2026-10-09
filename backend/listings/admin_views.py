from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth.models import User
from django.utils.text import slugify
from django.shortcuts import get_object_or_404
from .models import Category, Listing, Profile
from .serializers import CategorySerializer, ListingSerializer

# ================================
# 1. إدارة التصنيفات (Categories)
# ================================

@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdminUser])
def admin_create_category(request):
    name = request.data.get('name', '').strip()
    icon = request.data.get('icon', 'lucide:tag').strip()

    if not name:
        return Response({"success": False, "message": "اسم القسم مطلوب"}, status=400)

    slug = slugify(name, allow_unicode=True)
    if Category.objects.filter(slug=slug).exists():
        return Response({"success": False, "message": "هذا القسم موجود بالفعل"}, status=400)

    category = Category.objects.create(name=name, slug=slug, icon=icon)
    return Response({
        "success": True,
        "message": "تم إضافة القسم بنجاح",
        "data": CategorySerializer(category).data
    }, status=201)

@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated, IsAdminUser])
def admin_update_category(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    name = request.data.get('name', '').strip()
    icon = request.data.get('icon', '').strip()

    if name:
        category.name = name
        category.slug = slugify(name, allow_unicode=True)
    if icon:
        category.icon = icon

    category.save()
    return Response({
        "success": True,
        "message": "تم تعديل القسم بنجاح",
        "data": CategorySerializer(category).data
    })

@api_view(['DELETE'])
@permission_classes([IsAuthenticated, IsAdminUser])
def admin_delete_category(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    category.delete()
    return Response({"success": True, "message": "تم حذف القسم بنجاح"})

# ================================
# 2. إدارة الإعلانات (Listings)
# ================================

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminUser])
def admin_get_listings(request):
    status_filter = request.GET.get('status')
    listings = Listing.objects.select_related('seller', 'category').prefetch_related('images').order_by('-created_at')

    if status_filter:
        listings = listings.filter(status=status_filter)

    data = []
    for item in listings:
        data.append({
            'id': item.id,
            'title': item.title,
            'price': str(item.price),
            'status': item.status,
            'category': item.category.name if item.category else 'بدون قسم',
            'seller': {
                'id': item.seller.id,
                'name': item.seller.get_full_name() or item.seller.username,
                'email': item.seller.email
            },
            'created_at': item.created_at.strftime('%Y-%m-%d %I:%M %p') if hasattr(item, 'created_at') and item.created_at else ''
        })

    return Response({"success": True, "data": data})

@api_view(['PATCH'])
@permission_classes([IsAuthenticated, IsAdminUser])
def admin_update_listing_status(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id)
    new_status = request.data.get('status')

    if new_status not in ['available', 'sold', 'archived', 'pending']:
        return Response({"success": False, "message": "حالة غير صالحة"}, status=400)

    listing.status = new_status
    listing.save()
    return Response({"success": True, "message": "تم تحديث حالة الإعلان بنجاح", "status": listing.status})

@api_view(['DELETE'])
@permission_classes([IsAuthenticated, IsAdminUser])
def admin_delete_listing(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id)
    listing.delete()
    return Response({"success": True, "message": "تم حذف الإعلان نهائياً"})

# ================================
# 3. إدارة المستخدمين (Users)
# ================================

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminUser])
def admin_get_users(request):
    users = User.objects.all().order_by('-date_joined')
    data = []
    for u in users:
        phone = ''
        if hasattr(u, 'profile') and u.profile.phone:
            phone = u.profile.phone

        data.append({
            'id': u.id,
            'username': u.username,
            'name': u.get_full_name() or u.username,
            'email': u.email,
            'phone': phone,
            'is_active': u.is_active,
            'is_staff': u.is_staff,
            'listings_count': u.listings.count() if hasattr(u, 'listings') else 0,
            'date_joined': u.date_joined.strftime('%Y-%m-%d')
        })

    return Response({"success": True, "data": data})

@api_view(['PATCH'])
@permission_classes([IsAuthenticated, IsAdminUser])
def admin_toggle_user_status(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if user.is_superuser:
        return Response({"success": False, "message": "لا يمكن حظر الحساب الرئيسي (Superuser)"}, status=400)

    user.is_active = not user.is_active
    user.save()
    status_str = "تفعيل" if user.is_active else "حظر"
    return Response({
        "success": True,
        "message": f"تم {status_str} حساب المستخدم بنجاح",
        "is_active": user.is_active
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdminUser])
def admin_create_user(request):
    username = request.data.get('username', '').strip()
    email = request.data.get('email', '').strip()
    password = request.data.get('password', '').strip()
    first_name = request.data.get('first_name', '').strip()
    phone = request.data.get('phone', '').strip()
    is_staff = bool(request.data.get('is_staff', False))

    if not username or not password:
        return Response({'success': False, 'message': 'اسم المستخدم وكلمة المرور مطلوبان'}, status=400)

    if User.objects.filter(username=username).exists():
        return Response({'success': False, 'message': 'اسم المستخدم مستخدم بالفعل'}, status=400)

    if email and User.objects.filter(email=email).exists():
        return Response({'success': False, 'message': 'البريد الإلكتروني مستخدم بالفعل'}, status=400)

    user = User.objects.create_user(
        username=username,
        email=email,
        password=password,
        first_name=first_name,
        is_staff=is_staff
    )

    if hasattr(user, 'profile') and phone:
        user.profile.phone = phone
        user.profile.save()

    return Response({
        'success': True,
        'message': 'تم إنشاء الحساب بنجاح',
        'data': {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'is_staff': user.is_staff,
            'is_active': user.is_active
        }
    })


from .models import ListingReport

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_listing_report(request, listing_id):
    try:
        listing = Listing.objects.get(id=listing_id)
    except Listing.DoesNotExist:
        return Response({'success': False, 'message': 'الإعلان غير موجود'}, status=404)

    reason = request.data.get('reason', 'other')
    details = request.data.get('details', '').strip()

    report = ListingReport.objects.create(
        listing=listing,
        reporter=request.user,
        reason=reason,
        details=details
    )

    return Response({
        'success': True,
        'message': 'تم استلام بلاغك بنجاح وسيقوم فريق الإدارة بمراجعته فوراً',
        'report_id': report.id
    }, status=201)

@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminUser])
def admin_get_reports(request):
    reports = ListingReport.objects.select_related('listing', 'reporter', 'listing__seller').all()
    data = []
    reason_map = dict(ListingReport.REASON_CHOICES)
    for r in reports:
        data.append({
            'id': r.id,
            'listing_id': r.listing.id if r.listing else None,
            'listing_title': r.listing.title if r.listing else 'إعلان محذوف',
            'listing_slug': r.listing.slug if r.listing else '',
            'seller_id': r.listing.seller.id if (r.listing and r.listing.seller) else None,
            'seller_name': (r.listing.seller.get_full_name() or r.listing.seller.username) if (r.listing and r.listing.seller) else 'غير متوفر',
            'reporter_name': (r.reporter.get_full_name() or r.reporter.username) if r.reporter else 'مجهول',
            'reason_key': r.reason,
            'reason_label': reason_map.get(r.reason, r.reason),
            'details': r.details,
            'status': r.status,
            'created_at': r.created_at.strftime('%Y-%m-%d %H:%M')
        })
    return Response({'success': True, 'data': data})

@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdminUser])
def admin_dismiss_report(request, report_id):
    try:
        report = ListingReport.objects.get(id=report_id)
        report.status = 'dismissed'
        report.save()
        return Response({'success': True, 'message': 'تم تجاهل البلاغ بنجاح'})
    except ListingReport.DoesNotExist:
        return Response({'success': False, 'message': 'البلاغ غير موجود'}, status=404)

@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdminUser])
def admin_take_report_action(request, report_id):
    try:
        report = ListingReport.objects.select_related('listing', 'listing__seller').get(id=report_id)
    except ListingReport.DoesNotExist:
        return Response({'success': False, 'message': 'البلاغ غير موجود'}, status=404)

    action = request.data.get('action') # 'delete_listing' أو 'ban_user'
    
    if action == 'delete_listing' and report.listing:
        report.listing.delete()
        report.status = 'resolved'
        report.save()
        return Response({'success': True, 'message': 'تم حذف الإعلان المخالف وإغلاق البلاغ'})

    elif action == 'ban_user' and report.listing and report.listing.seller:
        seller = report.listing.seller
        seller.is_active = False
        seller.save()
        report.listing.delete()
        report.status = 'resolved'
        report.save()
        return Response({'success': True, 'message': 'تم حظر المستخدم وحذف الإعلان المخالف بنجاح'})

    return Response({'success': False, 'message': 'إجراء غير معروف'}, status=400)
