from django.conf import settings
from django.core.mail import send_mail
from rest_framework.decorators import throttle_classes
from .throttles import LoginRateThrottle, CreateListingRateThrottle
from django.core.cache import cache
from django.db.models import F
from django.db.models import Q
from .models import Notification, Profile
from rest_framework.decorators import api_view, permission_classes, parser_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError
from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Notification, Category, Listing, ListingImage
from .serializers import CategorySerializer, ListingSerializer, SellerSerializer
from .validators import validate_uploaded_images
from .pagination import paginate_queryset_custom, StandardResultsSetPagination

@api_view(['POST'])
@permission_classes([AllowAny])
@throttle_classes([LoginRateThrottle])
def login_view(request):
    email = request.data.get('email')
    password = request.data.get('password')
    user = User.objects.filter(email=email).first()
    if user and user.check_password(password):
        refresh = RefreshToken.for_user(user)
        serializer = SellerSerializer(user)
        user_data = dict(serializer.data)
        user_data['is_staff'] = user.is_staff
        user_data['is_superuser'] = user.is_superuser
        user_data['isAdmin'] = user.is_staff or user.is_superuser
        return Response({"success": True, "data": {"user": user_data, "token": str(refresh.access_token)}})
    return Response({"success": False, "message": "البيانات غير صحيحة"}, status=401)

@api_view(['GET'])
@permission_classes([AllowAny])
def get_categories(request):
    categories = Category.objects.all()
    serializer = CategorySerializer(categories, many=True)
    return Response({"success": True, "data": serializer.data})

@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
@parser_classes([MultiPartParser, FormParser])
@throttle_classes([CreateListingRateThrottle])
def listings_list(request):
    if request.method == 'GET':
        listings = Listing.objects.filter(status='available').select_related('seller', 'category').prefetch_related('images').order_by('-created_at')
        return paginate_queryset_custom(listings, request, ListingSerializer, default_page_size=12)

    elif request.method == 'POST':
        if not request.user.is_authenticated:
            return Response({"success": False, "message": "يجب تسجيل الدخول لنشر إعلان"}, status=401)
        user = request.user
        try:
            images = request.FILES.getlist('images')
            validate_uploaded_images(images)

            category_id = request.data.get('category_id')
            category = get_object_or_404(Category, id=category_id)
            listing = Listing.objects.create(
                title=request.data.get('title'),
                description=request.data.get('description'),
                price=request.data.get('price'),
                condition=request.data.get('condition', 'مستعمل'),
                location=request.data.get('location', 'غير محدد'),
                category=category,
                seller=user
            )
            for index, image in enumerate(images):
                ListingImage.objects.create(listing=listing, image=image, is_primary=(index == 0))
            serializer = ListingSerializer(listing, context={'request': request})
            return Response({"success": True, "data": serializer.data})
        except ValidationError as ve:
            return Response({"success": False, "message": ve.detail if isinstance(ve.detail, str) else ve.detail[0]}, status=400)
        except Exception as e:
            return Response({"success": False, "message": str(e)}, status=400)

@api_view(['GET'])
@permission_classes([AllowAny])
def search_listings(request):
    keyword = request.GET.get('q', '').strip()
    category_id = request.GET.get('category')
    condition = request.GET.get('condition')
    min_price = request.GET.get('minPrice')
    max_price = request.GET.get('maxPrice')
    location = request.GET.get('location', '').strip()
    sort = request.GET.get('sort', 'newest').strip()

    listings = Listing.objects.filter(status='available').select_related('seller', 'category').prefetch_related('images')

    if keyword:
        listings = listings.filter(Q(title__icontains=keyword) | Q(description__icontains=keyword))
    if category_id:
        if str(category_id).isdigit():
            listings = listings.filter(category_id=int(category_id))
        else:
            listings = listings.filter(Q(category__name__icontains=category_id) | Q(category__slug__icontains=category_id))
    if condition:
        listings = listings.filter(condition=condition)
    if location:
        listings = listings.filter(location__icontains=location)
    if min_price and str(min_price).replace('.', '', 1).isdigit():
        listings = listings.filter(price__gte=min_price)
    if max_price and str(max_price).replace('.', '', 1).isdigit():
        listings = listings.filter(price__lte=max_price)

    # معالجة الترتيب
    if sort == 'price_asc':
        listings = listings.order_by('price', '-created_at')
    elif sort == 'price_desc':
        listings = listings.order_by('-price', '-created_at')
    elif sort == 'oldest':
        listings = listings.order_by('created_at')
    else:
        listings = listings.order_by('-created_at')

    return paginate_queryset_custom(listings, request, ListingSerializer, default_page_size=12)

@api_view(['GET'])
@permission_classes([AllowAny])
def listing_detail(request, slug):
    listing = get_object_or_404(Listing.objects.select_related('seller', 'category').prefetch_related('images'), slug=slug)
    
    # التحقق من هوية المشاهد لمنع تكرار العداد عند الـ Refresh
    is_seller = request.user.is_authenticated and request.user.id == listing.seller_id
    
    if not is_seller:
        if request.user.is_authenticated:
            cache_key = f"viewed_listing_{listing.id}_user_{request.user.id}"
            # المستخدم المسجل: تحتسب مرة واحدة فقط دائماً (أو لمدة عام)
            timeout = 60 * 60 * 24 * 365
        else:
            # الزائر غير المسجل: التعرف عليه بالـ IP لمنع سبام الـ Refresh
            x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
            ip = x_forwarded_for.split(',')[0].strip() if x_forwarded_for else request.META.get('REMOTE_ADDR')
            cache_key = f"viewed_listing_{listing.id}_ip_{ip}"
            timeout = 60 * 60 * 24  # 24 ساعة

        if not cache.get(cache_key):
            cache.set(cache_key, True, timeout=timeout)
            Listing.objects.filter(id=listing.id).update(views=F('views') + 1)
            listing.views += 1

    serializer = ListingSerializer(listing, context={'request': request})
    return Response({"success": True, "data": serializer.data})

@api_view(['GET'])
@permission_classes([AllowAny])
def category_listings(request, slug):
    category = get_object_or_404(Category, slug=slug)
    listings = Listing.objects.filter(category=category, status='available').select_related('seller', 'category').prefetch_related('images').order_by('-created_at')
    
    paginator = StandardResultsSetPagination()
    page = paginator.paginate_queryset(listings, request)
    serializer = ListingSerializer(page if page is not None else listings, many=True, context={'request': request})
    
    return Response({
        "success": True,
        "pagination": {
            "total_count": paginator.page.paginator.count if page is not None else listings.count(),
            "total_pages": paginator.page.paginator.num_pages if page is not None else 1,
            "current_page": paginator.page.number if page is not None else 1,
            "has_next": paginator.page.has_next() if page is not None else False,
            "has_previous": paginator.page.has_previous() if page is not None else False,
        } if page is not None else None,
        "data": {
            "category": CategorySerializer(category).data,
            "listings": serializer.data
        }
    })

from rest_framework.decorators import permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.db.models import Avg
from .models import Notification, Favorite, SellerReview
from .serializers import FavoriteSerializer, SellerReviewSerializer

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def toggle_favorite(request, listing_id):
    user = request.user
    listing = get_object_or_404(Listing, id=listing_id)
    fav = Favorite.objects.filter(user=user, listing=listing).first()
    
    if fav:
        fav.delete()
        return Response({"success": True, "is_favorite": False, "message": "تمت الإزالة من المفضلة"})
    else:
        Favorite.objects.create(user=user, listing=listing)
        return Response({"success": True, "is_favorite": True, "message": "تمت الإضافة للمفضلة"})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_favorites(request):
    favorites = Favorite.objects.filter(user=request.user).select_related('listing').order_by('-created_at')
    listings = [fav.listing for fav in favorites]
    serializer = ListingSerializer(listings, many=True, context={'request': request})
    return Response({"success": True, "data": serializer.data})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_listings(request):
    listings = Listing.objects.filter(seller=request.user).order_by('-created_at')
    paginator = StandardResultsSetPagination()
    page = paginator.paginate_queryset(listings, request)
    serializer = ListingSerializer(page if page is not None else listings, many=True, context={'request': request})
    
    return Response({
        "success": True,
        "pagination": {
            "total_count": paginator.page.paginator.count if page is not None else listings.count(),
            "total_pages": paginator.page.paginator.num_pages if page is not None else 1,
            "current_page": paginator.page.number if page is not None else 1,
            "has_next": paginator.page.has_next() if page is not None else False,
            "has_previous": paginator.page.has_previous() if page is not None else False,
        } if page is not None else None,
        "data": serializer.data
    })


@api_view(['PATCH', 'POST'])
@permission_classes([IsAuthenticated])
def update_listing_status(request, pk):
    try:
        listing = Listing.objects.get(pk=pk, seller=request.user)
    except Listing.DoesNotExist:
        return Response({
            "success": False,
            "message": "الإعلان غير موجود أو ليس لديك صلاحية تعديله"
        }, status=404)

    new_status = request.data.get('status', '').strip().lower()
    valid_statuses = ['available', 'reserved', 'sold']

    if new_status not in valid_statuses:
        return Response({
            "success": False,
            "message": "حالة الإعلان غير صالحة. الحالات المتاحة: (available, reserved, sold)"
        }, status=400)

    listing.status = new_status
    listing.save(update_fields=['status'])

    return Response({
        "success": True,
        "message": "تم تحديث حالة الإعلان بنجاح",
        "status": listing.status
    })


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_listing(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id, seller=request.user)
    listing.delete()
    return Response({"success": True, "message": "تم حذف الإعلان بنجاح"})


@api_view(['GET'])
@permission_classes([AllowAny])
def seller_public_profile(request, seller_id):
    seller = get_object_or_404(User, id=seller_id)
    listings = Listing.objects.filter(seller=seller).order_by('-created_at')
    reviews = SellerReview.objects.filter(seller=seller)
    
    avg_rating = reviews.aggregate(Avg('rating'))['rating__avg'] or 0.0
    listings_serializer = ListingSerializer(listings, many=True, context={'request': request})
    reviews_serializer = SellerReviewSerializer(reviews, many=True)

    return Response({
        "success": True,
        "data": {
            "seller": {
                "id": seller.id,
                "name": seller.get_full_name() or seller.username,
                "username": seller.username,
                "joined_at": f"{seller.date_joined.strftime('%B %Y')}",
                "joined_year": seller.date_joined.year,
                "joined_month": seller.date_joined.strftime('%m'),
                "avg_rating": round(avg_rating, 1),
                "total_reviews": reviews.count()
            },
            "listings": listings_serializer.data,
            "reviews": reviews_serializer.data
        }
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_seller_review(request, seller_id):
    if request.user.id == int(seller_id):
        return Response({"success": False, "message": "لا يمكنك تقييم نفسك"}, status=400)

    seller = get_object_or_404(User, id=seller_id)
    rating = request.data.get('rating')
    comment = request.data.get('comment', '').strip()

    if not rating or int(rating) < 1 or int(rating) > 5:
        return Response({"success": False, "message": "التقييم يجب أن يكون بين 1 و 5 نجوم"}, status=400)

    review, created = SellerReview.objects.update_or_create(
        seller=seller,
        reviewer=request.user,
        defaults={'rating': int(rating), 'comment': comment}
    )

    return Response({
        "success": True,
        "message": "تم حفظ تقييمك بنجاح",
        "data": SellerReviewSerializer(review).data
    })

@api_view(['PUT', 'POST'])
@permission_classes([IsAuthenticated])
def update_profile(request):
    user = request.user
    data = request.data
    current_password = data.get('current_password', '').strip()

    if not current_password:
        return Response({
            "success": False,
            "message": "يرجى إدخال كلمة المرور الحالية لتأكيد هويتك"
        }, status=400)

    if not user.check_password(current_password):
        return Response({
            "success": False,
            "message": "كلمة المرور الحالية غير صحيحة"
        }, status=400)

    first_name = data.get('name', '').strip()
    if first_name:
        user.first_name = first_name

    email = data.get('email', '').strip()
    if email and email != user.email:
        if User.objects.filter(email=email).exclude(id=user.id).exists():
            return Response({
                "success": False,
                "message": "هذا البريد الإلكتروني مستخدم بالفعل من قبل حساب آخر"
            }, status=400)
        user.email = email

    new_password = data.get('new_password', '').strip()
    if new_password:
        if len(new_password) < 6:
            return Response({
                "success": False,
                "message": "كلمة المرور الجديدة يجب أن لا تقل عن 6 أحرف"
            }, status=400)
        user.set_password(new_password)

    user.save()

    # تحديث أو إنشاء البروفايل والصورة ورقم الهاتف
    profile, _ = Profile.objects.get_or_create(user=user)
    phone = data.get('phone', '').strip()
    if 'phone' in data:
        profile.phone = phone

    if 'avatar' in request.FILES:
        profile.avatar = request.FILES['avatar']
    
    profile.save()

    avatar_url = request.build_absolute_uri(profile.avatar.url) if profile.avatar else None

    return Response({
        "success": True,
        "message": "تم تحديث بياناتك بنجاح",
        "data": {
            "user": {
                "id": user.id,
                "username": user.username,
                "name": user.first_name or user.username,
                "email": user.email,
                "phone": profile.phone,
                "avatar": avatar_url
            }
        }
    })

@api_view(['PUT', 'POST', 'PATCH'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser])
def update_listing(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id, seller=request.user)
    
    title = request.data.get('title')
    price = request.data.get('price')
    description = request.data.get('description')
    condition = request.data.get('condition')
    location = request.data.get('location')

    if title:
        listing.title = title
    if price:
        listing.price = price
    if description:
        listing.description = description
    if condition:
        listing.condition = condition
    if location:
        listing.location = location

    listing.save()

    # معالجة الصور الجديدة المرفوعة أثناء التعديل
    new_images = request.FILES.getlist('images')
    if new_images:
        current_images_count = listing.images.count()
        if current_images_count + len(new_images) > 5:
            return Response({"success": False, "message": f"لا يمكن أن يتجاوز إجمالي الصور 5. المتبقي متاح: {5 - current_images_count}"}, status=400)
        validate_uploaded_images(new_images)
        for img in new_images:
            ListingImage.objects.create(listing=listing, image=img, is_primary=(listing.images.count() == 0))

    return Response({
        "success": True,
        "message": "تم تحديث الإعلان بنجاح",
        "data": ListingSerializer(listing, context={'request': request}).data
    })

@api_view(['GET'])
@permission_classes([AllowAny])
def listing_detail_by_id(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id)
    serializer = ListingSerializer(listing, context={'request': request})
    return Response({"success": True, "data": serializer.data})

import random
from .models import Notification, PasswordResetCode

@api_view(['POST'])
@permission_classes([AllowAny])
def password_reset_request(request):
    email = request.data.get('email', '').strip().lower()
    if not email:
        return Response({'success': False, 'message': 'يرجى إدخال البريد الإلكتروني'}, status=400)

    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return Response({'success': True, 'message': 'إذا كان هذا البريد مسجلاً لدينا، ستتلقى كود التحقق قريباً'})

    code = str(random.randint(100000, 999999))
    PasswordResetCode.objects.create(user=user, code=code)

    print('[PASSWORD RESET OTP] Email:', email, '| Code:', code)

    try:
        subject = 'رمز استعادة كلمة المرور - سوقنا'
        message = f'مرحباً،\n\nرمز التحقق لإعادة تعيين كلمة المرور الخاصة بك هو: {code}\nصلاحية الرمز 15 دقيقة.'
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [email],
            fail_silently=False,
        )
    except Exception as e:
        print('[EMAIL ERROR in Password Reset]:', str(e))

    return Response({'success': True, 'message': 'تم إرسال كود التحقق بنجاح'})


@api_view(['POST'])
@permission_classes([AllowAny])
def password_reset_confirm(request):
    email = request.data.get('email', '').strip().lower()
    code = request.data.get('code', '').strip()
    new_password = request.data.get('new_password', '').strip()

    if not email or not code or not new_password:
        return Response({'success': False, 'message': 'جميع الحقول مطلوبة'}, status=400)

    if len(new_password) < 8:
        return Response({'success': False, 'message': 'كلمة المرور يجب أن تكون 8 أحرف على الأقل'}, status=400)

    try:
        user = User.objects.get(email=email)
        reset_entry = PasswordResetCode.objects.filter(user=user, code=code).order_by('-created_at').first()

        if not reset_entry or not reset_entry.is_valid():
            return Response({'success': False, 'message': 'كود التحقق غير صحيح أو انتهت صلاحيته'}, status=400)

        user.set_password(new_password)
        user.save()

        reset_entry.is_used = True
        reset_entry.save()

        return Response({'success': True, 'message': 'تم تغيير كلمة المرور بنجاح، يمكنك الآن تسجيل الدخول'})
    except User.DoesNotExist:
        return Response({'success': False, 'message': 'بيانات غير صحيحة'}, status=400)


from rest_framework.permissions import IsAdminUser
from chat.models import Message

@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_system_stats(request):
    total_users = User.objects.count()
    total_listings = Listing.objects.count()
    total_messages = Message.objects.count()

    recent_listings = Listing.objects.select_related('seller').order_by('-created_at')[:5]
    activities = []

    for item in recent_listings:
        seller_name = item.seller.get_full_name() or item.seller.username
        activities.append({
            'type': 'إضافة إعلان',
            'user': seller_name,
            'details': item.title,
            'time': item.created_at.strftime('%Y-%m-%d %I:%M %p') if hasattr(item, 'created_at') else 'حديثاً',
            'status': 'نشط'
        })

    return Response({
        'success': True,
        'data': {
            'total_users': total_users,
            'total_listings': total_listings,
            'total_messages': total_messages,
            'pending_reports': 0,
            'activities': activities
        }
    })


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_listing_image(request, image_id):
    img = get_object_or_404(ListingImage, id=image_id)
    if img.listing.seller != request.user:
        return Response({"success": False, "message": "غير مصرح لك بحذف هذه الصورة"}, status=403)

    was_primary = img.is_primary
    listing = img.listing
    img.image.delete(save=False) # حذف الملف من القرص
    img.delete()

    # إذا كانت الصورة المحذوفة هي الرئيسية، اجعل الأولى المتبقية رئيسية
    if was_primary:
        first_remaining = listing.images.first()
        if first_remaining:
            first_remaining.is_primary = True
            first_remaining.save()

    return Response({"success": True, "message": "تم حذف الصورة بنجاح"})


@api_view(['POST'])
@permission_classes([AllowAny])
def register_view(request):
    try:
        name = request.data.get('name', '').strip()
        email = request.data.get('email', '').strip().lower()
        phone = request.data.get('phone', '').strip()
        location = request.data.get('location', '').strip()
        password = request.data.get('password', '').strip()

        if not name or not email or not phone or not password:
            return Response({'success': False, 'message': 'جميع الحقول مطلوبة'}, status=400)

        if User.objects.filter(email=email).exists():
            return Response({'success': False, 'message': 'هذا البريد مسجل بالفعل، يرجى تسجيل الدخول'}, status=400)

        code = str(random.randint(100000, 999999))

        cache_key = f'pending_registration_{email}'
        registration_data = {
            'name': name,
            'email': email,
            'phone': phone,
            'location': location,
            'password': password,
            'code': code
        }
        cache.set(cache_key, registration_data, timeout=900)

        print(f"==========================================")
        print(f"[REGISTRATION OTP] Email: {email} | Code: {code}")
        print(f"==========================================")

        try:
            send_mail(
                f'رمز تفعيل حسابك في سوقنا: {code}',
                f'مرحباً {name}، رمز التفعيل الخاص بك هو: {code}',
                'سوقنا <rmm83468@gmail.com>',
                [email],
                fail_silently=True,
            )
        except Exception as mail_err:
            print(f"[MAIL ERROR] {mail_err}")

        return Response({'success': True, 'message': 'تم إرسال رمز التحقق إلى بريدك الإلكتروني'})
    except Exception as e:
        print(f"[REGISTER CRITICAL ERROR] {e}")
        return Response({'success': False, 'message': f'حدث خطأ غير متوقع: {str(e)}'}, status=400)

@api_view(['POST'])
@permission_classes([AllowAny])
def verify_email_view(request):
    email = request.data.get('email', '').strip().lower()
    code = request.data.get('code', '').strip()

    if not email or not code:
        return Response({'success': False, 'message': 'البريد الإلكتروني وكود التحقق مطلوبان'}, status=400)

    cache_key = f'pending_registration_{email}'
    registration_data = cache.get(cache_key)

    # فحص الكاش للطلبات الجديدة
    if registration_data:
        if registration_data.get('code') != code:
            return Response({'success': False, 'message': 'رمز التحقق غير صحيح، يرجى التأكد وإعادة المحاولة'}, status=400)

        # الآن فقط يتم إنشاء الحساب رسمياً في قاعدة البيانات
        if User.objects.filter(email=email).exists():
            cache.delete(cache_key)
            return Response({'success': False, 'message': 'هذا الحساب تم إنشاؤه مسبقاً'}, status=400)

        name = registration_data['name']
        username = email.split('@')[0] + '_' + str(random.randint(100, 999))
        user = User.objects.create_user(
            username=username,
            email=email,
            password=registration_data['password'],
            first_name=name
        )
        user.is_active = True
        user.save()

        Profile.objects.update_or_create(
            user=user,
            defaults={'phone': registration_data.get('phone', '')}
        )

        # حذف البيانات المؤقتة بعد إنشاء الحساب
        cache.delete(cache_key)

        refresh = RefreshToken.for_user(user)
        serializer = SellerSerializer(user)
        return Response({
            'success': True,
            'message': 'تم تأكيد وتفعيل الحساب بنجاح!',
            'tokens': {
                'access': str(refresh.access_token),
                'refresh': str(refresh)
            },
            'user': serializer.data
        })

    # التحقق العكسي للحسابات القديمة إن وجدت
    user = User.objects.filter(email=email).first()
    if user:
        reset_entry = PasswordResetCode.objects.filter(user=user, code=code).order_by('-created_at').first()
        if reset_entry:
            user.is_active = True
            user.save()
            reset_entry.delete()
            refresh = RefreshToken.for_user(user)
            serializer = SellerSerializer(user)
            return Response({
                'success': True,
                'message': 'تم تأكيد الحساب بنجاح!',
                'tokens': {
                    'access': str(refresh.access_token),
                    'refresh': str(refresh)
                },
                'user': serializer.data
            })

    return Response({'success': False, 'message': 'انتهت صلاحية الرمز أو لم يتم العثور على طلب التسجيل، يرجى المحاولة من جديد'}, status=400)

from django.utils import timezone
from datetime import timedelta

@api_view(['POST'])
@permission_classes([AllowAny])
def resend_verification_code(request):
    email = request.data.get('email', '').strip().lower()
    if not email:
        return Response({'success': False, 'message': 'البريد الإلكتروني مطلوب'}, status=400)

    try:
        user = User.objects.get(email=email)
        code = str(random.randint(100000, 999999))
        PasswordResetCode.objects.filter(user=user).delete()
        PasswordResetCode.objects.create(user=user, code=code)

        print(f'\n==============================\n[RESENT OTP] Email: {email} | Code: {code}\n==============================\n')
        return Response({'success': True, 'message': 'تمت إعادة إرسال رمز التحقق بنجاح'})
    except User.DoesNotExist:
        return Response({'success': False, 'message': 'المستخدم غير موجود'}, status=404)


# --- دوال الإشعارات (In-App Notifications) ---
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_notifications(request):
    from .models import Notification
    from .serializers import NotificationSerializer
    notifications = Notification.objects.filter(recipient=request.user).order_by('-created_at')
    unread_count = notifications.filter(is_read=False).count()
    
    paginator = StandardResultsSetPagination()
    page = paginator.paginate_queryset(notifications, request)
    serializer = NotificationSerializer(page if page is not None else notifications[:30], many=True)
    
    return Response({
        "success": True,
        "unread_count": unread_count,
        "data": serializer.data
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def mark_notification_as_read(request, notification_id):
    try:
        notification = Notification.objects.get(id=notification_id, recipient=request.user)
        notification.is_read = True
        notification.save()
        unread_count = Notification.objects.filter(recipient=request.user, is_read=False).count()
        return Response({"success": True, "unread_count": unread_count})
    except Notification.DoesNotExist:
        return Response({"success": False, "message": "الإشعار غير موجود"}, status=404)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def mark_all_notifications_as_read(request):
    Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
    return Response({"success": True, "unread_count": 0, "message": "تم تعيين جميع الإشعارات كمقروءة"})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def bump_listing(request, listing_id):
    from django.utils import timezone
    try:
        listing = Listing.objects.get(id=listing_id, seller=request.user)
    except Listing.DoesNotExist:
        return Response({'success': False, 'message': 'الإعلان غير موجود أو ليس لديك صلاحية'}, status=404)

    # تحديث تاريخ الإعلان ليتصدر القائمة
    listing.created_at = timezone.now()
    listing.save(update_fields=['created_at'])

    return Response({
        'success': True,
        'message': 'تم تجديد الإعلان بنجاح وتصدره القائمة!',
        'created_at': listing.created_at
    })
