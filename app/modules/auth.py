"""
Simple shared-password gate for the team deployment.

This is intentionally minimal (one team-wide password, not per-user
accounts) since Phase 1 just needs to keep the pricing/margin data out of
public reach - not track who did what. The password lives in
.streamlit/secrets.toml locally, or in the Streamlit Community Cloud
"Secrets" dashboard when deployed (never committed to git).
"""
import streamlit as st


def require_password() -> None:
    """Blocks the rest of the app from rendering until the correct password is entered."""
    if st.session_state.get("authenticated"):
        return

    st.title("ChaproNet Estimator")
    st.write("Enter the team password to continue.")

    correct_password = st.secrets.get("app_password")
    if not correct_password:
        st.error(
            "No app_password is configured. Add one to .streamlit/secrets.toml "
            "(locally) or the app's Secrets settings (when deployed)."
        )
        st.stop()

    entered = st.text_input("Password", type="password", key="login_password")
    if st.button("Log In"):
        if entered == correct_password:
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("Incorrect password.")

    st.stop()
