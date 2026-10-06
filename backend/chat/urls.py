from django.urls import path
from . import views

urlpatterns = [
    path('conversations/', views.get_user_conversations, name='chat-conversations'),
    path('conversations/<int:conversation_id>/messages/', views.conversation_messages, name='chat-messages'),
    path('start/<int:listing_id>/', views.start_or_get_conversation, name='chat-start'),
    path('unread-count/', views.unread_count_summary, name='chat-unread-count'),
]
