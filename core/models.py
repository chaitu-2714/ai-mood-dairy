from django.db import models
from django.contrib.auth.models import User

class MoodEntry(models.Model):
    MOOD_TYPES = [
        ('FACIAL', 'Facial Recognition'),
        ('EMOJI', 'Emoji Selection'),
    ]
    
    EMOTIONS = [
        ('Happy', 'Happy'),
        ('Sad', 'Sad'),
        ('Angry', 'Angry'),
        ('Surprised', 'Surprised'),
        ('Fear', 'Fear'),
        ('Neutral', 'Neutral'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    emotion = models.CharField(max_length=50, choices=EMOTIONS)
    mood_type = models.CharField(max_length=10, choices=MOOD_TYPES)
    diary_text = models.TextField()
    suggestion = models.TextField(blank=True, null=True)
    expression_image = models.ImageField(upload_to='expressions/', blank=True, null=True)
    recommended_music = models.TextField(blank=True, null=True)
    recommended_books = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.emotion} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"

    class Meta:
        ordering = ['-created_at']
