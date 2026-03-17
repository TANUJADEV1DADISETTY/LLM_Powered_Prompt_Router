import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from router import process_request # type: ignore

def main():
    print("Welcome to the AI Prompt Router CLI!")
    print("Type your message (or 'quit' to exit).")
    while True:
        try:
            user_input = input("\nYou: ")
            if user_input.lower() in ['quit', 'exit']:
                break
            if not user_input.strip():
                continue
                
            result = process_request(user_input)
            print(f"\n[Intent: {result['intent']} | Confidence: {result['confidence']:.2f}]")
            print(f"Bot: {result['response']}")
        except (KeyboardInterrupt, EOFError):
            print("\nExiting...")
            break
        except Exception as e:
            print(f"\nError: {e}")

if __name__ == "__main__":
    main()
