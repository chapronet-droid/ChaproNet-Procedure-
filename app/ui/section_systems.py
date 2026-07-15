"""Section 2: System Selection. Controls which sections 3-5 show which questions."""
import streamlit as st

ALL_SYSTEMS = [
    "CCTV",
    "Access Control",
    "Intercom",
    "Networking/Wi-Fi",
    "Structured Cabling",
    "Audio/Video",
    "Service or Repair",
]


def render():
    st.write("Select every system this project involves. Only the matching questions will appear in the sections below.")
    selected = st.session_state.estimate["systems_selected"]

    cols = st.columns(2)
    new_selection = []
    for i, system in enumerate(ALL_SYSTEMS):
        with cols[i % 2]:
            checked = st.checkbox(system, value=system in selected, key=f"system_checkbox_{system}")
            if checked:
                new_selection.append(system)

    st.session_state.estimate["systems_selected"] = new_selection

    if not new_selection:
        st.warning("Select at least one system to continue.")
    else:
        st.success(f"Selected: {', '.join(new_selection)}")
