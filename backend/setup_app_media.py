import os

settings_path = 'core/settings.py'
with open(settings_path, 'r') as f:
    content = f.read()

if "'listings'," not in content:
    content = content.replace(
        "'corsheaders',",
        "'corsheaders',\n    'listings',"
    )

if 'MEDIA_URL' not in content:
    content += "\n# Media files (Uploads)\nMEDIA_URL = '/media/'\nMEDIA_ROOT = os.path.join(BASE_DIR, 'media')\n"
    if 'import os' not in content:
        content = "import os\n" + content

with open(settings_path, 'w') as f:
    f.write(content)
