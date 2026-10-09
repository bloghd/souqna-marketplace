from rest_framework import serializers
from .models import Notification, Category, Listing, ListingImage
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
        fields = ['id', 'name', 'phone', 'avatar', 'isVerified', 'joinDate', 'isAdmin']

    isAdmin = serializers.SerializerMethodField()
    phone = serializers.SerializerMethodField()

    def get_isAdmin(self, obj):
        return bool(obj.is_staff or obj.is_superuser)

    def get_phone(self, obj):
        try:
            return obj.profile.phone if hasattr(obj, 'profile') and obj.profile.phone else ''
        except Exception:
            return ''

    def get_name(self, obj):
        full_name = (obj.first_name or '').strip()
        if full_name:
            return full_name
        return obj.username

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
            'location', 'views', 'isPromoted', 'status', 'attributes', 'description', 
            'createdAt', 'image', 'images', 'seller', 'category'
        ]

    def _format_url(self, request, img_url):
        if not img_url:
            return "https://placehold.co/400x300?text=No+Image"
        if str(img_url).startswith(('http://', 'https://')):
            return str(img_url)
        if request:
            return request.build_absolute_uri(img_url)
        return str(img_url)

    def get_image(self, obj):
        request = self.context.get('request')
        img = obj.images.filter(is_primary=True).first() or obj.images.first()
        if img and hasattr(img, 'image') and img.image:
            url = getattr(img.image, 'url', str(img.image))
            return self._format_url(request, url)
        return "https://placehold.co/400x300?text=No+Image"

    def get_images(self, obj):
        request = self.context.get('request')
        result = []
        for img in obj.images.all():
            if hasattr(img, 'image') and img.image:
                url = getattr(img.image, 'url', str(img.image))
                result.append(self._format_url(request, url))
        return result

    def get_createdAt(self, obj):
        return obj.created_at.strftime("%Y-%m-%d")

from .models import Notification, Favorite, SellerReview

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

class NotificationSerializer(serializers.ModelSerializer):
    actor_name = serializers.SerializerMethodField()
    time_ago = serializers.SerializerMethodField()

    class Meta:
        model = Notification
        fields = ['id', 'verb', 'title', 'description', 'target_url', 'is_read', 'created_at', 'actor_name', 'time_ago']

    def get_actor_name(self, obj):
        if obj.actor:
            return obj.actor.get_full_name() or obj.actor.username
        return 'النظام'

    def get_time_ago(self, obj):
        from django.utils.timezone import now
        diff = now() - obj.created_at
        seconds = diff.total_seconds()
        if seconds < 60:
            return 'الآن'
        elif seconds < 3600:
            return f"منذ {int(seconds // 60)} دقيقة"
        elif seconds < 86400:
            return f"منذ {int(seconds // 3600)} ساعة"
        else:
            return f"منذ {int(seconds // 86400)} يوم"
