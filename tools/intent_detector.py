from google import genai
from config import GEMINI_API_KEY
import time
from langchain_core.prompts import PromptTemplate

client = genai.Client(api_key=GEMINI_API_KEY)

# LangChain prompt template — structures the Gemini intent detection prompt
intent_prompt = PromptTemplate.from_template("""
Classify the user's intent into exactly one word:
- return
- replacement
- refund
- unclear

Input: "{user_input}"
Respond with ONLY the word.
""")


def _local_intent(text: str) -> str | None:
    t = text.lower()
    if any(w in t for w in ["refund", "money back", "reimburse", "get my money"]):
        return "refund"
    if any(w in t for w in ["replace", "replacement", "swap", "exchange"]):
        return "replacement"
    if any(w in t for w in ["return", "send back", "give back", "ship back"]):
        return "return"
    return None


def detect_intent(user_input: str) -> str:
    local = _local_intent(user_input)
    if local:
        return local

    MODEL_ID = "models/gemini-2.5-flash-lite"

    # BUILD prompt using LangChain template instead of raw f-string
    formatted_prompt = intent_prompt.format(user_input=user_input)

    for attempt in range(2):
        try:
            response = client.models.generate_content(
                model=MODEL_ID,
                contents=formatted_prompt        # now uses LangChain-built prompt
            )
            if response.text:
                intent = response.text.strip().lower()
                if intent in ("return", "replacement", "refund", "unclear"):
                    return intent
                return "unclear"

        except Exception as e:
            if "429" in str(e):
                print(f"Rate limit hit. Waiting 10s... (Attempt {attempt+1}/2)")
                time.sleep(10)
                continue
            print(f"Connection Error: {e}")
            break

    return "unclear"