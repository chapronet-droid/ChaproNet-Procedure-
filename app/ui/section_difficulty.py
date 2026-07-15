"""
Section 6: Installation Difficulty.

Check every condition present at the site. The overall Installation
Difficulty Multiplier used in the pricing formula is the MAXIMUM
multiplier among everything checked here (see calculations.py docstring
for why). Multipliers themselves are configurable in
data/difficulty_multipliers.json.
"""
import streamlit as st

from modules.config_loader import load_difficulty_multipliers
from modules.calculations import calculate_difficulty_multiplier


def render():
    difficulty_config = load_difficulty_multipliers()
    conditions = difficulty_config["conditions"]
    selected = st.session_state.estimate["difficulty"]["selected_conditions"]

    st.write("Check every condition present at this site. Multipliers are configured in `data/difficulty_multipliers.json`.")

    ref = difficulty_config["reference_levels"]
    st.caption(
        f"Reference levels - Standard: {ref['standard_installation']}x | "
        f"Moderate: {ref['moderate_difficulty']}x | "
        f"Difficult: {ref['difficult_installation']}x | "
        f"Very Difficult: {ref['very_difficult_installation']}x"
    )

    new_selection = []
    cols = st.columns(2)
    condition_items = list(conditions.items())
    for i, (key, info) in enumerate(condition_items):
        with cols[i % 2]:
            checked = st.checkbox(
                f"{info['label']}  ({info['multiplier']}x)",
                value=key in selected,
                key=f"difficulty_{key}",
            )
            if checked:
                new_selection.append(key)

    st.session_state.estimate["difficulty"]["selected_conditions"] = new_selection

    overall_multiplier = calculate_difficulty_multiplier(new_selection, difficulty_config)
    st.divider()
    st.metric("Overall Installation Difficulty Multiplier", f"{overall_multiplier}x")
