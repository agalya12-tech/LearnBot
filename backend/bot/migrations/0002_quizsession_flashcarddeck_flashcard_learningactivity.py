import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('bot', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='QuizSession',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ('topic', models.CharField(max_length=200)),
                ('article_title', models.CharField(blank=True, max_length=200)),
                ('questions', models.JSONField(default=list)),
                ('score', models.IntegerField(blank=True, null=True)),
                ('total', models.IntegerField(default=0)),
                ('completed', models.BooleanField(default=False)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
            options={'ordering': ['-created_at']},
        ),
        migrations.CreateModel(
            name='FlashcardDeck',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ('topic', models.CharField(max_length=200)),
                ('article_title', models.CharField(blank=True, max_length=200)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
            options={'ordering': ['-created_at']},
        ),
        migrations.CreateModel(
            name='Flashcard',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ('deck', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='cards', to='bot.flashcarddeck')),
                ('front', models.TextField()),
                ('back', models.TextField()),
                ('known', models.BooleanField(default=False)),
            ],
            options={'ordering': ['id']},
        ),
        migrations.CreateModel(
            name='LearningActivity',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
                ('activity_type', models.CharField(choices=[('chat', 'Chat'), ('quiz', 'Quiz'), ('flashcard', 'Flashcard'), ('slides', 'Slides'), ('file_analyze', 'File Analysis'), ('resume', 'Resume')], max_length=20)),
                ('topic', models.CharField(max_length=200)),
                ('score', models.IntegerField(blank=True, null=True)),
                ('total', models.IntegerField(blank=True, null=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
            options={'ordering': ['-created_at']},
        ),
    ]
