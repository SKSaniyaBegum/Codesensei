# CodeSensei Final Demo Script

**Target runtime:** 4 minutes 30 seconds, including AI response waits.  
**Speaker labels:** The four project roles are used because personal names are not listed in the project documentation.  
**Demo mode:** Run the app locally with its configured Gemini key. No Streamlit Community Cloud URL has been verified.

## Before the timer

- Start the app using `python -m streamlit run app.py`.
- Use only the bundled sorting sample. Do not show API keys or private code.
- If an AI request or save fails, state that it failed; do not claim an answer was grounded or saved unless the UI confirms it.

## Timed demo

### 0:00–0:45 — Member 1: Frontend & Documentation

**Action:** Click **Load sample sorting program**, then **Analyze code**.

**Say:** “CodeSensei presents a bubble-sort example in a readable analysis screen. The sample is sent for explanation only; the app does not execute it. I worked on the Streamlit workflow, sample button, and result layout.”

### 0:45–1:45 — Member 2: AI / Prompt Engineer

**Action:** In **Optional question**, enter: “According to the local sorting notes, how does bubble sort work, and what is its worst-case time complexity?” Click **Analyze code**. Point to **References** if `sorting_algorithms.md` is listed.

**Say:** “The local sorting note describes adjacent comparisons and swaps, and explains why bubble sort has quadratic worst-case time. The reference label shows which local note was retrieved. I worked on the teaching prompt, keyword retrieval, and team-authored learning notes.”

**If the source is not listed:** Do not call the answer document-grounded; say that no local reference was shown.

### 1:45–3:20 — Member 3: Backend & Database

**Action:** Point to the complexity estimate. Then enter “Please save this analysis.” in **Optional question** and click **Analyze code**. Point to the save ID only if the success message appears.

**Say:** “For a general input of n items, these nested passes take O(n²) time. This version has no early-exit check, so even sorted input still takes O(n²); its auxiliary space is O(1). I worked on the shared backend, SQLite persistence, and validation for the save tool. A save is confirmed only when the app returns a success message and record ID.”

**If saving fails:** Say, “The analysis was not saved,” and do not report an ID.

### 3:20–4:30 — Member 4: Team Lead

**Action:** Close on the app’s safety note and state the deployment status.

**Say:** “This is a learning aid: explanations and complexity estimates are best-effort, and the local notes focus on Python and data structures and algorithms. CodeSensei does not execute or compile pasted code. SQLite is for this local workshop demo, and we have not verified a Streamlit Community Cloud deployment, so we are not presenting a live deployment URL. I coordinated the API, error handling, and release-readiness work.”

## Rehearsal check

Use a timer and follow the actions in order. Keep the whole walkthrough under five minutes, including response waits. Each member should be able to explain the contribution named in their part. If a response or confirmation is missing, use the stated fallback rather than claiming success.
