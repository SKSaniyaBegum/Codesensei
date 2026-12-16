import logging
import sqlite3
from uuid import UUID, uuid4

import streamlit as st

from ai import AIConfigurationError, AIServiceError
from backend import (
    AnalysisInputError,
    analyze_code,
    load_chat_history,
    save_chat_turn,
)

logger = logging.getLogger(__name__)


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
    st.subheader("Recent conversation")
    for message in chat_history:
        with st.chat_message(message["role"]):
            st.text(message["content"])

with st.form("analyzer_form"):
    code = st.text_area(
        "Your code",
        height=240,
        placeholder="Paste your code here...",
    )
    question = st.text_input(
        "Optional question",
        placeholder="For example: What is the time complexity?",
    )
    submitted = st.form_submit_button("Analyze code")

st.subheader("Analysis")

if submitted:
    try:
        result = analyze_code(code, question, session_id)
    except AnalysisInputError as error:
        st.error(str(error))
    except (AIConfigurationError, AIServiceError) as error:
        st.error(str(error))
    except Exception as error:
        logger.error("Analysis request failed (%s).", type(error).__name__)
        st.error("The analysis could not be completed. Please try again.")
    else:
        if result["answer"]:
            st.markdown(result["answer"])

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
