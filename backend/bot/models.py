import uuid
from django.db import models


class Session(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']


class Message(models.Model):
    ROLE_CHOICES = [('user', 'User'), ('bot', 'Bot')]
    session = models.ForeignKey(Session, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    content = models.TextField()
    source = models.CharField(max_length=200, blank=True, null=True)
    source_url = models.URLField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']


class QuizSession(models.Model):
    topic = models.CharField(max_length=200)
    article_title = models.CharField(max_length=200, blank=True)
    questions = models.JSONField(default=list)
    score = models.IntegerField(null=True, blank=True)
    total = models.IntegerField(default=0)
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']


class FlashcardDeck(models.Model):
    topic = models.CharField(max_length=200)
    article_title = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']


class Flashcard(models.Model):
    deck = models.ForeignKey(FlashcardDeck, on_delete=models.CASCADE, related_name='cards')
    front = models.TextField()
    back = models.TextField()
    known = models.BooleanField(default=False)

    class Meta:
        ordering = ['id']


class LearningActivity(models.Model):
    ACTIVITY_TYPES = [
        ('chat', 'Chat'),
        ('quiz', 'Quiz'),
        ('flashcard', 'Flashcard'),
        ('slides', 'Slides'),
        ('file_analyze', 'File Analysis'),
        ('resume', 'Resume'),
    ]
    activity_type = models.CharField(max_length=20, choices=ACTIVITY_TYPES)
    topic = models.CharField(max_length=200)
    score = models.IntegerField(null=True, blank=True)
    total = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
