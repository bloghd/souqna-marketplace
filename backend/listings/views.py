from rest_framework.decorators import api_view, permission_classes, parser_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken
from .models import Category, Listing, ListingImage
from .serializers import CategorySerializer, ListingSerializer, SellerSerializer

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
        keyword = request.GET.get('q', '').lower()
        category_id = request.GET.get('category')
        condition = request.GET.get('condition')
        min_price = request.GET.get('minPrice')
        max_price = request.GET.get('maxPrice')

        listings = Listing.objects.select_related('seller', 'category').prefetch_related('images')

        if keyword:
            listings = listings.filter(title__icontains=keyword)
        if category_id and category_id != 'null' and category_id.isdigit():
            listings = listings.filter(category_id=category_id)
        if condition:
            listings = listings.filter(condition=condition)
        if min_price:
            listings = listings.filter(price__gte=min_price)
        if max_price:
            listings = listings.filter(price__lte=max_price)

        listings = listings.order_by('-created_at')[:50]
        serializer = ListingSerializer(listings, many=True, context={'request': request})
        return Response({"success": True, "data": serializer.data})

    elif request.method == 'POST':
        if not request.user.is_authenticated:
            return Response({"success": False, "message": "يجب تسجيل الدخول لنشر إعلان"}, status=401)
        user = request.user
        try:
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
            images = request.FILES.getlist('images')
            for index, image in enumerate(images):
                ListingImage.objects.create(listing=listing, image=image, is_primary=(index == 0))
            serializer = ListingSerializer(listing, context={'request': request})
            return Response({"success": True, "data": serializer.data})
        except Exception as e:
            return Response({"success": False, "message": str(e)}, status=400)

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
    return Response({"success": True, "data": {"category": CategorySerializer(category).data, "listings": ListingSerializer(listings, many=True, context={'request': request}).data}})

@api_view(['GET'])
@permission_classes([AllowAny])
def search_listings(request):
    keyword = request.GET.get('q', '').lower()
    category_id = request.GET.get('category')
    condition = request.GET.get('condition')
    min_price = request.GET.get('minPrice')
    max_price = request.GET.get('maxPrice')

    listings = Listing.objects.select_related('seller', 'category').prefetch_related('images')

    if keyword:
        listings = listings.filter(title__icontains=keyword)
    if category_id and category_id != 'null' and category_id.isdigit():
        listings = listings.filter(category_id=category_id)
    if condition:
        listings = listings.filter(condition=condition)
    if min_price:
        listings = listings.filter(price__gte=min_price)
    if max_price:
        listings = listings.filter(price__lte=max_price)

    listings = listings.order_by('-created_at')[:50]
    serializer = ListingSerializer(listings, many=True, context={'request': request})
    return Response({"success": True, "data": serializer.data})
