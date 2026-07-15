"""Section 13: Internal Estimate Summary - full cost/margin detail for office use only."""
import streamlit as st

from modules.estimate_engine import compute_full_pricing
from modules.validation import ValidationError
from modules.internal_report import generate_internal_report
from modules.config_loader import PROJECT_ROOT


def render():
    estimate = st.session_state.estimate

    try:
        results = compute_full_pricing(estimate)
    except ValidationError as e:
        st.error(f"Cannot generate internal report: {e}")
        return

    estimate_number = st.session_state.get("estimate_number") or "DRAFT (not yet saved)"

    report_text = generate_internal_report(
        estimate=estimate,
        estimate_number=estimate_number,
        pricing_result=results["pricing_result"],
        labor_result=results["labor_result"],
        materials_result=results["materials_result"],
        risk_result=results["risk_result"],
        warnings=results["warnings"],
    )

    st.text_area("Internal Report Preview", value=report_text, height=600)

    col1, col2 = st.columns(2)
    with col1:
        st.download_button("Download Internal Report (.txt)", data=report_text, file_name=f"{estimate_number}_internal_report.txt")
    with col2:
        if st.button("Save Internal Report to output/ folder"):
            output_dir = PROJECT_ROOT / "output"
            output_dir.mkdir(parents=True, exist_ok=True)
            safe_name = (estimate["client"]["client_name"] or "estimate").replace(" ", "_")
            file_path = output_dir / f"{safe_name}_internal_report.txt"
            file_path.write_text(report_text, encoding="utf-8")
            st.success(f"Saved to {file_path}")
