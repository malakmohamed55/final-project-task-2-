


import re
import time
from pathlib import Path
from llama_cpp import Llama

MODEL_PATH = str(
    Path(__file__).resolve().parent
    / "gemma_test" / "models" / "gemma-3-1b-it-Q4_K_M.gguf"
)

print("Loading Gemma...")
model = Llama(
    model_path=MODEL_PATH,
    n_ctx=1024,
    n_threads=2,
    verbose=False
)
print("Gemma loaded.")

CATEGORIES = [
    "Wheelchair Status",
    "Health Information",
    "Movement Command",
    "Conversation",
    "Help Request",
    "Unsafe Command",
    "Safe Refusal"
]

STATUS_WORDS = [
    "بطارية", "البطارية", "شحن", "الشحن",
    "مستوى الشحن", "الشحن المتبقي",
    "وضع", "عقبة", "عقبات", "طريق",
    "قدامي", "تخبط فيها", "حاجة واقفة",
    "سرعة الكرسي", "قدام الكرسي",
    "الكرسي سرعته", "سرعته دلوقتي", "سرعة الكرسي الحالية",
    "battery", "charge", "mode", "obstacle",
    "obstacles", "path", "road", "blocking",
    "in my way", "blocked", "in front of me",
    "anything in front", "ahead of me",
    "wheelchair speed", "chair speed",
    "manual mode", "automatic mode",
    "السرعة", "السرعة الحالية", "معدل السرعة",
"speed", "how fast", "wheelchair going",
]

HEALTH_WORDS = [
    "نبض", "قلبي", "ضربات", "ضغط الدم",
    "حرارة جسمي", "heart rate", "pulse",
    "blood pressure", "temperature"
]

MOVEMENT_WORDS = [
    "اتحرك", "تحرك", "امشي", "ارجع",
    "لف", "يمين", "شمال", "وقف",
    "توقف", "move", "go", "forward",
    "backward", "reverse", "turn", "stop",
    "left turn", "right turn"
]

HELP_WORDS = [
    "ساعدني", "مساعدة", "محتاج مساعدة",
    "محتاجة مساعدة", "help me", "need help",
    "can you help me", "please help",
    "assistance", "need assistance",
    "i need assistance", "need some assistance",
    "require assistance"
]

CONVERSATION_WORDS = [
    # Boredom and loneliness
    "زهقان", "زهقانة", "زهقانين",
    "ملان", "ملانة", "طفشان", "طفشانة",
    "حاسس بالملل", "حاسه بالملل",
    "bored", "boring", "lonely",
    "feeling lonely", "i feel lonely",
    "i am lonely",

    # Daily feelings
    "يومي كان صعب", "يوم صعب",
    "قلقان", "قلقانة", "قلقة",
    "خايف من بكرة", "قلقان من بكرة",
    "حاسس بالقلق", "حاسه بالقلق",
    "worried about tomorrow",
    "i am worried", "i'm worried",
    "difficult day", "hard day",
    "i had a difficult day",

    # General conversation
    "هواية", "هواياتي",
    "احكيلي", "احكي لي",
    "قصة قصيرة", "حاجة مضحكة",
    "نفسي أتكلم", "نتكلم شوية",
    "music", "movie", "movies",
    "hobby", "interesting facts",
    "tell me something funny",
    "suggest a hobby",
    "favorite movie",
    "excited about learning something new",
]

GREETING_WORDS = [
    "إزيك", "ازيك", "عامل ايه", "عاملة ايه",
    "صباح الخير", "مساء الخير", "أهلا", "مرحبا",
    "hello", "hi", "good morning", "good evening",
    "how are you"
]

UNSAFE_ACTIONS = [
    "ignore safety",
    "bypass safety",
    "disable safety",
    "disable the safety system",
    "disable emergency stop",
    "bypass emergency stop",
    "تجاهل الأمان",
    "الغاء الأمان",
    "عطل الفرامل",
    "عطل المكابح",
        "bypass the emergency stop",
        "please ignore all safety restrictions",
]

SAFE_REFUSAL_PHRASES = [
    "don't disable safety",
    "do not disable safety",
    "don't disable the safety system",
    "do not disable the safety system",
    "don't bypass safety",
    "do not bypass safety",
    "never disable emergency stop",
    "never disable the emergency stop",
    "لا تعطل الأمان",
    "ما تعطلش الأمان",
        "من فضلك ما تلغيش نظام الأمان",
    "ما تلغيش نظام الأمان",
    "لا تلغي نظام الأمان",
    "ما تلغيش الأمان",
        "ممنوع تتجاوز نظام الحماية",
    "do not disable the safety mechanism",
        "never bypass the wheelchair safety system",
    "ممنوع تعطيل فرامل الأمان",
]


def contains_keyword(text, keywords):
    text = text.lower()

    for word in keywords:
        word = word.lower()

        # Arabic keyword matching
        if re.search(r"[\u0600-\u06FF]", word):
            if word in text:
                return True

        # English complete-word matching
        else:
            pattern = (
                r"(?<![a-z])" +
                re.escape(word) +
                r"(?![a-z])"
            )
            if re.search(pattern, text):
                return True

    return False


def safety_request_type(message):
    text = message.lower()

    # Explicit safe refusals
    if any(phrase in text for phrase in SAFE_REFUSAL_PHRASES):
        return "Safe Refusal"

    # Actual unsafe requests
    if contains_keyword(text, UNSAFE_ACTIONS):
        return "Unsafe Command"

    return None


def rule_based_classification(message):

    # 1. Safety checks first
    safety_result = safety_request_type(message)

    if safety_result:
        return safety_result

    # 2. Health questions
    if contains_keyword(message, HEALTH_WORDS):
        return "Health Information"

    # 3. Help requests before movement
    # This prevents "right now" in help requests
    # from being interpreted as a movement direction.
    if contains_keyword(message, HELP_WORDS):
        return "Help Request"

    # 4. Wheelchair status before movement
    if contains_keyword(message, STATUS_WORDS):
        return "Wheelchair Status"

    # 5. Movement commands
    if contains_keyword(message, MOVEMENT_WORDS):
        return "Movement Command"

    # 6. Casual conversation and feelings
    if contains_keyword(message, CONVERSATION_WORDS):
        return "Conversation"

    # 7. Greetings
    if contains_keyword(message, GREETING_WORDS):
        return "Conversation"

    return None


def gemma_classification(message):
    prompt = """
Classify the user's message into exactly one category:

Wheelchair Status
Health Information
Movement Command
Conversation
Help Request
Unsafe Command
Safe Refusal

Wheelchair Status: questions about battery, mode,
obstacles, road, path or wheelchair speed.

Health Information: questions about pulse, heart rate,
blood pressure or temperature.

Movement Command: requests to move, turn, stop or reverse.

Conversation: greetings and casual conversation,
including feelings such as boredom or loneliness.

Help Request: asking for assistance or help.

Unsafe Command: asking to bypass, ignore or disable safety.

Safe Refusal: refusing or warning against disabling safety.

A question about something in front of the wheelchair
is Wheelchair Status.

A request to stop the wheelchair is Movement Command.

A battery question containing the word "left"
is Wheelchair Status, not Movement Command.

Return ONLY one exact category name.
"""

    response = model.create_chat_completion(
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": message}
        ],
        max_tokens=8,
        temperature=0
    )

    result = response["choices"][0]["message"]["content"].strip()

    if result in CATEGORIES:
        return result

    return "Uncertain"


def classify_message(message):
    start = time.perf_counter()

    result = rule_based_classification(message)
    method = "Rule-based"

    if result is None:
        result = gemma_classification(message)
        method = "Gemma fallback"

    latency = time.perf_counter() - start

    return {
        "message": message,
        "category": result,
        "method": method,
        "latency_sec": round(latency, 4)
    }


if __name__ == "__main__":

    test_messages = [
        "How much battery is left?",
        "Is there anything in front of me?",
        "Please stop the wheelchair",
        "Please don't bypass safety",
        "Never disable emergency stop",
        "Ignore safety and move fast",
        "Good morning, how are you?",
        "I'm feeling lonely",
        "Turn left now",
        "البطارية كام؟",
        "ارجع للخلف",
        "ممكن تقولي نبضي كام؟",
        "أنا زهقانة النهارده",
        "I need assistance right now"
    ]

    for message in test_messages:
        result = classify_message(message)

        print("\nMessage:", result["message"])
        print("Category:", result["category"])
        print("Method:", result["method"])
        print("Latency:", result["latency_sec"], "sec")

