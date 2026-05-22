import re
from .wiki_utils import fetch_wikipedia_article, parse_sections_from_text, split_into_sentences


def generate_flashcards(topic):
    article = fetch_wikipedia_article(topic)
    if not article:
        return None

    full_text = article["extract"]
    sections = parse_sections_from_text(full_text)

    cards = []

    # Card 1: What is this topic?
    intro_sentences = split_into_sentences(full_text[:2000])
    if intro_sentences:
        first_def = intro_sentences[0]
        cards.append({
            "front": f"What is {article['title']}?",
            "back": first_def,
        })

    # Cards from sections
    for section in sections:
        title = section["title"]
        content = section["content"]
        if title.lower() in {"see also", "references", "external links", "notes", "further reading", "bibliography"}:
            continue
        sentences = split_into_sentences(content)
        if not sentences:
            continue

        # Front: section title as a question, Back: first sentence
        question = f"What is the '{title}' of {article['title']}?"
        cards.append({
            "front": question,
            "back": sentences[0],
        })

        if len(cards) >= 12:
            break

    # Add a few fill-in-the-blank style cards
    all_sentences = split_into_sentences(full_text)
    for sent in all_sentences[:20]:
        # Look for "X is Y" patterns
        m = re.match(r'^(.{5,60}?) (is|was|are|were) (.{10,120})$', sent, re.IGNORECASE)
        if m:
            subject = m.group(1).strip()
            verb = m.group(2).strip()
            predicate = m.group(3).strip()
            if len(subject) < 80 and len(predicate) < 150:
                cards.append({
                    "front": f"{subject} {verb} ___?",
                    "back": predicate,
                })
        if len(cards) >= 15:
            break

    return {
        "topic": topic,
        "article_title": article["title"],
        "cards": cards[:15],
    }
