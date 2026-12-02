import re
from wheelchair_core import normalize

def _has(t, words):
    return any(re.search(r"(?<!\w)" + re.escape(normalize(w)) + r"(?!\w)", t) for w in words)

RULES = [
 (["شكرا", "متشكر", "thanks", "thank you"],
  "العفو يا حبيبي، أنا هنا علشانك.", "You're welcome. I'm always here for you."),
 (["مع السلامه", "سلام", "تصبح على خير", "bye", "goodbye", "good night"],
  "مع السلامة، ربنا يخليك. أنا هنا لو احتجتني.", "Goodbye. I'm here whenever you need me."),
 (["انتي مين", "انت مين", "who are you", "what are you", "your name"],
  "أنا المساعد بتاع الكرسي. أقدر أجاوب على حالته وأساعدك تتحرك بأمان، وأتكلم معاك.",
  "I'm your wheelchair assistant. I can tell you about the chair, help you move safely, and chat."),
 (["تقدر تعمل ايه", "بتعمل ايه", "what can you do", "how can you help"],
  "أقدر أقولك بيانات الكرسي التجريبية، وأراجع أوامر الحركة وأتحقق من شروط الأمان، وأتكلم معاكي. مفيش تحريك فعلي للكرسي في النسخة دي.",
  "I can tell you simulated chair data, check movement commands against safety rules, and chat. This version does not physically move the wheelchair."),
 (["عامل ايه", "عامله ايه", "ازيك", "اخبارك", "how are you", "how are you doing"],
  "الحمد لله تمام. وانتي عاملة إيه؟", "I'm doing well, thank you. How are you today?"),
 (["صباح الخير", "good morning"], "صباح النور! نهارك سعيد.", "Good morning! I hope you have a lovely day."),
 (["مساء الخير", "good evening"], "مساء النور! يسعدني أكلمك.", "Good evening! Nice to talk with you."),
 (["اهلا", "مرحبا", "هاي", "hello", "hi", "hey"], "أهلاً بيك! أقدر أساعدك بإيه؟", "Hello! How can I help you?"),
 (["زهقان", "زهقانه", "ملل", "bored"],
  "معلش، تحبي نتكلم شوية؟ قوليلي عن يومك.", "I'm sorry you're bored. Would you like to tell me about your day?"),
 (["وحيد", "وحيده", "lonely"],
  "أنا معاكي، ومش لوحدك. تحبي نتكلم؟", "I'm here with you, you're not alone. Would you like to talk?"),
 (["حزين", "حزينه", "تعبان", "تعبانه", "sad", "tired"],
  "ألف سلامة عليكي. لو محتاجة حد من أهلك، قوليلي أساعدك.", "I'm sorry you feel that way. If you need family or a doctor, let me know."),
 (["ساعدني", "محتاج مساعده", "محتاجه مساعده", "help me", "i need help"],
  "أنا معاكي. قوليلي محتاجة إيه؟ ولو الموضوع عاجل كلّمي حد من أهلك أو اطلبي الإسعاف.",
  "I'm here. What do you need? If it's urgent, please call family or emergency services."),
]

def smalltalk(text):
    t = normalize(text)
    ar = any("\u0600" <= c <= "\u06FF" for c in text)
    for words, r_ar, r_en in RULES:
        if _has(t, words):
            return r_ar if ar else r_en
    return None

_BAD = re.compile(r"\d|تحركت|هتحرك|اتحرك|moved|will move|battery|بطاريه|بطارية|درجة|temperature|doctor says|diagnos", re.I)

def guard(reply, ar):
    if not reply or _BAD.search(reply):
        return ("مش متأكد من ده. تحبي نتكلم في حاجة تانية؟" if ar else
                "I'm not sure about that. Would you like to talk about something else?")
    return reply
