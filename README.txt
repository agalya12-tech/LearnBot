# LearnBot — Setup Instructions

## Languages Used
- Python (Django) — backend
- HTML — frontend template (backend/templates/index.html)
- CSS  — styles (backend/static/css/style.css)
- JavaScript + React (CDN) — frontend components (inline in index.html)

## Requirements
- Python 3.10+
- pip

## Setup & Run

1. Install Python dependencies:
   pip install django django-cors-headers requests

2. Go into the backend folder:
   cd learnbot/backend

3. Run migrations:
   python manage.py migrate

4. Start the server:
   python manage.py runserver 8000

5. Open your browser:
   http://localhost:8000

## Features
- Chat: Ask any question (Wikipedia + DuckDuckGo)
- Quiz: Auto-generate quizzes from Wikipedia
- Flashcards: Study cards on any topic
- Slides: Wikipedia-powered slide decks
- Analyze File: Paste/upload notes for analysis
- Resume: Score your resume out of 100
- Progress: Track all your learning activity

## Notes
- No AI API key needed
- No Node.js required — React is loaded from CDN
- Data saved in SQLite (backend/db.sqlite3)
