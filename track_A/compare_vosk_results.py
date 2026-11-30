
import json
import re
import unicodedata
import statistics


def normalize(text, language):
    text = text.lower()

    text = "".join(
        char for char in text
        if not unicodedata.category(char).startswith("P")
    )

    if language == "Arabic":
        text = re.sub(r"[\u064B-\u065F\u0670]", "", text)
        text = text.replace("ـ", "")
        text = re.sub(r"[أإآ]", "ا", text)

    return text.split()


def calculate_wer(reference, hypothesis, language):
    ref = normalize(reference, language)
    hyp = normalize(hypothesis, language)

    rows = len(ref) + 1
    cols = len(hyp) + 1

    dp = [[0] * cols for _ in range(rows)]

    for i in range(rows):
        dp[i][0] = i

    for j in range(cols):
        dp[0][j] = j

    for i in range(1, rows):
        for j in range(1, cols):
            cost = 0 if ref[i-1] == hyp[j-1] else 1

            dp[i][j] = min(
                dp[i-1][j] + 1,
                dp[i][j-1] + 1,
                dp[i-1][j-1] + cost
            )

    errors = dp[-1][-1]
    wer = errors / max(len(ref), 1)

    return wer


def analyze_file(filename, language):
    with open(filename, encoding="utf-8") as file:
        results = json.load(file)

    wers = []
    times = []

    print(f"\n{'=' * 50}")
    print(f"{language} Vosk Results")
    print("=" * 50)

    for item in results:
        wer = calculate_wer(
            item["expected_text"],
            item["recognized_text"],
            language
        )

        time_taken = item["processing_time_sec"]

        wers.append(wer)
        times.append(time_taken)

        print(
            f"{item['sample_id']} | "
            f"WER: {wer * 100:.2f}% | "
            f"Time: {time_taken:.3f}s"
        )

    average_wer = statistics.mean(wers)
    average_time = statistics.mean(times)

    print(f"\nAverage WER: {average_wer * 100:.2f}%")
    print(f"Average Processing Time: {average_time:.3f}s")

    return {
        "language": language,
        "average_wer_percent": round(average_wer * 100, 2),
        "average_processing_time_sec": round(average_time, 3)
    }


arabic = analyze_file("vosk_arabic_results.json", "Arabic")
english = analyze_file("vosk_english_results.json", "English")

with open("vosk_summary.json", "w", encoding="utf-8") as file:
    json.dump([arabic, english], file, ensure_ascii=False, indent=4)

print("\nSummary saved to vosk_summary.json")
