import sys
from app.llm.model import create_model
from app.services.assistant import InsuranceAssistant

EXAMPLES = [
    "I met with an accident yesterday. How do I initiate a claim?",
    "I paid my premium but haven't received confirmation.",
    "My insurance policy expires next week. How can I renew it?",
]


def main():
    print("1. Answer a question")
    print("2. Show analysis and answer")
    print("3. Stream an answer")
    print("4. Run example queries")
    choice = input("Choose an option (1-4): ").strip()
    if choice not in ("1", "2", "3", "4"):
        print("Please choose a number from 1 to 4.", file=sys.stderr)
        return 1
    try:
        assistant = InsuranceAssistant(create_model())
        if choice == "4":
            failed = False
            for query, result in zip(EXAMPLES, assistant.batch(EXAMPLES)):
                print(f"\nQuery: {query}")
                if isinstance(result, Exception):
                    print(f"Error: {result}", file=sys.stderr)
                    failed = True
                else:
                    print(result)
            return 1 if failed else 0
        query = input("Customer query: ")
        if choice == "2":
            result = assistant.analyze(query)
            print("Summary:", result["summary"])
            print("Classification:", result["classification"].model_dump())
            print("Recommended steps:", result["recommended_steps"])
            print("\nCustomer response:")
        if choice == "3":
            for chunk in assistant.stream(query):
                print(chunk, end="", flush=True)
            print()
        else:
            print(assistant.invoke(query))
        return 0
    except Exception as error:
        print(f"Unable to process the query: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
