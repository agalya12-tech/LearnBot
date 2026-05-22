import json
import requests
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.db.models import Avg, Count

from .models import Session, Message, QuizSession, FlashcardDeck, Flashcard, LearningActivity
from .quiz_utils import generate_quiz
from .flashcard_utils import generate_flashcards
from .slide_utils import generate_slides
from .resume_utils import analyze_resume, analyze_text_file

POPULAR_TOPICS = [
    {"title": "Black holes", "emoji": "🕳️", "query": "What is a black hole?"},
    {"title": "DNA & Genetics", "emoji": "🧬", "query": "How does DNA work?"},
    {"title": "The Internet", "emoji": "🌐", "query": "How does the internet work?"},
    {"title": "Climate change", "emoji": "🌍", "query": "What causes climate change?"},
    {"title": "Photosynthesis", "emoji": "🌿", "query": "How does photosynthesis work?"},
    {"title": "Quantum physics", "emoji": "⚛️", "query": "What is quantum physics?"},
    {"title": "Evolution", "emoji": "🦎", "query": "How does evolution work?"},
    {"title": "The Moon", "emoji": "🌕", "query": "How was the moon formed?"},
    {"title": "Artificial intelligence", "emoji": "🤖", "query": "How does artificial intelligence work?"},
    {"title": "Vaccines", "emoji": "💉", "query": "How do vaccines work?"},
]


import re
import random

CONVERSATIONAL_RESPONSES = {
    "greetings": {
        "patterns": [r"^h+i+!*$", r"^hey+!*$", r"^hello+!*$", r"^hiya$", r"^howdy$", r"^sup$", r"^yo$"],
        "responses": [
            "Hi there! 👋 I'm LearnBot. Ask me anything — science, history, technology, or any topic you're curious about!",
            "Hello! 😊 Ready to learn something new? Ask me any question or pick a topic!",
            "Hey! I'm here to help you learn. What topic are you curious about today?",
        ],
    },
    "how_are_you": {
        "patterns": [r"how are you", r"how r u", r"how do you do", r"how's it going", r"what's up", r"wassup", r"whats up"],
        "responses": [
            "I'm doing great, thanks for asking! 😄 I'm always ready to help you learn. What topic would you like to explore?",
            "All good here! I'm a learning bot powered by Wikipedia and DuckDuckGo. What would you like to know about?",
        ],
    },
    "who_are_you": {
        "patterns": [r"who are you", r"what are you", r"what is learnbot", r"tell me about yourself", r"what can you do"],
        "responses": [
            "I'm **LearnBot** 🎓 — your free learning assistant! I can:\n- Answer any question using Wikipedia & DuckDuckGo\n- Generate quizzes on any topic\n- Create flashcard sets for studying\n- Make slide presentations\n- Analyze text files or notes\n- Review your resume\n\nAll completely free, no AI API needed! What would you like to learn?",
        ],
    },
    "thanks": {
        "patterns": [r"^thanks?!*$", r"^thank you!*$", r"^thx!*$", r"^ty!*$", r"^cheers!*$", r"^great!*$", r"^awesome!*$", r"^cool!*$"],
        "responses": [
            "You're welcome! 😊 Ask me anything else you'd like to learn about.",
            "Happy to help! Let me know if you have more questions.",
            "Anytime! What else would you like to explore?",
        ],
    },
    "bye": {
        "patterns": [r"^bye+!*$", r"^goodbye!*$", r"^see you!*$", r"^cya!*$", r"^later!*$", r"^quit$", r"^exit$"],
        "responses": [
            "Goodbye! Keep learning! 📚",
            "See you later! Come back anytime to keep exploring. 👋",
        ],
    },
    "help": {
        "patterns": [r"^help!*$", r"^help me!*$", r"what can i (ask|do|say)", r"how does this work"],
        "responses": [
            "I'm LearnBot 🎓 — here's what you can do:\n\n💬 **Chat**: Ask any question (e.g. 'How does a black hole form?')\n🧠 **Quiz**: Use the Quiz tab to test your knowledge\n🃏 **Flashcards**: Create study cards on any topic\n📊 **Slides**: Generate a presentation on any subject\n📄 **Analyze File**: Upload notes and get a summary\n📋 **Resume**: Paste your resume for instant feedback\n\nJust type a question to get started!",
        ],
    },
    "ok_short": {
        "patterns": [r"^ok!*$", r"^okay!*$", r"^k!*$", r"^sure!*$", r"^fine!*$", r"^yep!*$", r"^yes!*$", r"^no!*$", r"^nope!*$", r"^hmm+!*$", r"^oh!*$", r"^ah!*$", r"^wow!*$"],
        "responses": [
            "Got it! Feel free to ask me anything — science, history, technology, and more. 🎓",
            "I'm here whenever you have a question. What would you like to learn about?",
        ],
    },
}


def get_conversational_response(text):
    """Return a canned conversational reply if the input is a greeting/small-talk, else None."""
    cleaned = text.strip().lower()
    # Strip punctuation for matching
    stripped = re.sub(r"[!?.,'\"]+$", "", cleaned).strip()

    for category, data in CONVERSATIONAL_RESPONSES.items():
        for pattern in data["patterns"]:
            if re.search(pattern, stripped, re.IGNORECASE):
                return {
                    "answer": random.choice(data["responses"]),
                    "source": "LearnBot",
                    "source_url": None,
                    "related_topics": [],
                }
    return None


def search_duckduckgo(query):
    try:
        url = f"https://api.duckduckgo.com/?q={requests.utils.quote(query)}&format=json&no_redirect=1&no_html=1&skip_disambig=1"
        resp = requests.get(url, headers={"User-Agent": "LearnBot/1.0"}, timeout=5)
        data = resp.json()
        answer = data.get("Answer") or data.get("AbstractText", "")
        if answer and len(answer.strip()) >= 20:
            related = [t.get("Text", "") for t in data.get("RelatedTopics", [])[:3] if t.get("Text")]
            return {"answer": answer, "source": data.get("AbstractSource") or "DuckDuckGo",
                    "source_url": data.get("AbstractURL") or None, "related_topics": related}
    except Exception:
        pass
    return None


def search_wikipedia(query):
    try:
        search_url = (f"https://en.wikipedia.org/w/api.php?action=query&list=search"
                      f"&srsearch={requests.utils.quote(query)}&format=json&srlimit=3&origin=*")
        resp = requests.get(search_url, headers={"User-Agent": "LearnBot/1.0"}, timeout=5)
        data = resp.json()
        results = data.get("query", {}).get("search", [])
        if not results:
            return None
        title = results[0]["title"]
        summary_url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{requests.utils.quote(title)}"
        resp2 = requests.get(summary_url, headers={"User-Agent": "LearnBot/1.0"}, timeout=5)
        summary = resp2.json()
        extract = summary.get("extract", "")
        if not extract:
            return None
        related = [r["title"] for r in results[1:]]
        return {"answer": extract, "source": "Wikipedia",
                "source_url": summary.get("content_urls", {}).get("desktop", {}).get("page"),
                "related_topics": related}
    except Exception:
        pass
    return None


def find_answer(question):
    # Check for greetings / small talk first — never hit Wikipedia for these
    conv = get_conversational_response(question)
    if conv:
        return conv

    result = search_duckduckgo(question)
    if result:
        return result
    result = search_wikipedia(question)
    if result:
        return result
    return {"answer": f'I couldn\'t find a specific answer to "{question}". Try rephrasing or asking about a more specific topic.',
            "source": "LearnBot", "source_url": None, "related_topics": []}


# ── Health ──────────────────────────────────────────────────────────────────

@require_http_methods(["GET"])
def health_check(request):
    return JsonResponse({"status": "ok"})


# ── Topics ───────────────────────────────────────────────────────────────────

@require_http_methods(["GET"])
def get_topics(request):
    return JsonResponse(POPULAR_TOPICS, safe=False)


# ── Chat ─────────────────────────────────────────────────────────────────────

@csrf_exempt
@require_http_methods(["POST"])
def ask_question(request):
    try:
        body = json.loads(request.body)
        question = body.get("question", "").strip()
        if not question:
            return JsonResponse({"error": "Question is required"}, status=400)
    except (json.JSONDecodeError, KeyError):
        return JsonResponse({"error": "Invalid request"}, status=400)
    result = find_answer(question)
    LearningActivity.objects.create(activity_type='chat', topic=question[:200])
    return JsonResponse({"answer": result["answer"], "source": result["source"],
                         "sourceUrl": result["source_url"], "relatedTopics": result["related_topics"]})


@csrf_exempt
@require_http_methods(["POST"])
def create_session(request):
    session = Session.objects.create()
    return JsonResponse({"id": str(session.id), "createdAt": session.created_at.isoformat()}, status=201)


@csrf_exempt
@require_http_methods(["GET", "POST"])
def session_messages(request, session_id):
    try:
        session = Session.objects.get(id=session_id)
    except Session.DoesNotExist:
        return JsonResponse({"error": "Session not found"}, status=404)

    if request.method == "GET":
        msgs = list(session.messages.values("id", "session_id", "role", "content", "source", "source_url", "created_at"))
        for m in msgs:
            m["sessionId"] = str(m.pop("session_id"))
            m["sourceUrl"] = m.pop("source_url")
            m["createdAt"] = m.pop("created_at").isoformat()
        return JsonResponse(msgs, safe=False)

    try:
        body = json.loads(request.body)
        content = body.get("content", "").strip()
        if not content:
            return JsonResponse({"error": "Content is required"}, status=400)
    except (json.JSONDecodeError, KeyError):
        return JsonResponse({"error": "Invalid request"}, status=400)

    user_msg = Message.objects.create(session=session, role="user", content=content)
    answer = find_answer(content)
    bot_msg = Message.objects.create(session=session, role="bot", content=answer["answer"],
                                     source=answer["source"], source_url=answer["source_url"])
    LearningActivity.objects.create(activity_type='chat', topic=content[:200])

    def fmt(m):
        return {"id": m.id, "sessionId": str(m.session_id), "role": m.role, "content": m.content,
                "source": m.source, "sourceUrl": m.source_url, "createdAt": m.created_at.isoformat()}

    return JsonResponse({"userMessage": fmt(user_msg), "botMessage": fmt(bot_msg)})


# ── Quiz ──────────────────────────────────────────────────────────────────────

@csrf_exempt
@require_http_methods(["POST"])
def generate_quiz_view(request):
    try:
        body = json.loads(request.body)
        topic = body.get("topic", "").strip()
        if not topic:
            return JsonResponse({"error": "Topic is required"}, status=400)
    except (json.JSONDecodeError, KeyError):
        return JsonResponse({"error": "Invalid request"}, status=400)

    result = generate_quiz(topic)
    if not result:
        return JsonResponse({"error": f"Could not generate quiz for '{topic}'. Try a more specific topic."}, status=404)

    qs = QuizSession.objects.create(
        topic=topic,
        article_title=result.get("article_title", topic),
        questions=result["questions"],
        total=len(result["questions"])
    )
    return JsonResponse({"id": qs.id, "topic": qs.topic, "article_title": qs.article_title,
                         "questions": qs.questions, "total": qs.total})


@csrf_exempt
@require_http_methods(["POST"])
def submit_quiz(request, quiz_id):
    try:
        qs = QuizSession.objects.get(id=quiz_id)
    except QuizSession.DoesNotExist:
        return JsonResponse({"error": "Quiz not found"}, status=404)

    try:
        body = json.loads(request.body)
        answers = body.get("answers", [])
    except (json.JSONDecodeError, KeyError):
        return JsonResponse({"error": "Invalid request"}, status=400)

    score = 0
    results = []
    for i, q in enumerate(qs.questions):
        user_answer = answers[i] if i < len(answers) else None
        correct = user_answer == q.get("answer")
        if correct:
            score += 1
        results.append({"question": q["question"], "your_answer": user_answer,
                         "correct_answer": q["answer"], "correct": correct,
                         "explanation": q.get("explanation", "")})

    qs.score = score
    qs.completed = True
    qs.save()
    LearningActivity.objects.create(activity_type='quiz', topic=qs.topic, score=score, total=qs.total)

    return JsonResponse({"score": score, "total": qs.total,
                         "percentage": round(score / qs.total * 100) if qs.total else 0,
                         "results": results})


@require_http_methods(["GET"])
def list_quizzes(request):
    quizzes = QuizSession.objects.filter(completed=True).values(
        "id", "topic", "article_title", "score", "total", "created_at")
    return JsonResponse([{**q, "created_at": q["created_at"].isoformat()} for q in quizzes], safe=False)


# ── Flashcards ────────────────────────────────────────────────────────────────

@csrf_exempt
@require_http_methods(["POST"])
def generate_flashcards_view(request):
    try:
        body = json.loads(request.body)
        topic = body.get("topic", "").strip()
        if not topic:
            return JsonResponse({"error": "Topic is required"}, status=400)
    except (json.JSONDecodeError, KeyError):
        return JsonResponse({"error": "Invalid request"}, status=400)

    result = generate_flashcards(topic)
    if not result or not result.get("cards"):
        return JsonResponse({"error": f"Could not generate flashcards for '{topic}'."}, status=404)

    deck = FlashcardDeck.objects.create(topic=topic, article_title=result.get("article_title", topic))
    cards_to_create = [Flashcard(deck=deck, front=c["front"], back=c["back"]) for c in result["cards"]]
    Flashcard.objects.bulk_create(cards_to_create)
    LearningActivity.objects.create(activity_type='flashcard', topic=topic)

    cards = list(deck.cards.values("id", "front", "back", "known"))
    return JsonResponse({"id": deck.id, "topic": deck.topic, "article_title": deck.article_title,
                         "cards": cards, "card_count": len(cards)})


@require_http_methods(["GET"])
def list_flashcard_decks(request):
    decks = FlashcardDeck.objects.annotate(card_count=Count('cards')).values(
        "id", "topic", "article_title", "created_at", "card_count")
    return JsonResponse([{**d, "created_at": d["created_at"].isoformat()} for d in decks], safe=False)


@csrf_exempt
@require_http_methods(["PATCH"])
def update_flashcard(request, card_id):
    try:
        card = Flashcard.objects.get(id=card_id)
    except Flashcard.DoesNotExist:
        return JsonResponse({"error": "Card not found"}, status=404)
    try:
        body = json.loads(request.body)
        card.known = body.get("known", card.known)
        card.save()
    except (json.JSONDecodeError, KeyError):
        return JsonResponse({"error": "Invalid request"}, status=400)
    return JsonResponse({"id": card.id, "known": card.known})


# ── Slides ────────────────────────────────────────────────────────────────────

@csrf_exempt
@require_http_methods(["POST"])
def generate_slides_view(request):
    try:
        body = json.loads(request.body)
        topic = body.get("topic", "").strip()
        if not topic:
            return JsonResponse({"error": "Topic is required"}, status=400)
    except (json.JSONDecodeError, KeyError):
        return JsonResponse({"error": "Invalid request"}, status=400)

    result = generate_slides(topic)
    if not result:
        return JsonResponse({"error": f"Could not generate slides for '{topic}'."}, status=404)

    LearningActivity.objects.create(activity_type='slides', topic=topic)
    return JsonResponse(result)


# ── File Analysis ─────────────────────────────────────────────────────────────

@csrf_exempt
@require_http_methods(["POST"])
def analyze_file_view(request):
    text = ""
    if request.FILES.get("file"):
        f = request.FILES["file"]
        try:
            text = f.read().decode("utf-8", errors="ignore")
        except Exception:
            return JsonResponse({"error": "Could not read file."}, status=400)
    else:
        try:
            body = json.loads(request.body)
            text = body.get("text", "").strip()
        except (json.JSONDecodeError, KeyError):
            return JsonResponse({"error": "Invalid request"}, status=400)

    if not text or len(text) < 50:
        return JsonResponse({"error": "Please provide text with at least 50 characters."}, status=400)

    result = analyze_text_file(text)
    LearningActivity.objects.create(activity_type='file_analyze', topic="File Analysis")
    return JsonResponse(result)


# ── Resume Analysis ───────────────────────────────────────────────────────────

@csrf_exempt
@require_http_methods(["POST"])
def analyze_resume_view(request):
    text = ""
    if request.FILES.get("file"):
        f = request.FILES["file"]
        try:
            text = f.read().decode("utf-8", errors="ignore")
        except Exception:
            return JsonResponse({"error": "Could not read file."}, status=400)
    else:
        try:
            body = json.loads(request.body)
            text = body.get("text", "").strip()
        except (json.JSONDecodeError, KeyError):
            return JsonResponse({"error": "Invalid request"}, status=400)

    if not text or len(text) < 100:
        return JsonResponse({"error": "Please provide resume text with at least 100 characters."}, status=400)

    result = analyze_resume(text)
    LearningActivity.objects.create(activity_type='resume', topic="Resume Analysis")
    return JsonResponse(result)


# ── Progress ──────────────────────────────────────────────────────────────────

@require_http_methods(["GET"])
def get_progress(request):
    total_activities = LearningActivity.objects.count()
    by_type = list(LearningActivity.objects.values('activity_type').annotate(count=Count('id')))

    quizzes = LearningActivity.objects.filter(activity_type='quiz', score__isnull=False)
    quiz_count = quizzes.count()
    avg_score = quizzes.aggregate(avg=Avg('score'))['avg']
    avg_pct = None
    if avg_score is not None:
        totals = quizzes.aggregate(avg_total=Avg('total'))['avg_total'] or 1
        avg_pct = round(avg_score / totals * 100)

    recent = list(LearningActivity.objects.values(
        'id', 'activity_type', 'topic', 'score', 'total', 'created_at')[:20])
    for r in recent:
        r['created_at'] = r['created_at'].isoformat()

    topics_studied = LearningActivity.objects.values('topic').distinct().count()
    decks_count = FlashcardDeck.objects.count()
    slides_count = LearningActivity.objects.filter(activity_type='slides').count()

    return JsonResponse({
        "total_activities": total_activities,
        "topics_studied": topics_studied,
        "quiz_count": quiz_count,
        "avg_quiz_score_pct": avg_pct,
        "flashcard_decks": decks_count,
        "slides_generated": slides_count,
        "by_type": by_type,
        "recent_activities": recent,
    })
