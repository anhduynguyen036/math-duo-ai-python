# MathDuo AI - Elementary Math Practice with Socratic AI Tutor

A web application built with **Python + Streamlit** that helps elementary school students (Grades 1-5) practice 5 core math skills (**Addition, Subtraction, Multiplication, Division, and Word Problems**) plus a **Mixed Review** mode, powered by a **Socratic AI Tutor**, a **5-step NLP Pipeline**, and a **Learning Progress Dashboard** for parents and teachers.

## Key Features

- **Structured Practice & Mixed Review:** A bank of **60 math questions** (5 topics x 12 questions) plus a shuffled **Mixed Review** mode combining `+`, `-`, `x`, `÷`, and Word Problems. Filter by **Grade (1-5)** and **Difficulty (`Easy / Medium / Hard`)**, get instant green/red visual answer feedback, and celebrate scores `>= 90%` with balloons.
- **Socratic AI Tutor (Never Gives Away Answers):** Guides students step by step using kid-friendly everyday examples (candies, apples, blocks) and includes an **offline fallback hint mode** when no API key is configured or the network is unavailable.
- **5-Step NLP Pipeline (`lib/nlp.py`):**
  1. Text preprocessing & normalization (`normalize_text`).
  2. Number entity extraction for digits and English number words `0..99` (`extract_numbers_from_text`).
  3. **6-intent classification** and prompt-injection detection (`analyze_student_message`).
  4. Dynamic Socratic dialogue policy by intent and turn count (`build_socratic_policy_prompt`).
  5. Output Guardrail (`check_answer_leak`) that blocks accidental answer leaks in both digits and words.
- **Learning Progress Dashboard:** 4 summary metric cards, color-coded progress bars across all 5 math skills (including attempts from Mixed Review mapped to their real skill), recent practice history table, and **Load Sample Data** / **Clear Data** buttons (persisted in `data/progress.json`).

## Project Structure

```text
math-duo-ai-python/
├── .streamlit/
│   └── config.toml       # Light pastel theme configuration
├── app.py                # 3 screens: Home, Practice (+ Socratic AI Chat), Dashboard
├── data/
│   └── questions.py      # 60 elementary math questions (5 topics x 12 questions)
├── lib/
│   ├── nlp.py            # 5-step NLP pipeline (normalize, numbers, intent, policy, guardrail)
│   ├── tutor.py          # Gemini API (gemini-2.5-flash) integration + offline fallback
│   └── progress.py       # JSON persistence in data/progress.json
├── test_nlp.py           # Automated unit tests for data, NLP, guardrail, progress, fallback
└── requirements.txt      # Python dependencies
```

## Setup & Run

1. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
2. *(Optional, for live Gemini responses)* Create a `.env` file in the project root and add your `GEMINI_API_KEY`:
   ```env
   GEMINI_API_KEY=your_api_key_here
   ```
   *(Without an API key, the app still works fully in offline fallback hint mode.)*
3. Run automated unit tests:
   ```powershell
   python test_nlp.py
   ```
4. Launch the Streamlit app:
   ```powershell
   streamlit run app.py --server.headless true
   ```
   Then open `http://localhost:8501` in your browser.
