from rest_framework.decorators import throttle_classes
from listings.throttles import SendMessageRateThrottle
from listings.models import Notification
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Q

from listings.models import Listing
from .models import Conversation, Message
from .serializers import ConversationSerializer, MessageSerializer

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_conversations(request):
    user = request.user
    conversations = Conversation.objects.filter(
        Q(buyer=user) | Q(seller=user)
    ).select_related('buyer', 'seller', 'listing').prefetch_related('messages', 'listing__images')
    
    serializer = ConversationSerializer(conversations, many=True, context={'request': request})
    return Response({"success": True, "data": serializer.data})

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
@throttle_classes([SendMessageRateThrottle])
def conversation_messages(request, conversation_id):
    user = request.user
    conversation = get_object_or_404(
        Conversation.objects.filter(Q(buyer=user) | Q(seller=user)),
        id=conversation_id
    )

    if request.method == 'GET':
        # تعليم الرسائل الواردة كمقروءة
        conversation.messages.filter(is_read=False).exclude(sender=user).update(is_read=True)
        messages = conversation.messages.select_related('sender').all()
        serializer = MessageSerializer(messages, many=True)
        return Response({"success": True, "data": serializer.data})

    elif request.method == 'POST':
        content = (request.data.get('content') or request.data.get('message') or '').strip()
        if not content:
            return Response({"success": False, "message": "لا يمكن إرسال رسالة فارغة"}, status=400)

        message = Message.objects.create(
            conversation=conversation,
            sender=user,
            content=content
        )
        conversation.save()

        # إرسال إشعار للطرف الآخر في المحادثة
        recipient = conversation.seller if conversation.buyer == user else conversation.buyer
        sender_name = user.get_full_name() or user.username
        snippet = content[:60] + ('...' if len(content) > 60 else '')
        Notification.objects.create(
            recipient=recipient,
            actor=user,
            verb='message',
            title=f'رسالة جديدة من {sender_name}',
            description=snippet,
            target_url=f'/chat?conversation={conversation.id}'
        )
        serializer = MessageSerializer(message)
        return Response({"success": True, "data": serializer.data})

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def start_or_get_conversation(request, listing_id):
    user = request.user
    listing = get_object_or_404(Listing.objects.select_related('seller'), id=listing_id)

    if listing.seller == user:
        return Response({"success": False, "message": "لا يمكنك بدء محادثة مع نفسك"}, status=400)

    conversation, created = Conversation.objects.get_or_create(
        listing=listing,
        buyer=user,
        defaults={'seller': listing.seller}
    )

    initial_message = request.data.get('message', '').strip()
    if initial_message and created:
        Message.objects.create(
            conversation=conversation,
            sender=user,
            content=initial_message
        )
        sender_name = user.get_full_name() or user.username
        Notification.objects.create(
            recipient=listing.seller,
            actor=user,
            verb='message',
            title=f'استفسار جديد عن إعلانك من {sender_name}',
            description=f'بخصوص "{listing.title}": {initial_message[:60]}',
            target_url=f'/chat?conversation={conversation.id}'
        )

    serializer = ConversationSerializer(conversation, context={'request': request})
    return Response({"success": True, "data": serializer.data})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def unread_count_summary(request):
    user = request.user
    count = Message.objects.filter(
        conversation__buyer=user,
        is_read=False
    ).exclude(sender=user).count() + Message.objects.filter(
        conversation__seller=user,
        is_read=False
    ).exclude(sender=user).count()
    
    return Response({"success": True, "unreadCount": count})
