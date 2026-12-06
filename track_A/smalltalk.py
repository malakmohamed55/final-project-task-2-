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


# ---- extra everyday talk (added) ----
import random as _random
import datetime as _dt

_EXT = [
 (["صداع", "ألم", "وجع", "بيوجعني", "دوخه", "دايخ", "دايخه", "headache", "pain", "hurts", "dizzy"],
  "ألف سلامة عليكي. لو الوجع شديد أو مستمر كلّمي حد من أهلك أو الدكتور، ولو الحالة طارئة اطلبي الإسعاف.",
  "I'm sorry you are in pain. If it is strong or does not go away, please tell family or a doctor, and call emergency services if it is urgent."),
 (["جعان", "جعانه", "hungry"],
  "لو جعانة قولي لحد من أهلك يحضّرلك أكل. تحبي نتكلم عن أكلة بتحبيها؟",
  "If you are hungry, please ask someone to prepare food. Would you like to talk about your favorite meal?"),
 (["عطشان", "عطشانه", "thirsty"],
  "اشربي مياه يا حبيبتي، ولو محتاجة حد يجيبلك قوليله.",
  "Please have some water, and ask someone to bring it if you need help."),
 (["نعسان", "نعسانه", "عايزه انام", "sleepy"],
  "ارتاحي يا حبيبتي، النوم مهم. تصبحي على خير.",
  "Please rest, sleep is important. Good night."),
 (["بحبك", "love you"],
  "ربنا يخليكي. أنا هنا علشانك.", "That is kind of you. I'm always here for you."),
 (["اسمك ايه", "اسمك", "what is your name"],
  "أنا مساعد الكرسي. تقدري تنادي عليا يا كرسي.", "I'm your wheelchair assistant. You can call me Wheelchair."),
 (["احفادي", "ولادي", "بنتي", "ابني", "اهلي", "grandchildren", "my family", "my kids"],
  "الأهل نعمة كبيرة. احكيلي عنهم، اسمهم إيه وبتحبي تعملي معاهم إيه؟",
  "Family is a blessing. Tell me about them. What do you like to do together?"),
 (["نكته", "نكت", "joke", "funny"], None, None),
]

_JOKES_AR = ["مرة واحد راح للدكتور قاله: مفيش حاجة تعبانه فيا غير إني بنسى. قاله الدكتور: من امتى؟ قاله: من امتى إيه؟",
             "واحد سأل صاحبه: الساعة كام؟ قاله: بدري. قاله: بدري على إيه؟ قاله: على إني أعرف."]
_JOKES_EN = ["Why did the scarecrow win an award? Because he was outstanding in his field.",
             "I told my plant a joke. It did not laugh, but it did seem to grow on me."]

def _ext_talk(text):
    t = normalize(text)
    ar = any("\u0600" <= c <= "\u06FF" for c in text)
    if _has(t, ["الساعه كام", "كام الساعه", "what time is it", "current time"]):
        n = _dt.datetime.now().strftime("%H:%M")
        return ("الساعة دلوقتي " + n + " حسب ساعة الجهاز.") if ar else ("It is " + n + " according to this device's clock.")
    if _has(t, ["النهارده ايه", "تاريخ النهارده", "what day is it", "today's date", "what is the date"]):
        d = _dt.datetime.now().strftime("%Y-%m-%d")
        return ("تاريخ النهارده " + d + " حسب ساعة الجهاز.") if ar else ("Today is " + d + " according to this device's clock.")
    for words, r_ar, r_en in _EXT:
        if _has(t, words):
            if r_ar is None:
                return _random.choice(_JOKES_AR) if ar else _random.choice(_JOKES_EN)
            return r_ar if ar else r_en
    return None

_orig_smalltalk = smalltalk

def smalltalk(text):
    r = _orig_smalltalk(text)
    if r:
        return r
    return _ext_talk(text)
