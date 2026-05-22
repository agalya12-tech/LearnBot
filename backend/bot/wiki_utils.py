import re
import random
import requests

HEADERS = {"User-Agent": "LearnBot/1.0"}


def fetch_wikipedia_article(topic):
    """Search and fetch full Wikipedia article text."""
    try:
        search_url = (
            f"https://en.wikipedia.org/w/api.php?action=query&list=search"
            f"&srsearch={requests.utils.quote(topic)}&format=json&srlimit=1&origin=*"
        )
        r = requests.get(search_url, headers=HEADERS, timeout=5)
        results = r.json().get("query", {}).get("search", [])
        if not results:
            return None
        title = results[0]["title"]

        content_url = (
            f"https://en.wikipedia.org/w/api.php?action=query&prop=extracts"
            f"&explaintext=true&titles={requests.utils.quote(title)}&format=json&origin=*"
        )
        r2 = requests.get(content_url, headers=HEADERS, timeout=8)
        pages = r2.json().get("query", {}).get("pages", {})
        page = next(iter(pages.values()))
        extract = page.get("extract", "")
        if not extract:
            return None
        return {"title": title, "extract": extract}
    except Exception:
        return None


def fetch_wikipedia_sections(topic):
    """Fetch Wikipedia article broken into sections."""
    try:
        search_url = (
            f"https://en.wikipedia.org/w/api.php?action=query&list=search"
            f"&srsearch={requests.utils.quote(topic)}&format=json&srlimit=1&origin=*"
        )
        r = requests.get(search_url, headers=HEADERS, timeout=5)
        results = r.json().get("query", {}).get("search", [])
        if not results:
            return None
        title = results[0]["title"]

        sections_url = (
            f"https://en.wikipedia.org/w/api.php?action=parse&page={requests.utils.quote(title)}"
            f"&prop=sections&format=json&origin=*"
        )
        r2 = requests.get(sections_url, headers=HEADERS, timeout=8)
        sections_data = r2.json().get("parse", {}).get("sections", [])

        content_url = (
            f"https://en.wikipedia.org/w/api.php?action=query&prop=extracts"
            f"&explaintext=true&titles={requests.utils.quote(title)}&format=json&origin=*"
        )
        r3 = requests.get(content_url, headers=HEADERS, timeout=8)
        pages = r3.json().get("query", {}).get("pages", {})
        page = next(iter(pages.values()))
        full_text = page.get("extract", "")

        return {"title": title, "sections": sections_data, "full_text": full_text}
    except Exception:
        return None


def split_into_sentences(text):
    """Split text into meaningful sentences."""
    raw = re.split(r'(?<=[.!?])\s+', text)
    return [s.strip() for s in raw if len(s.strip()) > 50 and not s.strip().startswith("==")]


def extract_intro(text):
    """Get the introductory paragraphs before the first section."""
    parts = re.split(r'\n==', text, maxsplit=1)
    return parts[0].strip() if parts else text[:2000]


def parse_sections_from_text(full_text):
    """Parse sections from Wikipedia plaintext."""
    sections = []
    current_title = "Introduction"
    current_content = []

    for line in full_text.split("\n"):
        m = re.match(r'^(={2,3})\s*(.+?)\s*\1$', line)
        if m:
            if current_content:
                content = " ".join(current_content).strip()
                if content:
                    sections.append({"title": current_title, "content": content})
            current_title = m.group(2)
            current_content = []
        elif line.strip():
            current_content.append(line.strip())

    if current_content:
        content = " ".join(current_content).strip()
        if content:
            sections.append({"title": current_title, "content": content})

    return sections


def make_sentence_false(sentence):
    """Modify a sentence to make it factually incorrect."""
    # Try logical negation
    for pair in [(" is ", " is not "), (" was ", " was not "), (" are ", " are not "),
                 (" can ", " cannot "), (" has ", " has not "), (" have ", " have not ")]:
        if pair[0] in sentence:
            return sentence.replace(pair[0], pair[1], 1)

    # Try swapping a number
    numbers = re.findall(r'\b\d{1,6}\b', sentence)
    if numbers:
        n = numbers[0]
        fake = str(int(n) * 2 + random.randint(1, 10))
        return sentence.replace(n, fake, 1)

    return None
