import streamlit as st

from ai import AIConfigurationError, AIServiceError
from backend import AnalysisInputError, analyze_code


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
        result = analyze_code(code, question)
    except AnalysisInputError as error:
        st.error(str(error))
    except (AIConfigurationError, AIServiceError) as error:
        st.error(str(error))
    else:
        st.markdown(result["answer"])
