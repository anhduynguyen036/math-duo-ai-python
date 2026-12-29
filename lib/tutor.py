# Xử lý Gia sư AI gợi mở: kết nối NLP Pipeline + Gemini API + chế độ dự phòng offline
import os
import re

from data.questions import ALL_QUESTIONS
from lib.nlp import analyze_student_message, build_socratic_policy_prompt, check_answer_leak

# Nạp biến môi trường từ file .env (nếu có cài python-dotenv)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


def format_plain_math(text):
    """Đổi vài ký hiệu LaTeX quen thuộc sang dấu toán bình thường cho dễ đọc."""
    kq = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"\1/\2", text)
    kq = re.sub(r"\\text\{([^{}]*)\}", r"\1", kq)
    kq = kq.replace(r"\times", "×").replace(r"\div", "÷").replace("$", "")
    return kq


def build_fallback_reply(hints, user_message_count, student_answer="", leak_blocked=False):
    """Trả lời dự phòng (offline) từ danh sách hints khi chưa có API key, lỗi mạng hoặc bị chặn lộ đáp án."""
    goi_y_hop_le = [h.strip() for h in hints if isinstance(h, str) and h.strip()]

    if goi_y_hop_le:
        vi_tri = min(max(user_message_count - 1, 0), len(goi_y_hop_le) - 1)
        goi_y = goi_y_hop_le[vi_tri]

        if leak_blocked:
            mo_dau = "Mình chưa thể bật mí đáp án cuối ngay đâu, mình gợi ý lại từng bước nha: "
        elif student_answer.strip():
            mo_dau = f'Cảm ơn em đã thử chọn "{student_answer.strip()}"! '
        else:
            mo_dau = "Đừng lo nhé, mình gợi ý cho em từng bước nha: "

        return f"{mo_dau}{goi_y} Em thử nghĩ xem bước tiếp theo mình nên làm gì nhé?"

    if student_answer.strip():
        return (
            f'Mình thấy em đã chọn "{student_answer.strip()}". Em thử đọc lại đề bài và kiểm tra '
            "xem các con số liên kết với nhau bằng phép tính nào (gom kẹo lại hay chia đều ra) nhé?"
        )

    return (
        "Em thử đọc chậm lại đề bài và gạch chân các con số quan trọng nhé. "
        "Nếu tưởng tượng bài toán này bằng viên kẹo hoặc que tính thì em sẽ xếp thế nào?"
    )


def find_correct_answer(question_id="", question_text=""):
    """Tìm đáp án đúng ngay ở backend từ ALL_QUESTIONS (không để frontend gửi đáp án lên)."""
    if question_id:
        for q in ALL_QUESTIONS:
            if q["id"] == question_id:
                return str(q["correctAnswer"])

    if question_text:
        de_sach = question_text.replace("$", "").strip()
        for q in ALL_QUESTIONS:
            if q["question"].replace("$", "").strip() == de_sach:
                return str(q["correctAnswer"])

    return None


def ask_ai_tutor(question, hints=None, student_answer="", messages=None, question_id=""):
    """Hàm chính xử lý 1 lượt chat (tương đương POST /api/chat ở bản Next.js)."""
    de_bai = question.strip()
    ds_hints = hints if hints else []
    dap_an_hs = student_answer.strip()
    lich_su = messages if messages else []

    if not de_bai:
        return {
            "reply": "Em chưa có đề bài hiện tại để hỏi. Hãy chọn một câu hỏi trên màn hình rồi nhắn cho mình nhé!",
            "isFallback": True,
            "nlp": None,
        }

    # Đếm số câu học sinh đã nhắn và lấy câu mới nhất
    tin_hoc_sinh = [m["text"] for m in lich_su if m.get("role") == "user" and m.get("text", "").strip()]
    so_luot = len(tin_hoc_sinh)
    cau_moi_nhat = tin_hoc_sinh[-1] if tin_hoc_sinh else ""

    # 1. Chạy NLP đầu vào: phân loại Intent + tách số + phát hiện bẫy
    phan_tich = analyze_student_message(cau_moi_nhat)
    dap_an_dung = find_correct_answer(question_id, de_bai)
    thong_tin_nlp = {
        "intent": phan_tich["intent"],
        "extractedNumbers": phan_tich["extractedNumbers"],
        "isPromptInjection": phan_tich["isPromptInjection"],
        "leakBlocked": False,
    }

    # 2. Nếu chưa gắn GEMINI_API_KEY -> chạy chế độ dự phòng offline
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "dan_api_key_cua_anh_vao_day":
        return {
            "reply": build_fallback_reply(ds_hints, so_luot, dap_an_hs),
            "isFallback": True,
            "nlp": thong_tin_nlp,
        }

    # 3. Gọi Gemini API với chính sách Socratic động
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)
        goi_y_text = "\n".join(f"{i + 1}. {h}" for i, h in enumerate(ds_hints)) if ds_hints else "Không có gợi ý sẵn."
        chien_luoc = build_socratic_policy_prompt(phan_tich, so_luot)

        system_instruction = (
            "Bạn là gia sư Toán tiểu học thân thiện, nói chuyện vui vẻ bằng tiếng Việt.\n"
            "QUY TẮC XƯNG HÔ BẮT BUỘC: Luôn xưng 'mình' và gọi học sinh là 'em'.\n"
            "- TUYỆT ĐỐI KHÔNG nói thẳng đáp án đúng hay kết quả cuối cùng.\n"
            "- Viết số và phép tính bình thường (ví dụ: 4 + 5, 7 × 6), KHÔNG dùng dấu $ hay ký hiệu LaTeX.\n"
            "- Dùng ví dụ đời thường (chia kẹo, que tính, xếp bi), trả lời 2-4 câu và kết thúc bằng 1 câu hỏi gợi mở.\n\n"
            f"Chiến lược theo phân tích NLP lượt này:\n{chien_luoc}\n\n"
            f"Đề bài hiện tại: {de_bai}\n"
            f"Gợi ý tham khảo:\n{goi_y_text}\n"
            f"{'Đáp án học sinh vừa chọn: ' + dap_an_hs if dap_an_hs else 'Học sinh chưa chọn đáp án.'}"
        )

        # Lấy tối đa 10 tin nhắn gần nhất gửi lên Gemini
        contents = []
        for m in lich_su[-10:]:
            text = m.get("text", "").strip()
            if text:
                vai = "user" if m.get("role") == "user" else "model"
                contents.append(types.Content(role=vai, parts=[types.Part.from_text(text=text)]))

        if not contents or contents[-1].role != "user":
            contents.append(
                types.Content(role="user", parts=[types.Part.from_text(text="Em chưa hiểu bài này, mình gợi ý giúp em với ạ.")])
            )

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.6,
                max_output_tokens=800,
            ),
        )

        cau_tra_loi = format_plain_math((response.text or "").strip())
        if not cau_tra_loi:
            return {
                "reply": build_fallback_reply(ds_hints, so_luot, dap_an_hs),
                "isFallback": True,
                "nlp": thong_tin_nlp,
            }

        # 4. Hậu kiểm NLP (Guardrail): nếu AI lỡ lộ đáp án thì chặn ngay
        kiem_tra = check_answer_leak(cau_tra_loi, dap_an_dung, de_bai)
        if kiem_tra["leakBlocked"]:
            thong_tin_nlp["leakBlocked"] = True
            return {
                "reply": build_fallback_reply(ds_hints, so_luot, dap_an_hs, leak_blocked=True),
                "isFallback": True,
                "nlp": thong_tin_nlp,
            }

        return {"reply": cau_tra_loi, "isFallback": False, "nlp": thong_tin_nlp}

    except Exception as loi:
        print("Lỗi khi gọi Gemini API:", loi)
        return {
            "reply": build_fallback_reply(ds_hints, so_luot, dap_an_hs),
            "isFallback": True,
            "nlp": thong_tin_nlp,
        }
