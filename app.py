import logging
import sqlite3
from uuid import UUID, uuid4

import streamlit as st

from ai import AIConfigurationError, AIServiceError
from backend import (
    AnalysisInputError,
    _user_requested_save,
    analyze_code,
    load_chat_history,
    save_chat_turn,
)

logger = logging.getLogger(__name__)
SAMPLE_SORTING_CODE = """def bubble_sort(items):
    for end in range(len(items) - 1, 0, -1):
        for index in range(end):
            if items[index] > items[index + 1]:
                items[index], items[index + 1] = items[index + 1], items[index]
    return items


numbers = [5, 2, 4, 1]
print(bubble_sort(numbers))
"""
SAMPLE_SORTING_QUESTION = "Explain bubble sort time and space complexity."


def get_current_session_id() -> str:
    """Read the session ID from the URL or create a new one."""
    url_session_id = st.query_params.get("session_id", "")
    try:
        session_id = str(UUID(url_session_id))
    except (TypeError, ValueError):
        session_id = str(uuid4())

    if url_session_id != session_id:
        st.query_params["session_id"] = session_id
    return session_id


st.set_page_config(
    page_title="CodeSensei",
    page_icon=":material/school:",
    layout="centered",
)

st.html(
    """
    <style>
    .stApp {
        --primary-color: #4f46e5;
        --background-color: #f8fafc;
        --secondary-background-color: #ffffff;
        --text-color: #0f172a;
        color: #0f172a;
        color-scheme: light;
        font-family: "Segoe UI", "Trebuchet MS", sans-serif;
        background:
            radial-gradient(
                ellipse at 8% 2%,
                rgba(79, 70, 229, 0.09),
                transparent 34rem
            ),
            radial-gradient(
                ellipse at 94% 14%,
                rgba(6, 182, 212, 0.08),
                transparent 32rem
            ),
            linear-gradient(135deg, #f8fafc 0%, #f5f7ff 55%, #faf8ff 100%);
    }

    .cs-hero {
        position: relative;
        isolation: isolate;
        overflow: hidden;
        margin: 0 0 1.6rem;
        padding: clamp(1.5rem, 5vw, 2.8rem);
        border: 1px solid rgba(79, 70, 229, 0.14);
        border-radius: 26px;
        background: linear-gradient(
            125deg,
            #e8f1ff 0%,
            #e9eaff 55%,
            #f1eaff 100%
        );
        box-shadow:
            0 18px 42px rgba(30, 41, 90, 0.1),
            inset 0 1px 0 rgba(255, 255, 255, 0.85);
        color: #0f172a;
        perspective: 1000px;
        transform-style: preserve-3d;
        transition: transform 220ms ease, box-shadow 220ms ease;
        animation: cs-enter 560ms cubic-bezier(0.2, 0.7, 0.2, 1) both;
    }

    .cs-hero::after {
        position: absolute;
        z-index: 0;
        top: -6rem;
        right: -3rem;
        width: 17rem;
        height: 17rem;
        border: 1px solid rgba(255, 255, 255, 0.8);
        border-radius: 50%;
        background: radial-gradient(
            circle at 35% 35%,
            rgba(255, 255, 255, 0.72),
            rgba(6, 182, 212, 0.16) 68%,
            transparent 70%
        );
        box-shadow: inset -14px -10px 24px rgba(79, 70, 229, 0.1);
        content: "";
        pointer-events: none;
        transform: translateZ(24px) rotateY(-16deg);
        animation: cs-float 7s ease-in-out infinite alternate;
    }

    .cs-hero > * {
        position: relative;
        z-index: 1;
    }

    .cs-hero__eyebrow {
        margin: 0 0 0.7rem;
        color: #7c3aed;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
    }

    .cs-hero h1 {
        max-width: 14ch;
        margin: 0;
        color: #0f172a;
        font-family: "Segoe UI", "Trebuchet MS", sans-serif;
        font-size: clamp(2.1rem, 5vw, 3.5rem);
        font-weight: 750;
        letter-spacing: -0.045em;
        line-height: 1.06;
    }

    .cs-hero__description {
        max-width: 58ch;
        margin: 1rem 0 0;
        color: #334155;
        font-size: clamp(1rem, 2vw, 1.12rem);
        line-height: 1.65;
    }

    .cs-hero__features {
        display: flex;
        flex-wrap: wrap;
        gap: 0.55rem;
        margin-top: 1.35rem;
    }

    .cs-hero__feature {
        padding: 0.42rem 0.75rem;
        border: 1px solid rgba(79, 70, 229, 0.14);
        border-radius: 999px;
        background: rgba(255, 255, 255, 0.82);
        color: #1e293b;
        font-size: 0.84rem;
        font-weight: 600;
        box-shadow: 0 3px 10px rgba(30, 41, 90, 0.06);
    }

    .stApp h1,
    .stApp h2,
    .stApp h3 {
        color: #0f172a;
    }

    .st-key-load_sample_code button,
    .st-key-analyze_code_submit button {
        min-height: 3rem;
        border: 1px solid #c7d2fe;
        border-radius: 14px;
        color: #312e81;
        font-weight: 650;
        transition:
            transform 180ms ease,
            border-color 180ms ease,
            box-shadow 180ms ease,
            background-color 180ms ease;
    }

    .st-key-load_sample_code button {
        background: linear-gradient(110deg, #eff6ff, #f5f3ff) !important;
    }

    .st-key-analyze_code_submit button {
        border-color: #4338ca !important;
        background: #4f46e5 !important;
        color: #ffffff !important;
        box-shadow: 0 7px 18px rgba(79, 70, 229, 0.22);
    }

    .st-key-load_sample_code button:hover,
    .st-key-analyze_code_submit button:hover {
        transform: translateY(-2px) scale(1.01);
        border-color: #4338ca;
        box-shadow: 0 11px 22px rgba(79, 70, 229, 0.24);
    }

    .st-key-analyze_code_submit button:hover {
        background: #4338ca !important;
    }

    .st-key-load_sample_code button:focus-visible,
    .st-key-analyze_code_submit button:focus-visible {
        outline: 3px solid #0e7490;
        outline-offset: 3px;
    }

    .st-key-code_input textarea,
    .st-key-question_input input {
        border: 1px solid #cbd5e1;
        border-radius: 13px;
        background-color: #ffffff;
        color: #0f172a;
        transition: border-color 160ms ease, box-shadow 160ms ease;
    }

    .st-key-code_input textarea {
        font-family: "Cascadia Code", "SFMono-Regular", Consolas, monospace;
    }

    .st-key-code_input textarea:focus,
    .st-key-question_input input:focus {
        border-color: #4f46e5;
        box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.16);
    }

    .st-key-code_input textarea::placeholder,
    .st-key-question_input input::placeholder {
        color: #64748b;
    }

    .st-key-analyzer_form {
        border-color: #e2e8f0;
        border-radius: 20px;
        background: #ffffff;
        box-shadow: 0 10px 28px rgba(15, 23, 42, 0.07);
    }

    .st-key-analysis_panel {
        padding: clamp(1rem, 3vw, 1.6rem);
        border: 1px solid #e0e7ff;
        border-radius: 22px;
        background: linear-gradient(
            145deg,
            #ffffff,
            #f5f7ff
        );
        box-shadow: 0 14px 34px rgba(15, 23, 42, 0.09);
    }

    .st-key-time_complexity_card,
    .st-key-space_complexity_card {
        border-color: #dbeafe;
        border-radius: 16px;
        background: linear-gradient(135deg, #ffffff, #f0f9ff);
        box-shadow: 0 6px 18px rgba(15, 23, 42, 0.05);
        transition: transform 180ms ease, box-shadow 180ms ease;
    }

    .stApp a {
        color: #4338ca;
        text-decoration-color: rgba(67, 56, 202, 0.4);
        text-underline-offset: 0.16em;
    }

    .stApp details {
        border-color: #e0e7ff;
        border-radius: 16px;
        background: #ffffff;
    }

    @keyframes cs-enter {
        from {
            opacity: 0;
        }
        to {
            opacity: 1;
        }
    }

    @keyframes cs-float {
        from {
            transform: translate3d(0, 0, 24px) rotateY(-16deg) rotateZ(-4deg);
        }
        to {
            transform: translate3d(-8px, 10px, 34px) rotateY(8deg) rotateZ(5deg);
        }
    }

    @media (min-width: 641px) and (max-width: 900px) {
        .cs-hero {
            padding: 2rem;
        }
    }

    @media (max-width: 640px) {
        .cs-hero {
            padding: 1.35rem 1.2rem;
            border-radius: 20px;
        }

        .cs-hero h1 {
            font-size: clamp(1.9rem, 10vw, 2.5rem);
        }

        .cs-hero__features {
            gap: 0.4rem;
        }

        .cs-hero__feature {
            font-size: 0.78rem;
        }
    }

    @media (hover: hover) and (prefers-reduced-motion: no-preference) {
        .cs-hero:hover,
        .st-key-analyzer_form:hover,
        .st-key-analysis_panel:hover {
            transform: perspective(1000px) rotateX(0.7deg) translateY(-2px);
            box-shadow: 0 18px 38px rgba(15, 23, 42, 0.13);
        }

        .st-key-analyzer_form,
        .st-key-analysis_panel {
            transition: transform 220ms ease, box-shadow 220ms ease;
        }

        .st-key-time_complexity_card:hover,
        .st-key-space_complexity_card:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 24px rgba(6, 182, 212, 0.12);
        }
    }

    @media (prefers-reduced-motion: reduce) {
        .cs-hero,
        .cs-hero::after {
            animation: none;
        }

        .cs-hero {
            transition: none;
        }

        .st-key-load_sample_code button,
        .st-key-analyze_code_submit button,
        .st-key-code_input textarea,
        .st-key-question_input input,
        .st-key-analyzer_form,
        .st-key-analysis_panel,
        .st-key-time_complexity_card,
        .st-key-space_complexity_card {
            transition: none;
        }

        .cs-hero:hover,
        .st-key-load_sample_code button:hover,
        .st-key-analyze_code_submit button:hover,
        .st-key-analyzer_form:hover,
        .st-key-analysis_panel:hover {
            transform: none;
        }
    }
    </style>
    """
)

st.html(
    """
    <section class="cs-hero" aria-labelledby="codesensei-hero-title">
        <p class="cs-hero__eyebrow">AI-assisted code learning</p>
        <h1 id="codesensei-hero-title">Understand your code. Build confidence.</h1>
        <p class="cs-hero__description">
            Get a clear explanation, explore complexity, and discover practical
            improvements — without executing your code.
        </p>
        <div class="cs-hero__features" aria-label="CodeSensei features">
            <span class="cs-hero__feature">Plain-English explanations</span>
            <span class="cs-hero__feature">Local learning notes</span>
            <span class="cs-hero__feature">No code execution</span>
        </div>
    </section>
    """
)

st.caption(
    "Code in any programming language is accepted. Explanations for languages "
    "other than Python are best-effort. Do not paste passwords, API keys, or private code."
)

session_id = get_current_session_id()
try:
    chat_history = load_chat_history(session_id)
except sqlite3.Error as error:
    logger.error("Chat history load failed (%s).", type(error).__name__)
    chat_history = []
    st.warning(
        "Chat history is temporarily unavailable. You can still analyze code."
    )

if chat_history:
    with st.expander(
        "Recent conversation",
        expanded=False,
        icon=":material/history:",
    ):
        for message in chat_history:
            avatar = (
                ":material/school:"
                if message["role"] == "assistant"
                else ":material/person:"
            )
            with st.chat_message(message["role"], avatar=avatar):
                if message["role"] == "assistant":
                    st.markdown(message["content"])
                else:
                    st.text(message["content"])

if "code_input" not in st.session_state:
    st.session_state["code_input"] = ""
if "question_input" not in st.session_state:
    st.session_state["question_input"] = ""

if st.button(
    "Load sample sorting program",
    icon=":material/code:",
    key="load_sample_code",
    width="stretch",
):
    st.session_state["code_input"] = SAMPLE_SORTING_CODE
    st.session_state["question_input"] = SAMPLE_SORTING_QUESTION
st.caption("The sample is provided for explanation only; CodeSensei does not run it.")

with st.form("analyzer_form", border=True):
    code = st.text_area(
        "Your code",
        height=240,
        placeholder="Paste your code here...",
        key="code_input",
    )
    question = st.text_input(
        "Optional question",
        placeholder="For example: What is the time complexity?",
        key="question_input",
    )
    submitted = st.form_submit_button(
        "Analyze code",
        type="primary",
        icon=":material/auto_awesome:",
        key="analyze_code_submit",
        width="stretch",
    )

st.subheader("Your analysis", icon=":material/auto_awesome:")

if submitted:
    with st.container(border=True, key="analysis_panel"):
        try:
            structured_output = not _user_requested_save(question)
            result = analyze_code(
                code,
                question,
                session_id,
                structured_output=structured_output,
            )
        except AnalysisInputError as error:
            st.error(str(error), icon=":material/error:")
        except (AIConfigurationError, AIServiceError) as error:
            st.error(str(error), icon=":material/error:")
        except Exception as error:
            logger.error("Analysis request failed (%s).", type(error).__name__)
            st.error(
                "The analysis could not be completed. Please try again.",
                icon=":material/error:",
            )
        else:
            if "summary" in result:
                st.subheader("Summary", icon=":material/summarize:")
                st.write(result["summary"])

                st.subheader("Explanation", icon=":material/menu_book:")
                st.markdown(result["explanation"])

                time_column, space_column = st.columns(2, gap="medium")
                with time_column.container(
                    border=True,
                    key="time_complexity_card",
                ):
                    st.caption("Time complexity")
                    st.write(result["time_complexity"])
                with space_column.container(
                    border=True,
                    key="space_complexity_card",
                ):
                    st.caption("Auxiliary space")
                    st.write(result["space_complexity"])

                st.subheader("Suggestions", icon=":material/lightbulb:")
                if result["suggestions"]:
                    for suggestion in result["suggestions"]:
                        st.markdown(f"- {suggestion}")
                else:
                    st.write("No specific improvements were suggested.")

                st.subheader("References", icon=":material/library_books:")
                if result["references"]:
                    for reference in result["references"]:
                        st.markdown(f"- `{reference}`")
                else:
                    st.caption("No local learning notes were retrieved.")
            elif result["answer"]:
                st.markdown(result["answer"])

            if result["answer"]:
                user_message = f"Code:\n{code}"
                if question.strip():
                    user_message += f"\n\nQuestion:\n{question.strip()}"
                try:
                    save_chat_turn(session_id, user_message, result["answer"])
                except sqlite3.Error as error:
                    logger.error(
                        "Chat history save failed (%s).", type(error).__name__
                    )
                    st.error(
                        "The analysis was generated, but it could not be saved to chat history.",
                        icon=":material/error:",
                    )

            if "analysis_id" in result:
                st.success(
                    f"Analysis saved. ID: {result['analysis_id']}",
                    icon=":material/check_circle:",
                )
            elif "save_error" in result:
                st.error(result["save_error"], icon=":material/error:")
