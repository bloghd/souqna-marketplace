import os

settings_path = 'core/settings.py'
with open(settings_path, 'r') as f:
    content = f.read()

if 'rest_framework' not in content:
    content = content.replace(
        "'django.contrib.staticfiles',",
        "'django.contrib.staticfiles',\n    'rest_framework',\n    'corsheaders',"
    )

if 'CorsMiddleware' not in content:
    content = content.replace(
        "'django.middleware.security.SecurityMiddleware',",
        "'django.middleware.security.SecurityMiddleware',\n    'corsheaders.middleware.CorsMiddleware',"
    )

if 'CORS_ALLOW_ALL_ORIGINS' not in content:
    content += "\n\n# CORS SETTINGS\nCORS_ALLOW_ALL_ORIGINS = True  # للتطوير فقط\n"

with open(settings_path, 'w') as f:
    f.write(content)
