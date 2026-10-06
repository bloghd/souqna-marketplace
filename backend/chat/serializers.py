from rest_framework import serializers
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from .models import Conversation, Message

class MessageSerializer(serializers.ModelSerializer):
    senderId = serializers.IntegerField(source='sender.id', read_only=True)
    text = serializers.CharField(source='content')
    createdAt = serializers.DateTimeField(source='created_at', format="%H:%M", read_only=True)
    isRead = serializers.BooleanField(source='is_read', read_only=True)

    class Meta:
        model = Message
        fields = ['id', 'senderId', 'text', 'createdAt', 'isRead']

class ConversationSerializer(serializers.ModelSerializer):
    otherUser = serializers.SerializerMethodField()
    lastMessage = serializers.SerializerMethodField()
    unreadCount = serializers.SerializerMethodField()
    listingTitle = serializers.CharField(source='listing.title', read_only=True)
    listingPrice = serializers.DecimalField(source='listing.price', max_digits=12, decimal_places=2, read_only=True)
    listingImage = serializers.SerializerMethodField()

    class Meta:
        model = Conversation
        fields = [
            'id', 'otherUser', 'lastMessage', 'unreadCount',
            'listingTitle', 'listingPrice', 'listingImage', 'updated_at'
        ]

    def get_otherUser(self, obj):
        request_user = self.context['request'].user
        other = obj.seller if request_user == obj.buyer else obj.buyer
        
        # حساب حالة الاتصال بناءً على آخر نشاط/دخول
        is_online = False
        last_seen_text = "غير متاح"
        
        last_activity = getattr(other, 'last_login', None)
        if last_activity:
            now = timezone.now()
            diff = now - last_activity
            if diff < timedelta(minutes=5):
                is_online = True
                last_seen_text = "متصل الآن"
            elif diff < timedelta(days=1):
                hours = int(diff.total_seconds() // 3600)
                last_seen_text = f"آخر ظهور منذ {hours} ساعة" if hours > 0 else "آخر ظهور منذ قليل"
            else:
                last_seen_text = f"آخر ظهور في {last_activity.strftime('%d/%m/%Y')}"
        else:
            last_seen_text = "غير متصل"

        # الاسم المفضل: الاسم الكامل ثم first_name ثم username
        display_name = other.get_full_name() or other.first_name or other.username

        return {
            'id': other.id,
            'name': display_name,
            'username': other.username,
            'avatar': f"https://ui-avatars.com/api/?name={display_name}&background=10b981&color=fff",
            'is_online': is_online,
            'last_seen': last_seen_text
        }

    def get_lastMessage(self, obj):
        last_msg = obj.messages.last()
        return last_msg.content if last_msg else "بدأت المحادثة"

    def get_unreadCount(self, obj):
        request_user = self.context['request'].user
        return obj.messages.filter(is_read=False).exclude(sender=request_user).count()

    def get_listingImage(self, obj):
        first_img = obj.listing.images.first()
        if first_img:
            request = self.context.get('request')
            return request.build_absolute_uri(first_img.image.url) if request else first_img.image.url
        return None
