from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Conversation, Message
from listings.serializers import ListingSerializer, SellerSerializer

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
        return {
            'id': other.id,
            'name': other.first_name or other.username,
            'avatar': None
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
