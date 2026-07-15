"""Section 14: Saved Estimates - browse history and record actual project outcomes."""
import streamlit as st
import pandas as pd

from modules.db import get_all_estimates, get_estimate, update_actuals


def render():
    estimates = get_all_estimates()

    if not estimates:
        st.info("No estimates saved yet. Complete Section 11 (Pricing Output) and click Save Estimate.")
        return

    df = pd.DataFrame(estimates)[[
        "estimate_number", "created_date", "client_name", "address", "system_types",
        "estimated_revenue", "estimated_cost", "estimated_gross_profit", "estimated_gross_margin",
        "approval_status",
    ]]
    df["estimated_gross_margin"] = df["estimated_gross_margin"].apply(lambda v: f"{v:.1%}" if v is not None else "")
    st.dataframe(df, width="stretch", hide_index=True)

    st.divider()
    st.subheader("Record Actual Results")
    st.caption("Once a project is complete, record the real cost and hours here to compare estimated vs. actual performance.")

    ids = [e["id"] for e in estimates]
    labels = {e["id"]: f"{e['estimate_number']} - {e['client_name']} ({e['address']})" for e in estimates}
    selected_id = st.selectbox("Select Estimate", ids, format_func=lambda i: labels[i])

    record = get_estimate(selected_id)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        final_approved_price = st.number_input(
            "Final Approved Price ($)", min_value=0.0, step=25.0,
            value=float(record["final_approved_price"] or record["target_price"] or 0.0),
        )
    with col2:
        actual_project_cost = st.number_input(
            "Actual Project Cost ($)", min_value=0.0, step=25.0,
            value=float(record["actual_project_cost"] or 0.0),
        )
    with col3:
        actual_labor_hours = st.number_input(
            "Actual Labor Hours", min_value=0.0, step=1.0,
            value=float(record["actual_labor_hours"] or 0.0),
        )
    with col4:
        statuses = ["Draft", "Pending Review", "Approved", "Sent to Client", "Won", "Lost"]
        current_status = record["approval_status"] if record["approval_status"] in statuses else "Draft"
        approval_status = st.selectbox("Approval Status", statuses, index=statuses.index(current_status))

    if st.button("Update Actuals"):
        update_actuals(
            estimate_id=selected_id,
            final_approved_price=final_approved_price,
            actual_project_cost=actual_project_cost,
            actual_labor_hours=actual_labor_hours,
            approval_status=approval_status,
        )
        st.success("Actuals updated.")
        st.rerun()

    if record["actual_project_cost"] is not None and record["final_approved_price"] is not None:
        final_profit = record["final_approved_price"] - record["actual_project_cost"]
        st.metric("Final Project Profit (last saved)", f"${final_profit:,.2f}")
