"""Section 3: CCTV questions. Only relevant if CCTV was selected in Section 2."""
import streamlit as st

CAMERA_TYPES = ["Dome", "Bullet", "Turret", "PTZ", "Fisheye/360"]
RESOLUTIONS = ["2MP", "4MP", "5MP", "8MP (4K)"]
RECORDER_TYPES = ["NVR", "DVR", "Cloud/Hybrid"]


def render():
    if "CCTV" not in st.session_state.estimate["systems_selected"]:
        st.info("CCTV was not selected in Section 2. Go back and select it if this project includes cameras.")
        return

    d = st.session_state.estimate["cctv"]

    st.subheader("Camera Scope")
    col1, col2, col3 = st.columns(3)
    with col1:
        d["num_cameras"] = st.number_input("Total Number of Cameras", min_value=0, step=1, value=int(d["num_cameras"]))
    with col2:
        d["indoor_qty"] = st.number_input("Indoor Camera Quantity", min_value=0, step=1, value=int(d["indoor_qty"]))
    with col3:
        d["outdoor_qty"] = st.number_input("Outdoor Camera Quantity", min_value=0, step=1, value=int(d["outdoor_qty"]))

    if d["indoor_qty"] + d["outdoor_qty"] != d["num_cameras"] and d["num_cameras"] > 0:
        st.warning("Indoor + outdoor quantity does not match total number of cameras. Double-check counts.")

    col1, col2 = st.columns(2)
    with col1:
        d["camera_type"] = st.selectbox("Camera Type", CAMERA_TYPES, index=CAMERA_TYPES.index(d["camera_type"]) if d["camera_type"] in CAMERA_TYPES else 0)
    with col2:
        d["resolution"] = st.selectbox("Resolution", RESOLUTIONS, index=RESOLUTIONS.index(d["resolution"]) if d["resolution"] in RESOLUTIONS else 0)

    col1, col2, col3 = st.columns(3)
    with col1:
        d["audio_required"] = st.checkbox("Audio Requirement", value=d["audio_required"])
    with col2:
        d["night_vision_required"] = st.checkbox("Night-Vision Requirement", value=d["night_vision_required"])
    with col3:
        d["analytics_required"] = st.checkbox("Analytics / AI Requirement", value=d["analytics_required"])

    st.subheader("Recording & Viewing")
    col1, col2, col3 = st.columns(3)
    with col1:
        d["recorder_type"] = st.selectbox("Recorder Type", RECORDER_TYPES, index=RECORDER_TYPES.index(d["recorder_type"]) if d["recorder_type"] in RECORDER_TYPES else 0)
    with col2:
        d["recorder_channels"] = st.number_input("Recorder Channel Capacity", min_value=0, step=1, value=int(d["recorder_channels"]))
    with col3:
        d["storage_duration_days"] = st.number_input("Storage Duration (days)", min_value=0, step=1, value=int(d["storage_duration_days"]))

    col1, col2 = st.columns(2)
    with col1:
        d["monitor_required"] = st.checkbox("Monitor Requirement", value=d["monitor_required"])
    with col2:
        d["remote_viewing_required"] = st.checkbox("Remote-Viewing Requirement", value=d["remote_viewing_required"])

    st.subheader("Existing Conditions & Cabling")
    col1, col2 = st.columns(2)
    with col1:
        d["existing_cameras_removed_qty"] = st.number_input(
            "Existing Cameras Being Removed (qty)", min_value=0, step=1, value=int(d["existing_cameras_removed_qty"])
        )
    with col2:
        d["existing_wiring_reused_qty"] = st.number_input(
            "Existing Wiring Being Reused (qty of runs)", min_value=0, step=1, value=int(d["existing_wiring_reused_qty"])
        )

    col1, col2, col3 = st.columns(3)
    with col1:
        d["new_cable_runs"] = st.number_input("New Cable Runs (qty)", min_value=0, step=1, value=int(d["new_cable_runs"]))
    with col2:
        d["avg_cable_length_ft"] = st.number_input("Average Cable Length (ft)", min_value=0, step=10, value=int(d["avg_cable_length_ft"]))
    with col3:
        d["long_cable_run_qty"] = st.number_input("Long Cable Runs (qty over 200ft)", min_value=0, step=1, value=int(d["long_cable_run_qty"]))

    col1, col2, col3 = st.columns(3)
    with col1:
        d["conduit_required"] = st.checkbox("Conduit Requirement", value=d["conduit_required"])
    with col2:
        d["conduit_run_qty"] = st.number_input("Conduit Runs (qty)", min_value=0, step=1, value=int(d["conduit_run_qty"]), disabled=not d["conduit_required"])
    with col3:
        d["lift_required"] = st.checkbox("Lift or Ladder Requirement", value=d["lift_required"])

    st.subheader("Network & Power")
    col1, col2 = st.columns(2)
    with col1:
        d["network_equipment_required"] = st.checkbox("Network Equipment Required (switch/PoE)", value=d["network_equipment_required"])
        d["cellular_internet_required"] = st.checkbox("Cellular Internet Requirement", value=d["cellular_internet_required"])
    with col2:
        d["power_supply_notes"] = st.text_input("Power Supply Requirements / Notes", value=d["power_supply_notes"])
