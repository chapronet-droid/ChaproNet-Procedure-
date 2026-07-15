"""Section 1: Client and Property information."""
import streamlit as st


PROPERTY_TYPES = [
    "Commercial Office", "Retail", "Industrial/Warehouse", "Multi-Family Residential",
    "Single-Family Residential", "Healthcare", "Education", "Government/Municipal", "Other",
]
PROJECT_TYPES = ["New Installation", "Replacement", "Expansion", "Repair"]


def render():
    c = st.session_state.estimate["client"]

    st.subheader("Client Information")
    col1, col2 = st.columns(2)
    with col1:
        c["client_name"] = st.text_input("Client Name", value=c["client_name"])
        c["phone"] = st.text_input("Client Phone", value=c["phone"])
    with col2:
        c["company_name"] = st.text_input("Company Name", value=c["company_name"])
        c["email"] = st.text_input("Client Email", value=c["email"])

    st.subheader("Property")
    c["address"] = st.text_input("Property Address", value=c["address"])

    col1, col2, col3 = st.columns(3)
    with col1:
        c["property_type"] = st.selectbox(
            "Property Type", PROPERTY_TYPES,
            index=PROPERTY_TYPES.index(c["property_type"]) if c["property_type"] in PROPERTY_TYPES else 0,
        )
    with col2:
        c["num_floors"] = st.number_input("Number of Floors", min_value=1, step=1, value=int(c["num_floors"]))
    with col3:
        c["building_size_sqft"] = st.number_input(
            "Approximate Building Size (sq ft)", min_value=0, step=100, value=int(c["building_size_sqft"])
        )

    col1, col2 = st.columns(2)
    with col1:
        c["occupied_status"] = st.radio(
            "Property Status", ["Occupied", "Under Construction"],
            index=0 if c["occupied_status"] == "Occupied" else 1, horizontal=True,
        )
    with col2:
        c["project_type"] = st.selectbox(
            "Project Type", PROJECT_TYPES,
            index=PROJECT_TYPES.index(c["project_type"]) if c["project_type"] in PROJECT_TYPES else 0,
        )

    st.subheader("Schedule & Site Restrictions")
    c["preferred_completion_date"] = st.date_input("Preferred Completion Date", value=c["preferred_completion_date"])
    c["work_hour_restrictions"] = st.text_area(
        "Work-Hour Restrictions",
        value=c["work_hour_restrictions"],
        placeholder="e.g. Business hours only 8am-5pm, no weekend access",
    )
    c["parking_restrictions"] = st.text_area(
        "Parking / Loading Restrictions",
        value=c["parking_restrictions"],
        placeholder="e.g. Street parking only, loading dock reserved 9am-11am",
    )

    if not c["client_name"] or not c["address"]:
        st.warning("Client name and property address are required before this estimate can be saved.")
