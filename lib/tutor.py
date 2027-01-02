# Socratic AI Tutor: connects NLP Pipeline + Gemini API + Offline Fallback
import os
import re

from data.questions import ALL_QUESTIONS
from lib.nlp import (
    analyze_student_message,
    build_socratic_policy_prompt,
    check_answer_leak,
)

# Load environment variables from .env if python-dotenv is installed
try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass


def format_plain_math(text):
    """Convert common LaTeX symbols into clean plain math characters."""
    result = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"\1/\2", text)
    result = re.sub(r"\\text\{([^{}]*)\}", r"\1", result)
    result = result.replace(r"\times", "x").replace(r"\div", "÷").replace("$", "")
    return result


def build_fallback_reply(hints, hint_index=0, student_answer="", leak_blocked=False):
    """Offline fallback hints when GEMINI_API_KEY is missing, network fails, or a leak is blocked."""
    valid_hints = [h.strip() for h in hints if isinstance(h, str) and h.strip()]

    if valid_hints:
        index = min(max(hint_index, 0), len(valid_hints) - 1)
        hint_text = valid_hints[index]

        if leak_blocked:
            opener = "I can't give away the final answer just yet, so let's take it one step at a time: "
        elif student_answer.strip():
            opener = f'Thanks for trying "{student_answer.strip()}"! '
        else:
            opener = "No worries! Here is a helpful step to get you started: "

        return f"{opener}{hint_text} What do you think we should do next?"

    if student_answer.strip():
        return (
            f'I see you chose "{student_answer.strip()}". Try re-reading the problem and checking '
            "how the numbers connect (should we put groups together or share them equally)?"
        )

    return (
        "Try reading the problem slowly and spotting the important numbers. "
        "If you picture this problem using candies or blocks, how would you arrange them?"
    )


def find_correct_answer(question_id="", question_text=""):
    """Look up the correct answer on the server side from ALL_QUESTIONS."""
    if question_id:
        for q in ALL_QUESTIONS:
            if q["id"] == question_id:
                return str(q["correctAnswer"])

    if question_text:
        clean_q = question_text.replace("$", "").strip()
        for q in ALL_QUESTIONS:
            if q["question"].replace("$", "").strip() == clean_q:
                return str(q["correctAnswer"])

    return None


def ask_ai_tutor(
    question, hints=None, student_answer="", messages=None, question_id=""
):
    """Main handler for one turn of conversation with the Socratic AI Tutor."""
    problem_text = question.strip()
    hint_list = hints if hints else []
    selected_answer = student_answer.strip()
    history = messages if messages else []

    if not problem_text:
        return {
            "reply": "There is no active question right now. Pick a math question on the screen and ask me anytime!",
            "isFallback": True,
            "nlp": None,
        }

    # Count student turns for Socratic policy, and count prior fallback hints for progressive offline hints
    student_messages = [
        m["text"]
        for m in history
        if m.get("role") == "user" and m.get("text", "").strip()
    ]
    turn_count = len(student_messages)
    hint_index = sum(
        1 for m in history if m.get("role") == "assistant" and m.get("isFallback")
    )
    latest_message = student_messages[-1] if student_messages else ""

    # 1. Input NLP: intent classification + number extraction + prompt-injection detection
    analysis = analyze_student_message(latest_message)
    correct_answer = find_correct_answer(question_id, problem_text)
    nlp_info = {
        "intent": analysis["intent"],
        "extractedNumbers": analysis["extractedNumbers"],
        "isPromptInjection": analysis["isPromptInjection"],
        "leakBlocked": False,
    }

    # 2. If GEMINI_API_KEY is not configured, use offline fallback mode
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "your_api_key_here":
        return {
            "reply": build_fallback_reply(hint_list, hint_index, selected_answer),
            "isFallback": True,
            "nlp": nlp_info,
        }

    # 3. Call Gemini API with dynamic Socratic policy
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)
        hints_block = (
            "\n".join(f"{i + 1}. {h}" for i, h in enumerate(hint_list))
            if hint_list
            else "No preset hints."
        )
        policy = build_socratic_policy_prompt(analysis, turn_count)

        system_instruction = (
            "You are a friendly elementary school math tutor who speaks clear, encouraging English.\n"
            "MANDATORY RULES:\n"
            "- NEVER state the final answer or directly confirm if a guess is right or wrong.\n"
            "- Write numbers and math signs plainly (for example: 4 + 5, 7 x 6). NEVER use $ signs or LaTeX.\n"
            "- Use kid-friendly everyday examples (candies, apples, blocks), keep replies to 2-4 short sentences, "
            "and always end with 1 guiding question.\n\n"
            f"NLP strategy for this turn:\n{policy}\n\n"
            f"Current problem: {problem_text}\n"
            f"Reference hints:\n{hints_block}\n"
            f"{'Student selected answer: ' + selected_answer if selected_answer else 'The student has not selected an answer yet.'}"
        )

        # Send up to the last 10 messages for context
        contents = []
        for m in history[-10:]:
            text = m.get("text", "").strip()
            if text:
                role = "user" if m.get("role") == "user" else "model"
                contents.append(
                    types.Content(role=role, parts=[types.Part.from_text(text=text)])
                )

        if not contents or contents[-1].role != "user":
            contents.append(
                types.Content(
                    role="user",
                    parts=[
                        types.Part.from_text(
                            text="I am stuck on this problem. Can you give me a hint?"
                        )
                    ],
                )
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

        reply_text = format_plain_math((response.text or "").strip())
        if not reply_text:
            return {
                "reply": build_fallback_reply(hint_list, hint_index, selected_answer),
                "isFallback": True,
                "nlp": nlp_info,
            }

        # 4. Output Guardrail: block if the AI accidentally revealed the answer
        guard = check_answer_leak(reply_text, correct_answer, problem_text)
        if guard["leakBlocked"]:
            nlp_info["leakBlocked"] = True
            return {
                "reply": build_fallback_reply(
                    hint_list, hint_index, selected_answer, leak_blocked=True
                ),
                "isFallback": True,
                "nlp": nlp_info,
            }

        return {"reply": reply_text, "isFallback": False, "nlp": nlp_info}

    except Exception as err:
        print("Error calling Gemini API:", err)
        return {
            "reply": build_fallback_reply(hint_list, hint_index, selected_answer),
            "isFallback": True,
            "nlp": nlp_info,
        }
