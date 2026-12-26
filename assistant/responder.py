"""Intent routing and simulated answers. Topics: if-else, operators, dictionaries."""


def clean_prompt(text: str) -> str:
    """Trim and collapse spaces. Reject blank input."""
    cleaned = " ".join(text.split())
    if not cleaned:
        raise ValueError("Question cannot be empty.")
    return cleaned


def detect_intent(text: str) -> str:
    lowered = text.lower()
    words = lowered.split()
    if not any(c.isalnum() for c in lowered):
        return "unknown"
    elif words[0] in ("summarize", "summarise", "summary"):
        return "summary"
    elif lowered in ("history", "show history", "view history"):
        return "history"
    else:
        return "search"


def calculate_token_usage(*texts: str) -> int:
    """Estimate only: about 4 tokens for every 3 words."""
    words = sum(len(t.split()) for t in texts)
    return round(words * 4 / 3)


def generate_response(request: dict, matches: list) -> dict:
    """Build a clearly labelled simulated answer from retrieved text."""
    if not matches:
        status, source = "not_found", "none"
        answer = "I could not find enough information in the documents to answer that."
    else:
        status = "success"
        detailed = request["model"] == "demo-model-detailed"
        chosen = matches if detailed else matches[:1]
        source = ", ".join(sorted({m["source"] for m in chosen}))
        answer = "[SIMULATED ANSWER] " + " ".join(m["excerpt"] for m in chosen)
        limit = request["settings"]["max_tokens"] * 3 // 4   # tokens -> words
        if len(answer.split()) > limit:
            answer = " ".join(answer.split()[:limit]) + " ..."
    return {"status": status, "answer": answer, "source": source,
            "tokens_used": calculate_token_usage(request["question"], answer)}
