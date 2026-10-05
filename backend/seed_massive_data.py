import os
import django
import random
import io
from django.core.files.base import ContentFile
from PIL import Image

# تهيئة بيئة جانجو
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.contrib.auth.models import User
from listings.models import Category, Listing, ListingImage

print("⏳ جاري تنظيف البيانات القديمة وبناء هيكل جديد...")
Listing.objects.all().delete()
Category.objects.all().delete()

# 1. إنشاء 3 مستخدمين عاديين للتجارب
users = []
for i in range(1, 4):
    user_email = f'user{i}@souqna.com'
    u, created = User.objects.get_or_create(username=f'user{i}', email=user_email)
    u.set_password('password')
    u.first_name = f'مستخدم'
    u.last_name = f'رقم {i}'
    u.save()
    users.append(u)

print("✅ تم إنشاء 3 حسابات مستخدمين (كلمة المرور للجميع: password).")

# 2. بيانات 10 أقسام واقعية بمنتجاتها
marketplace_data = {
    'سيارات': {
        'icon': 'lucide:car',
        'items': ['كيا سبورتاج 2022', 'هيونداي توسان', 'تويوتا كورولا فابريكا', 'نيسان صني كسر زيرو', 'مرسيدس C180', 'فيات تيبو', 'شيفروليه اوبترا', 'رينو لوجان', 'سكودا اوكتافيا', 'ام جي 5']
    },
    'عقارات': {
        'icon': 'lucide:home',
        'items': ['شقة 150م للبيع', 'فيلا لقطة بالتجمع', 'محل تجاري تشطيب كامل', 'شقة إيجار جديد', 'شاليه بالساحل', 'رووف للبيع', 'أرض زراعية', 'مكتب إداري', 'عمارة سكنية', 'شقة استوديو مفروش']
    },
    'موبايلات وتابلت': {
        'icon': 'lucide:smartphone',
        'items': ['ايفون 14 برو ماكس', 'سامسونج S23 الترا', 'شاومي نوت 12', 'اوبو رينو 8', 'ايفون 11', 'تابلت لينوفو', 'ايباد برو', 'سامسونج A54', 'هواوي نوفا', 'ريلمي 11 برو']
    },
    'إلكترونيات وأجهزة': {
        'icon': 'lucide:monitor',
        'items': ['شاشة 55 بوصة سمارت', 'لابتوب ديل جيمنج', 'بلايستيشن 5', 'تكييف شارب 1.5 حصان', 'ثلاجة LG', 'غسالة سامسونج', 'ميكروويف فريش', 'لابتوب ماك بوك', 'كاميرا كانون', 'سماعات ابل ايربودز']
    },
    'أثاث وديكور': {
        'icon': 'lucide:sofa',
        'items': ['ركنة مودرن', 'غرفة نوم زان', 'سفرة 6 كراسي', 'مكتب خشب', 'نجف كريستال', 'انتريه كلاسيك', 'مرتبة يانسن', 'جزامة خشب', 'سجادة النساجون', 'ستائر بلاك اوت']
    },
    'ملابس وموضة': {
        'icon': 'lucide:shirt',
        'items': ['جاكيت جلد طبيعي', 'فستان زفاف', 'حذاء رياضي نايك', 'قميص رجالي ماركة', 'طقم خروج بناتي', 'ساعة كاسيو أصلية', 'نظارة شمس ريبان', 'شنطة حريمي كروس', 'بدلة رجالي كاملة', 'ترنج رياضي اديداس']
    },
    'مستلزمات أطفال': {
        'icon': 'lucide:baby',
        'items': ['عربة أطفال شيكو', 'سرير بيبي خشب', 'كرسي طعام', 'ملابس حديثي الولادة', 'مشاية أطفال', 'لعبة بازل', 'ببرونة افينت', 'شنطة حفاضات', 'كار سيت', 'عجلة أطفال']
    },
    'وظائف': {
        'icon': 'lucide:briefcase',
        'items': ['مطلوب محاسب خبرة', 'مهندس موقع مدني', 'مندوب مبيعات', 'موظف كول سنتر', 'سكرتيرة حسنة المظهر', 'مطور ويب فرونت اند', 'مصمم جرافيك', 'فني صيانة', 'سائق رخصة مهنية', 'شيف مطعم شرقي']
    },
    'خدمات': {
        'icon': 'lucide:wrench',
        'items': ['نقل عفش وتغليف', 'تأسيس سباكة', 'تصميم لوجوهات', 'صيانة تكييفات', 'تشطيب شقق سوبر لوكس', 'تنظيف منازل', 'مدرس رياضيات', 'تصوير أفراح', 'تأجير سيارات زفاف', 'تركيب كاميرات مراقبة']
    },
    'هوايات ورياضة': {
        'icon': 'lucide:bike',
        'items': ['عجلة ترينكس جبلية', 'جيتار كلاسيك', 'مجموعة روايات نجيب محفوظ', 'دمبل 10 كيلو', 'مضرب تنس', 'بلايستيشن 4 معدل', 'طاولة بلياردو', 'تريدميل كهربائي', 'كاميرا نيكون', 'كتب تاريخية']
    }
}

# 3. دالة توليد صور ملونة سريعة
def generate_image(color, filename):
    img = Image.new('RGB', (400, 300), color=color)
    b = io.BytesIO()
    img.save(b, format='JPEG')
    return ContentFile(b.getvalue(), name=filename)

colors = ['#ef4444', '#3b82f6', '#10b981', '#f59e0b', '#8b5cf6', '#ec4899', '#14b8a6', '#f43f5e', '#334155', '#d946ef']
locations = ['القاهرة', 'الفيوم', 'الإسكندرية', 'الجيزة', 'المنصورة', 'طنطا', 'أسيوط', 'شرم الشيخ']
conditions = ['جديد', 'مستعمل']

print("⏳ جاري بناء 10 أقسام و 100 إعلان... (قد يستغرق 10-15 ثانية)")

for cat_name, data in marketplace_data.items():
    # إنشاء القسم
    category = Category.objects.create(name=cat_name, icon=data['icon'])
    
    # إنشاء 10 إعلانات بداخل هذا القسم
    for idx, item_title in enumerate(data['items']):
        seller = random.choice(users)
        price = random.randint(100, 50000) if cat_name not in ['سيارات', 'عقارات'] else random.randint(100000, 5000000)
        
        listing = Listing.objects.create(
            title=item_title,
            description=f'إعلان مميز عن {item_title}. متاح الآن بأفضل سعر. تواصل معي لمعرفة التفاصيل كاملة والمعاينة.',
            price=price,
            condition=random.choice(conditions),
            location=random.choice(locations),
            category=category,
            seller=seller,
            views=random.randint(10, 500),
            is_promoted=(random.random() > 0.85) # 15% من الإعلانات مميزة
        )
        
        # إنشاء صورة الغلاف بلون عشوائي
        color = random.choice(colors)
        ListingImage.objects.create(
            listing=listing, 
            image=generate_image(color, f'img_{listing.id}.jpg'), 
            is_primary=True
        )

print("🎉 اكتمل زرع 10 أقسام و 100 إعلان بنجاح مبهر!")
