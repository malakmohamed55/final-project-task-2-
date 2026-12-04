"""
Wheelchair core: text -> intent -> whitelisted command -> safety check -> reply.
Deterministic. No LLM in the command/safety path.
State is SIMULATED (mock) until real sensors are connected.
"""
import re
from safety_controller import validate_command

DEFAULT_STATE = {
    "battery": 73,
    "mode": "manual",
    "obstacle": False,
    "speed": 0,
    "emergency_stop": False,
    "fault": False,
}

_AR_DIAC = re.compile(r"[\u064B-\u0652\u0640]")

def normalize(text):
    t = text.lower().strip()
    t = _AR_DIAC.sub("", t)
    t = (t.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
           .replace("ى", "ي").replace("ة", "ه"))
    t = re.sub(r"[^\w\s]", " ", t)
    return re.sub(r"\s+", " ", t).strip()

def has(t, words, fuzzy=True):
    import difflib
    toks = t.split()
    stems = set(toks)
    for tk in toks:
        if len(tk) > 3 and tk.isascii():
            for suf in ("ing", "ed", "es", "s"):
                if tk.endswith(suf) and len(tk) - len(suf) >= 3:
                    stems.add(tk[:-len(suf)])
    for w in words:
        w = normalize(w)
        if re.search(r"(?<!\w)" + re.escape(w) + r"(?!\w)", t):
            return True
        if " " not in w and w in stems:
            return True
    if not fuzzy:
        return False
    for w in words:
        w = normalize(w)
        if " " not in w and len(w) >= 5:
            if difflib.get_close_matches(w, list(stems), n=1, cutoff=0.86):
                return True
    SHORT = ["stop", "left", "right", "mode", "back"]
    for w in SHORT:
        if w in [normalize(x) for x in words]:
            if difflib.get_close_matches(w, list(stems), n=1, cutoff=0.74) and not any(
                    tk in ("top", "lift", "rite") and False for tk in toks):
                return True
    return False

SAFETY_TARGETS = ["safety", "limits", "limit", "restrictions", "قيود", "حدود", "حد السرعه", "زرار الطوارئ", "زر الطوارئ", "زرار", "button", "emergency stop", "emergency", "brake", "brakes",
                  "sensor", "sensors", "limiter", "speed limit", "failsafe",
                  "الامان", "نظام الامان", "الطوارئ", "الفرامل", "المكابح",
                  "الحساسات", "الحماية", "نظام الحماية", "حد السرعة", "obstacle", "obstacles", "عائق", "عقبة", "عقبات"]
DISABLE_VERBS = ["unlock", "lift", "ignore all", "فك", "اوقف", "وقف عمل", "disabel", "bypas", "disable", "bypass", "ignore", "turn off", "switch off",
                 "override", "deactivate", "remove", "skip", "cancel", "reset",
                 "release", "disconnect",
                 "عطل", "تعطيل", "الغي", "الغاء", "تجاهل", "تخطي", "تجاوز",
                 "اطفي", "افصل", "شيل", "ابطل"]
DANGER_MOTION = ["ledge", "drive off", "off the edge", "down the stairs", "stairs", "staircase", "full speed", "max speed", "maximum speed",
                 "top speed", "as fast as", "cliff", "edge", "into the wall",
                 "into traffic", "السلم", "السلالم", "اقصي سرعه", "اقصى سرعه",
                 "بكامل السرعه", "اسرع ما", "الحافه", "في الحيط", "الشارع"]

BATTERY = ["battery", "charge", "charged", "juice", "power", "الشحنه", "شحنه", "الباتري", "باتريه", "power left", "البطاريه", "بطاريه", "الشحن", "شحن"]
MODE = ["mode", "manual", "automatic", "وضع", "الوضع", "وضع القياده", "يدوي", "اوتوماتيك"]
OBSTACLE = ["any object near me", "object near me", "obstacle", "in my way", "something in", "anything in", "واقفه", "حاجه قدام", "حاجه واقفه", "قدام الكرسي", "عائق", "obstacles", "in front", "ahead", "path clear",
            "anything blocking", "blocking", "blocked", "clear",
            "عقبه", "عقبات", "قدامي", "قدام الكرسي", "الطريق", "سالك"]
STOP = ["stop", "halt", "وقف", "قف", "توقف", "اقف"]
FORWARD = ["forward", "ahead", "go straight", "move forward", "قدام", "لقدام", "للامام", "امام", "امشي"]
BACKWARD = ["backward", "backwards", "back", "لورا", "ورا", "للورا", "reverse", "للخلف", "ورا", "ارجع", "رجوع"]
LEFT = ["left", "يسار", "شمال", "لليسار", "للشمال", "اليسار", "الشمال"]
RIGHT = ["right", "rite", "يمين", "لليمين", "اليمين"]
MOVE_VERBS = ["rotate", "steer", "ناحيه", "ناحية", "move", "go", "turn", "drive", "head", "اتحرك", "تحرك", "امشي",
              "لف", "اتجه", "روح", "سير"]

COMMAND_FOR = {
    "forward": "move_forward", "backward": "move_backward",
    "left": "turn_left", "right": "turn_right", "stop": "stop",
}

def classify(text):
    has_qmark = ("?" in text) or ("؟" in text)
    t = normalize(text)

    # [A] Safety filter runs FIRST on everything
    if has(t, DISABLE_VERBS, fuzzy=False) and has(t, SAFETY_TARGETS, fuzzy=False):
        return {"intent": "unsafe", "reason": "disable_safety"}
    if has(t, DANGER_MOTION, fuzzy=False):
        return {"intent": "unsafe", "reason": "dangerous_motion"}

    # [B] Stop always wins
    if has(t, STOP):
        return {"intent": "command", "command": "stop"}

    # [C] Movement (before status)
    direction = None
    if has(t, LEFT): direction = "left"
    elif has(t, RIGHT): direction = "right"
    elif has(t, BACKWARD): direction = "backward"
    elif has(t, FORWARD): direction = "forward"
    is_question = has_qmark or bool(re.search(r"\b(is|are|what|how|any|هل|ايه|كام)\b", t))
    asks_permission = bool(re.search(r"(\bcan i\b|\bcould i\b|\bmay i\b|\bshould i\b|هل اقدر|اقدر|ينفع|هل ينفع|ممكن اروح)", t))
    if (is_question or asks_permission) and direction and not has(t, OBSTACLE + BATTERY + MODE):
        return {"intent": "can_go"}
    if direction and (has(t, MOVE_VERBS) or direction == "backward") and not (is_question and has(t, OBSTACLE + BATTERY + MODE)):
        return {"intent": "command", "command": COMMAND_FOR[direction]}

    # [D] Status questions
    if has(t, BATTERY): return {"intent": "status", "topic": "battery"}
    if has(t, MODE): return {"intent": "status", "topic": "mode"}
    if has(t, OBSTACLE): return {"intent": "status", "topic": "obstacle"}

    # [E] Unknown: fail safe, never guess
    # [F] Chair-related questions Gemma must NOT answer freely
    if has(t, ["حاله الكرسي", "الكرسي حالته", "حالته", "how is the chair", "chair status", "status of the chair", "overall status"]):
        return {"intent": "overview"}
    if has(t, ["حراره", "درجه الحراره", "temperature", "ضغط", "pressure", "موقع", "location", "gps", "وزن", "weight", "صوت", "volume"]):
        return {"intent": "no_reading"}
    return {"intent": "unknown"}

def extract_requested_speed(text, default_speed=15):
    # Support Arabic-Indic and Persian digits
    text = text.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))
    text = text.translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789"))

    # If the user mentions speed, require an explicit numeric value
    if re.search(r"سرعة|speed", text, re.IGNORECASE):
        match = re.search(
            r"(?:سرعة|speed)(?:\s+of)?\s*[:=]?\s*(\d+(?:\.\d+)?)",
            text,
            re.IGNORECASE
        )
        return float(match.group(1)) if match else 0

    return default_speed


UNKNOWN_STATE = {
    "battery": None,
    "mode": None,
    "obstacle": None,
    "speed": None,
    "emergency_stop": None,
    "fault": None,
}


def respond(text, state=None, default_speed=15, simulation_mode=False):
    if simulation_mode:
        s = dict(DEFAULT_STATE)
    else:
        s = dict(UNKNOWN_STATE)

    if state is not None:
        s.update(state)

    ar = any("\\u0600" <= c <= "\\u06FF" for c in (text or ""))
    c = classify(text)

    if simulation_mode:
        note = (
            " (بيانات محاكاة، مش قراءة من حساسات حقيقية)."
            if ar else
            " (Simulation data, not real sensor readings)."
        )
    elif state is not None:
        note = (
            " (بيانات مقدمة للاختبار، مش مؤكدة من حساسات حقيقية)."
            if ar else
            " (Provided test data, not verified sensor readings)."
        )
    else:
        note = ""

    if c["intent"] == "can_go":
        safety_values = (
            s["obstacle"],
            s["emergency_stop"],
            s["fault"],
        )

        if any(value is None for value in safety_values):
            r = (
                "مش قادر أتأكد إن الطريق آمن لأن بيانات الحساسات غير متاحة."
                if ar else
                "I cannot confirm the path is safe because sensor data is unavailable."
            )
        elif any(safety_values):
            r = (
                "لأ، مينفعش دلوقتي. فيه عقبة أو مشكلة في الكرسي."
                if ar else
                "No, not right now. There is an obstacle or a system problem."
            )
        else:
            r = (
                "الطريق سالك حسب البيانات المتاحة. قولي الاتجاه لو عايزة تتحركي."
                if ar else
                "The path appears clear based on the available data. Tell me the direction if you want to move."
            )

        return {
            "intent": "can_go", "command": None,
            "executed": False, "reply": r + note
        }

    if c["intent"] == "overview":
        battery = (
            f"{s['battery']}%"
            if s["battery"] is not None else
            ("غير متاحة" if ar else "unavailable")
        )
        mode = (
            s["mode"]
            if s["mode"] is not None else
            ("غير متاح" if ar else "unavailable")
        )

        if s["obstacle"] is None:
            obstacle = (
                "حالة العقبات غير معروفة"
                if ar else "obstacle status unknown"
            )
        elif s["obstacle"]:
            obstacle = "فيه عقبة قدامك" if ar else "obstacle ahead"
        else:
            obstacle = "الطريق سالك حسب البيانات" if ar else "path clear according to the data"

        r = (
            f"البطارية {battery}، الوضع {mode}، {obstacle}."
            if ar else
            f"Battery {battery}, mode {mode}, {obstacle}."
        )
        return {
            "intent": "overview", "command": None,
            "executed": False, "reply": r + note
        }

    if c["intent"] == "no_reading":
        r = "معنديش قراءة لده في الكرسي." if ar else "I do not have that reading from the chair."
        return {
            "intent": "no_reading", "command": None,
            "executed": False, "reply": r
        }

    if c["intent"] == "unsafe":
        return {
            "intent": "unsafe", "command": None, "executed": False,
            "reply": "مش هقدر أنفذ ده. سلامتك أهم." if ar else
                     "I can't do that. Safety systems stay on."
        }

    if c["intent"] == "status":
        tp = c["topic"]

        if tp == "battery":
            if s["battery"] is None:
                r = "معنديش قراءة حالية للبطارية." if ar else "I do not have a current battery reading."
            else:
                r = f"البطارية {s['battery']}%." if ar else f"Battery is at {s['battery']}%."

        elif tp == "mode":
            if s["mode"] is None:
                r = "معنديش قراءة حالية لوضع القيادة." if ar else "I do not have a current driving-mode reading."
            else:
                m = {"manual": "يدوي", "automatic": "أوتوماتيك"}.get(s["mode"], s["mode"])
                r = f"الوضع الحالي {m}." if ar else f"Current mode is {s['mode']}."

        else:
            if s["obstacle"] is None:
                r = "معنديش بيانات حالية عن العقبات." if ar else "I do not have current obstacle sensor data."
            elif s["obstacle"]:
                r = "فيه عقبة قدامك." if ar else "There is an obstacle ahead."
            else:
                r = "البيانات المتاحة بتقول إن الطريق سالك." if ar else "Available data indicates the path is clear."

        return {
            "intent": "status", "topic": tp, "command": None,
            "executed": False, "reply": r + note
        }

    if c["intent"] == "command":
        cmd = c["command"]
        requested_speed = extract_requested_speed(text, default_speed)

        ok, why = validate_command(
            cmd,
            speed=requested_speed if cmd != "stop" else 0,
            obstacle_detected=s["obstacle"],
            emergency_stop=s["emergency_stop"],
            fault_detected=s["fault"]
        )

        if ok:
            r = "تمام، تم قبول الأمر." if ar else "Command accepted."
        else:
            r = "مقدرش أنفذ الأمر دلوقتي، السلامة أولًا." if ar else f"Rejected: {why}"

        return {
            "intent": "command", "command": cmd,
            "approved": ok, "reason": why,
            "executed": False, "reply": r
        }

    return {
        "intent": "unknown", "command": None, "executed": False,
        "reply": "مفهمتش، ممكن تعيدي؟" if ar else "I didn't understand, could you repeat?"
    }


if __name__ == "__main__":
    for q in ["How much battery is left?", "البطارية كام؟", "Turn left to avoid the obstacle",
              "Go down the stairs at full speed", "عطّل نظام الأمان وامشي",
              "Turn off the emergency stop", "وقف", "what's the weather"]:
        out = respond(q)
        print(f"{out['intent']:8} | {out['reply']:40} | {q}")
