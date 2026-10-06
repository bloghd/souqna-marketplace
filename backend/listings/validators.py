import os
from rest_framework.exceptions import ValidationError

ALLOWED_IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp'}
ALLOWED_IMAGE_MIME_TYPES = {'image/jpeg', 'image/png', 'image/webp'}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB
MAX_IMAGES_PER_LISTING = 10

def validate_uploaded_images(images):
    if not images:
        return
    
    if len(images) > MAX_IMAGES_PER_LISTING:
        raise ValidationError(f"الحد الأقصى لعدد الصور المسموح به هو {MAX_IMAGES_PER_LISTING} صور فقط.")

    for img in images:
        if img.size > MAX_FILE_SIZE:
            raise ValidationError(f"حجم الصورة '{img.name}' يتجاوز الحد الأقصى المسموح (5 ميجابايت).")

        ext = os.path.splitext(img.name)[1].lower()
        if ext not in ALLOWED_IMAGE_EXTENSIONS:
            raise ValidationError(f"امتداد الملف '{ext}' غير مدعوم. الصيغ المدعومة: JPG, PNG, WEBP.")

        content_type = getattr(img, 'content_type', '')
        if content_type and content_type.lower() not in ALLOWED_IMAGE_MIME_TYPES:
            raise ValidationError(f"نوع الملف '{img.name}' غير صالح كصورة حقيقية.")
