import os

settings_path = 'core/settings.py'
with open(settings_path, 'r') as f:
    content = f.read()

if 'rest_framework_simplejwt' not in content:
    content = content.replace(
        "'rest_framework',",
        "'rest_framework',\n    'rest_framework_simplejwt',"
    )
    
    # إضافة إعدادات حماية REST API
    jwt_settings = """
# REST FRAMEWORK & JWT SETTINGS
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    )
}

from datetime import timedelta
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(days=7),
    'AUTH_HEADER_TYPES': ('Bearer',),
}
"""
    content += jwt_settings
    with open(settings_path, 'w') as f:
        f.write(content)
    print("تم إعداد JWT بنجاح!")
