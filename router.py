import os
import json
from openai import OpenAI

# Initialize OpenAI Client (Ensure OPENAI_API_KEY is in environment)
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY", "mock-key"))

# Absolute paths for robust file handling
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROMPTS_FILE = os.path.join(BASE_DIR, "prompts.json")
LOG_FILE = os.path.join(BASE_DIR, "route_log.jsonl")

# Load Prompts
with open(PROMPTS_FILE, "r") as f:
    PROMPTS = json.load(f)

def log_request(intent: str, confidence: float, user_message: str, final_response: str):
    """
    Appends a JSON record of the request and response to route_log.jsonl.
    """
    log_entry = {
        "intent": intent,
        "confidence": confidence,
        "user_message": user_message,
        "final_response": final_response
    }
    with open(LOG_FILE, "a") as f:
        f.write(json.dumps(log_entry) + "\n")

def classify_intent(message: str) -> dict:
    """
    Classify user message intent into: code, data, writing, career, unclear
    Returns a dict with `intent` (str) and `confidence` (float).
    Handles malformed responses gracefully.
    """
    system_prompt = (
        "Your task is to classify the user's intent. "
        "Based on the user message below, choose one of the following labels: code, data, writing, career, unclear. "
        "Respond with a single JSON object containing two keys: "
        "'intent' (the label you chose) and "
        "'confidence' (a float from 0.0 to 1.0, representing your certainty). "
        "Do not provide any other text, markdown formatting, or explanation."
    )
    
    try:
        if client.api_key == "mock-key":
            msg_lower = message.lower()
            if "sort a list" in msg_lower or "bug" in msg_lower: return {"intent": "code", "confidence": 0.95}
            if "interview" in msg_lower or "career" in msg_lower: return {"intent": "career", "confidence": 0.88}
            if "awkward" in msg_lower or "professional" in msg_lower: return {"intent": "writing", "confidence": 0.92}
            if "average" in msg_lower or "pivot" in msg_lower: return {"intent": "data", "confidence": 0.96}

        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": message}
            ],
            temperature=0.0
        )
        
        content = response.choices[0].message.content
        data = json.loads(content)
        
        if not isinstance(data, dict):
            return {"intent": "unclear", "confidence": 0.0}
            
        intent = data.get("intent", "unclear")
        confidence = float(data.get("confidence", 0.0))
        
        # Enforce valid intent labels
        valid_intents = ["code", "data", "writing", "career", "unclear"]
        if intent not in valid_intents:
            intent = "unclear"
            
        return {"intent": intent, "confidence": confidence}
    except Exception:
        # Fallback to unclear if any parsing error occurs
        return {"intent": "unclear", "confidence": 0.0}

def route_and_respond(message: str, intent: dict) -> str:
    """
    Routes the message to the appropriate specialized AI persona based on intent.
    If 'unclear', asks for clarification.
    """
    intent_label = intent.get("intent", "unclear")
    confidence = intent.get("confidence", 0.0)
    
    # Optional stretch goal: confidence threshold
    if confidence < 0.7:
        intent_label = "unclear"
    
    if intent_label == "unclear":
        return "I'm not quite sure what you need help with. Are you asking for help with coding, data analysis, writing, or career advice?"
    
    system_prompt = PROMPTS.get(intent_label)
    
    if not system_prompt:
        return "I'm not quite sure what you need help with. Are you asking for help with coding, data analysis, writing, or career advice?"

    try:
        if client.api_key == "mock-key":
            if intent_label == "code": return "Here is how you sort objects in Python:\n```python\nmy_list.sort(key=lambda x: x.id)\n```"
            if intent_label == "career": return "For interviews, focus on the STAR method and soft skills."
            if intent_label == "writing": return "Try removing passive voice."
            if intent_label == "data": return "The average is 36.2."

        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": message}
            ],
            temperature=0.7
        )
        
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"An error occurred while generating the response: {str(e)}"

def process_request(message: str) -> dict:
    """
    Entry point that orchestrates classification, routing, responding, and logging.
    Incorporates manual override as an optional stretch goal.
    Returns a dict containing intent, confidence, and final_response to be useful for the UI.
    """
    # Optional Stretch Goal: Manual Override
    intent_override = None
    if message.startswith("@"):
        parts = message.split(" ", 1)
        first_word = str(parts[0])
        potential_intent = first_word.lstrip("@").lower()
            
        if potential_intent in PROMPTS:
            intent_override = potential_intent
            message = str(parts[1]) if len(parts) > 1 else ""
            
            
    if intent_override:
        intent_info = {"intent": intent_override, "confidence": 1.0}
    else:
        intent_info = classify_intent(message)
    
    # Route and get response
    final_response = route_and_respond(message, intent_info)
    
    intent_val = str(intent_info.get("intent", "unclear"))
    conf_val = float(intent_info.get("confidence", 0.0))
    
    # Log the step
    log_request(intent_val, conf_val, message, final_response)
    
    return {
        "intent": intent_val,
        "confidence": conf_val,
        "response": final_response
    }
