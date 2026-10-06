from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
from .models import Category, Listing

class ListingsSecurityAndLogicTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user1 = User.objects.create_user(username='user1', password='Password123!', email='u1@test.com')
        self.user2 = User.objects.create_user(username='user2', password='Password123!', email='u2@test.com')
        self.category = Category.objects.create(name='إلكترونيات', slug='electronics')
        
        self.listing1 = Listing.objects.create(
            seller=self.user1,
            title='هاتف مستعمل',
            slug='used-phone-1',
            description='وصف الهاتف',
            price=1500.00,
            category=self.category,
            location='القاهرة'
        )

    def test_unauthenticated_cannot_update_listing(self):
        response = self.client.put(f'/api/v1/listings/{self.listing1.id}/update/', {'title': 'اختراق'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_user_cannot_update_others_listing_idor_prevention(self):
        self.client.force_authenticate(user=self.user2)
        response = self.client.put(f'/api/v1/listings/{self.listing1.id}/update/', {'title': 'تعديل غير مصرح'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.listing1.refresh_from_db()
        self.assertEqual(self.listing1.title, 'هاتف مستعمل')

    def test_user_cannot_delete_others_listing(self):
        self.client.force_authenticate(user=self.user2)
        response = self.client.delete(f'/api/v1/listings/{self.listing1.id}/delete/')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertTrue(Listing.objects.filter(id=self.listing1.id).exists())

    def test_owner_can_update_and_delete_listing(self):
        self.client.force_authenticate(user=self.user1)
        # تحديث
        update_resp = self.client.put(f'/api/v1/listings/{self.listing1.id}/update/', {'price': 1400.00}, format='json')
        self.assertEqual(update_resp.status_code, status.HTTP_200_OK)
        self.listing1.refresh_from_db()
        self.assertEqual(float(self.listing1.price), 1400.00)
        # حذف
        del_resp = self.client.delete(f'/api/v1/listings/{self.listing1.id}/delete/')
        self.assertEqual(del_resp.status_code, status.HTTP_200_OK)
        self.assertFalse(Listing.objects.filter(id=self.listing1.id).exists())

    def test_prevent_self_review(self):
        self.client.force_authenticate(user=self.user1)
        response = self.client.post(f'/api/v1/seller/{self.user1.id}/review/', {
            'rating': 5,
            'comment': 'أنا بائع ممتاز'
        })
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(response.data.get('success'))
