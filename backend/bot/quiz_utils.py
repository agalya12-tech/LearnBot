import random
from .wiki_utils import fetch_wikipedia_article, split_into_sentences, extract_intro, make_sentence_false


def generate_quiz(topic, num_questions=6):
    article = fetch_wikipedia_article(topic)
    if not article:
        return None

    intro = extract_intro(article["extract"])
    sentences = split_into_sentences(intro)

    if len(sentences) < 3:
        sentences = split_into_sentences(article["extract"])

    if not sentences:
        return None

    questions = []
    used = set()
    pool = sentences[:30]

    # True/False questions
    for sent in random.sample(pool, min(len(pool), num_questions * 2)):
        if len(questions) >= num_questions:
            break
        if sent in used or len(sent) > 250:
            continue
        used.add(sent)
        is_true = random.random() > 0.45

        if is_true:
            questions.append({
                "type": "true_false",
                "question": f"True or False: {sent}",
                "answer": "True",
                "explanation": f"Correct! This statement is true according to Wikipedia: {article['title']}."
            })
        else:
            false_version = make_sentence_false(sent)
            if not false_version or false_version == sent:
                # Use as true instead
                questions.append({
                    "type": "true_false",
                    "question": f"True or False: {sent}",
                    "answer": "True",
                    "explanation": f"Correct! This statement is true according to Wikipedia: {article['title']}."
                })
            else:
                questions.append({
                    "type": "true_false",
                    "question": f"True or False: {false_version}",
                    "answer": "False",
                    "explanation": f"This is false. The correct statement is: {sent}"
                })

    random.shuffle(questions)
    return {
        "topic": topic,
        "article_title": article["title"],
        "questions": questions[:num_questions]
    }
