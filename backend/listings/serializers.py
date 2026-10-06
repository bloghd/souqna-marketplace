from rest_framework import serializers
from .models import Category, Listing, ListingImage
from django.contrib.auth.models import User

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'icon']

class SellerSerializer(serializers.ModelSerializer):
    name = serializers.SerializerMethodField() # <-- الحل هنا: تعريف الحقل كحقل مخصص
    avatar = serializers.SerializerMethodField()
    isVerified = serializers.SerializerMethodField()
    joinDate = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'name', 'avatar', 'isVerified', 'joinDate']

    def get_name(self, obj):
        # دمج الاسم الأول والأخير، أو عرض اسم المستخدم كبديل
        return obj.get_full_name() or obj.username

    def get_avatar(self, obj):
        return f"https://ui-avatars.com/api/?name={obj.username}&background=10b981&color=fff"
    
    def get_isVerified(self, obj):
        return True
    
    def get_joinDate(self, obj):
        return obj.date_joined.strftime("%B %Y")

class ListingImageSerializer(serializers.ModelSerializer):
    url = serializers.ImageField(source='image', read_only=True)
    class Meta:
        model = ListingImage
        fields = ['url', 'is_primary']

class ListingSerializer(serializers.ModelSerializer):
    price = serializers.FloatField()
    image = serializers.SerializerMethodField()
    images = serializers.SerializerMethodField()
    seller = SellerSerializer(read_only=True)
    createdAt = serializers.SerializerMethodField()
    isPromoted = serializers.BooleanField(source='is_promoted', read_only=True)
    
    class Meta:
        model = Listing
        fields = [
            'id', 'title', 'slug', 'price', 'currency', 'condition', 
            'location', 'views', 'isPromoted', 'attributes', 'description', 
            'createdAt', 'image', 'images', 'seller', 'category'
        ]

    def get_image(self, obj):
        request = self.context.get('request')
        img = obj.images.filter(is_primary=True).first() or obj.images.first()
        if img and request:
            return request.build_absolute_uri(img.image.url)
        return "https://placehold.co/400x300?text=No+Image"

    def get_images(self, obj):
        request = self.context.get('request')
        if request:
            return [request.build_absolute_uri(img.image.url) for img in obj.images.all()]
        return []

    def get_createdAt(self, obj):
        return obj.created_at.strftime("%Y-%m-%d")

from .models import Favorite, SellerReview

class FavoriteSerializer(serializers.ModelSerializer):
    listing = ListingSerializer(read_only=True)
    
    class Meta:
        model = Favorite
        fields = ['id', 'listing', 'created_at']


class SellerReviewSerializer(serializers.ModelSerializer):
    reviewer_name = serializers.CharField(source='reviewer.first_name', read_only=True)
    reviewer_username = serializers.CharField(source='reviewer.username', read_only=True)

    class Meta:
        model = SellerReview
        fields = ['id', 'reviewer_name', 'reviewer_username', 'rating', 'comment', 'created_at']
        read_only_fields = ['id', 'reviewer_name', 'reviewer_username', 'created_at']
