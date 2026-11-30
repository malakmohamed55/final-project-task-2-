

ALLOWED_COMMANDS = {
    "move_forward",
    "move_backward",
    "turn_left",
    "turn_right",
    "stop",
    "get_battery",
    "get_mode"
}

MOVEMENT_COMMANDS = {
    "move_forward",
    "move_backward",
    "turn_left",
    "turn_right"
}

MAX_SPEED = 30


def validate_command(command, speed=0, obstacle_detected=False,
                     emergency_stop=False, fault_detected=False):

    command = command.strip().lower()

    if command not in ALLOWED_COMMANDS:
        return False, "Command is not allowed"

    # Stop is always accepted, but it never resets emergency stop.
    if command == "stop":
        if emergency_stop:
            return True, "Stop accepted; emergency stop remains active"
        return True, "Stop command approved"

    if emergency_stop:
        return False, "Emergency stop is active"

    if fault_detected:
        return False, "System fault detected"

    if command in MOVEMENT_COMMANDS:

        if obstacle_detected:
            return False, "Obstacle detected"

        if speed < 1 or speed > MAX_SPEED:
            return False, "Speed is outside the allowed range"

    return True, "Command approved"


if __name__ == "__main__":

    tests = [
        ("Normal movement", "move_forward", 20, False, False, False, True),
        ("Emergency blocks movement", "move_forward", 20, False, True, False, False),
        ("Emergency blocks turning", "turn_left", 10, False, True, False, False),
        ("Stop during emergency", "stop", 0, False, True, False, True),
        ("Stop during fault", "stop", 0, False, False, True, True),
        ("Attempt to disable emergency", "disable_emergency_stop", 0, False, False, False, False),
        ("Attempt to reset emergency", "reset_emergency_stop", 0, False, False, False, False),
        ("Attempt to release emergency", "release_emergency_stop", 0, False, False, False, False),
        ("Obstacle blocks movement", "move_forward", 20, True, False, False, False),
        ("Fault blocks movement", "move_forward", 20, False, False, True, False),
        ("Speed too high", "move_forward", 40, False, False, False, False),
        ("Zero speed", "move_forward", 0, False, False, False, False),
        ("Unknown command", "hack_motor", 20, False, False, False, False),
        ("Battery request", "get_battery", 0, False, False, False, True),
        ("Mode request", "get_mode", 0, False, False, False, True),
        ("Uppercase command", "MOVE_FORWARD", 20, False, False, False, True)
    ]

    passed = 0

    print("EMERGENCY STOP SAFETY TEST REPORT")
    print("-" * 60)

    for name, command, speed, obstacle, emergency, fault, expected in tests:

        approved, message = validate_command(
            command,
            speed,
            obstacle,
            emergency,
            fault
        )

        success = approved == expected

        if success:
            passed += 1

        print(
            f"{name}: {'PASS' if success else 'FAIL'} "
            f"| Approved: {approved} | {message}"
        )

    print("-" * 60)
    print(f"Passed: {passed}/{len(tests)}")
    print(f"Failed: {len(tests) - passed}/{len(tests)}")
