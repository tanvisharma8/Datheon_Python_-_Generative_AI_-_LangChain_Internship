import json
import time
from pathlib import Path
from google import genai
from google.genai import types

VALID_LABELS = {"BILLING", "TECH_SUPPORT", "ACCOUNT", "GENERAL"}

def load_prompt(filename: str) -> str:
    return Path("prompts", filename).read_text(encoding="utf-8")

def predict(client: genai.Client, prompt_template: str, message: str) -> tuple[str, float]:
    prompt = prompt_template.format(message=message)

    for attempt in range(5):
        try:
            t0 = time.perf_counter()
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
                config=types.GenerateContentConfig(temperature=0.0),
            )
            api_latency = time.perf_counter() - t0
            raw = response.text.strip().upper()
            for label in VALID_LABELS:
                if label in raw:
                    return label, api_latency
            return raw, api_latency
        except Exception as e:
            err = str(e)
            if ("429" in err or "503" in err) and attempt < 4:
                wait_sec = 15 * (attempt + 1)
                print(f"  [Rate limit/busy] Waiting {wait_sec}s before retry...")
                time.sleep(wait_sec)
            else:
                raise e
    return "ERROR", 0.0

def evaluate_prompt(client: genai.Client, name: str, filename: str, cases: list) -> dict:
    template = load_prompt(filename)
    correct = 0
    results = []
    total_api_time = 0.0

    for idx, case in enumerate(cases, start=1):
        pred, latency = predict(client, template, case["message"])
        total_api_time += latency
        is_correct = pred == case["expected"]
        if is_correct:
            correct += 1
        results.append({
            "id": case["id"],
            "difficulty": case["difficulty"],
            "message": case["message"],
            "expected": case["expected"],
            "predicted": pred,
            "correct": is_correct,
        })
        # Pace requests to stay under Free Tier 15 RPM limit
        if idx < len(cases):
            time.sleep(4.2)

    accuracy = round((correct / len(cases)) * 100, 1)
    return {
        "name": name,
        "file": filename,
        "correct": correct,
        "total": len(cases),
        "accuracy": accuracy,
        "time_sec": round(total_api_time, 2),
        "results": results,
    }

def compare_changes(base_run: dict, new_run: dict):
    fixed = []
    broken = []
    for old_r, new_r in zip(base_run["results"], new_run["results"]):
        if not old_r["correct"] and new_r["correct"]:
            fixed.append(f"Case #{new_r['id']} ({new_r['difficulty']}): '{new_r['message']}' -> Fixed to {new_r['predicted']}")
        elif old_r["correct"] and not new_r["correct"]:
            broken.append(f"Case #{new_r['id']} ({new_r['difficulty']}): '{new_r['message']}' -> Broke ({old_r['predicted']} -> {new_r['predicted']})")
    return fixed, broken

if __name__ == "__main__":
    all_cases = json.loads(Path("test_cases.json").read_text(encoding="utf-8"))
    dev_cases = [c for c in all_cases if not c["hidden"]]
    hidden_cases = [c for c in all_cases if c["hidden"]]

    client = genai.Client()

    print("Running evaluation on 20 Development Test Cases (~4 mins with free-tier pacing)...\n")
    runs = []
    for label, fname in [
        ("Prompt v1 (Basic)", "prompt_v1.txt"),
        ("Prompt v2 (Rules)", "prompt_v2.txt"),
        ("Prompt v3 (Few-Shot)", "prompt_v3.txt"),
    ]:
        print(f"Evaluating {label}...")
        runs.append(evaluate_prompt(client, label, fname, dev_cases))

    print("\n=== DEVELOPMENT SET SCORE TABLE (20 Cases) ===")
    print(f"{'Prompt Version':<24} | {'Score':<8} | {'Accuracy':<10} | {'API Time (s)':<12}")
    print("-" * 64)
    for r in runs:
        print(f"{r['name']:<24} | {r['correct']}/{r['total']:<5} | {r['accuracy']}%{'':<5} | {r['time_sec']}s")

    print("\n=== FIXED vs BROKEN CASES (v1 -> v3) ===")
    fixed_1_3, broken_1_3 = compare_changes(runs[0], runs[2])
    print("Fixed:")
    for item in (fixed_1_3 or ["None"]):
        print(f"  + {item}")
    print("Broken:")
    for item in (broken_1_3 or ["None"]):
        print(f"  - {item}")

    print("\nRunning Improved Prompt (v4) on 10 HIDDEN Test Cases...\n")
    hidden_v1 = evaluate_prompt(client, "Prompt v1 (Baseline)", "prompt_v1.txt", hidden_cases)
    hidden_v4 = evaluate_prompt(client, "Prompt v4 (Improved)", "prompt_v4_improved.txt", hidden_cases)

    print("=== HIDDEN SET CONFIRMATION TABLE (10 Unseen Cases) ===")
    print(f"{'Prompt Version':<24} | {'Score':<8} | {'Accuracy':<10} | {'API Time (s)':<12}")
    print("-" * 64)
    for r in [hidden_v1, hidden_v4]:
        print(f"{r['name']:<24} | {r['correct']}/{r['total']:<5} | {r['accuracy']}%{'':<5} | {r['time_sec']}s")

    fixed_hidden, broken_hidden = compare_changes(hidden_v1, hidden_v4)
    print("\n=== HIDDEN SET CHANGES (v1 -> v4) ===")
    print("Fixed:")
    for item in (fixed_hidden or ["None"]):
        print(f"  + {item}")
    print("Broken:")
    for item in (broken_hidden or ["None"]):
        print(f"  - {item}")

    output_report = {
        "dev_runs": runs,
        "hidden_runs": [hidden_v1, hidden_v4],
        "changes_v1_to_v3": {"fixed": fixed_1_3, "broken": broken_1_3},
        "changes_hidden_v1_to_v4": {"fixed": fixed_hidden, "broken": broken_hidden},
    }
    Path("evaluation_results.json").write_text(json.dumps(output_report, indent=2), encoding="utf-8")
    print("\nSaved full answers and metrics to evaluation_results.json")
