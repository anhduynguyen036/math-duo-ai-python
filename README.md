# MathDuo AI — Nền tảng học Toán Tiểu học tích hợp AI

Ứng dụng web viết bằng **Python + Streamlit** giúp học sinh tiểu học (lớp 1–5) luyện tập 5 kỹ năng Toán (**Cộng, Trừ, Nhân, Chia, Toán lời văn**), tích hợp **Gia sư AI gợi mở tư duy (Socratic)** cùng **NLP Pipeline 5 bước** và **Dashboard quản lý tiến độ** cho phụ huynh, giáo viên.

## Tính năng nổi bật

- **Luyện tập phân cấp:** Ngân hàng **60 câu hỏi** (5 chủ đề × 12 câu), lọc nhanh theo **Khối lớp (1–5)** và **Mức độ (`Dễ / Vừa / Khó`)**, tô màu xanh/đỏ trực quan sau khi chọn đáp án và bắn bóng bay chúc mừng khi đạt `>= 90%`.
- **Gia sư AI Socratic (không lộ đáp án):** Hướng dẫn từng bước bằng ví dụ đời thường (chia kẹo, que tính, xếp bi), cố định xưng hô `mình – em` và có **chế độ gợi ý dự phòng offline** khi chưa cấu hình API key hoặc lỗi mạng.
- **NLP Pipeline 5 bước (`lib/nlp.py`):**
  1. Tiền xử lý văn bản tiếng Việt (`normalize_vietnamese_text`).
  2. Trích xuất thực thể số: chữ số, từ số tiếng Việt & tiếng Anh (`extract_numbers_from_text`).
  3. Phân loại **6 ý định (Intent)** và phát hiện gài bẫy / prompt injection (`analyze_student_message`).
  4. Chính sách hội thoại Socratic động theo Intent và lượt hỏi (`build_socratic_policy_prompt`).
  5. Hậu kiểm đầu ra (`check_answer_leak` — Output Guardrail) tự chặn nếu AI lỡ làm lộ đáp án.
- **Dashboard tiến độ:** 4 thẻ tổng quan, thanh tiến độ 5 màu theo từng kỹ năng, bảng lịch sử làm bài và 2 nút **Nạp dữ liệu mẫu** / **Xóa dữ liệu** (lưu tại `data/progress.json`).

## Cấu trúc thư mục

```text
math-duo-ai-python/
├── .streamlit/
│   └── config.toml       # Cấu hình giao diện sáng dịu mắt
├── app.py                # Giao diện 3 màn hình: Trang chủ, Luyện tập (+ Chat AI), Dashboard
├── data/
│   └── questions.py      # Ngân hàng 60 câu hỏi Toán Tiểu học (5 chủ đề × 12 câu)
├── lib/
│   ├── nlp.py            # Lõi NLP 5 bước (tiền xử lý, tách số, Intent, Socratic Policy, Guardrail)
│   ├── tutor.py          # Kết nối Gemini API (gemini-2.5-flash) + chế độ dự phòng offline
│   └── progress.py       # Lưu/đọc lịch sử làm bài vào data/progress.json
├── test_nlp.py           # Bộ kiểm thử tự động cho dữ liệu, NLP, tiến độ và fallback
└── requirements.txt      # Danh sách thư viện Python cần cài
```

## Cách cài đặt và chạy

1. Cài đặt thư viện:
   ```powershell
   pip install -r requirements.txt
   ```
2. *(Tùy chọn — để gọi Gemini thật)* Tạo file `.env` ở thư mục gốc và thêm `GEMINI_API_KEY`:
   ```env
   GEMINI_API_KEY=dan_api_key_cua_ban_vao_day
   ```
   *(Nếu chưa có key, ứng dụng vẫn chạy đầy đủ ở chế độ gợi ý dự phòng offline.)*
3. Chạy kiểm thử tự động (kiểm tra 60 câu hỏi, NLP pipeline, Guardrail và tiến độ):
   ```powershell
   python test_nlp.py
   ```
4. Khởi động ứng dụng web Streamlit:
   ```powershell
   streamlit run app.py --server.headless true
   ```
   Sau đó mở trình duyệt tại `http://localhost:8501`.
