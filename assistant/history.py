"""Conversation history. Topics: lists, sets, JSON files, exceptions."""
import json
from datetime import datetime

from .config import HISTORY_FILE


def load_conversation(path=HISTORY_FILE) -> list:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        required = {"question", "answer", "source", "tokens_used"}
        if not isinstance(data, list) or not all(
                isinstance(item, dict) and required <= item.keys()
                and isinstance(item["question"], str)
                and isinstance(item["tokens_used"], int) for item in data):
            raise ValueError("unexpected structure")
        return data
    except FileNotFoundError:
        return []
    except (ValueError, OSError):        # JSONDecodeError is a ValueError
        backup = path.with_name(f"history_bad_{datetime.now():%Y%m%d_%H%M%S}.json")
        try:
            path.rename(backup)
            print(f"Warning: saved history was invalid. Moved to {backup.name}.")
        except OSError:
            print("Warning: saved history could not be read.")
        return []


def save_conversation(history: list, path=HISTORY_FILE) -> None:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(history, indent=2), encoding="utf-8")
    except OSError:
        print("Warning: history could not be saved.")


def question_stats(history: list) -> tuple:
    """Return (unique questions, duplicate count), ignoring case and spacing."""
    seen = set()
    unique = []
    for item in history:
        key = " ".join(item["question"].lower().split()).rstrip("?.! ")
        if key not in seen:
            seen.add(key)
            unique.append(item["question"])
    return unique, len(history) - len(unique)


def display_chat_history(history: list) -> None:
    if not history:
        print("No conversations yet.")
        return
    for number, item in enumerate(history, start=1):
        print(f"\n{number}. Q: {item['question']}")
        print(f"   A: {item['answer']}")
        print(f"   Source: {item['source']} | Estimated tokens: {item['tokens_used']}")
    print(f"\nTotal questions: {len(history)}")
