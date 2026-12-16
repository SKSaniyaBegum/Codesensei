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


st.set_page_config(page_title="CodeSensei")

st.title("CodeSensei - Understand Any Code")
st.write(
    "Paste a code sample and add an optional question. "
    "CodeSensei is designed to explain code without running it."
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
    with st.expander("Recent conversation", expanded=False):
        for message in chat_history:
            with st.chat_message(message["role"]):
                if message["role"] == "assistant":
                    st.markdown(message["content"])
                else:
                    st.text(message["content"])

if "code_input" not in st.session_state:
    st.session_state["code_input"] = ""
if "question_input" not in st.session_state:
    st.session_state["question_input"] = ""

if st.button("Load sample sorting program"):
    st.session_state["code_input"] = SAMPLE_SORTING_CODE
    st.session_state["question_input"] = SAMPLE_SORTING_QUESTION
st.caption("The sample is provided for explanation only; CodeSensei does not run it.")

with st.form("analyzer_form"):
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
    submitted = st.form_submit_button("Analyze code")

st.subheader("Analysis")

if submitted:
    try:
        structured_output = not _user_requested_save(question)
        result = analyze_code(
            code,
            question,
            session_id,
            structured_output=structured_output,
        )
    except AnalysisInputError as error:
        st.error(str(error))
    except (AIConfigurationError, AIServiceError) as error:
        st.error(str(error))
    except Exception as error:
        logger.error("Analysis request failed (%s).", type(error).__name__)
        st.error("The analysis could not be completed. Please try again.")
    else:
        if "summary" in result:
            st.subheader("Summary")
            st.write(result["summary"])

            st.subheader("Explanation")
            st.markdown(result["explanation"])

            time_column, space_column = st.columns(2)
            with time_column:
                st.markdown("**Time complexity**")
                st.write(result["time_complexity"])
            with space_column:
                st.markdown("**Auxiliary space**")
                st.write(result["space_complexity"])

            st.subheader("Suggestions")
            if result["suggestions"]:
                for suggestion in result["suggestions"]:
                    st.markdown(f"- {suggestion}")
            else:
                st.write("No specific improvements were suggested.")

            st.subheader("References")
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
                logger.error("Chat history save failed (%s).", type(error).__name__)
                st.error(
                    "The analysis was generated, but it could not be saved to chat history."
                )

        if "analysis_id" in result:
            st.success(f"Analysis saved. ID: {result['analysis_id']}")
        elif "save_error" in result:
            st.error(result["save_error"])
