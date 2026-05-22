from .wiki_utils import fetch_wikipedia_article, parse_sections_from_text, split_into_sentences, extract_intro


def generate_slides(topic):
    article = fetch_wikipedia_article(topic)
    if not article:
        return None

    full_text = article["extract"]
    intro_text = extract_intro(full_text)
    intro_sentences = split_into_sentences(intro_text)

    slides = []

    # Slide 1: Title slide
    intro_summary = " ".join(intro_sentences[:2]) if intro_sentences else f"An overview of {topic}."
    slides.append({
        "type": "title",
        "title": article["title"],
        "content": intro_summary,
        "bullet_points": [],
    })

    # Content slides from sections
    sections = parse_sections_from_text(full_text)
    skip_titles = {"see also", "references", "external links", "notes", "further reading", "bibliography", "gallery"}

    for section in sections:
        title = section["title"]
        if title.lower() in skip_titles:
            continue

        content = section["content"]
        sentences = split_into_sentences(content)
        if len(sentences) < 1:
            continue

        # Create bullet points (3-4 key sentences)
        bullets = sentences[:4]
        summary = sentences[0] if sentences else ""

        slides.append({
            "type": "content",
            "title": title,
            "content": summary,
            "bullet_points": bullets[1:4],
        })

        if len(slides) >= 8:
            break

    # Final slide: Key Takeaways
    key_points = split_into_sentences(intro_text)[:3]
    slides.append({
        "type": "summary",
        "title": "Key Takeaways",
        "content": f"Summary of what we learned about {article['title']}",
        "bullet_points": key_points,
    })

    return {
        "topic": topic,
        "article_title": article["title"],
        "slides": slides,
        "slide_count": len(slides),
    }
