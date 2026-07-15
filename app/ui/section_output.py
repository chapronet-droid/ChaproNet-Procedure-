"""Section 11: Pricing Output - the full calculation result and warnings."""
import streamlit as st

from modules.estimate_engine import compute_full_pricing
from modules.validation import ValidationError
from modules.db import save_estimate


def render():
    estimate = st.session_state.estimate

    try:
        results = compute_full_pricing(estimate)
    except ValidationError as e:
        st.error(f"Cannot calculate pricing: {e}")
        st.info("Go back to Section 9 (Pricing Configuration) and fix the margin settings.")
        return

    pricing = results["pricing_result"]
    labor = results["labor_result"]
    materials = results["materials_result"]
    risk = results["risk_result"]
    warnings = results["warnings"]

    st.subheader("Cost Summary")
    col1, col2, col3 = st.columns(3)
    col1.metric("Estimated Direct Cost", f"${pricing.direct_cost.total:,.2f}")
    col2.metric("Estimated Labor Hours", f"{labor.total_task_hours}")
    col3.metric("Estimated Project Duration", f"{labor.estimated_project_days} days")

    col1, col2, col3 = st.columns(3)
    col1.metric("Internal Labor Cost", f"${pricing.direct_cost.internal_labor_cost:,.2f}")
    col2.metric("Materials Cost", f"${pricing.direct_cost.materials_cost:,.2f}")
    col3.metric("Subcontractor Cost", f"${pricing.direct_cost.subcontractor_cost:,.2f}")

    col1, col2, col3 = st.columns(3)
    col1.metric("Overhead Amount", f"${pricing.overhead_amount:,.2f}")
    col2.metric("Contingency Amount", f"${pricing.contingency_amount:,.2f}")
    col3.metric("Difficulty Multiplier", f"{pricing.difficulty_multiplier}x")

    st.divider()
    st.subheader("Recommended Pricing")
    col1, col2, col3 = st.columns(3)
    col1.metric("Minimum Price", f"${pricing.minimum_price:,.2f}", help=f"At {pricing.minimum_margin_pct:.0%} margin")
    col2.metric("Target Price", f"${pricing.target_price:,.2f}", help=f"At {pricing.target_margin_pct:.0%} margin")
    col3.metric("Premium Price", f"${pricing.premium_price:,.2f}", help=f"Target + {pricing.premium_adder_pct:.0%}")

    col1, col2 = st.columns(2)
    col1.metric("Gross Profit $ (at target)", f"${pricing.gross_profit_dollars:,.2f}")
    col2.metric("Gross Margin % (at target)", f"{pricing.gross_margin_pct:.1%}")

    if warnings:
        st.divider()
        st.subheader("Warnings")
        for w in warnings:
            st.warning(w)

    st.divider()
    st.subheader("Save This Estimate")
    estimate["approval_status"] = st.selectbox(
        "Approval Status", ["Draft", "Pending Review", "Approved", "Sent to Client", "Won", "Lost"],
        index=["Draft", "Pending Review", "Approved", "Sent to Client", "Won", "Lost"].index(estimate.get("approval_status", "Draft")),
    )
    estimate["notes"] = st.text_area("Internal Notes", value=estimate.get("notes", ""))

    if st.button("Save Estimate", type="primary"):
        client = estimate["client"]
        if not client["client_name"] or not client["address"]:
            st.error("Client name and property address (Section 1) are required before saving.")
        else:
            summary = {
                "client_name": client["client_name"],
                "company_name": client["company_name"],
                "address": client["address"],
                "system_types": ", ".join(estimate["systems_selected"]),
                "estimated_revenue": pricing.target_price,
                "estimated_cost": pricing.subtotal_before_profit,
                "estimated_gross_profit": pricing.gross_profit_dollars,
                "estimated_gross_margin": pricing.gross_margin_pct,
                "minimum_price": pricing.minimum_price,
                "target_price": pricing.target_price,
                "premium_price": pricing.premium_price,
                "approval_status": estimate["approval_status"],
            }
            estimate_number = save_estimate(summary, estimate)
            st.session_state.estimate_number = estimate_number
            st.success(f"Estimate saved as {estimate_number}. View it anytime in Section 14 (Saved Estimates).")
