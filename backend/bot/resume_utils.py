import re


STRONG_ACTION_VERBS = [
    "achieved", "built", "created", "designed", "developed", "drove", "engineered",
    "established", "executed", "generated", "implemented", "improved", "increased",
    "launched", "led", "managed", "optimized", "reduced", "spearheaded", "streamlined",
    "transformed", "delivered", "collaborated", "mentored", "founded", "architected",
    "automated", "scaled", "shipped", "deployed",
]

WEAK_VERBS = ["worked", "helped", "assisted", "was responsible for", "participated", "involved"]

SKILL_KEYWORDS = [
    "python", "javascript", "java", "react", "node", "django", "sql", "aws", "docker",
    "kubernetes", "git", "html", "css", "typescript", "machine learning", "data analysis",
    "project management", "agile", "scrum", "leadership", "communication", "teamwork",
    "problem solving", "excel", "tableau", "figma", "photoshop", "c++", "go", "rust",
]

SECTIONS_EXPECTED = ["experience", "education", "skills", "summary", "contact"]


def analyze_resume(text):
    lower = text.lower()
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    word_count = len(text.split())

    feedback = []
    score = 0
    max_score = 100

    # 1. Check sections
    found_sections = []
    for sec in SECTIONS_EXPECTED:
        if sec in lower:
            found_sections.append(sec)
            score += 8

    missing = [s for s in SECTIONS_EXPECTED if s not in found_sections]
    if missing:
        feedback.append({
            "type": "warning",
            "title": "Missing sections",
            "detail": f"Consider adding: {', '.join(missing).title()}. These sections help recruiters quickly find key information.",
        })
    else:
        feedback.append({
            "type": "success",
            "title": "All key sections present",
            "detail": "Your resume includes all essential sections: Experience, Education, Skills, Summary, and Contact.",
        })

    # 2. Check contact info
    has_email = bool(re.search(r'[\w.+-]+@[\w-]+\.[a-z]{2,}', lower))
    has_phone = bool(re.search(r'\+?\d[\d\s\-().]{7,}', text))
    has_linkedin = "linkedin" in lower or "github" in lower

    if has_email:
        score += 5
    else:
        feedback.append({"type": "error", "title": "No email found", "detail": "Add your email address to the contact section."})

    if has_phone:
        score += 5
    else:
        feedback.append({"type": "warning", "title": "No phone number found", "detail": "Consider adding a phone number for recruiters to reach you."})

    if has_linkedin:
        score += 5
        feedback.append({"type": "success", "title": "LinkedIn/GitHub profile detected", "detail": "Great! Including your LinkedIn or GitHub strengthens your resume."})

    # 3. Action verbs
    found_strong = [v for v in STRONG_ACTION_VERBS if v in lower]
    found_weak = [v for v in WEAK_VERBS if v in lower]

    if len(found_strong) >= 5:
        score += 15
        feedback.append({"type": "success", "title": f"{len(found_strong)} strong action verbs found", "detail": f"Strong verbs detected: {', '.join(found_strong[:6])}. These make your experience sound impactful."})
    elif len(found_strong) >= 2:
        score += 8
        feedback.append({"type": "info", "title": f"{len(found_strong)} action verbs found", "detail": f"Good start with: {', '.join(found_strong)}. Try to use more specific action verbs like 'architected', 'scaled', or 'delivered'."})
    else:
        feedback.append({"type": "error", "title": "Few strong action verbs", "detail": "Use more action verbs like 'Built', 'Led', 'Delivered', 'Optimized' to make your experience stand out."})

    if found_weak:
        feedback.append({"type": "warning", "title": "Weak verbs detected", "detail": f"Consider replacing weak verbs ({', '.join(found_weak)}) with more powerful alternatives."})

    # 4. Skills check
    found_skills = [s for s in SKILL_KEYWORDS if s in lower]
    if len(found_skills) >= 6:
        score += 15
        feedback.append({"type": "success", "title": f"{len(found_skills)} technical skills found", "detail": f"Skills detected: {', '.join(found_skills[:8])}."})
    elif len(found_skills) >= 3:
        score += 8
        feedback.append({"type": "info", "title": f"{len(found_skills)} skills found", "detail": f"Found: {', '.join(found_skills)}. Add more specific technical skills relevant to your target role."})
    else:
        feedback.append({"type": "warning", "title": "Few skills listed", "detail": "Add a dedicated Skills section listing your technical and soft skills."})

    # 5. Quantified achievements (numbers)
    numbers_in_text = re.findall(r'\b\d+[%x]?\b', text)
    percentages = [n for n in numbers_in_text if "%" in n or int(n.replace("%", "").replace("x", "") or 0) > 10]
    if len(percentages) >= 3:
        score += 15
        feedback.append({"type": "success", "title": "Good use of metrics", "detail": "You have quantified achievements (numbers/percentages). This is excellent and highly valued by recruiters."})
    elif numbers_in_text:
        score += 7
        feedback.append({"type": "info", "title": "Add more metrics", "detail": "Try to quantify more achievements. For example: 'Increased sales by 30%' or 'Managed a team of 8 engineers'."})
    else:
        feedback.append({"type": "error", "title": "No metrics found", "detail": "Quantify your achievements! Numbers make your impact concrete and memorable."})

    # 6. Length check
    if 300 <= word_count <= 800:
        score += 10
        feedback.append({"type": "success", "title": f"Good length ({word_count} words)", "detail": "Your resume is an appropriate length (1-2 pages equivalent)."})
    elif word_count < 200:
        score += 3
        feedback.append({"type": "warning", "title": f"Resume too short ({word_count} words)", "detail": "Your resume seems very short. Add more detail about your experience and skills."})
    else:
        score += 5
        feedback.append({"type": "warning", "title": f"Resume may be too long ({word_count} words)", "detail": "Consider trimming to 1-2 pages. Recruiters typically spend 6-7 seconds on initial review."})

    # Cap score
    score = min(score, max_score)

    grade = "A" if score >= 80 else "B" if score >= 65 else "C" if score >= 50 else "D"
    grade_label = {
        "A": "Excellent",
        "B": "Good",
        "C": "Needs Improvement",
        "D": "Significant Work Needed",
    }[grade]

    return {
        "score": score,
        "grade": grade,
        "grade_label": grade_label,
        "word_count": word_count,
        "found_sections": found_sections,
        "found_skills": found_skills[:10],
        "found_action_verbs": found_strong[:8],
        "feedback": feedback,
    }


def analyze_text_file(text):
    """Analyze an uploaded text file/notes."""
    words = text.split()
    word_count = len(words)
    sentences = [s.strip() for s in re.split(r'[.!?]', text) if len(s.strip()) > 10]
    sentence_count = len(sentences)
    paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]

    # Extract frequent words (simple keyword extraction)
    stop_words = {"the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
                  "of", "with", "by", "from", "is", "was", "are", "were", "be", "been",
                  "it", "this", "that", "as", "at", "be", "has", "had", "have", "he",
                  "she", "they", "we", "you", "i", "my", "your", "his", "her", "its",
                  "our", "their", "not", "no", "so", "if", "do", "did", "does", "can",
                  "could", "would", "should", "will", "may", "might", "shall", "also",
                  "than", "then", "when", "which", "who", "what", "how", "where", "why"}

    word_freq = {}
    for word in words:
        clean = re.sub(r'[^a-zA-Z]', '', word.lower())
        if clean and len(clean) > 3 and clean not in stop_words:
            word_freq[clean] = word_freq.get(clean, 0) + 1

    top_keywords = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:12]

    # Reading level estimate (Flesch-Kincaid simplified)
    avg_words_per_sentence = word_count / max(sentence_count, 1)
    avg_syllables = sum(max(1, len(re.findall(r'[aeiouAEIOU]', w))) for w in words) / max(word_count, 1)
    reading_ease = 206.835 - (1.015 * avg_words_per_sentence) - (84.6 * avg_syllables)
    if reading_ease >= 70:
        level = "Easy (Middle School)"
    elif reading_ease >= 50:
        level = "Standard (High School)"
    elif reading_ease >= 30:
        level = "Difficult (College)"
    else:
        level = "Very Difficult (Academic)"

    # First few sentences as summary
    summary = " ".join(sentences[:3]) if sentences else text[:300]

    return {
        "word_count": word_count,
        "sentence_count": sentence_count,
        "paragraph_count": len(paragraphs),
        "reading_level": level,
        "top_keywords": [{"word": k, "count": v} for k, v in top_keywords],
        "summary": summary,
    }
