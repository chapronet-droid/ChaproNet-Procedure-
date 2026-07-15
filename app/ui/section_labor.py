"""
Section 7: Labor Calculation.

Task quantities are auto-derived from the CCTV/Access/Network answers
(modules.labor.derive_task_quantities) and shown here as editable defaults.
Hourly rates, crew size, and mobilization charge come from
data/labor_rates.json but can be overridden per-estimate below.
"""
import streamlit as st

from modules.config_loader import load_labor_rates
from modules.labor import derive_task_quantities, calculate_labor


def render():
    labor_rates = load_labor_rates()
    labor_state = st.session_state.estimate["labor"]
    task_labels = labor_rates.get("task_labels", {})

    derived = derive_task_quantities(st.session_state.estimate)

    if st.button("Reset task quantities to auto-calculated defaults"):
        labor_state["task_quantity_overrides"] = {}
        st.rerun()

    st.subheader("Task Quantities")
    st.caption("Pre-filled from earlier sections. Adjust any value if the auto-calculated quantity is wrong.")

    overrides = labor_state["task_quantity_overrides"]
    all_task_keys = sorted(set(list(derived.keys()) + list(overrides.keys())))

    task_quantities = {}
    cols = st.columns(2)
    for i, key in enumerate(all_task_keys):
        default_val = overrides.get(key, derived.get(key, 0))
        label = task_labels.get(key, key.replace("_", " ").title())
        with cols[i % 2]:
            val = st.number_input(label, min_value=0, step=1, value=int(default_val), key=f"labor_task_{key}")
        task_quantities[key] = val
        overrides[key] = val

    st.subheader("Cable Runs")
    long_cable_runs = st.session_state.estimate["cctv"].get("long_cable_run_qty", 0)
    st.write(f"Long cable runs (from CCTV section): **{long_cable_runs}** "
             f"(adds {labor_rates.get('long_cable_run_extra_hours', 0)} hrs each)")

    st.subheader("Crew & Rates")
    col1, col2, col3 = st.columns(3)
    with col1:
        crew_size = st.number_input(
            "Estimated Crew Size", min_value=1, step=1,
            value=int(labor_state["crew_size"] or labor_rates["crew_defaults"]["default_crew_size"]),
        )
        labor_state["crew_size"] = crew_size
    with col2:
        travel_hours = st.number_input(
            "Travel Time (hours)", min_value=0.0, step=0.5,
            value=float(labor_state["travel_hours"] if labor_state["travel_hours"] is not None else labor_rates["crew_defaults"]["default_travel_hours"]),
        )
        labor_state["travel_hours"] = travel_hours
    with col3:
        mobilization_fee = st.number_input(
            "Mobilization Charge ($)", min_value=0.0, step=25.0,
            value=float(labor_state["mobilization_fee"] if labor_state["mobilization_fee"] is not None else labor_rates["mobilization_charge"]),
        )
        labor_state["mobilization_fee"] = mobilization_fee

    col1, col2, col3 = st.columns(3)
    with col1:
        pm_hours = st.number_input(
            "Project-Manager Hours (blank = auto)", min_value=0.0, step=0.5,
            value=float(labor_state["pm_hours_override"]) if labor_state["pm_hours_override"] is not None else 0.0,
        )
        use_auto_pm = st.checkbox("Auto-calculate PM hours", value=labor_state["pm_hours_override"] is None)
        labor_state["pm_hours_override"] = None if use_auto_pm else pm_hours
    with col2:
        labor_state["electrician_hours"] = st.number_input(
            "Electrician Hours", min_value=0.0, step=0.5, value=float(labor_state["electrician_hours"])
        )
    with col3:
        labor_state["locksmith_hours"] = st.number_input(
            "Locksmith Hours", min_value=0.0, step=0.5, value=float(labor_state["locksmith_hours"])
        )

    with st.expander("Hourly Rates (from data/labor_rates.json)"):
        rates = labor_rates["hourly_rates"]
        st.write(
            f"Lead Technician: ${rates['lead_technician']}/hr | Helper: ${rates['helper']}/hr | "
            f"Project Manager: ${rates['project_manager']}/hr | Electrician: ${rates['electrician']}/hr | "
            f"Locksmith: ${rates['locksmith']}/hr"
        )
        st.caption("Edit data/labor_rates.json to change these company-wide.")

    result = calculate_labor(
        task_quantities=task_quantities,
        long_cable_runs=long_cable_runs,
        pm_hours_override=labor_state["pm_hours_override"],
        electrician_hours=labor_state["electrician_hours"],
        locksmith_hours=labor_state["locksmith_hours"],
        travel_hours=labor_state["travel_hours"],
        crew_size=labor_state["crew_size"],
        labor_rates=labor_rates,
        mobilization_fee=labor_state["mobilization_fee"],
    )

    st.divider()
    st.subheader("Labor Summary")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Task Hours", result.total_task_hours)
    col2.metric("Estimated Project Days", result.estimated_project_days)
    col3.metric("Total Labor Cost", f"${result.total_labor_cost:,.2f}")
    col4.metric("Mobilization Fee", f"${result.mobilization_fee:,.2f}")
