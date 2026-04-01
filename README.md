# AI Mood Diary 🧠💬

AI Mood Diary is a full-stack web application that automatically detects and records a user's daily emotions using **Computer Vision** (webcam) and manual **Emoji** selection. The system generates automatic diary entries based on the detected emotional state.

## ✨ Features
- **Facial Expression Recognition**: Uses OpenCV and AI to analyze facial landmarks and classify emotions (Happy, Sad, Angry, Surprised, Fear, Neutral).
- **Manual Emoji Selection**: Quickly log your mood with a single click.
- **AI Diary Generation**: Reflective and insightful diary entries are automatically generated based on your emotional state.
- **Visual Analytics**: Interactive dashboard with mood patterns and historical charts.
- **Secure Authentication**: User accounts to protect personal diary history.
- **Premium UI**: Modern glassmorphism design with vibrant gradients and smooth animations.

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- Webcam for facial recognition

### Installation
1. Clone the repository or extract the project.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run migrations:
   ```bash
   python manage.py migrate
   ```
4. Start the development server:
   ```bash
   python manage.py runserver
   ```
5. Open `http://127.0.0.1:8000` in your browser.

## 🛠️ Technology Stack
- **Backend**: Python, Django, SQLite
- **AI / CV**: OpenCV DNN, ONNX Runtime, FERPlus (8-emotion) Model
- **Preprocessing**: CLAHE (Contrast Limited Adaptive Histogram Equalization), Bicubic Resizing
- **Visualization**: Chart.js
- **Styling**: Vanilla CSS with Glassmorphism

## 📝 Usage
1. **Sign Up**: Create a personal account.
2. **Dashboard**: View your mood trends and history.
3. **Record Mood**: 
   - Click "Analyze Expression" to use your webcam.
   - Or select an Emoji representing your current mood.
4. **Diary**: Read the automatically generated entry and export or print it for your records.
