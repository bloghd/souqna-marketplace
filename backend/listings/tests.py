from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
from .models import Category, Listing, PasswordResetCode, ListingImage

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
        update_resp = self.client.put(f'/api/v1/listings/{self.listing1.id}/update/', {'price': 1400.00}, format='json')
        self.assertEqual(update_resp.status_code, status.HTTP_200_OK)
        self.listing1.refresh_from_db()
        self.assertEqual(float(self.listing1.price), 1400.00)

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


class PasswordResetTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='resetuser', email='reset@test.com', password='OldPassword123!')

    def test_request_and_confirm_password_reset(self):
        # 1. طلب الكود
        req_resp = self.client.post('/api/v1/auth/password-reset-request/', {'email': 'reset@test.com'}, format='json')
        self.assertEqual(req_resp.status_code, 200)
        self.assertTrue(req_resp.data.get('success'))

        code_entry = PasswordResetCode.objects.filter(user=self.user).first()
        self.assertIsNotNone(code_entry)

        # 2. تأكيد وتغيير كلمة المرور
        confirm_resp = self.client.post('/api/v1/auth/password-reset-confirm/', {
            'email': 'reset@test.com',
            'code': code_entry.code,
            'new_password': 'BrandNewPassword123!'
        }, format='json')
        self.assertEqual(confirm_resp.status_code, 200)
        self.assertTrue(confirm_resp.data.get('success'))

        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('BrandNewPassword123!'))

    def test_invalid_or_expired_code_rejected(self):
        confirm_resp = self.client.post('/api/v1/auth/password-reset-confirm/', {
            'email': 'reset@test.com',
            'code': '000000',
            'new_password': 'BrandNewPassword123!'
        }, format='json')
        self.assertEqual(confirm_resp.status_code, 400)
        self.assertFalse(confirm_resp.data.get('success'))

class AdminStatsSecurityTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.regular_user = User.objects.create_user(username='regular', password='Password123!')
        self.admin_user = User.objects.create_user(username='admin', password='Password123!', is_staff=True)

    def test_regular_user_denied_admin_stats(self):
        self.client.force_authenticate(user=self.regular_user)
        response = self.client.get('/api/v1/admin/stats/')
        self.assertEqual(response.status_code, 403)

    def test_staff_user_can_access_admin_stats(self):
        self.client.force_authenticate(user=self.admin_user)
        response = self.client.get('/api/v1/admin/stats/')
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data.get('success'))
        self.assertIn('total_users', response.data.get('data', {}))

class ListingImageTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.owner = User.objects.create_user(username='imgowner', password='Password123!')
        self.other = User.objects.create_user(username='otheruser', password='Password123!')
        self.cat = Category.objects.create(name='اختبار', slug='test-cat')
        self.listing = Listing.objects.create(
            seller=self.owner,
            title='منتج تجربة صور',
            slug='test-img-listing',
            description='وصف',
            price=500,
            category=self.cat
        )
        self.img1 = ListingImage.objects.create(listing=self.listing, image='listings/images/test1.jpg', is_primary=True)
        self.img2 = ListingImage.objects.create(listing=self.listing, image='listings/images/test2.jpg', is_primary=False)

    def test_other_user_cannot_delete_image(self):
        self.client.force_authenticate(user=self.other)
        resp = self.client.delete(f'/api/v1/listings/images/{self.img1.id}/delete/')
        self.assertEqual(resp.status_code, 403)
        self.assertTrue(ListingImage.objects.filter(id=self.img1.id).exists())

    def test_owner_can_delete_image_and_reassign_primary(self):
        self.client.force_authenticate(user=self.owner)
        resp = self.client.delete(f'/api/v1/listings/images/{self.img1.id}/delete/')
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(ListingImage.objects.filter(id=self.img1.id).exists())
        self.img2.refresh_from_db()
        self.assertTrue(self.img2.is_primary)

class AdvancedSearchTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='searcher', password='Password123!')
        self.cat = Category.objects.create(name='عقارات', slug='real-estate')
        self.item1 = Listing.objects.create(
            seller=self.user, title='شقة للبيع بالفيوم', description='موقع مميز جدا',
            price=300000, category=self.cat, location='الفيوم'
        )
        self.item2 = Listing.objects.create(
            seller=self.user, title='فيلا راقية', description='حديقة واسعة بالفيوم',
            price=900000, category=self.cat, location='الفيوم'
        )
        self.item3 = Listing.objects.create(
            seller=self.user, title='شقة بالقاهرة', description='قريبة من المترو',
            price=500000, category=self.cat, location='القاهرة'
        )

    def test_search_by_location(self):
        resp = self.client.get('/api/v1/search/?location=الفيوم')
        self.assertEqual(resp.status_code, 200)
        titles = [x['title'] for x in resp.data['data']]
        self.assertIn('شقة للبيع بالفيوم', titles)
        self.assertIn('فيلا راقية', titles)
        self.assertNotIn('شقة بالقاهرة', titles)

    def test_search_ordering_by_price_asc_and_desc(self):
        resp_asc = self.client.get('/api/v1/search/?sort=price_asc')
        prices_asc = [float(x['price']) for x in resp_asc.data['data']]
        self.assertEqual(prices_asc, sorted(prices_asc))

        resp_desc = self.client.get('/api/v1/search/?sort=price_desc')
        prices_desc = [float(x['price']) for x in resp_desc.data['data']]
        self.assertEqual(prices_desc, sorted(prices_desc, reverse=True))
