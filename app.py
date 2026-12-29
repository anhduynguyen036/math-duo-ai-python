# Giao diện web MathDuo AI bằng Python + Streamlit (gồm 3 màn hình: Trang chủ, Luyện tập, Dashboard)
# Cách chạy an toàn (không tự mở Edge): streamlit run app.py --server.headless true
from datetime import datetime
import html
import streamlit as st

from data.questions import ALL_QUESTIONS, DIFFICULTY_LABELS, MATH_TOPICS, TOPIC_LABELS
from lib.nlp import get_intent_label
from lib.progress import clear_progress, get_progress, get_topic_stats, save_attempt, seed_demo_progress
from lib.tutor import ask_ai_tutor, format_plain_math

NHAN_DAP_AN = ["A", "B", "C", "D"]
GOI_Y_NHANH = [
    "Chưa hiểu bước đầu",
    "Ví dụ chia kẹo",
    "Thêm gợi ý",
]

# Bảng 5 màu tươi vui cho 5 chủ đề Toán (khớp 1:1 với bản Next.js gốc)
MAU_CHU_DE = {
    "addition":       {"nen": "#D1FAE5", "dam": "#10B981", "chu": "#047857", "ky_hieu": "+"},
    "subtraction":    {"nen": "#E0F2FE", "dam": "#0EA5E9", "chu": "#0369A1", "ky_hieu": "−"},
    "multiplication": {"nen": "#EDE9FE", "dam": "#8B5CF6", "chu": "#6D28D9", "ky_hieu": "×"},
    "division":       {"nen": "#FEF3C7", "dam": "#F59E0B", "chu": "#B45309", "ky_hieu": "÷"},
    "word_problem":   {"nen": "#FFE4E6", "dam": "#F43F5E", "chu": "#BE123C", "ky_hieu": "📖"},
}

MAU_DO_KHO = {
    "easy":   {"nen": "#DCFCE7", "chu": "#15803D"},
    "medium": {"nen": "#FEF3C7", "chu": "#B45309"},
    "hard":   {"nen": "#FFE4E6", "chu": "#BE123C"},
}

# Logo rô-bốt mini từ bản Next.js gốc (Navbar.tsx)
LOGO_ROBOT_SVG = (
    '<svg viewBox="0 0 48 48" width="38" height="38" style="flex-shrink:0;">'
    '<path d="M24 7v8" stroke="#4f46e5" stroke-width="4"/>'
    '<circle cx="24" cy="6" r="4" fill="#ffb629"/>'
    '<rect x="1" y="21" width="46" height="13" rx="6" fill="#9891ff"/>'
    '<rect x="5" y="12" width="38" height="31" rx="13" fill="#5145e5"/>'
    '<rect x="10" y="18" width="28" height="19" rx="9" fill="white"/>'
    '<path d="M18 25v3m12-3v3" stroke="#342e84" stroke-linecap="round" stroke-width="4"/>'
    '<path d="M21 31q3 3 6 0" fill="none" stroke="#342e84" stroke-linecap="round" stroke-width="2"/>'
    '</svg>'
)

# Hình gia sư rô-bốt vũ trụ SpaceTutor từ bản Next.js gốc (page.tsx)
SPACE_TUTOR_SVG = (
    '<svg viewBox="0 0 480 260" style="width:100%; max-width:340px; height:auto; flex-shrink:0;">'
    '<defs>'
    '<linearGradient id="shell" x2=".28" y2="1"><stop offset=".35" stop-color="white"/><stop offset="1" stop-color="#b4cbff"/></linearGradient>'
    '<linearGradient id="visor" x2="0" y2="1"><stop stop-color="#363478"/><stop offset="1" stop-color="#121442"/></linearGradient>'
    '<path id="spark" d="M0-12Q1-1 10 0Q1 1 0 12Q-1 1-10 0Q-1-1 0-12"/>'
    '</defs>'
    '<ellipse cx="250" cy="140" rx="224" ry="77" transform="rotate(-16 250 140)" stroke="white" stroke-opacity=".35" stroke-dasharray="6 7" fill="none"/>'
    '<g transform="translate(91 77) rotate(-27)">'
    '<circle r="32" fill="#ff9d55"/><path d="M-32 0a32 32 0 0 1 64 0q-32 9-64 0" fill="#ffce66"/>'
    '<path d="M-27-6C-110 12 110 12 27-6" stroke="#fff2b0" stroke-width="7" fill="none"/>'
    '<ellipse cx="-5" cy="-21" rx="10" ry="4" fill="#ffeb9c"/>'
    '</g>'
    '<g fill="#fff3ac"><use href="#spark" x="169" y="38"/><use href="#spark" x="425" y="84"/><use href="#spark" x="61" y="206"/><use href="#spark" x="340" y="216"/></g>'
    '<g fill="white" opacity=".8"><circle cx="133" cy="138" r="3"/><circle cx="367" cy="30" r="4"/><circle cx="25" cy="96" r="4"/><circle cx="441" cy="175" r="3"/></g>'
    '<g fill="none" stroke-width="9" stroke-linecap="round"><path d="M107 185l26 10m-8-18-10 26" stroke="#65f8da"/><path d="M382 177l30-10m-19-7v0m8 24v0" stroke="#ffbbdc"/></g>'
    '<ellipse cx="243" cy="244" rx="64" ry="6" fill="#312193" opacity=".3"/>'
    '<g transform="rotate(-10 251 132)">'
    '<g fill="url(#shell)"><ellipse cx="184" cy="164" rx="18" ry="35" transform="rotate(40 184 164)"/><ellipse cx="337" cy="134" rx="18" ry="36" transform="rotate(42 337 134)"/><path d="M198 144q-3 81 54 81t50-81Z"/></g>'
    '<path d="M224 176q26 6 52 0" stroke="#5b60ef" stroke-width="17" stroke-linecap="round"/>'
    '<path d="M243 177l7 6 8-6" stroke="#83fcff" stroke-width="4" fill="none" stroke-linecap="round"/>'
    '<path d="M250 55V24" stroke="white" stroke-width="7"/>'
    '<circle cx="250" cy="24" r="12" fill="#ffbc2f"/><circle cx="247" cy="20" r="5" fill="#fff3ae"/>'
    '<rect x="156" y="76" width="188" height="53" rx="22" fill="#87b1ff"/>'
    '<rect x="164" y="71" width="172" height="61" rx="25" fill="#4747d9"/>'
    '<rect x="174" y="41" width="152" height="119" rx="53" fill="url(#shell)"/>'
    '<rect x="187" y="60" width="126" height="83" rx="38" fill="url(#visor)"/>'
    '<path d="M203 88q7-18 31-18" stroke="#6268bd" stroke-width="5" fill="none" stroke-linecap="round"/>'
    '<path d="M222 94v12m56-12v12" stroke="#69f8ff" stroke-width="12" stroke-linecap="round"/>'
    '<path d="M240 112q10 13 20 0" stroke="#69f8ff" stroke-width="5" stroke-linecap="round" fill="none"/>'
    '<path d="M207 116h9m68 0h9" stroke="#ff98c7" stroke-width="6" stroke-linecap="round"/>'
    '</g>'
    '<path d="M351 79l9-15m4 25 18-4" stroke="#ffdf70" stroke-width="6" stroke-linecap="round"/>'
    '</svg>'
)


def ve_html(snippet):
    """Hàm phụ: gộp HTML thành 1 dòng sạch để Markdown không bao giờ hiểu nhầm </div> thành khung code."""
    sach = "".join(dong.strip() for dong in snippet.splitlines())
    st.markdown(sach, unsafe_allow_html=True)


def ap_dung_nen_vui_tuoi():
    """Tạo nền pastel chấm bi nhẹ kiểu vở học sinh và bo góc mềm cho nút bấm."""
    ve_html("""
    <style>
    .stApp {
        background-color: #f5f7ff;
        background-image:
            radial-gradient(circle at 12% 10%, rgba(165, 180, 252, 0.22), transparent 36%),
            radial-gradient(circle at 88% 85%, rgba(167, 243, 208, 0.25), transparent 38%),
            radial-gradient(#cbd5e1 1px, transparent 1px);
        background-size: 100% 100%, 100% 100%, 24px 24px;
    }
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #ffffff;
        border-radius: 18px;
        border-color: #e2e8f0;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }
    </style>
    """)


def khoi_tao_bien():
    """Khởi tạo các biến nhớ của trang web (chạy 1 lần khi mới mở)."""
    mac_dinh = {
        "page": "home",
        "topic": "addition",
        "difficulty": "easy",
        "grade": "all",
        "index": 0,
        "selected_answer": None,
        "correct_count": 0,
        "is_finished": False,
        "da_ban_bong_bay": False,
        "chat_qid": None,
        "chat_messages": [],
        "cho_ai_tra_loi": False,
    }
    for key, val in mac_dinh.items():
        if key not in st.session_state:
            st.session_state[key] = val


def bat_dau_luyen_tap(topic, difficulty, grade="all"):
    """Đặt lại điểm và câu hỏi về từ đầu khi đổi chủ đề / độ khó / khối lớp / bấm Làm lại."""
    st.session_state.topic = topic
    st.session_state.difficulty = difficulty
    st.session_state.grade = grade
    st.session_state.index = 0
    st.session_state.selected_answer = None
    st.session_state.correct_count = 0
    st.session_state.is_finished = False
    st.session_state.da_ban_bong_bay = False
    st.session_state.chat_qid = None
    st.session_state.chat_messages = []
    st.session_state.cho_ai_tra_loi = False


def tao_loi_chao(de_bai):
    return {
        "role": "assistant",
        "text": (
            f'Chào em! Mình là gia sư AI. Mình sẽ không bật mí đáp án đâu mà sẽ cùng em giải từng bước nhé!\n'
            f'"{de_bai}"\nEm đang vướng ở chỗ nào nào?'
        ),
        "isFallback": False,
        "nlp": None,
    }


def ve_bong_bong_chat(msg):
    """Vẽ 1 bong bóng chat: học sinh bên PHẢI (xanh), gia sư AI bên TRÁI (trắng)."""
    van_ban = format_plain_math(msg["text"]) if msg["role"] == "assistant" else msg["text"]
    noi_dung = html.escape(van_ban).replace("\n", "<br>")

    if msg["role"] == "user":
        ve_html(f"""
        <div style="display:flex; justify-content:flex-end; margin:8px 0;">
            <div style="max-width:80%; background:linear-gradient(135deg,#4F46E5,#6366F1); color:#FFFFFF;
                        padding:10px 14px; border-radius:16px 16px 4px 16px;
                        font-size:14px; line-height:1.5; box-shadow:0 2px 6px rgba(79,70,229,0.22);">
                {noi_dung}
            </div>
        </div>
        """)
        return

    nhan_phu = ""
    nlp = msg.get("nlp")
    if msg.get("isFallback") and not (nlp and nlp.get("leakBlocked")):
        nhan_phu += '<div style="margin-top:6px; font-size:11px; color:#D97706;">🟠 Chế độ gợi ý dự phòng (offline)</div>'

    if nlp:
        the = [f"NLP: {get_intent_label(nlp['intent'])}"]
        if nlp.get("extractedNumbers"):
            the.append("Số: " + ", ".join(str(x) for x in nlp["extractedNumbers"]))
        if nlp.get("isPromptInjection"):
            the.append("Phát hiện bẫy")
        if nlp.get("leakBlocked"):
            the.append("🛡️ Guardrail: Đã chặn lộ đáp án")

        cac_pill = "".join(
            f'<span style="display:inline-block; background:#EEF2FF; color:#4338CA; '
            f'padding:2px 8px; border-radius:999px; font-size:11px; font-weight:600; margin:4px 4px 0 0;">'
            f'{html.escape(t)}</span>'
            for t in the
        )
        nhan_phu += f'<div style="margin-top:4px;">{cac_pill}</div>'

    ve_html(f"""
    <div style="display:flex; justify-content:flex-start; align-items:flex-start; gap:8px; margin:8px 0;">
        <div style="width:32px; height:32px; border-radius:50%; background:#EEF2FF; border:1px solid #C7D2FE;
                    display:flex; align-items:center; justify-content:center; flex-shrink:0; font-size:16px;">
            🤖
        </div>
        <div style="max-width:82%; background:#FFFFFF; color:#1E293B; border:1px solid #E2E8F0;
                    padding:10px 14px; border-radius:16px 16px 16px 4px;
                    font-size:14px; line-height:1.5; box-shadow:0 1px 3px rgba(15,23,42,0.05);">
            <div>{noi_dung}</div>
            {nhan_phu}
        </div>
    </div>
    """)


def ve_navbar():
    """Thanh menu trên cùng với logo rô-bốt từ bản MathDuo AI gốc."""
    col1, col2, col3 = st.columns([6, 2, 2])
    with col1:
        ve_html(f"""
        <div style="display:flex; align-items:center; gap:10px; padding:4px 0;">
            {LOGO_ROBOT_SVG}
            <span style="font-size:24px; font-weight:900; color:#0F172A; letter-spacing:-0.5px;">
                MathDuo <span style="color:#4F46E5;">AI</span>
            </span>
        </div>
        """)
    with col2:
        if st.button("🏠 Trang chủ", use_container_width=True, type="primary" if st.session_state.page == "home" else "secondary"):
            st.session_state.page = "home"
            st.rerun()
    with col3:
        if st.button("📊 Dashboard", use_container_width=True, type="primary" if st.session_state.page == "dashboard" else "secondary"):
            st.session_state.page = "dashboard"
            st.rerun()
    st.divider()


# MÀN HÌNH 1: TRANG CHỦ
def ve_trang_chu():
    # Banner tím xanh kèm chú rô-bốt SpaceTutor giống bản gốc
    ve_html(f"""
    <div style="background:linear-gradient(135deg, #4338CA 0%, #4F46E5 50%, #7C3AED 100%);
                color:#FFFFFF; padding:24px 32px; border-radius:26px; margin-bottom:24px;
                display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:16px;
                box-shadow:0 10px 25px rgba(79,70,229,0.22);">
        <div style="flex:1; min-width:260px;">
            <div style="font-size:13px; font-weight:800; letter-spacing:1.2px; color:#E0E7FF;">
                🎓 TOÁN TIỂU HỌC
            </div>
            <div style="font-size:40px; font-weight:900; line-height:1.15; margin:8px 0;">
                Học Toán <span style="color:#FDE68A;">thật vui!</span>
            </div>
            <div style="font-size:15px; line-height:1.6; color:#EEF2FF; max-width:440px;">
                Chọn chủ đề em thích và thử sức nhé! Khi gặp bài khó, gia sư AI sẽ gợi ý từng bước cho em.
            </div>
        </div>
        <div style="display:flex; justify-content:center; flex-shrink:0;">
            {SPACE_TUTOR_SVG}
        </div>
    </div>
    """)

    col_trai, col_phai = st.columns([3, 2])
    with col_trai:
        st.subheader("🧩 Chọn chủ đề")
    with col_phai:
        cac_muc = ["easy", "medium", "hard"]
        muc_hien_tai = st.session_state.difficulty if st.session_state.difficulty in cac_muc else "easy"
        muc_chon = st.radio(
            "Mức độ luyện tập",
            options=cac_muc,
            format_func=lambda x: DIFFICULTY_LABELS[x],
            horizontal=True,
            index=cac_muc.index(muc_hien_tai),
        )
        st.session_state.difficulty = muc_chon

    cols = st.columns(len(MATH_TOPICS))
    for col, chu_de in zip(cols, MATH_TOPICS):
        mau = MAU_CHU_DE[chu_de["id"]]
        with col:
            with st.container(border=True):
                ve_html(f"""
                <div style="background:{mau['nen']}; border-radius:14px; height:96px; margin-bottom:12px;
                            display:flex; align-items:center; justify-content:center;">
                    <div style="width:54px; height:54px; border-radius:16px; background:{mau['dam']};
                                color:#FFFFFF; font-size:28px; font-weight:900;
                                display:flex; align-items:center; justify-content:center;
                                transform:rotate(-5deg); box-shadow:0 4px 0 rgba(0,0,0,0.14);">
                        {mau['ky_hieu']}
                    </div>
                </div>
                <div style="font-size:18px; font-weight:800; color:#0F172A; margin-bottom:4px;">
                    {chu_de['name']}
                </div>
                <div style="font-size:13px; color:#475569; min-height:58px; line-height:1.45; margin-bottom:10px;">
                    {chu_de['shortDesc']}
                </div>
                """)
                if st.button("Luyện tập →", key=f"go-{chu_de['id']}", use_container_width=True, type="primary"):
                    bat_dau_luyen_tap(chu_de["id"], muc_chon)
                    st.session_state.page = "practice"
                    st.rerun()


# MÀN HÌNH TỔNG KẾT ĐIỂM (sau khi làm xong hết câu)
def ve_tong_ket(topic, tong_cau, so_dung):
    so_sai = tong_cau - so_dung
    phan_tram = round((so_dung / tong_cau) * 100) if tong_cau > 0 else 0
    mau = MAU_CHU_DE.get(topic, MAU_CHU_DE["addition"])

    if phan_tram >= 90:
        sao, tieu_de, loi_nhan = 3, "Xuất sắc!", "Em làm bài rất chính xác và nắm chắc kiến thức rồi đấy!"
    elif phan_tram >= 70:
        sao, tieu_de, loi_nhan = 2, "Làm tốt lắm!", "Em đã hiểu bài khá vững, cố thêm một chút nữa nhé!"
    elif phan_tram >= 50:
        sao, tieu_de, loi_nhan = 1, "Cố gắng tốt!", "Em đã đi đúng hướng rồi, hãy luyện thêm cho chắc hơn nhé!"
    else:
        sao, tieu_de, loi_nhan = 0, "Đừng nản nhé!", "Thử làm lại và hỏi thêm gia sư AI ở bên cạnh nhé!"

    if phan_tram >= 90 and not st.session_state.da_ban_bong_bay:
        st.balloons()
        st.session_state.da_ban_bong_bay = True

    with st.container(border=True):
        ve_html(f"""
        <div style="text-align:center; padding:8px 0 12px 0;">
            <span style="display:inline-block; background:{mau['nen']}; color:{mau['chu']};
                         padding:4px 14px; border-radius:999px; font-size:13px; font-weight:700;">
                {TOPIC_LABELS.get(topic, topic)}
            </span>
            <div style="font-size:30px; font-weight:900; color:#0F172A; margin-top:8px;">🏆 {tieu_de}</div>
            <div style="font-size:15px; color:#475569; margin:6px 0 10px 0;">{loi_nhan}</div>
            <div style="font-size:28px;">{'⭐' * sao}{'☆' * (3 - sao)} <strong style="color:#4F46E5;">{phan_tram}%</strong></div>
        </div>
        """)

        c1, c2, c3 = st.columns(3)
        c1.metric("✅ Đúng", so_dung)
        c2.metric("❌ Sai", so_sai)
        c3.metric("📝 Tổng câu", tong_cau)

        st.write("")
        b1, b2, b3 = st.columns(3)
        if b1.button("🔁 Làm lại", use_container_width=True, type="primary"):
            bat_dau_luyen_tap(topic, st.session_state.difficulty, st.session_state.grade)
            st.rerun()
        if b2.button("📊 Xem Dashboard", use_container_width=True):
            st.session_state.page = "dashboard"
            st.rerun()
        if b3.button("🏠 Về trang chủ", use_container_width=True):
            st.session_state.page = "home"
            st.rerun()


def bat_dau_gui_tin_nhan(noi_dung):
    """Bước 1: Hiện ngay tin nhắn học sinh lên khung chat rồi bật cờ chờ AI trả lời."""
    if not noi_dung.strip():
        return
    st.session_state.chat_messages.append({"role": "user", "text": noi_dung.strip()})
    st.session_state.cho_ai_tra_loi = True
    st.rerun()


# MÀN HÌNH 2: LUYỆN TẬP + CHAT AI
def ve_trang_luyen_tap():
    topic = st.session_state.topic
    difficulty = st.session_state.difficulty
    grade = st.session_state.grade
    ten_chu_de = TOPIC_LABELS.get(topic, topic)
    mau = MAU_CHU_DE.get(topic, MAU_CHU_DE["addition"])

    ds_cau = [
        q for q in ALL_QUESTIONS
        if q["topic"] == topic
        and (difficulty == "all" or q["difficulty"] == difficulty)
        and (grade == "all" or q["grade"] == grade)
    ]

    col_trai, col_lop, col_phai = st.columns([3, 1.3, 2])
    with col_trai:
        ve_html(f"""
        <div style="display:flex; align-items:center; gap:10px;">
            <span style="width:40px; height:40px; border-radius:12px; background:{mau['dam']}; color:#FFFFFF;
                         font-size:20px; font-weight:900; display:inline-flex; align-items:center; justify-content:center;">
                {mau['ky_hieu']}
            </span>
            <div>
                <div style="font-size:24px; font-weight:900; color:#0F172A; line-height:1.1;">{ten_chu_de}</div>
                <div style="font-size:13px; color:#475569;">Đã đúng: <strong style="color:#059669;">{st.session_state.correct_count}</strong> / {len(ds_cau)} câu</div>
            </div>
        </div>
        """)
    with col_lop:
        cac_lop = ["all", 1, 2, 3, 4, 5]
        lop_moi = st.selectbox(
            "Khối lớp",
            options=cac_lop,
            format_func=lambda x: "Tất cả lớp" if x == "all" else f"Lớp {x}",
            index=cac_lop.index(grade if grade in cac_lop else "all"),
        )
        if lop_moi != grade:
            bat_dau_luyen_tap(topic, difficulty, lop_moi)
            st.rerun()
    with col_phai:
        cac_bo_loc = ["all", "easy", "medium", "hard"]
        nhan_bo_loc = {"all": "Tất cả", **DIFFICULTY_LABELS}
        loc_moi = st.radio(
            "Bộ lọc độ khó",
            options=cac_bo_loc,
            format_func=lambda x: nhan_bo_loc[x],
            horizontal=True,
            index=cac_bo_loc.index(difficulty if difficulty in cac_bo_loc else "all"),
        )
        if loc_moi != difficulty:
            bat_dau_luyen_tap(topic, loc_moi, grade)
            st.rerun()

    if not ds_cau:
        st.warning("Chưa có câu hỏi nào cho bộ lọc này.")
        return

    da_lam = len(ds_cau) if st.session_state.is_finished else st.session_state.index + (1 if st.session_state.selected_answer else 0)
    st.progress(min(1.0, da_lam / len(ds_cau)))

    if st.session_state.is_finished:
        ve_tong_ket(topic, len(ds_cau), st.session_state.correct_count)
        return

    cau_hien_tai = ds_cau[st.session_state.index]

    if st.session_state.chat_qid != cau_hien_tai["id"]:
        st.session_state.chat_qid = cau_hien_tai["id"]
        st.session_state.chat_messages = [tao_loi_chao(format_plain_math(cau_hien_tai["question"]))]
        st.session_state.cho_ai_tra_loi = False

    col_quiz, col_chat = st.columns([7, 5], gap="large")

    with col_quiz:
        with st.container(border=True):
            mau_dk = MAU_DO_KHO[cau_hien_tai["difficulty"]]
            ve_html(f"""
            <div style="display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:8px; margin-bottom:12px;">
                <span style="background:#EEF2FF; color:#4338CA; padding:4px 12px; border-radius:999px; font-size:13px; font-weight:700;">
                    Câu {st.session_state.index + 1} / {len(ds_cau)}
                </span>
                <div style="display:flex; gap:6px;">
                    <span style="background:#E0F2FE; color:#0369A1; padding:4px 10px; border-radius:999px; font-size:12px; font-weight:700;">
                        Lớp {cau_hien_tai['grade']}
                    </span>
                    <span style="background:{mau_dk['nen']}; color:{mau_dk['chu']}; padding:4px 10px; border-radius:999px; font-size:12px; font-weight:700;">
                        Mức độ: {DIFFICULTY_LABELS[cau_hien_tai['difficulty']]}
                    </span>
                </div>
            </div>
            """)

            st.markdown(f"#### {cau_hien_tai['question']}")

            da_chon = st.session_state.selected_answer is not None
            cot_dap_an = st.columns(2)

            for i, lua_chon in enumerate(cau_hien_tai["options"]):
                nhan_hien_thi = f"{NHAN_DAP_AN[i]}. {format_plain_math(lua_chon)}"
                with cot_dap_an[i % 2]:
                    if not da_chon:
                        if st.button(
                            nhan_hien_thi,
                            key=f"opt-{cau_hien_tai['id']}-{i}",
                            use_container_width=True,
                        ):
                            la_dung = (lua_chon == cau_hien_tai["correctAnswer"])
                            st.session_state.selected_answer = lua_chon
                            if la_dung:
                                st.session_state.correct_count += 1
                            save_attempt(cau_hien_tai["id"], topic, la_dung)
                            st.rerun()
                    else:
                        # Đã chọn đáp án: tô xanh câu đúng, tô đỏ câu chọn sai, các câu khác làm mờ
                        if lua_chon == cau_hien_tai["correctAnswer"]:
                            nen, vien, chu, bieu_tuong = "#DCFCE7", "#10B981", "#065F46", "✅"
                        elif lua_chon == st.session_state.selected_answer:
                            nen, vien, chu, bieu_tuong = "#FFE4E6", "#F43F5E", "#9F1239", "❌"
                        else:
                            nen, vien, chu, bieu_tuong = "#F8FAFC", "#E2E8F0", "#94A3B8", ""

                        ve_html(f"""
                        <div style="background:{nen}; border:2px solid {vien}; color:{chu};
                                    border-radius:10px; padding:9px 14px; margin-bottom:12px;
                                    font-size:14px; font-weight:700;
                                    display:flex; justify-content:space-between; align-items:center;">
                            <span>{html.escape(nhan_hien_thi)}</span>
                            <span>{bieu_tuong}</span>
                        </div>
                        """)

            if da_chon:
                if st.session_state.selected_answer == cau_hien_tai["correctAnswer"]:
                    st.success("🎉 Chính xác! Em làm giỏi lắm!")
                else:
                    st.error(f"Chưa đúng rồi! Đáp án đúng là: **{cau_hien_tai['correctAnswer']}**")
                st.info(f"**Lời giải:** {cau_hien_tai['explanation']}")

                la_cau_cuoi = (st.session_state.index + 1 >= len(ds_cau))
                if st.button("Xem kết quả tổng kết →" if la_cau_cuoi else "Câu tiếp theo →", type="primary", use_container_width=True):
                    if la_cau_cuoi:
                        st.session_state.is_finished = True
                    else:
                        st.session_state.index += 1
                        st.session_state.selected_answer = None
                    st.rerun()

    with col_chat:
        with st.container(border=True):
            # Thanh tiêu đề xanh tươi cho khung chat Gia sư AI
            ve_html(f"""
            <div style="background:linear-gradient(135deg, #0EA5E9, #2563EB); color:#FFFFFF;
                        padding:12px 16px; border-radius:14px; margin-bottom:10px;
                        display:flex; align-items:center; justify-content:space-between; gap:10px;">
                <div style="display:flex; align-items:center; gap:10px;">
                    <div style="width:36px; height:36px; border-radius:50%; background:rgba(255,255,255,0.22);
                                display:flex; align-items:center; justify-content:center; font-size:18px;">🤖</div>
                    <div>
                        <div style="font-size:15px; font-weight:800; line-height:1.2;">Gia Sư AI Gợi Mở (Socratic)</div>
                        <div style="font-size:12px; opacity:0.9;">Chủ đề: {ten_chu_de} · Không lộ đáp án</div>
                    </div>
                </div>
                <span style="background:rgba(255,255,255,0.22); padding:3px 10px; border-radius:999px; font-size:11px; font-weight:700;">
                    Trực tuyến
                </span>
            </div>
            """)

            khung_chat = st.container(height=350)
            with khung_chat:
                for msg in st.session_state.chat_messages:
                    ve_bong_bong_chat(msg)

                if st.session_state.cho_ai_tra_loi:
                    with st.spinner("🤖 Gia sư AI đang suy nghĩ gợi ý cho em..."):
                        ket_qua = ask_ai_tutor(
                            question_id=cau_hien_tai["id"],
                            question=format_plain_math(cau_hien_tai["question"]),
                            hints=[format_plain_math(h) for h in cau_hien_tai["hints"]],
                            student_answer=(
                                format_plain_math(st.session_state.selected_answer)
                                if st.session_state.selected_answer
                                else ""
                            ),
                            messages=st.session_state.chat_messages,
                        )
                    st.session_state.chat_messages.append({
                        "role": "assistant",
                        "text": ket_qua["reply"],
                        "isFallback": ket_qua["isFallback"],
                        "nlp": ket_qua["nlp"],
                    })
                    st.session_state.cho_ai_tra_loi = False
                    st.rerun()

            cot_nhanh = st.columns(len(GOI_Y_NHANH))
            for i, cau_mau in enumerate(GOI_Y_NHANH):
                if cot_nhanh[i].button(
                    cau_mau,
                    key=f"q-{cau_hien_tai['id']}-{i}",
                    disabled=st.session_state.cho_ai_tra_loi,
                    use_container_width=True,
                ):
                    bat_dau_gui_tin_nhan(cau_mau)

            cau_nhap = st.chat_input("Nhập câu hỏi của em...", disabled=st.session_state.cho_ai_tra_loi)
            if cau_nhap:
                bat_dau_gui_tin_nhan(cau_nhap)


# MÀN HÌNH 3: DASHBOARD
def ve_dashboard():
    col1, col2, col3 = st.columns([5, 2, 2])
    with col1:
        st.subheader("📊 Dashboard Quản Lý Tiến Độ")
        st.caption("Theo dõi kết quả luyện tập 5 kỹ năng Toán dành cho phụ huynh và giáo viên.")
    if col2.button("📥 Nạp dữ liệu mẫu", type="primary", use_container_width=True):
        seed_demo_progress()
        st.rerun()
    if col3.button("🗑️ Xóa dữ liệu", use_container_width=True):
        clear_progress()
        st.rerun()

    records = get_progress()
    thong_ke = get_topic_stats(records)

    tong = len(records)
    dung = sum(1 for r in records if r.get("isCorrect"))
    sai = tong - dung
    ty_le = round((dung / tong) * 100) if tong > 0 else 0

    # 4 thẻ tổng quan có màu sắc rõ ràng cho phụ huynh dễ nhìn
    ve_html(f"""
    <div style="display:grid; grid-template-columns:repeat(4, 1fr); gap:14px; margin:12px 0 20px 0;">
        <div style="background:#FFFFFF; border:1px solid #E2E8F0; border-top:4px solid #4F46E5; border-radius:16px; padding:16px;">
            <div style="font-size:13px; color:#64748B; font-weight:600;">Tổng số câu đã làm</div>
            <div style="font-size:32px; font-weight:900; color:#0F172A; margin-top:4px;">{tong}</div>
        </div>
        <div style="background:#FFFFFF; border:1px solid #E2E8F0; border-top:4px solid #10B981; border-radius:16px; padding:16px;">
            <div style="font-size:13px; color:#64748B; font-weight:600;">Số câu đúng</div>
            <div style="font-size:32px; font-weight:900; color:#059669; margin-top:4px;">{dung}</div>
        </div>
        <div style="background:#FFFFFF; border:1px solid #E2E8F0; border-top:4px solid #F43F5E; border-radius:16px; padding:16px;">
            <div style="font-size:13px; color:#64748B; font-weight:600;">Số câu sai</div>
            <div style="font-size:32px; font-weight:900; color:#E11D48; margin-top:4px;">{sai}</div>
        </div>
        <div style="background:#FFFFFF; border:1px solid #E2E8F0; border-top:4px solid #0EA5E9; border-radius:16px; padding:16px;">
            <div style="font-size:13px; color:#64748B; font-weight:600;">Tỷ lệ chính xác</div>
            <div style="font-size:32px; font-weight:900; color:#0284C7; margin-top:4px;">{ty_le}%</div>
        </div>
    </div>
    """)

    with st.container(border=True):
        st.markdown("#### 🎯 Tiến độ theo 5 kỹ năng Toán")
        for s in thong_ke:
            so_sai = s["total"] - s["correct"]
            mau = MAU_CHU_DE[s["topic"]]
            ve_html(f"""
            <div style="margin:12px 0;">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px; font-size:14px;">
                    <span style="background:{mau['nen']}; color:{mau['chu']}; padding:3px 12px; border-radius:999px; font-weight:700;">
                        {mau['ky_hieu']} {s['name']}
                    </span>
                    <span style="color:#475569;">
                        Đúng <strong style="color:#059669;">{s['correct']}</strong> / Sai <strong style="color:#E11D48;">{so_sai}</strong>
                        &nbsp;·&nbsp; <strong style="color:#0F172A;">{s['accuracy']}%</strong>
                    </span>
                </div>
                <div style="width:100%; height:12px; background:#F1F5F9; border-radius:999px; overflow:hidden;">
                    <div style="width:{s['accuracy']}%; height:100%; background:{mau['dam']}; border-radius:999px;"></div>
                </div>
            </div>
            """)

    with st.container(border=True):
        st.markdown("#### 🕒 Lịch sử làm bài gần đây")
        lich_su_moi = sorted(records, key=lambda r: r.get("timestamp", 0), reverse=True)
        if not lich_su_moi:
            st.info("Chưa có dữ liệu làm bài. Bấm **Nạp dữ liệu mẫu** hoặc quay lại **Trang chủ** để luyện tập.")
        else:
            bang = []
            for item in lich_su_moi:
                thoi_gian = datetime.fromtimestamp(item["timestamp"] / 1000).strftime("%H:%M:%S %d/%m/%Y")
                bang.append({
                    "Mã câu hỏi": item["questionId"],
                    "Chủ đề": TOPIC_LABELS.get(item["topic"], item["topic"]),
                    "Kết quả": "✅ Đúng" if item["isCorrect"] else "❌ Sai",
                    "Thời gian": thoi_gian,
                })
            st.dataframe(bang, use_container_width=True, hide_index=True)


# CHẠY ỨNG DỤNG
st.set_page_config(page_title="MathDuo AI — Toán Tiểu học", page_icon="🤖", layout="wide")
ap_dung_nen_vui_tuoi()
khoi_tao_bien()
ve_navbar()

if st.session_state.page == "practice":
    ve_trang_luyen_tap()
elif st.session_state.page == "dashboard":
    ve_dashboard()
else:
    ve_trang_chu()
