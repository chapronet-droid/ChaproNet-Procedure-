"""Section 10: Risk Questions and scoring."""
import streamlit as st

from modules.config_loader import load_risk_config
from modules.risk import calculate_risk


def render():
    risk_config = load_risk_config()
    risk_state = st.session_state.estimate["risk"]
    answers = risk_state["answers"]

    st.write("Answer every question based on current site conditions.")

    for q in risk_config["questions"]:
        current = answers.get(q["key"])
        idx = 0 if current == "Yes" else (1 if current == "No" else None)
        choice = st.radio(
            q["text"], ["Yes", "No"], index=idx if idx is not None else None,
            horizontal=True, key=f"risk_{q['key']}",
        )
        answers[q["key"]] = choice

    result = calculate_risk(answers, risk_config)

    st.divider()
    col1, col2, col3 = st.columns(3)
    col1.metric("Risk Score", f"{result.score} / {result.max_possible_score}")
    col2.metric("Risk Level", result.level)
    col3.metric("Recommended Contingency", f"{result.recommended_contingency_pct:.0%}")

    if result.unanswered_keys:
        st.warning(f"{len(result.unanswered_keys)} question(s) still unanswered.")

    if result.requires_management_review:
        st.error("Risk level is Very High. This estimate requires management review before it is sent to the client.")

    st.subheader("Contingency Override")
    use_override = st.checkbox("Override the recommended contingency percentage", value=risk_state["contingency_override"] is not None)
    if use_override:
        override_val = st.slider(
            "Contingency % (override)", 0.0, 0.40,
            value=float(risk_state["contingency_override"] if risk_state["contingency_override"] is not None else result.recommended_contingency_pct),
            step=0.01,
        )
        risk_state["contingency_override"] = override_val
    else:
        risk_state["contingency_override"] = None
