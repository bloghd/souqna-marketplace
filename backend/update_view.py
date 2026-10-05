with open('listings/views.py', 'r', encoding='utf-8') as f:
    content = f.read()

old_code = """        # إذا لم يكن المستخدم مسجلاً، نستخدم الأدمن مؤقتاً أو نرفض الطلب
        # للتطوير سنربطه بأول مستخدم
        user = request.user if request.user.is_authenticated else User.objects.first()"""

new_code = """        # حماية صارمة: منع الإضافة لغير المسجلين
        if not request.user.is_authenticated:
            return Response({"success": False, "message": "يجب تسجيل الدخول لنشر إعلان"}, status=401)
        user = request.user"""

if old_code in content:
    content = content.replace(old_code, new_code)
    with open('listings/views.py', 'w', encoding='utf-8') as f:
        f.write(content)
    print("تم تأمين الباك إند بنجاح!")
