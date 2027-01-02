# Save and load student practice history using a local JSON file
import json
import random
import time
from pathlib import Path

from data.questions import MATH_TOPICS

# Default storage path: data/progress.json
DEFAULT_STORAGE_PATH = Path(__file__).resolve().parent.parent / "data" / "progress.json"


def get_progress(storage_path=DEFAULT_STORAGE_PATH):
    """Read all saved practice attempts."""
    if not storage_path.exists():
        return []
    try:
        content = storage_path.read_text(encoding="utf-8")
        data = json.loads(content)
        return data if isinstance(data, list) else []
    except Exception:
        return []


def save_records_file(records, storage_path):
    storage_path.parent.mkdir(parents=True, exist_ok=True)
    storage_path.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")


def save_attempt(question_id, topic, is_correct, storage_path=DEFAULT_STORAGE_PATH):
    """Prepend a new practice attempt to the history list."""
    existing = get_progress(storage_path)
    now_ms = int(time.time() * 1000)
    rand_code = random.randint(10000, 99999)

    new_record = {
        "id": f"{now_ms}-{rand_code}",
        "questionId": question_id,
        "topic": topic,
        "isCorrect": bool(is_correct),
        "timestamp": now_ms,
    }

    updated = [new_record] + existing
    save_records_file(updated, storage_path)
    return updated


def clear_progress(storage_path=DEFAULT_STORAGE_PATH):
    """Delete all saved practice history."""
    if storage_path.exists():
        storage_path.unlink()


def seed_demo_progress(storage_path=DEFAULT_STORAGE_PATH):
    """Load 6 sample attempts to quickly preview the Dashboard."""
    now_ms = int(time.time() * 1000)
    one_hour = 3_600_000
    demo_records = [
        {"id": "demo-1", "questionId": "add-01", "topic": "addition", "isCorrect": True, "timestamp": now_ms - one_hour * 5},
        {"id": "demo-2", "questionId": "add-02", "topic": "addition", "isCorrect": True, "timestamp": now_ms - one_hour * 4},
        {"id": "demo-3", "questionId": "sub-01", "topic": "subtraction", "isCorrect": False, "timestamp": now_ms - one_hour * 3},
        {"id": "demo-4", "questionId": "mul-01", "topic": "multiplication", "isCorrect": True, "timestamp": now_ms - one_hour * 2},
        {"id": "demo-5", "questionId": "div-01", "topic": "division", "isCorrect": False, "timestamp": now_ms - one_hour},
        {"id": "demo-6", "questionId": "wp-01", "topic": "word_problem", "isCorrect": True, "timestamp": now_ms - one_hour // 2},
    ]
    save_records_file(demo_records, storage_path)
    return demo_records


def get_topic_stats(records):
    """Calculate total attempts, correct count, and accuracy % for each of the 5 math skills."""
    results = []
    for topic_info in MATH_TOPICS:
        total = 0
        correct = 0
        for r in records:
            if r.get("topic") == topic_info["id"]:
                total += 1
                if r.get("isCorrect"):
                    correct += 1

        accuracy = 0 if total == 0 else round((correct / total) * 100)
        results.append({
            "topic": topic_info["id"],
            "name": topic_info["name"],
            "total": total,
            "correct": correct,
            "accuracy": accuracy,
        })
    return results
