from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify
import uuid

class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="اسم القسم")
    slug = models.SlugField(unique=True, blank=True, allow_unicode=True)
    icon = models.CharField(max_length=50, default='lucide:tag', verbose_name="أيقونة القسم")

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class Listing(models.Model):
    STATUS_CHOICES = (
        ('available', 'متاح'),
        ('reserved', 'محجوز'),
        ('sold', 'تم البيع'),
    )

    CONDITION_CHOICES = (
        ('جديد', 'جديد'),
        ('مستعمل', 'مستعمل'),
    )
    
    title = models.CharField(max_length=200, verbose_name="عنوان الإعلان")
    slug = models.SlugField(unique=True, blank=True, allow_unicode=True, max_length=255)
    description = models.TextField(verbose_name="الوصف")
    price = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="السعر")
    currency = models.CharField(max_length=10, default='ج.م', verbose_name="العملة")
    condition = models.CharField(max_length=20, choices=CONDITION_CHOICES, default='مستعمل', verbose_name="الحالة")
    location = models.CharField(max_length=100, verbose_name="الموقع")
    views = models.PositiveIntegerField(default=0, verbose_name="المشاهدات")
    is_promoted = models.BooleanField(default=False, verbose_name="إعلان مميز")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available', verbose_name="حالة الإعلان")
    
    attributes = models.JSONField(default=dict, blank=True, verbose_name="الخصائص الديناميكية")
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاريخ النشر")
    updated_at = models.DateTimeField(auto_now=True)

    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='listings', verbose_name="القسم")
    seller = models.ForeignKey(User, on_delete=models.CASCADE, related_name='listings', verbose_name="البائع")

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title, allow_unicode=True)
            self.slug = f"{base_slug}-{uuid.uuid4().hex[:6]}"
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

class ListingImage(models.Model):
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='listings/images/', verbose_name="الصورة")
    is_primary = models.BooleanField(default=False, verbose_name="صورة رئيسية")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image for {self.listing.title}"

class Favorite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites', verbose_name="المستخدم")
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name='favorited_by', verbose_name="الإعلان")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'listing')
        verbose_name = "مفضلة"
        verbose_name_plural = "المفضلات"

    def __str__(self):
        return f"{self.user.username} -> {self.listing.title}"


class SellerReview(models.Model):
    seller = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_reviews', verbose_name="البائع")
    reviewer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='given_reviews', verbose_name="المُقيِّم")
    rating = models.PositiveSmallIntegerField(choices=[(i, str(i)) for i in range(1, 6)], verbose_name="التقييم")
    comment = models.TextField(blank=True, verbose_name="التعليق")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('seller', 'reviewer')
        ordering = ['-created_at']
        verbose_name = "تقييم البائع"
        verbose_name_plural = "تقييمات البائعين"

    def __str__(self):
        return f"{self.reviewer.username} rated {self.seller.username} ({self.rating}/5)"

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField(upload_to='profiles/avatars/', null=True, blank=True, verbose_name="الصورة الشخصية")
    phone = models.CharField(max_length=20, blank=True, verbose_name="رقم الهاتف")

    def __str__(self):
        return f"Profile of {self.user.username}"


class PasswordResetCode(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reset_codes')
    code = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)

    def is_valid(self):
        from django.utils import timezone
        from datetime import timedelta
        if self.is_used:
            return False
        return timezone.now() <= self.created_at + timedelta(minutes=15)

    def __str__(self):
        return f'{self.user.email} - {self.code}'

class Notification(models.Model):
    NOTIFICATION_TYPES = (
        ('favorite', 'إضافة للمفضلة'),
        ('price_drop', 'انخفاض في السعر'),
        ('message', 'رسالة جديدة'),
        ('system', 'إشعار نظام'),
    )

    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    actor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='triggered_notifications')
    verb = models.CharField(max_length=20, choices=NOTIFICATION_TYPES, default='system')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default='')
    target_url = models.CharField(max_length=255, blank=True, default='')
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.recipient.username} - {self.title}"


class ListingReport(models.Model):
    REASON_CHOICES = (
        ('fraud', 'احتيال أو نصب'),
        ('prohibited', 'سلعة أو خدمة محظورة'),
        ('misleading', 'معلومات مضللة أو سعر وهمي'),
        ('offensive', 'محتوى غير لائق أو مسيء'),
        ('duplicate', 'إعلان مكرر أو سبام'),
        ('other', 'سبب آخر'),
    )

    STATUS_CHOICES = (
        ('pending', 'قيد المراجعة'),
        ('resolved', 'تم اتخاذ إجراء'),
        ('dismissed', 'تم التجاهل'),
    )

    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name='reports')
    reporter = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='submitted_reports')
    reason = models.CharField(max_length=30, choices=REASON_CHOICES, default='misleading')
    details = models.TextField(blank=True, default='')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'بلاغ #{self.id} على {self.listing.title}'
