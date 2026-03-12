import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ai_mood_diary.settings')
django.setup()
from django.contrib.auth.models import User

if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'password123')
    print("Superuser 'admin' created with password 'password123'")
else:
    print("Superuser 'admin' already exists")
