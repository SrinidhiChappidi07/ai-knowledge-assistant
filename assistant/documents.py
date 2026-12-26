"""Reading, searching and summarizing documents. Topics: files, strings, loops, sets."""
import csv
import re

from .config import KNOWLEDGE_DIR, SUPPORTED_FORMATS

STOP_WORDS = {"a", "an", "the", "is", "are", "was", "of", "to", "in", "on", "for", "and",
              "or", "what", "how", "when", "where", "who", "which", "do", "does", "i", "my",
              "me", "can", "be", "many", "much", "about", "with", "there", "please", "tell",
              "it", "we", "you", "get", "have"}


def keywords(text: str) -> set:
    """Return meaningful lowercase words, with a simple plural trim."""
    words = re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", text.lower())
    return {w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss") else w
            for w in words if w not in STOP_WORDS}


def read_document(path) -> str:
    """Read one TXT, CSV or PDF file as plain text."""
    suffix = path.suffix.lower()
    if suffix not in SUPPORTED_FORMATS:
        raise ValueError(f"Unsupported file format: {suffix or 'none'}")
    if not path.is_file():
        raise FileNotFoundError(f"Document not found: {path.name}")
    if suffix == ".txt":
        return path.read_text(encoding="utf-8")
    if suffix == ".csv":
        with open(path, newline="", encoding="utf-8") as file:
            return "\n".join(", ".join(f"{k}: {v}" for k, v in row.items())
                             for row in csv.DictReader(file))
    try:
        from pypdf import PdfReader
    except ImportError:
        raise ValueError("PDF support needs: pip install pypdf")
    return "\n".join(page.extract_text() or "" for page in PdfReader(path).pages)


def load_documents(folder=KNOWLEDGE_DIR) -> dict:
    """Return {filename: text}. A bad file is reported and skipped."""
    documents = {}
    if not folder.is_dir():
        print(f"Error: knowledge folder '{folder.name}' was not found.")
        return documents
    for path in sorted(folder.iterdir()):
        try:
            documents[path.name] = read_document(path)
        except Exception as error:      # one damaged file must not stop the app
            print(f"Skipped {path.name}: {error}")
    return documents


def search_documents(question: str, documents: dict, limit: int = 3) -> list:
    """Score each line by how many question keywords it contains."""
    query = keywords(question)
    matches = []
    for name, text in documents.items():
        for line in text.splitlines():
            score = len(query & keywords(line))
            # Longer questions need at least two matching words to avoid weak answers
            if score >= (2 if len(query) >= 3 else 1):
                matches.append({"source": name, "excerpt": line.strip(), "score": score})
    matches.sort(key=lambda m: m["score"], reverse=True)
    if not matches:
        return []
    best = matches[0]["score"]
    return [m for m in matches if m["score"] == best][:limit]


def summarize_document(name: str, documents: dict, sentences: int = 3) -> dict:
    """Simulated summary: word count plus the first few content lines."""
    lookup = {}
    for filename in documents:
        lookup[filename.lower()] = filename
        lookup[filename.lower().rsplit(".", 1)[0]] = filename
    filename = lookup.get(name.strip().lower())
    if filename is None:
        raise FileNotFoundError(f"No document named '{name}'. Available: {', '.join(documents)}")
    lines = [line for line in documents[filename].splitlines() if line.strip()]
    body = lines[1:] if filename.endswith(".txt") else lines
    return {"source": filename,
            "word_count": len(documents[filename].split()),
            "summary": "\n".join(f"- {line}" for line in body[:sentences])}
