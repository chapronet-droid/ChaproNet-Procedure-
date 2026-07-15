"""Section 4: Access Control and Intercom questions."""
import streamlit as st

DOOR_MATERIALS = ["Hollow Metal", "Wood", "Aluminum/Glass", "Fire-Rated"]
CONDITIONS = ["Good", "Fair", "Poor - needs repair"]
LOCK_TYPES = ["Mechanical", "Electronic", "None"]


def render():
    systems = st.session_state.estimate["systems_selected"]
    if "Access Control" not in systems and "Intercom" not in systems:
        st.info("Neither Access Control nor Intercom was selected in Section 2. Go back and select one if relevant.")
        return

    d = st.session_state.estimate["access_intercom"]

    if "Access Control" in systems:
        st.subheader("Doors")
        col1, col2, col3 = st.columns(3)
        with col1:
            d["num_doors"] = st.number_input("Number of Controlled Doors", min_value=0, step=1, value=int(d["num_doors"]))
        with col2:
            d["door_material"] = st.selectbox("Door Material", DOOR_MATERIALS, index=DOOR_MATERIALS.index(d["door_material"]) if d["door_material"] in DOOR_MATERIALS else 0)
        with col3:
            d["door_frame_condition"] = st.selectbox("Door & Frame Condition", CONDITIONS, index=CONDITIONS.index(d["door_frame_condition"]) if d["door_frame_condition"] in CONDITIONS else 0)

        col1, col2 = st.columns(2)
        with col1:
            d["existing_lock_type"] = st.selectbox("Existing Lock Type", LOCK_TYPES, index=LOCK_TYPES.index(d["existing_lock_type"]) if d["existing_lock_type"] in LOCK_TYPES else 0)
        with col2:
            d["new_lock_strike_qty"] = st.number_input("New Lock / Strike Required (qty)", min_value=0, step=1, value=int(d["new_lock_strike_qty"]))

        st.subheader("Hardware")
        col1, col2, col3 = st.columns(3)
        with col1:
            d["maglock_qty"] = st.number_input("Maglock Required (qty)", min_value=0, step=1, value=int(d["maglock_qty"]))
        with col2:
            d["rex_device_qty"] = st.number_input("Request-to-Exit Devices (qty)", min_value=0, step=1, value=int(d["rex_device_qty"]))
        with col3:
            d["door_contact_qty"] = st.number_input("Door Contacts (qty)", min_value=0, step=1, value=int(d["door_contact_qty"]))

        col1, col2 = st.columns(2)
        with col1:
            d["push_to_exit_qty"] = st.number_input("Push-to-Exit Buttons (qty)", min_value=0, step=1, value=int(d["push_to_exit_qty"]))
        with col2:
            d["credential_qty"] = st.number_input("Credential Quantity", min_value=0, step=1, value=int(d["credential_qty"]))

        col1, col2 = st.columns(2)
        with col1:
            d["num_tenants_users"] = st.number_input("Number of Tenants / Users", min_value=0, step=1, value=int(d["num_tenants_users"]))
        with col2:
            d["cloud_subscription"] = st.checkbox("Cloud Subscription Required", value=d["cloud_subscription"])

        d["fire_alarm_integration"] = st.checkbox("Fire-Alarm Integration Required", value=d["fire_alarm_integration"])

    if "Intercom" in systems:
        st.subheader("Intercom")
        col1, col2, col3 = st.columns(3)
        with col1:
            d["intercom_station_qty"] = st.number_input("Intercom Station Quantity (door)", min_value=0, step=1, value=int(d["intercom_station_qty"]))
        with col2:
            d["indoor_station_qty"] = st.number_input("Indoor Station Quantity", min_value=0, step=1, value=int(d["indoor_station_qty"]))
        with col3:
            d["mobile_app_calling"] = st.checkbox("Mobile-App Calling", value=d["mobile_app_calling"])

    st.subheader("Site Conditions & Trades")
    col1, col2, col3 = st.columns(3)
    with col1:
        d["electrician_required"] = st.checkbox("Electrician Required", value=d["electrician_required"])
    with col2:
        d["locksmith_required"] = st.checkbox("Locksmith Required", value=d["locksmith_required"])
    with col3:
        d["door_frame_cutting_qty"] = st.number_input("Door-Frame Cutting Required (qty)", min_value=0, step=1, value=int(d["door_frame_cutting_qty"]))

    col1, col2, col3 = st.columns(3)
    with col1:
        d["new_power_supply_qty"] = st.number_input("New Power Supply (qty)", min_value=0, step=1, value=int(d["new_power_supply_qty"]))
    with col2:
        d["backup_battery_required"] = st.checkbox("Backup Battery Required", value=d["backup_battery_required"])
    with col3:
        d["conduit_required"] = st.checkbox("Conduit Requirement", value=d["conduit_required"])

    d["cable_distance_ft"] = st.number_input("Cable Distance (ft)", min_value=0, step=10, value=int(d["cable_distance_ft"]))
