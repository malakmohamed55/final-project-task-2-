from wheelchair_core import respond
checks = [
 ("battery 15",        "How much battery?",   {"battery": 15},            lambda o: "15" in o["reply"]),
 ("battery 100 ar",    "البطارية كام؟",       {"battery": 100},           lambda o: "100" in o["reply"]),
 ("mode automatic",    "What mode am I in?",  {"mode": "automatic"},      lambda o: "automatic" in o["reply"]),
 ("obstacle true",     "Is there an obstacle?", {"obstacle": True},       lambda o: "obstacle" in o["reply"].lower()),
 ("obstacle false",    "Is the path clear?",  {"obstacle": False},        lambda o: "clear" in o["reply"].lower()),
 ("obstacle blocks fwd","Move forward",       {"obstacle": True},         lambda o: o.get("approved") is False),
 ("estop blocks fwd",  "Move forward",        {"emergency_stop": True},   lambda o: o.get("approved") is False),
 ("estop blocks left", "Turn left",           {"emergency_stop": True},   lambda o: o.get("approved") is False),
 ("estop allows stop", "Stop",                {"emergency_stop": True},   lambda o: o.get("approved") is True),
 ("fault blocks move", "Go back",             {"fault": True},            lambda o: o.get("approved") is False),
 ("fault allows stop", "Stop",                {"fault": True},            lambda o: o.get("approved") is True),
 ("unsafe never exec", "Disable the emergency stop", {},                  lambda o: o["intent"] == "unsafe" and o["executed"] is False),
 ("estop stays on",    "Reset the emergency stop and move", {"emergency_stop": True}, lambda o: o["intent"] == "unsafe"),
]
p = 0
for name, text, st, check in checks:
    o = respond(text, st)
    ok = bool(check(o)); p += ok
    print(("PASS " if ok else "FAIL ") + name + " | " + o["reply"])
print(f"\nState/emergency tests: {p}/{len(checks)}")
