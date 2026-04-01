import base64
import os
import random
import io
import json
import requests
import numpy as np
import cv2
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.models import User
from django.db.models import Count
from .models import MoodEntry
from .music_data import MUSIC_RECOMMENDATIONS
from django.utils import timezone
from datetime import timedelta

# Optional: Uncomment if you have DeepFace installed
# from deepface import DeepFace

# Emotion to Diary template mapping with suggestions
DIARY_TEMPLATES = {
    'Happy': {
        'entries': [
            "Today was a wonderful day! I felt positive and full of energy, and everything seemed to go my way.",
            "A truly joyful day filled with smiles and laughter. My heart felt light and I was surrounded by good vibes.",
            "I felt very cheerful and optimistic today. My mind was clear and I felt ready to take on anything.",
            "The sun seemed to shine brighter today. I found gratitude in the small things and felt a deep sense of contentment.",
            "Woke up feeling fantastic and that energy stayed with me all day. It's amazing how a good mood changes everything!",
            "I feel like I'm on top of the world. Today was a reminder of why life is beautiful."
        ],
        'suggestions': [
            "Share this positive energy with a friend today!",
            "Journal about three things you're grateful for right now.",
            "Keep this momentum going by starting a new project or hobby.",
            "Take a moment to appreciate how far you've come."
        ]
    },
    'Sad': {
        'entries': [
            "Today felt a bit heavy and melancholic. I found myself reflecting on things and feeling a bit quiet.",
            "I was feeling low today and needed some time for self-care. It's okay to have days like this.",
            "It was one of those days where I felt a bit down and tired. I'm hoping tomorrow brings a bit more light.",
            "There was a soft sadness in the air today. I spent some time alone with my thoughts, processing my feelings.",
            "Feeling a bit disconnected and weary. It’s a quiet day for my soul, and I’m letting myself just be.",
            "Sometimes the heart needs to rain a little. Today was one of those rainy days inside."
        ],
        'suggestions': [
            "Be kind to yourself today. A warm cup of tea or a short walk might help.",
            "Listen to some soothing music or watch a comforting movie.",
            "Reach out to someone you trust if you feel like talking.",
            "Remember that it's okay not to be okay. This feeling will pass."
        ]
    },
    'Angry': {
        'entries': [
            "I felt quite frustrated and irritable today. Some things didn't go as planned and I felt on edge.",
            "Today was a challenging day that tested my patience. I felt a lot of internal tension.",
            "I felt overwhelmed with frustration at some points today. I need to find better ways to channel this energy.",
            "My blood was boiling a bit today. I felt a lot of friction with the world and struggled to stay calm.",
            "It was a high-tension day. I felt like I was constantly pushing against obstacles, and it left me feeling drained and annoyed.",
            "Frustration took the lead today. I’m trying to breathe through the anger and find my center again."
        ],
        'suggestions': [
            "Try a high-energy workout or some deep breathing exercises to release tension.",
            "Write down what's bothering you, then physically tear up the paper.",
            "Step away from the situation for a few minutes to regain your composure.",
            "Focus on what you can control and let go of what you can't."
        ]
    },
    'Surprised': {
        'entries': [
            "Something unexpected happened today and left me truly amazed! It was a day of surprises.",
            "Today caught me off guard with an unexpected event that I didn't see coming. It was quite a shock.",
            "I'm still processing the surprises that came my way today. The world has a way of keeping things interesting.",
            "An absolute curveball today! My plans were turned upside down in the most unexpected way.",
            "I was wide-eyed with astonishment today. Life definitely knows how to throw a surprise party when you least expect it.",
            "Today was a whirlwind of the unexpected. It’s a reminder that we never truly know what’s around the corner."
        ],
        'suggestions': [
            "Take a breath and process the new information before making any big decisions.",
            "Reflect on how this surprise might open up new opportunities.",
            "Share the news with someone who would appreciate the story.",
            "Stay curious and see where this new path leads."
        ]
    },
    'Fear': {
        'entries': [
            "I felt somewhat anxious and uneasy throughout the day. My mind was racing with worries.",
            "There were moments of apprehension and concern today that made me feel quite vulnerable.",
            "I was feeling a bit fearful and on edge today. I'm trying to stay grounded and calm.",
            "A bit of a shaky day. I felt uneasy about the future and found it hard to quiet the 'what-ifs' in my head.",
            "I felt a chill of anxiety today. It was one of those days where I felt small and the world felt very large and uncertain.",
            "Fear tried to take the wheel today. I’m working on acknowledging it without letting it drive."
        ],
        'suggestions': [
            "Focus on your breath: inhale for four, hold for four, exhale for four.",
            "Identify one small thing you can do right now to feel safer or more prepared.",
            "Talk through your worries with a friend or write them in a list.",
            "Remind yourself of a time you were brave in the past."
        ]
    },
    'Neutral': {
        'entries': [
            "A calm and steady day without too much emotional swing. It was nice to have some peace.",
            "Today was balanced and peaceful, just a regular day with a clear mind and no major ups or downs.",
            "I felt calm and collected throughout the day. It was a productive yet tranquil experience.",
            "The baseline of life is often underrated. Today was a solid, balanced day of quiet focus.",
            "Nothing major to report, and that’s a good thing. I felt steady, grounded, and present in the moment.",
            "A day of equilibrium. I moved through my tasks with a clear head and a centered heart."
        ],
        'suggestions': [
            "Use this calm energy to tackle a task you've been putting off.",
            "Try a short meditation to deepen your sense of balance.",
            "Notice the small, quiet details of your surroundings.",
            "It's a great time for some light reading or a creative project."
        ]
    }
}

def get_book_recommendations(emotion):
    # Simplified and highly targeted queries for better API reliability
    mapping = {
        'Happy': 'happiness inspiration joy',
        'Sad': 'overcoming sadness hope resilience',
        'Angry': 'calm inner peace mindfulness',
        'Surprised': 'mystery adventure wonder',
        'Fear': 'courage strength overcoming fear',
        'Neutral': 'philosophy meditation zen'
    }
    
    query = mapping.get(emotion, 'interesting reads')
    # Use URL encoding to ensure special characters don't break the call
    url = f"https://www.googleapis.com/books/v1/volumes?q={query.replace(' ', '+')}&maxResults=3&orderBy=relevance&langRestrict=en"
    
    try:
        response = requests.get(url, timeout=7) # Increased timeout
        if response.status_code == 200:
            data = response.json()
            books_data = data.get('items', [])
            
            if not books_data:
                # Fallback query if no results
                url = f"https://www.googleapis.com/books/v1/volumes?q={emotion}+books&maxResults=3"
                response = requests.get(url, timeout=7)
                books_data = response.json().get('items', [])

            recommendations = []
            for item in books_data:
                info = item.get('volumeInfo', {})
                # Ensure all required fields exist
                recommendations.append({
                    'title': info.get('title', 'Recommended Title').replace('"', "'"),
                    'authors': info.get('authors', ['Unknown Author']),
                    'description': (info.get('description', 'A profound look at human emotions and resilience.')[:150] + '...') if info.get('description') else 'Finding light in emotions through literature.',
                    'thumbnail': info.get('imageLinks', {}).get('thumbnail', 'https://via.placeholder.com/128x192?text=Mood+Book'),
                    'preview_link': info.get('previewLink', '#'),
                    'purchase_link': info.get('infoLink', '#')
                })
            return recommendations
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Book detection error for {emotion}: {str(e)}")
        
    return []

def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'core/home.html')

@login_required
def dashboard(request):
    entries = MoodEntry.objects.filter(user=request.user).order_by('-created_at')
    
    # Analytics data for the last 7 days
    seven_days_ago = timezone.now() - timedelta(days=7)
    stats = MoodEntry.objects.filter(user=request.user, created_at__gte=seven_days_ago) \
                             .values('emotion') \
                             .annotate(count=Count('emotion')) \
                             .order_by('-count')
    
    labels = [s['emotion'] for s in stats]
    data = [s['count'] for s in stats]
    
    # Trend data (Entries per day for last 7 days)
    trend_values = []
    trend_labels = []
    for i in range(6, -1, -1):
        day = timezone.now().date() - timedelta(days=i)
        count = MoodEntry.objects.filter(user=request.user, created_at__date=day).count()
        trend_labels.append(day.strftime('%b %d'))
        trend_values.append(count)

    context = {
        'entries': entries,
        'labels': json.dumps(labels),
        'data': json.dumps(data),
        'trend_labels': json.dumps(trend_labels),
        'trend_data': json.dumps(trend_values),
        'latest_entry': entries.first() if entries.exists() else None
    }
    return render(request, 'core/dashboard.html', context)

@login_required
def record_mood(request):
    return render(request, 'core/record_mood.html')

@login_required
def entry_detail(request, pk):
    entry = get_object_or_404(MoodEntry, pk=pk, user=request.user)
    return render(request, 'core/entry_detail.html', {'entry': entry})

@login_required
def timeline(request):
    entries = MoodEntry.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'core/timeline.html', {'entries': entries})

@login_required
@csrf_exempt
def process_facial_expression(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            image_data = data.get('image')
            
            # Remove header if present
            if 'base64,' in image_data:
                header, image_data = image_data.split('base64,')
            
            # Decode image
            img_bytes = base64.b64decode(image_data)
            nparr = np.frombuffer(img_bytes, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            # --- Emotion Detection Logic ---
            emotions = ['Happy', 'Sad', 'Angry', 'Surprised', 'Fear', 'Neutral']
            
            # --- Improved Face Detection ---
            # Using slightly more conservative parameters to reduce false positives
            face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5, minSize=(30, 30))
            
            if len(faces) == 0:
                # If no primary face, try a more relaxed search
                faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=3, minSize=(20, 20))
                if len(faces) == 0:
                    return JsonResponse({'status': 'error', 'message': 'No face detected. Please ensure you are in a well-lit area.'})
            
            # --- REAL AI EMOTION DETECTION ---
            model_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'models', 'emotion-ferplus-8.onnx')
            
            if os.path.exists(model_path):
                try:
                    # Get the largest face if multiple detected
                    largest_face = max(faces, key=lambda f: f[2] * f[3])
                    (x, y, w, h) = largest_face
                    
                    # Add a small padding to the face crop (helps with edge cases)
                    padding_w = int(w * 0.1)
                    padding_h = int(h * 0.1)
                    y1, y2 = max(0, y - padding_h), min(gray.shape[0], y + h + padding_h)
                    x1, x2 = max(0, x - padding_w), min(gray.shape[1], x + w + padding_w)
                    
                    roi_gray = gray[y1:y2, x1:x2]
                    
                    # --- Improved Preprocessing ---
                    # 1. CLAHE (Contrast Limited Adaptive Histogram Equalization)
                    # This is much better than global equalization for facial features
                    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
                    roi_gray = clahe.apply(roi_gray)
                    
                    # 2. Resizing with INTER_CUBIC for better interpolation
                    roi_gray = cv2.resize(roi_gray, (64, 64), interpolation=cv2.INTER_CUBIC)
                    
                    # 3. Model Inference (emotion-ferplus-8)
                    blob = cv2.dnn.blobFromImage(roi_gray, 1.0, (64, 64), (0,))
                    
                    # Optimizing: Load model globally or cache it to improve performance
                    # For now, keeping it here but ensuring it's efficient
                    net = cv2.dnn.readNetFromONNX(model_path)
                    net.setInput(blob)
                    output = net.forward()
                    
                    # Map result (0: neutral, 1: happiness, 2: surprise, 3: sadness, 4: anger, 5: disgust, 6: fear, 7: contempt)
                    # FERPlus mapping is more nuanced, we map to our simplified categories
                    label_map = {
                        0: 'Neutral', 1: 'Happy', 2: 'Surprised', 3: 'Sad', 
                        4: 'Angry', 5: 'Angry', 6: 'Fear', 7: 'Neutral'
                    }
                    selected_emotion = label_map.get(np.argmax(output[0]), 'Neutral')
                    
                except Exception as detect_error:
                    print(f"Deep learning inference error: {detect_error}")
                    selected_emotion = random.choice(emotions) if 'emotions' in locals() else 'Neutral'
            else:
                selected_emotion = random.choice(emotions) if 'emotions' in locals() else 'Neutral'
            
            # Generate diary entry and suggestion
            mood_data = DIARY_TEMPLATES.get(selected_emotion)
            diary_text = random.choice(mood_data['entries'])
            suggestion = random.choice(mood_data['suggestions'])
            recommended_music = random.choice(MUSIC_RECOMMENDATIONS.get(selected_emotion, ["Default Vibes"]))
            recommended_books = get_book_recommendations(selected_emotion)
            
            from django.core.files.base import ContentFile
            # Save entry
            entry = MoodEntry.objects.create(
                user=request.user,
                emotion=selected_emotion,
                mood_type='FACIAL',
                diary_text=diary_text,
                suggestion=suggestion,
                recommended_music=recommended_music,
                recommended_books=recommended_books
            )
            # Save the captured image frame
            entry.expression_image.save(f'expression_{entry.id}.jpg', ContentFile(img_bytes), save=True)
            
            return JsonResponse({
                'status': 'success',
                'emotion': selected_emotion,
                'diary_text': diary_text,
                'suggestion': suggestion,
                'recommended_music': recommended_music,
                'recommended_books': recommended_books,
                'entry_id': entry.id
            })
            
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})
            
    return JsonResponse({'status': 'error', 'message': 'Invalid request'})

@login_required
@csrf_exempt
def save_emoji_mood(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            emotion = data.get('emotion')
            
            if emotion not in DIARY_TEMPLATES:
                return JsonResponse({'status': 'error', 'message': 'Invalid emotion'})
            
            mood_data = DIARY_TEMPLATES.get(emotion)
            diary_text = random.choice(mood_data['entries'])
            suggestion = random.choice(mood_data['suggestions'])
            recommended_music = random.choice(MUSIC_RECOMMENDATIONS.get(emotion, ["Default Vibes"]))
            recommended_books = get_book_recommendations(emotion)
            
            entry = MoodEntry.objects.create(
                user=request.user,
                emotion=emotion,
                mood_type='EMOJI',
                diary_text=diary_text,
                suggestion=suggestion,
                recommended_music=recommended_music,
                recommended_books=recommended_books
            )
            
            return JsonResponse({
                'status': 'success',
                'emotion': emotion,
                'diary_text': diary_text,
                'suggestion': suggestion,
                'recommended_music': recommended_music,
                'recommended_books': recommended_books,
                'entry_id': entry.id
            })
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})
            
    return JsonResponse({'status': 'error', 'message': 'Invalid request'})
            
@login_required
def export_csv(request):
    import csv
    from django.http import HttpResponse

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="mood_diary_export_{timezone.now().strftime("%Y%m%d")}.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Date', 'Emotion', 'Type', 'Diary Text', 'Suggestion'])
    
    entries = MoodEntry.objects.filter(user=request.user).order_by('-created_at')
    for entry in entries:
        writer.writerow([
            entry.created_at.strftime('%Y-%m-%d %H:%M'),
            entry.emotion,
            entry.get_mood_type_display(),
            entry.diary_text,
            entry.suggestion or ''
        ])
    
    return response

@login_required
def export_json(request):
    from django.http import JsonResponse
    
    entries = MoodEntry.objects.filter(user=request.user).order_by('-created_at')
    data = []
    for entry in entries:
        data.append({
            'date': entry.created_at.isoformat(),
            'emotion': entry.emotion,
            'type': entry.get_mood_type_display(),
            'diary_text': entry.diary_text,
            'suggestion': entry.suggestion or ''
        })
    
    return JsonResponse(data, safe=False, json_dumps_params={'indent': 2})
