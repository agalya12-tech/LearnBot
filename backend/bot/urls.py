from django.urls import path
from . import views

urlpatterns = [
    path('healthz', views.health_check),
    path('bot/topics', views.get_topics),
    path('bot/ask', views.ask_question),
    path('bot/sessions', views.create_session),
    path('bot/sessions/<str:session_id>/messages', views.session_messages),

    path('quiz/generate', views.generate_quiz_view),
    path('quiz/<int:quiz_id>/submit', views.submit_quiz),
    path('quiz/history', views.list_quizzes),

    path('flashcards/generate', views.generate_flashcards_view),
    path('flashcards/decks', views.list_flashcard_decks),
    path('flashcards/card/<int:card_id>', views.update_flashcard),

    path('slides/generate', views.generate_slides_view),

    path('analyze/file', views.analyze_file_view),
    path('analyze/resume', views.analyze_resume_view),

    path('progress', views.get_progress),
]
