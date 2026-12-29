# MathDuo AI — Phiên bản 100% Python (Streamlit)

Đây là bản chuyển đổi **1:1 về dữ liệu, logic và NLP Pipeline** từ dự án Next.js (`d:\math-duo-ai`) sang Python thuần để dễ đọc hiểu và trình bày bảo vệ đồ án.

## Cấu trúc thư mục

```text
math-duo-ai-python/
├── app.py                # Giao diện 3 màn hình: Trang chủ, Luyện tập (+ Chat AI), Dashboard
├── data/
│   └── questions.py      # Trọn bộ 60 câu hỏi Toán Tiểu học (5 chủ đề × 12 câu)
├── lib/
│   ├── nlp.py            # Lõi NLP 5 bước (tiền xử lý, tách số, 6 Intent, Socratic Policy, Guardrail)
│   ├── tutor.py          # Gọi Gemini API (gemini-2.5-flash) + chế độ dự phòng offline
│   └── progress.py       # Lưu/đọc lịch sử làm bài vào data/progress.json
├── test_nlp.py           # Bộ test tự động kiểm tra 60 câu hỏi, NLP, Progress và Fallback
├── requirements.txt      # Danh sách thư viện Python cần cài
└── .env.example          # Mẫu file cấu hình GEMINI_API_KEY
```

## Cách cài đặt và chạy

1. Mở Terminal tại thư mục `d:\math-duo-ai-python`:
   ```powershell
   cd d:\math-duo-ai-python
   pip install -r requirements.txt
   ```
2. *(Tùy chọn — để gọi Gemini thật)* Copy `.env.example` thành `.env` rồi dán `GEMINI_API_KEY` vào. *(Nếu chưa có key, app vẫn chạy bình thường ở chế độ gợi ý dự phòng offline.)*
3. Chạy bộ kiểm thử NLP & dữ liệu (không cần cài thêm thư viện nào):
   ```powershell
   python test_nlp.py
   ```
4. Chạy ứng dụng web Streamlit:
   ```powershell
   streamlit run app.py
   ```
