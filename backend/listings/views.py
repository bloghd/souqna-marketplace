from rest_framework.decorators import api_view, permission_classes, parser_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError
from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Category, Listing, ListingImage
from .serializers import CategorySerializer, ListingSerializer, SellerSerializer
from .validators import validate_uploaded_images
from .pagination import paginate_queryset_custom, StandardResultsSetPagination

@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    email = request.data.get('email')
    password = request.data.get('password')
    user = User.objects.filter(email=email).first()
    if user and user.check_password(password):
        refresh = RefreshToken.for_user(user)
        serializer = SellerSerializer(user)
        return Response({"success": True, "data": {"user": serializer.data, "token": str(refresh.access_token)}})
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
def listings_list(request):
    if request.method == 'GET':
        listings = Listing.objects.select_related('seller', 'category').prefetch_related('images').order_by('-created_at')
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

    listings = Listing.objects.select_related('seller', 'category').prefetch_related('images')

    if keyword:
        listings = listings.filter(title__icontains=keyword)
    if category_id and str(category_id).isdigit():
        listings = listings.filter(category_id=int(category_id))
    if condition:
        listings = listings.filter(condition=condition)
    if min_price and str(min_price).replace('.', '', 1).isdigit():
        listings = listings.filter(price__gte=min_price)
    if max_price and str(max_price).replace('.', '', 1).isdigit():
        listings = listings.filter(price__lte=max_price)

    listings = listings.order_by('-created_at')
    return paginate_queryset_custom(listings, request, ListingSerializer, default_page_size=12)

@api_view(['GET'])
@permission_classes([AllowAny])
def listing_detail(request, slug):
    listing = get_object_or_404(Listing.objects.select_related('seller', 'category').prefetch_related('images'), slug=slug)
    listing.views += 1
    listing.save(update_fields=['views'])
    serializer = ListingSerializer(listing, context={'request': request})
    return Response({"success": True, "data": serializer.data})

@api_view(['GET'])
@permission_classes([AllowAny])
def category_listings(request, slug):
    category = get_object_or_404(Category, slug=slug)
    listings = Listing.objects.filter(category=category).select_related('seller', 'category').prefetch_related('images').order_by('-created_at')
    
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
