import time
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from router import process_request # type: ignore

TEST_MESSAGES = [
    "how do i sort a list of objects in python?",
    "explain this sql query for me",
    "This paragraph sounds awkward, can you help me fix it?",
    "I'm preparing for a job interview, any tips?",
    "what's the average of these numbers: 12, 45, 23, 67, 34",
    "Help me make this better.",
    "I need to write a function that takes a user id and returns their profile, but also i need help with my resume.",
    "hey",
    "Can you write me a poem about clouds?",
    "Rewrite this sentence to be more professional.",
    "I'm not sure what to do with my career.",
    "what is a pivot table",
    "fxi thsi bug pls: for i in range(10) print(i)",
    "How do I structure a cover letter?",
    "My boss says my writing is too verbose."
]

def run_tests():
    print("Running tests...\n")
    for msg in TEST_MESSAGES:
        print(f"User Message: {msg}")
        try:
            result = process_request(msg)
            print(f"Intent: {result['intent']}")
            print(f"Confidence: {result['confidence']}")
            print(f"Response: {result['response']}\n")
        except Exception as e:
            print(f"Error processing text: {e}")
        print("-" * 40)
        time.sleep(1) # Sleep to avoid rate limits

if __name__ == "__main__":
    run_tests()
