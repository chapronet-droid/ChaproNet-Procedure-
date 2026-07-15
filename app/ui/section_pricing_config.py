"""
Section 9: Pricing Formula configuration.

Defaults load from data/pricing_config.json but can be overridden per
estimate here. Gross margin inputs are hard-capped in the UI (slider max)
and re-validated in modules.validation so a margin >= 100% can never reach
the pricing formula and divide by zero.
"""
import streamlit as st

from modules.config_loader import load_pricing_config
from modules.validation import ValidationError, validate_margin_pct, validate_margin_ordering


def render():
    defaults = load_pricing_config()
    overrides = st.session_state.estimate["pricing_overrides"]

    # Seed overrides from the config file defaults the first time this estimate touches this section.
    for key, value in defaults.items():
        overrides.setdefault(key, value)

    max_margin = defaults["max_allowed_gross_margin_pct"]

    st.subheader("Markup vs. Margin")
    st.caption(
        "Markup is a cost-plus percentage applied to materials before the overall project margin is applied. "
        "Gross margin is (Selling Price - Cost) / Selling Price - the percentage of the final price that is profit."
    )
    overrides["material_markup_pct"] = st.slider("Material Markup %", 0.0, 1.0, value=float(overrides["material_markup_pct"]), step=0.01, format="%.0f%%")

    col1, col2 = st.columns(2)
    with col1:
        overrides["minimum_gross_margin_pct"] = st.slider(
            "Minimum Acceptable Gross Margin %", 0.0, max_margin, value=float(overrides["minimum_gross_margin_pct"]), step=0.01
        )
    with col2:
        overrides["target_gross_margin_pct"] = st.slider(
            "Target Gross Margin %", 0.0, max_margin, value=float(overrides["target_gross_margin_pct"]), step=0.01
        )

    overrides["premium_price_adder_pct"] = st.slider(
        "Premium Price Adder % (on top of target price)", 0.0, 0.50, value=float(overrides["premium_price_adder_pct"]), step=0.01
    )

    try:
        validate_margin_pct(overrides["minimum_gross_margin_pct"], max_margin, "Minimum acceptable gross margin")
        validate_margin_pct(overrides["target_gross_margin_pct"], max_margin, "Target gross margin")
    except ValidationError as e:
        st.error(str(e))

    for w in validate_margin_ordering(overrides["minimum_gross_margin_pct"], overrides["target_gross_margin_pct"]):
        st.warning(w)

    st.subheader("Overhead & Fees")
    col1, col2, col3 = st.columns(3)
    with col1:
        overrides["overhead_pct"] = st.slider("Overhead %", 0.0, 0.50, value=float(overrides["overhead_pct"]), step=0.01)
    with col2:
        overrides["sales_commission_pct"] = st.slider("Sales Commission %", 0.0, 0.30, value=float(overrides["sales_commission_pct"]), step=0.01)
    with col3:
        overrides["payment_processing_fee_pct"] = st.slider("Payment Processing Fee %", 0.0, 0.10, value=float(overrides["payment_processing_fee_pct"]), step=0.005, format="%.1f%%")

    col1, col2 = st.columns(2)
    with col1:
        overrides["minimum_service_charge"] = st.number_input(
            "Minimum Service Charge ($)", min_value=0.0, step=25.0, value=float(overrides["minimum_service_charge"])
        )
    with col2:
        overrides["contingency_pct_default"] = st.slider(
            "Default Contingency % (used if risk section hasn't been completed)",
            0.0, 0.30, value=float(overrides["contingency_pct_default"]), step=0.01,
        )

    st.subheader("Other Direct Costs")
    st.caption("Subcontractor cost, equipment rental, permits, travel, shipping, and any other one-off direct costs for this project.")
    extras = st.session_state.estimate["direct_cost_extras"]
    col1, col2, col3 = st.columns(3)
    with col1:
        extras["subcontractor_cost"] = st.number_input("Subcontractor Cost ($)", min_value=0.0, step=25.0, value=float(extras["subcontractor_cost"]))
        extras["equipment_rental"] = st.number_input("Equipment Rental ($)", min_value=0.0, step=25.0, value=float(extras["equipment_rental"]))
    with col2:
        extras["permits"] = st.number_input("Permits ($)", min_value=0.0, step=25.0, value=float(extras["permits"]))
        extras["travel"] = st.number_input("Travel ($)", min_value=0.0, step=25.0, value=float(extras["travel"]))
    with col3:
        extras["shipping"] = st.number_input("Shipping ($)", min_value=0.0, step=25.0, value=float(extras["shipping"]))
        extras["other_direct_costs"] = st.number_input("Other Direct Costs ($)", min_value=0.0, step=25.0, value=float(extras["other_direct_costs"]))
