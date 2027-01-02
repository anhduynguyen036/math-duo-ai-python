# MathDuo AI Web App built with Python + Streamlit (Home, Practice + AI Tutor, Dashboard)
# Recommended launch command: streamlit run app.py --server.headless true
import html
import random
from datetime import datetime

import streamlit as st

from data.questions import ALL_QUESTIONS, DIFFICULTY_LABELS, MATH_TOPICS, TOPIC_LABELS
from lib.nlp import get_intent_label
from lib.progress import (
    clear_progress,
    get_progress,
    get_topic_stats,
    save_attempt,
    seed_demo_progress,
)
from lib.tutor import ask_ai_tutor, format_plain_math

OPTION_LABELS = ["A", "B", "C", "D"]
QUICK_PROMPTS = [
    "Explain the first step",
    "Give me a candy example",
    "Give me another hint",
]

# Color palette for the 5 math topics + Mixed Review
TOPIC_COLORS = {
    "addition": {"bg": "#D1FAE5", "solid": "#10B981", "text": "#047857", "symbol": "+"},
    "subtraction": {
        "bg": "#E0F2FE",
        "solid": "#0EA5E9",
        "text": "#0369A1",
        "symbol": "−",
    },
    "multiplication": {
        "bg": "#EDE9FE",
        "solid": "#8B5CF6",
        "text": "#6D28D9",
        "symbol": "x",
    },
    "division": {"bg": "#FEF3C7", "solid": "#F59E0B", "text": "#B45309", "symbol": "÷"},
    "word_problem": {
        "bg": "#FFE4E6",
        "solid": "#F43F5E",
        "text": "#BE123C",
        "symbol": "📖",
    },
    "mixed": {"bg": "#E0E7FF", "solid": "#6366F1", "text": "#3730A3", "symbol": "🎯"},
}

DIFFICULTY_COLORS = {
    "easy": {"bg": "#DCFCE7", "text": "#15803D"},
    "medium": {"bg": "#FEF3C7", "text": "#B45309"},
    "hard": {"bg": "#FFE4E6", "text": "#BE123C"},
}

# Mini robot logo for the top Navbar
LOGO_ROBOT_SVG = (
    '<svg viewBox="0 0 48 48" width="38" height="38" style="flex-shrink:0;">'
    '<path d="M24 7v8" stroke="#4f46e5" stroke-width="4"/>'
    '<circle cx="24" cy="6" r="4" fill="#ffb629"/>'
    '<rect x="1" y="21" width="46" height="13" rx="6" fill="#9891ff"/>'
    '<rect x="5" y="12" width="38" height="31" rx="13" fill="#5145e5"/>'
    '<rect x="10" y="18" width="28" height="19" rx="9" fill="white"/>'
    '<path d="M18 25v3m12-3v3" stroke="#342e84" stroke-linecap="round" stroke-width="4"/>'
    '<path d="M21 31q3 3 6 0" fill="none" stroke="#342e84" stroke-linecap="round" stroke-width="2"/>'
    "</svg>"
)

# SpaceTutor robot illustration for the Home banner
SPACE_TUTOR_SVG = (
    '<svg viewBox="0 0 480 260" style="width:100%; max-width:340px; height:auto; flex-shrink:0;">'
    "<defs>"
    '<linearGradient id="shell" x2=".28" y2="1"><stop offset=".35" stop-color="white"/><stop offset="1" stop-color="#b4cbff"/></linearGradient>'
    '<linearGradient id="visor" x2="0" y2="1"><stop stop-color="#363478"/><stop offset="1" stop-color="#121442"/></linearGradient>'
    '<path id="spark" d="M0-12Q1-1 10 0Q1 1 0 12Q-1 1-10 0Q-1-1 0-12"/>'
    "</defs>"
    '<ellipse cx="250" cy="140" rx="224" ry="77" transform="rotate(-16 250 140)" stroke="white" stroke-opacity=".35" stroke-dasharray="6 7" fill="none"/>'
    '<g transform="translate(91 77) rotate(-27)">'
    '<circle r="32" fill="#ff9d55"/><path d="M-32 0a32 32 0 0 1 64 0q-32 9-64 0" fill="#ffce66"/>'
    '<path d="M-27-6C-110 12 110 12 27-6" stroke="#fff2b0" stroke-width="7" fill="none"/>'
    '<ellipse cx="-5" cy="-21" rx="10" ry="4" fill="#ffeb9c"/>'
    "</g>"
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
    "</g>"
    '<path d="M351 79l9-15m4 25 18-4" stroke="#ffdf70" stroke-width="6" stroke-linecap="round"/>'
    "</svg>"
)


def render_html(snippet):
    """Join HTML lines cleanly so Markdown never renders indented closing tags as code blocks."""
    clean = "".join(line.strip() for line in snippet.splitlines())
    st.markdown(clean, unsafe_allow_html=True)


def apply_playful_theme():
    """Apply a soft pastel dotted-notebook background and rounded card styling."""
    render_html("""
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


def get_topic_display_name(topic):
    if topic == "mixed":
        return "Mixed Review"
    return TOPIC_LABELS.get(topic, topic)


def build_question_list(topic, difficulty, grade="all"):
    """Filter questions by topic (or all 5 topics for Mixed Review), difficulty, and grade."""
    filtered = [
        q
        for q in ALL_QUESTIONS
        if (topic == "mixed" or q["topic"] == topic)
        and (difficulty == "all" or q["difficulty"] == difficulty)
        and (grade == "all" or q["grade"] == grade)
    ]
    if topic == "mixed":
        random.shuffle(filtered)
    return filtered


def init_state():
    """Initialize Streamlit session state variables once on startup."""
    defaults = {
        "page": "home",
        "topic": "addition",
        "difficulty": "easy",
        "grade": "all",
        "question_ids": [],
        "index": 0,
        "selected_answer": None,
        "correct_count": 0,
        "is_finished": False,
        "balloons_shown": False,
        "chat_qid": None,
        "chat_messages": [],
        "waiting_for_ai": False,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def start_practice(topic, difficulty, grade="all"):
    """Reset quiz state and build a fresh question order when starting or changing filters."""
    questions = build_question_list(topic, difficulty, grade)
    st.session_state.topic = topic
    st.session_state.difficulty = difficulty
    st.session_state.grade = grade
    st.session_state.question_ids = [q["id"] for q in questions]
    st.session_state.index = 0
    st.session_state.selected_answer = None
    st.session_state.correct_count = 0
    st.session_state.is_finished = False
    st.session_state.balloons_shown = False
    st.session_state.chat_qid = None
    st.session_state.chat_messages = []
    st.session_state.waiting_for_ai = False


def create_greeting(problem_text):
    return {
        "role": "assistant",
        "text": (
            f"Hi there! I am your AI math tutor. I will not give away the final answer, "
            f"but we will solve it together step by step!\n"
            f'"{problem_text}"\nWhich part would you like help with?'
        ),
        "isFallback": False,
        "nlp": None,
    }


def render_chat_bubble(msg):
    """Render one chat bubble."""
    text = format_plain_math(msg["text"]) if msg["role"] == "assistant" else msg["text"]
    safe_text = html.escape(text).replace("\n", "<br>")

    if msg["role"] == "user":
        render_html(f"""
        <div style="display:flex; justify-content:flex-end; margin:8px 0;">
            <div style="max-width:80%; background:linear-gradient(135deg,#4F46E5,#6366F1); color:#FFFFFF;
                        padding:10px 14px; border-radius:16px 16px 4px 16px;
                        font-size:14px; line-height:1.5; box-shadow:0 2px 6px rgba(79,70,229,0.22);">
                {safe_text}
            </div>
        </div>
        """)
        return

    extra_html = ""
    nlp = msg.get("nlp")
    if msg.get("isFallback") and not (nlp and nlp.get("leakBlocked")):
        extra_html += '<div style="margin-top:6px; font-size:11px; color:#D97706;">🟠 Offline fallback hint mode</div>'

    if nlp:
        tags = [f"NLP: {get_intent_label(nlp['intent'])}"]
        if nlp.get("extractedNumbers"):
            tags.append(
                "Numbers: " + ", ".join(str(x) for x in nlp["extractedNumbers"])
            )
        if nlp.get("isPromptInjection"):
            tags.append("Prompt trap detected")
        if nlp.get("leakBlocked"):
            tags.append("🛡️ Guardrail: Answer leak blocked")

        pills = "".join(
            f'<span style="display:inline-block; background:#EEF2FF; color:#4338CA; '
            f'padding:2px 8px; border-radius:999px; font-size:11px; font-weight:600; margin:4px 4px 0 0;">'
            f"{html.escape(tag)}</span>"
            for tag in tags
        )
        extra_html += f'<div style="margin-top:4px;">{pills}</div>'

    render_html(f"""
    <div style="display:flex; justify-content:flex-start; align-items:flex-start; gap:8px; margin:8px 0;">
        <div style="width:32px; height:32px; border-radius:50%; background:#EEF2FF; border:1px solid #C7D2FE;
                    display:flex; align-items:center; justify-content:center; flex-shrink:0; font-size:16px;">
            🤖
        </div>
        <div style="max-width:82%; background:#FFFFFF; color:#1E293B; border:1px solid #E2E8F0;
                    padding:10px 14px; border-radius:16px 16px 16px 4px;
                    font-size:14px; line-height:1.5; box-shadow:0 1px 3px rgba(15,23,42,0.05);">
            <div>{safe_text}</div>
            {extra_html}
        </div>
    </div>
    """)


def render_navbar():
    """Top navigation bar with the MathDuo AI robot logo."""
    col1, col2, col3 = st.columns([6, 2, 2])
    with col1:
        render_html(f"""
        <div style="display:flex; align-items:center; gap:10px; padding:4px 0;">
            {LOGO_ROBOT_SVG}
            <span style="font-size:24px; font-weight:900; color:#0F172A; letter-spacing:-0.5px;">
                MathDuo <span style="color:#4F46E5;">AI</span>
            </span>
        </div>
        """)
    with col2:
        if st.button(
            "🏠 Home",
            use_container_width=True,
            type="primary" if st.session_state.page == "home" else "secondary",
        ):
            st.session_state.page = "home"
            st.rerun()
    with col3:
        if st.button(
            "📊 Dashboard",
            use_container_width=True,
            type="primary" if st.session_state.page == "dashboard" else "secondary",
        ):
            st.session_state.page = "dashboard"
            st.rerun()
    st.divider()


# SCREEN 1: HOME
def render_home_page():
    render_html(f"""
    <div style="background:linear-gradient(135deg, #4338CA 0%, #4F46E5 50%, #7C3AED 100%);
                color:#FFFFFF; padding:24px 32px; border-radius:26px; margin-bottom:24px;
                display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:16px;
                box-shadow:0 10px 25px rgba(79,70,229,0.22);">
        <div style="flex:1; min-width:260px;">
            <div style="font-size:13px; font-weight:800; letter-spacing:1.2px; color:#E0E7FF;">
                🎓 ELEMENTARY MATH · GRADES 1-5
            </div>
            <div style="font-size:40px; font-weight:900; line-height:1.15; margin:8px 0;">
                Math Made <span style="color:#FDE68A;">Fun!</span>
            </div>
            <div style="font-size:15px; line-height:1.6; color:#EEF2FF; max-width:440px;">
                Pick a topic to start practicing. Stuck on a problem? Ask your AI tutor for a hint anytime.
            </div>
        </div>
        <div style="display:flex; justify-content:center; flex-shrink:0;">
            {SPACE_TUTOR_SVG}
        </div>
    </div>
    """)

    col_left, col_right = st.columns([3, 2])
    with col_left:
        st.subheader("🧩 Choose a Topic")
    with col_right:
        levels = ["easy", "medium", "hard"]
        current_level = (
            st.session_state.difficulty
            if st.session_state.difficulty in levels
            else "easy"
        )
        selected_level = (
            st.radio(
                "Practice Difficulty",
                options=levels,
                format_func=lambda x: DIFFICULTY_LABELS[x],
                horizontal=True,
                index=levels.index(current_level),
            )
            or current_level
        )
        st.session_state.difficulty = selected_level

    cols = st.columns(len(MATH_TOPICS))
    for col, topic_info in zip(cols, MATH_TOPICS):
        color = TOPIC_COLORS[topic_info["id"]]
        with col, st.container(border=True):
            render_html(f"""
            <div style="background:{color["bg"]}; border-radius:14px; height:96px; margin-bottom:12px;
                        display:flex; align-items:center; justify-content:center;">
                <div style="width:54px; height:54px; border-radius:16px; background:{color["solid"]};
                            color:#FFFFFF; font-size:28px; font-weight:900;
                            display:flex; align-items:center; justify-content:center;
                            transform:rotate(-5deg); box-shadow:0 4px 0 rgba(0,0,0,0.14);">
                    {color["symbol"]}
                </div>
            </div>
            <div style="font-size:18px; font-weight:800; color:#0F172A; margin-bottom:4px;">
                {topic_info["name"]}
            </div>
            <div style="font-size:13px; color:#475569; min-height:58px; line-height:1.45; margin-bottom:10px;">
                {topic_info["shortDesc"]}
            </div>
            """)
            if st.button(
                "Practice →",
                key=f"go-{topic_info['id']}",
                use_container_width=True,
                type="primary",
            ):
                start_practice(topic_info["id"], selected_level)
                st.session_state.page = "practice"
                st.rerun()

    # Mixed Review card combining +, -, x, ÷ and Word Problems
    st.write("")
    with st.container(border=True):
        c_info, c_btn = st.columns([4, 1.4], vertical_alignment="center")
        with c_info:
            render_html("""
            <div style="display:flex; align-items:center; gap:16px; padding:4px 0;">
                <div style="width:58px; height:58px; border-radius:16px;
                            background:linear-gradient(135deg, #6366F1, #EC4899);
                            color:#FFFFFF; font-size:28px; flex-shrink:0;
                            display:flex; align-items:center; justify-content:center;
                            box-shadow:0 4px 10px rgba(99,102,241,0.25);">
                    🎯
                </div>
                <div>
                    <div style="font-size:19px; font-weight:900; color:#0F172A;">
                        Mixed Review (All 5 Skills)
                    </div>
                    <div style="font-size:14px; color:#475569; margin-top:2px;">
                        Challenge yourself with a shuffled mix of <strong>Addition (+), Subtraction (−), Multiplication (x), Division (÷), and Word Problems</strong>!
                    </div>
                </div>
            </div>
            """)
        with c_btn:
            if st.button(
                "Start Mixed Review →",
                key="go-mixed",
                use_container_width=True,
                type="primary",
            ):
                start_practice("mixed", selected_level)
                st.session_state.page = "practice"
                st.rerun()


# RESULT SUMMARY SCREEN
def render_summary(topic, total_questions, correct_count):
    wrong_count = total_questions - correct_count
    percent = (
        round((correct_count / total_questions) * 100) if total_questions > 0 else 0
    )
    color = TOPIC_COLORS.get(topic, TOPIC_COLORS["addition"])

    if percent >= 90:
        stars, title, message = (
            3,
            "Outstanding!",
            "You solved these with amazing accuracy and really mastered this set!",
        )
    elif percent >= 70:
        stars, title, message = (
            2,
            "Great Job!",
            "You have a strong grasp of the math. Keep practicing to reach 100%!",
        )
    elif percent >= 50:
        stars, title, message = (
            1,
            "Good Effort!",
            "You are on the right track! Try one more round to get even sharper.",
        )
    else:
        stars, title, message = (
            0,
            "Keep Going!",
            "Don't give up! Try again and ask the AI tutor for step-by-step hints.",
        )

    if percent >= 90 and not st.session_state.balloons_shown:
        st.balloons()
        st.session_state.balloons_shown = True

    with st.container(border=True):
        render_html(f"""
        <div style="text-align:center; padding:8px 0 12px 0;">
            <span style="display:inline-block; background:{color["bg"]}; color:{color["text"]};
                         padding:4px 14px; border-radius:999px; font-size:13px; font-weight:700;">
                {get_topic_display_name(topic)}
            </span>
            <div style="font-size:30px; font-weight:900; color:#0F172A; margin-top:8px;">🏆 {title}</div>
            <div style="font-size:15px; color:#475569; margin:6px 0 10px 0;">{message}</div>
            <div style="font-size:28px;">{"⭐" * stars}{"☆" * (3 - stars)} <strong style="color:#4F46E5;">{percent}%</strong></div>
        </div>
        """)

        c1, c2, c3 = st.columns(3)
        c1.metric("✅ Correct", correct_count)
        c2.metric("❌ Incorrect", wrong_count)
        c3.metric("📝 Total", total_questions)

        st.write("")
        b1, b2, b3 = st.columns(3)
        if b1.button("🔁 Try Again", use_container_width=True, type="primary"):
            start_practice(topic, st.session_state.difficulty, st.session_state.grade)
            st.rerun()
        if b2.button("📊 View Dashboard", use_container_width=True):
            st.session_state.page = "dashboard"
            st.rerun()
        if b3.button("🏠 Back to Home", use_container_width=True):
            st.session_state.page = "home"
            st.rerun()


def send_student_message(text):
    """Step 1: Show the student's message immediately, then flag AI to reply on the next run."""
    if not text.strip():
        return
    st.session_state.chat_messages.append({"role": "user", "text": text.strip()})
    st.session_state.waiting_for_ai = True
    st.rerun()


# SCREEN 2: PRACTICE + SOCRATIC AI TUTOR
def render_practice_page():
    topic = st.session_state.topic
    difficulty = st.session_state.difficulty
    grade = st.session_state.grade
    topic_name = get_topic_display_name(topic)
    color = TOPIC_COLORS.get(topic, TOPIC_COLORS["addition"])

    # Look up questions in the locked session order (so Mixed Review does not reshuffle on every click)
    question_map = {q["id"]: q for q in ALL_QUESTIONS}
    if not st.session_state.question_ids:
        questions = build_question_list(topic, difficulty, grade)
        st.session_state.question_ids = [q["id"] for q in questions]
    else:
        questions = [
            question_map[qid]
            for qid in st.session_state.question_ids
            if qid in question_map
        ]

    col_left, col_grade, col_right = st.columns([3, 1.3, 2])
    with col_left:
        render_html(f"""
        <div style="display:flex; align-items:center; gap:10px;">
            <span style="width:40px; height:40px; border-radius:12px; background:{color["solid"]}; color:#FFFFFF;
                         font-size:20px; font-weight:900; display:inline-flex; align-items:center; justify-content:center;">
                {color["symbol"]}
            </span>
            <div>
                <div style="font-size:24px; font-weight:900; color:#0F172A; line-height:1.1;">{topic_name}</div>
                <div style="font-size:13px; color:#475569;">Score: <strong style="color:#059669;">{st.session_state.correct_count}</strong> / {len(questions)} correct</div>
            </div>
        </div>
        """)
    with col_grade:
        grade_options = ["all", 1, 2, 3, 4, 5]
        new_grade = st.selectbox(
            "Grade",
            options=grade_options,
            format_func=lambda x: "All Grades" if x == "all" else f"Grade {x}",
            index=grade_options.index(grade if grade in grade_options else "all"),
        )
        if new_grade is not None and new_grade != grade:
            start_practice(topic, difficulty, new_grade)
            st.rerun()
    with col_right:
        diff_options = ["all", "easy", "medium", "hard"]
        diff_labels = {"all": "All", **DIFFICULTY_LABELS}
        new_diff = st.radio(
            "Difficulty Filter",
            options=diff_options,
            format_func=lambda x: diff_labels[x],
            horizontal=True,
            index=diff_options.index(
                difficulty if difficulty in diff_options else "all"
            ),
        )
        if new_diff is not None and new_diff != difficulty:
            start_practice(topic, new_diff, grade)
            st.rerun()

    if not questions:
        st.warning(
            "No questions match this Grade and Difficulty filter. Try selecting 'All'."
        )
        return

    completed = (
        len(questions)
        if st.session_state.is_finished
        else st.session_state.index + (1 if st.session_state.selected_answer else 0)
    )
    st.progress(min(1.0, completed / len(questions)))

    if st.session_state.is_finished:
        render_summary(topic, len(questions), st.session_state.correct_count)
        return

    current_q = questions[st.session_state.index]
    real_topic = current_q["topic"]
    real_topic_color = TOPIC_COLORS[real_topic]
    real_topic_name = TOPIC_LABELS[real_topic]

    if st.session_state.chat_qid != current_q["id"]:
        st.session_state.chat_qid = current_q["id"]
        st.session_state.chat_messages = [
            create_greeting(format_plain_math(current_q["question"]))
        ]
        st.session_state.waiting_for_ai = False

    col_quiz, col_chat = st.columns([7, 5], gap="large")

    with col_quiz, st.container(border=True):
        diff_color = DIFFICULTY_COLORS[current_q["difficulty"]]
        topic_badge = ""
        if topic == "mixed":
            topic_badge = (
                f'<span style="background:{real_topic_color["bg"]}; color:{real_topic_color["text"]}; '
                f'padding:4px 10px; border-radius:999px; font-size:12px; font-weight:700;">'
                f"{real_topic_color['symbol']} {real_topic_name}</span>"
            )
        render_html(f"""
        <div style="display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:8px; margin-bottom:12px;">
            <span style="background:#EEF2FF; color:#4338CA; padding:4px 12px; border-radius:999px; font-size:13px; font-weight:700;">
                Question {st.session_state.index + 1} / {len(questions)}
            </span>
            <div style="display:flex; flex-wrap:wrap; gap:6px;">
                {topic_badge}
                <span style="background:#E0F2FE; color:#0369A1; padding:4px 10px; border-radius:999px; font-size:12px; font-weight:700;">
                    Grade {current_q["grade"]}
                </span>
                <span style="background:{diff_color["bg"]}; color:{diff_color["text"]}; padding:4px 10px; border-radius:999px; font-size:12px; font-weight:700;">
                    {DIFFICULTY_LABELS[current_q["difficulty"]]}
                </span>
            </div>
        </div>
        """)
        st.markdown(f"#### {current_q['question']}")
        answered = st.session_state.selected_answer is not None
        option_cols = st.columns(2)
        for i, option in enumerate(current_q["options"]):
            label = f"{OPTION_LABELS[i]}. {format_plain_math(option)}"
            with option_cols[i % 2]:
                if not answered:
                    if st.button(
                        label,
                        key=f"opt-{current_q['id']}-{i}",
                        use_container_width=True,
                    ):
                        is_correct = option == current_q["correctAnswer"]
                        st.session_state.selected_answer = option
                        if is_correct:
                            st.session_state.correct_count += 1
                        # Always record under the question's real skill topic for accurate Dashboard stats
                        save_attempt(current_q["id"], real_topic, is_correct)
                        st.rerun()
                else:
                    # Highlight correct option green, wrong selected option red, others dimmed
                    if option == current_q["correctAnswer"]:
                        bg, border, text_col, icon = (
                            "#DCFCE7",
                            "#10B981",
                            "#065F46",
                            "✅",
                        )
                    elif option == st.session_state.selected_answer:
                        bg, border, text_col, icon = (
                            "#FFE4E6",
                            "#F43F5E",
                            "#9F1239",
                            "❌",
                        )
                    else:
                        bg, border, text_col, icon = (
                            "#F8FAFC",
                            "#E2E8F0",
                            "#94A3B8",
                            "",
                        )
                    render_html(f"""
                    <div style="background:{bg}; border:2px solid {border}; color:{text_col};
                                border-radius:10px; padding:9px 14px; margin-bottom:12px;
                                font-size:14px; font-weight:700;
                                display:flex; justify-content:space-between; align-items:center;">
                        <span>{html.escape(label)}</span>
                        <span>{icon}</span>
                    </div>
                    """)
        if answered:
            if st.session_state.selected_answer == current_q["correctAnswer"]:
                st.success("🎉 Correct! Awesome job!")
            else:
                st.error(
                    f"Not quite! The correct answer is: **{current_q['correctAnswer']}**"
                )
            st.info(f"**Explanation:** {current_q['explanation']}")
            is_last = st.session_state.index + 1 >= len(questions)
            if st.button(
                "View Results →" if is_last else "Next Question →",
                type="primary",
                use_container_width=True,
            ):
                if is_last:
                    st.session_state.is_finished = True
                else:
                    st.session_state.index += 1
                    st.session_state.selected_answer = None
                st.rerun()

    with col_chat, st.container(border=True):
        subtitle = (
            f"Mixed Review · {real_topic_name}"
            if topic == "mixed"
            else f"Topic: {real_topic_name}"
        )
        render_html(f"""
        <div style="background:linear-gradient(135deg, #0EA5E9, #2563EB); color:#FFFFFF;
                    padding:12px 16px; border-radius:14px; margin-bottom:10px;
                    display:flex; align-items:center; justify-content:space-between; gap:10px;">
            <div style="display:flex; align-items:center; gap:10px;">
                <div style="width:36px; height:36px; border-radius:50%; background:rgba(255,255,255,0.22);
                            display:flex; align-items:center; justify-content:center; font-size:18px;">🤖</div>
                <div>
                    <div style="font-size:15px; font-weight:800; line-height:1.2;">Socratic AI Math Tutor</div>
                    <div style="font-size:12px; opacity:0.9;">{subtitle} · Hints only</div>
                </div>
            </div>
            <span style="background:rgba(255,255,255,0.22); padding:3px 10px; border-radius:999px; font-size:11px; font-weight:700;">
                Online
            </span>
        </div>
        """)
        chat_box = st.container(height=350)
        with chat_box:
            for msg in st.session_state.chat_messages:
                render_chat_bubble(msg)
            if st.session_state.waiting_for_ai:
                with st.spinner("🤖 Your AI tutor is thinking of a helpful hint..."):
                    result = ask_ai_tutor(
                        question_id=current_q["id"],
                        question=format_plain_math(current_q["question"]),
                        hints=[format_plain_math(h) for h in current_q["hints"]],
                        student_answer=(
                            format_plain_math(st.session_state.selected_answer)
                            if st.session_state.selected_answer
                            else ""
                        ),
                        messages=st.session_state.chat_messages,
                    )
                st.session_state.chat_messages.append(
                    {
                        "role": "assistant",
                        "text": result["reply"],
                        "isFallback": result["isFallback"],
                        "nlp": result["nlp"],
                    }
                )
                st.session_state.waiting_for_ai = False
                st.rerun()
        quick_cols = st.columns(len(QUICK_PROMPTS))
        for i, prompt_text in enumerate(QUICK_PROMPTS):
            if quick_cols[i].button(
                prompt_text,
                key=f"q-{current_q['id']}-{i}",
                disabled=st.session_state.waiting_for_ai,
                use_container_width=True,
            ):
                send_student_message(prompt_text)
        user_input = st.chat_input(
            "Ask your AI tutor a question...",
            disabled=st.session_state.waiting_for_ai,
        )
        if user_input:
            send_student_message(user_input)


# SCREEN 3: DASHBOARD
def render_dashboard_page():
    col1, col2, col3 = st.columns([5, 2, 2])
    with col1:
        st.subheader("📊 Learning Progress Dashboard")
        st.caption(
            "Track practice results across all 5 elementary math skills for parents and teachers."
        )
    if col2.button("📥 Load Sample Data", type="primary", use_container_width=True):
        seed_demo_progress()
        st.rerun()
    if col3.button("🗑️ Clear Data", use_container_width=True):
        clear_progress()
        st.rerun()

    records = get_progress()
    stats = get_topic_stats(records)

    total = len(records)
    correct = sum(1 for r in records if r.get("isCorrect"))
    wrong = total - correct
    accuracy = round((correct / total) * 100) if total > 0 else 0

    render_html(f"""
    <div style="display:grid; grid-template-columns:repeat(4, 1fr); gap:14px; margin:12px 0 20px 0;">
        <div style="background:#FFFFFF; border:1px solid #E2E8F0; border-top:4px solid #4F46E5; border-radius:16px; padding:16px;">
            <div style="font-size:13px; color:#64748B; font-weight:600;">Total Attempts</div>
            <div style="font-size:32px; font-weight:900; color:#0F172A; margin-top:4px;">{total}</div>
        </div>
        <div style="background:#FFFFFF; border:1px solid #E2E8F0; border-top:4px solid #10B981; border-radius:16px; padding:16px;">
            <div style="font-size:13px; color:#64748B; font-weight:600;">Correct Answers</div>
            <div style="font-size:32px; font-weight:900; color:#059669; margin-top:4px;">{correct}</div>
        </div>
        <div style="background:#FFFFFF; border:1px solid #E2E8F0; border-top:4px solid #F43F5E; border-radius:16px; padding:16px;">
            <div style="font-size:13px; color:#64748B; font-weight:600;">Incorrect Answers</div>
            <div style="font-size:32px; font-weight:900; color:#E11D48; margin-top:4px;">{wrong}</div>
        </div>
        <div style="background:#FFFFFF; border:1px solid #E2E8F0; border-top:4px solid #0EA5E9; border-radius:16px; padding:16px;">
            <div style="font-size:13px; color:#64748B; font-weight:600;">Overall Accuracy</div>
            <div style="font-size:32px; font-weight:900; color:#0284C7; margin-top:4px;">{accuracy}%</div>
        </div>
    </div>
    """)

    with st.container(border=True):
        st.markdown("#### 🎯 Progress by Math Skill")
        for s in stats:
            wrong_s = s["total"] - s["correct"]
            color = TOPIC_COLORS[s["topic"]]
            render_html(f"""
            <div style="margin:12px 0;">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px; font-size:14px;">
                    <span style="background:{color["bg"]}; color:{color["text"]}; padding:3px 12px; border-radius:999px; font-weight:700;">
                        {color["symbol"]} {s["name"]}
                    </span>
                    <span style="color:#475569;">
                        Correct <strong style="color:#059669;">{s["correct"]}</strong> / Incorrect <strong style="color:#E11D48;">{wrong_s}</strong>
                        &nbsp;·&nbsp; <strong style="color:#0F172A;">{s["accuracy"]}%</strong>
                    </span>
                </div>
                <div style="width:100%; height:12px; background:#F1F5F9; border-radius:999px; overflow:hidden;">
                    <div style="width:{s["accuracy"]}%; height:100%; background:{color["solid"]}; border-radius:999px;"></div>
                </div>
            </div>
            """)

    with st.container(border=True):
        st.markdown("#### 🕒 Recent Practice History")
        recent_records = sorted(
            records, key=lambda r: r.get("timestamp", 0), reverse=True
        )
        if not recent_records:
            st.info(
                "No practice data yet. Click **Load Sample Data** or return **Home** to start practicing."
            )
        else:
            table_rows = []
            for item in recent_records:
                formatted_time = datetime.fromtimestamp(
                    item["timestamp"] / 1000
                ).strftime("%Y-%m-%d %H:%M:%S")
                table_rows.append(
                    {
                        "Question ID": item["questionId"],
                        "Topic": TOPIC_LABELS.get(item["topic"], item["topic"]),
                        "Result": "✅ Correct" if item["isCorrect"] else "❌ Incorrect",
                        "Timestamp": formatted_time,
                    }
                )
            st.dataframe(table_rows, use_container_width=True, hide_index=True)


# RUN APP
st.set_page_config(
    page_title="MathDuo AI - Elementary Math", page_icon="🤖", layout="wide"
)
apply_playful_theme()
init_state()
render_navbar()

if st.session_state.page == "practice":
    render_practice_page()
elif st.session_state.page == "dashboard":
    render_dashboard_page()
else:
    render_home_page()
