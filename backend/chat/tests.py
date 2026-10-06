from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
from listings.models import Category, Listing
from .models import Conversation, Message

class ChatWorkflowTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.seller = User.objects.create_user(username='seller_user', password='Password123!')
        self.buyer = User.objects.create_user(username='buyer_user', password='Password123!')
        self.third_party = User.objects.create_user(username='third_party', password='Password123!')
        
        self.category = Category.objects.create(name='سيارات', slug='cars')
        self.listing = Listing.objects.create(
            seller=self.seller,
            title='سيارة للبيع',
            slug='car-for-sale',
            description='حالة ممتازة',
            price=250000,
            category=self.category,
            location='الجيزة'
        )

    def test_seller_cannot_chat_with_self(self):
        self.client.force_authenticate(user=self.seller)
        response = self.client.post(f'/api/v1/chat/start/{self.listing.id}/', {'message': 'أكلم نفسي'})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_buyer_can_start_conversation_and_send_message(self):
        self.client.force_authenticate(user=self.buyer)
        start_resp = self.client.post(f'/api/v1/chat/start/{self.listing.id}/', {'message': 'هل السيارة متاحة؟'})
        self.assertEqual(start_resp.status_code, status.HTTP_200_OK)
        
        conv_id = start_resp.data['data']['id']
        conv = Conversation.objects.get(id=conv_id)
        self.assertEqual(conv.messages.count(), 1)
        self.assertEqual(conv.messages.first().content, 'هل السيارة متاحة؟')

        # إرسال رسالة تالية من المشتري
        msg_resp = self.client.post(f'/api/v1/chat/conversations/{conv_id}/messages/', {'content': 'كم السعر النهائي؟'})
        self.assertEqual(msg_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(conv.messages.count(), 2)

    def test_third_party_cannot_access_private_chat(self):
        conv = Conversation.objects.create(listing=self.listing, buyer=self.buyer, seller=self.seller)
        Message.objects.create(conversation=conv, sender=self.buyer, content='رسالة سرية')

        # محاولة دخول مستخدم غريب لا ينتمي للمحادثة
        self.client.force_authenticate(user=self.third_party)
        get_resp = self.client.get(f'/api/v1/chat/conversations/{conv.id}/messages/')
        self.assertEqual(get_resp.status_code, status.HTTP_404_NOT_FOUND)

    def test_unread_count_summary_accuracy(self):
        conv = Conversation.objects.create(listing=self.listing, buyer=self.buyer, seller=self.seller)
        # رسالة من المشتري إلى البائع
        Message.objects.create(conversation=conv, sender=self.buyer, content='رسالة 1', is_read=False)
        Message.objects.create(conversation=conv, sender=self.buyer, content='رسالة 2', is_read=False)

        # فحص عداد البائع (يجب أن يكون 2)
        self.client.force_authenticate(user=self.seller)
        resp_seller = self.client.get('/api/v1/chat/unread-count/')
        self.assertEqual(resp_seller.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_seller.data.get('unreadCount'), 2)

        # فحص عداد المشتري (مرسل الرسائل، يجب أن يكون 0)
        self.client.force_authenticate(user=self.buyer)
        resp_buyer = self.client.get('/api/v1/chat/unread-count/')
        self.assertEqual(resp_buyer.status_code, status.HTTP_200_OK)
        self.assertEqual(resp_buyer.data.get('unreadCount'), 0)
