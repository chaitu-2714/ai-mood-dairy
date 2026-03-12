import os
import django
import random
from django.utils import timezone
from datetime import timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ai_mood_diary.settings')
django.setup()

from django.contrib.auth.models import User
from core.models import MoodEntry
from core.views import DIARY_TEMPLATES

def populate_sample_data():
    try:
        user = User.objects.get(username='admin')
    except User.DoesNotExist:
        print("Admin user not found. Please create one first.")
        return

    # Clear existing entries for a clean start if preferred
    # MoodEntry.objects.filter(user=user).delete()

    emotions = ['Happy', 'Sad', 'Angry', 'Surprised', 'Fear', 'Neutral']
    types = ['FACIAL', 'EMOJI']

    # Generate entries for the last 14 days
    now = timezone.now()
    for i in range(25):
        days_ago = random.randint(0, 14)
        hours_ago = random.randint(0, 23)
        minutes_ago = random.randint(0, 59)
        
        emotion = random.choice(emotions)
        mood_type = random.choice(types)
        
        config = DIARY_TEMPLATES[emotion]
        diary_text = random.choice(config['entries'])
        suggestion = random.choice(config['suggestions'])
        
        entry = MoodEntry.objects.create(
            user=user,
            emotion=emotion,
            mood_type=mood_type,
            diary_text=diary_text,
            suggestion=suggestion
        )
        
        # Manually update created_at for historical data
        entry.created_at = now - timedelta(days=days_ago, hours=hours_ago, minutes=minutes_ago)
        entry.save()

    print(f"Successfully populated 25 sample entries for user '{user.username}'.")

if __name__ == "__main__":
    populate_sample_data()
