# Lưu và đọc lịch sử làm bài bằng file JSON (thay cho localStorage của trình duyệt)
import json
import random
import time
from pathlib import Path

from data.questions import MATH_TOPICS

# File mặc định lưu lịch sử: d:\math-duo-ai-python\data\progress.json
DEFAULT_STORAGE_PATH = Path(__file__).resolve().parent.parent / "data" / "progress.json"


def get_progress(storage_path=DEFAULT_STORAGE_PATH):
    """Đọc toàn bộ danh sách lượt làm bài đã lưu."""
    if not storage_path.exists():
        return []
    try:
        noi_dung = storage_path.read_text(encoding="utf-8")
        du_lieu = json.loads(noi_dung)
        return du_lieu if isinstance(du_lieu, list) else []
    except Exception:
        return []


def luu_file(records, storage_path):
    storage_path.parent.mkdir(parents=True, exist_ok=True)
    storage_path.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")


def save_attempt(question_id, topic, is_correct, storage_path=DEFAULT_STORAGE_PATH):
    """Lưu thêm 1 lượt làm bài mới lên đầu danh sách."""
    danh_sach_cu = get_progress(storage_path)
    now_ms = int(time.time() * 1000)
    ma_ngau_nhien = random.randint(10000, 99999)

    ban_ghi_moi = {
        "id": f"{now_ms}-{ma_ngau_nhien}",
        "questionId": question_id,
        "topic": topic,
        "isCorrect": bool(is_correct),
        "timestamp": now_ms,
    }

    danh_sach_moi = [ban_ghi_moi] + danh_sach_cu
    luu_file(danh_sach_moi, storage_path)
    return danh_sach_moi


def clear_progress(storage_path=DEFAULT_STORAGE_PATH):
    """Xóa sạch lịch sử làm bài."""
    if storage_path.exists():
        storage_path.unlink()


def seed_demo_progress(storage_path=DEFAULT_STORAGE_PATH):
    """Nạp 6 dòng dữ liệu mẫu để demo nhanh Dashboard."""
    now_ms = int(time.time() * 1000)
    mot_gio = 3_600_000
    du_lieu_mau = [
        {"id": "demo-1", "questionId": "add-01", "topic": "addition", "isCorrect": True, "timestamp": now_ms - mot_gio * 5},
        {"id": "demo-2", "questionId": "add-02", "topic": "addition", "isCorrect": True, "timestamp": now_ms - mot_gio * 4},
        {"id": "demo-3", "questionId": "sub-01", "topic": "subtraction", "isCorrect": False, "timestamp": now_ms - mot_gio * 3},
        {"id": "demo-4", "questionId": "mul-01", "topic": "multiplication", "isCorrect": True, "timestamp": now_ms - mot_gio * 2},
        {"id": "demo-5", "questionId": "div-01", "topic": "division", "isCorrect": False, "timestamp": now_ms - mot_gio},
        {"id": "demo-6", "questionId": "wp-01", "topic": "word_problem", "isCorrect": True, "timestamp": now_ms - mot_gio // 2},
    ]
    luu_file(du_lieu_mau, storage_path)
    return du_lieu_mau


def get_topic_stats(records):
    """Tính số câu đã làm, số câu đúng và % chính xác cho từng chủ đề trong 5 kỹ năng."""
    ket_qua = []
    for chu_de in MATH_TOPICS:
        tong = 0
        dung = 0
        for r in records:
            if r.get("topic") == chu_de["id"]:
                tong += 1
                if r.get("isCorrect"):
                    dung += 1

        ty_le = 0 if tong == 0 else round((dung / tong) * 100)
        ket_qua.append({
            "topic": chu_de["id"],
            "name": chu_de["name"],
            "total": tong,
            "correct": dung,
            "accuracy": ty_le,
        })
    return ket_qua
