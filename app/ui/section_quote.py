"""Section 12: Customer-facing Quote Summary. No internal costs/margins ever appear here."""
import streamlit as st
from pathlib import Path

from modules.estimate_engine import compute_full_pricing
from modules.validation import ValidationError
from modules.quote_generator import generate_customer_quote
from modules.config_loader import PROJECT_ROOT


def render():
    estimate = st.session_state.estimate
    extras = estimate["quote_extras"]

    try:
        results = compute_full_pricing(estimate)
    except ValidationError as e:
        st.error(f"Cannot generate quote: {e}")
        return

    with st.expander("Customize Quote Text (optional)"):
        extras["exclusions"] = st.text_area("Exclusions (blank = use standard text)", value=extras["exclusions"])
        extras["assumptions"] = st.text_area("Assumptions (blank = use standard text)", value=extras["assumptions"])
        extras["warranty_text"] = st.text_area("Warranty (blank = use standard text)", value=extras["warranty_text"])
        extras["payment_schedule_text"] = st.text_area("Payment Schedule (blank = use standard text)", value=extras["payment_schedule_text"])
        extras["optional_upgrades_text"] = st.text_area("Optional Upgrades", value=extras["optional_upgrades_text"])
        extras["project_schedule_text"] = st.text_area("Project Schedule (blank = use standard text)", value=extras["project_schedule_text"])

    quote_text = generate_customer_quote(
        estimate=estimate,
        materials_line_items=estimate["materials"]["line_items"],
        recommended_price=results["pricing_result"].target_price,
        exclusions=extras["exclusions"] or None,
        assumptions=extras["assumptions"] or None,
        warranty_text=extras["warranty_text"] or None,
        payment_schedule_text=extras["payment_schedule_text"] or None,
        optional_upgrades_text=extras["optional_upgrades_text"] or None,
        project_schedule_text=extras["project_schedule_text"] or None,
    )

    st.text_area("Customer Quote Preview", value=quote_text, height=500)

    col1, col2 = st.columns(2)
    with col1:
        st.download_button("Download Quote (.txt)", data=quote_text, file_name=f"{estimate['client']['client_name'] or 'quote'}_proposal.txt")
    with col2:
        if st.button("Save Quote to output/ folder"):
            output_dir = PROJECT_ROOT / "output"
            output_dir.mkdir(parents=True, exist_ok=True)
            safe_name = (estimate["client"]["client_name"] or "quote").replace(" ", "_")
            file_path = output_dir / f"{safe_name}_customer_quote.txt"
            file_path.write_text(quote_text, encoding="utf-8")
            st.success(f"Saved to {file_path}")
