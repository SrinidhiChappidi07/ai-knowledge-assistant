"""AI Knowledge Assistant (core version, no LLM). Run: python main.py"""
from assistant.config import load_config
from assistant.documents import load_documents, search_documents, summarize_document
from assistant.history import (display_chat_history, load_conversation,
                               question_stats, save_conversation)
from assistant.responder import (calculate_token_usage, clean_prompt,
                                 detect_intent, generate_response)

MENU = """
1. Ask a question
2. Summarize a document
3. View conversation history
4. View application configuration
5. View unique questions
6. Exit"""


def handle_summary(name, documents):
    try:
        result = summarize_document(name, documents)
    except FileNotFoundError as error:
        print(f"Error: {error}")
        return
    print(f"\n[SIMULATED SUMMARY] {result['source']} ({result['word_count']} words)")
    print(result["summary"])


def handle_question(text, config, documents, history):
    try:
        question = clean_prompt(text)
    except ValueError as error:
        print(f"Error: {error}")
        return

    intent = detect_intent(question)
    if intent == "summary":
        parts = question.split(maxsplit=1)
        if len(parts) == 2:
            handle_summary(parts[1], documents)
        else:
            print("Please name a document, e.g. summarize HR_Policy")
    elif intent == "history":
        display_chat_history(history)
    elif intent == "search":
        request = {"user_id": config["user_name"], "model": config["model_name"],
                   "question": question,
                   "settings": {"temperature": config["temperature"],
                                "max_tokens": config["max_tokens"]}}
        response = generate_response(request, search_documents(question, documents))
        if response["status"] in ("success", "not_found"):
            print(f"\n{response['answer']}")
            print(f"Source: {response['source']}")
            history.append({"question": question, **response})
            if config["memory_enabled"]:
                save_conversation(history)
        else:
            print("Error: the request could not be processed.")
    else:
        print("Sorry, I did not understand that. Ask a question about the documents.")


def main():
    config = load_config()
    documents = load_documents()
    history = load_conversation() if config["memory_enabled"] else []
    print(f"Welcome to {config['app_name']}, {config['user_name']}!")
    print(f"Loaded {len(documents)} document(s).")

    while True:
        print(MENU)
        try:
            choice = input("Choose an option (1-6): ").strip()
            if choice == "1":
                handle_question(input("Your question: "), config, documents, history)
            elif choice == "2":
                print("Available:", ", ".join(documents) or "none")
                handle_summary(input("Document name: "), documents)
            elif choice == "3":
                display_chat_history(history)
            elif choice == "4":
                for key, value in config.items():
                    print(f"{key}: {value}")
            elif choice == "5":
                unique, duplicates = question_stats(history)
                for question in unique:
                    print("-", question)
                print(f"Unique: {len(unique)} | Duplicates: {duplicates}")
            elif choice == "6":
                total = sum(item["tokens_used"] for item in history)
                cost = total / 1000 * config["cost_per_1000_tokens"]
                print(f"Estimated tokens: {total} | Illustrative cost: ${cost:.5f}")
                print("Goodbye!")
                break
            else:
                print("Invalid choice. Enter a number from 1 to 6.")
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break


if __name__ == "__main__":
    main()
