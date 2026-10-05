import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.contrib.auth.models import User

if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@souqna.com', 'password')
    print("تم إنشاء حساب المدير العام بنجاح (admin / password)")
else:
    print("حساب المدير العام موجود بالفعل.")
