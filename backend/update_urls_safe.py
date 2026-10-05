with open('listings/urls.py', 'r', encoding='utf-8') as f:
    content = f.read()

if 'safe_views' not in content:
    content = content.replace(
        "from . import views",
        "from . import views\nfrom . import safe_views"
    )
    content = content.replace(
        "]",
        "    path('chats', safe_views.get_chats, name='get_chats'),\n]"
    )
    with open('listings/urls.py', 'w', encoding='utf-8') as f:
        f.write(content)
    print("✅ تم تأمين مسار المحادثات في الباك إند.")
