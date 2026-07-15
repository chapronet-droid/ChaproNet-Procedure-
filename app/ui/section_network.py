"""Section 5: Networking, Structured Cabling, and Audio/Video questions."""
import streamlit as st

CABLE_CATEGORIES = ["Cat5e", "Cat6", "Cat6A", "Fiber"]
CEILING_TYPES = ["Drop Ceiling", "Open Ceiling", "Hard Ceiling/Drywall"]
WALL_TYPES = ["Drywall", "Concrete", "Brick", "Plaster", "Metal Stud"]


def render():
    systems = st.session_state.estimate["systems_selected"]
    relevant = {"Networking/Wi-Fi", "Structured Cabling", "Audio/Video"} & set(systems)
    if not relevant:
        st.info("None of Networking/Wi-Fi, Structured Cabling, or Audio/Video were selected in Section 2.")
        return

    d = st.session_state.estimate["network_av"]

    if "Structured Cabling" in systems or "Networking/Wi-Fi" in systems:
        st.subheader("Structured Cabling & Networking")
        col1, col2, col3 = st.columns(3)
        with col1:
            d["num_data_drops"] = st.number_input("Number of Data Drops", min_value=0, step=1, value=int(d["num_data_drops"]))
        with col2:
            d["cable_category"] = st.selectbox("Cable Category", CABLE_CATEGORIES, index=CABLE_CATEGORIES.index(d["cable_category"]) if d["cable_category"] in CABLE_CATEGORIES else 0)
        with col3:
            d["avg_cable_length_ft"] = st.number_input("Average Cable Length (ft)", min_value=0, step=10, value=int(d["avg_cable_length_ft"]))

        col1, col2, col3 = st.columns(3)
        with col1:
            d["patch_panel_required"] = st.checkbox("Patch Panel Requirement", value=d["patch_panel_required"])
        with col2:
            d["rack_required"] = st.checkbox("Network Rack Requirement", value=d["rack_required"])
        with col3:
            d["poe_switch_required"] = st.checkbox("PoE Switch Requirement", value=d["poe_switch_required"])

        col1, col2, col3 = st.columns(3)
        with col1:
            d["access_point_qty"] = st.number_input("Access-Point Quantity", min_value=0, step=1, value=int(d["access_point_qty"]))
        with col2:
            d["internet_service_required"] = st.checkbox("Internet Service Requirement", value=d["internet_service_required"])
        with col3:
            d["fiber_required"] = st.checkbox("Fiber Requirement", value=d["fiber_required"])

        col1, col2 = st.columns(2)
        with col1:
            d["ceiling_type"] = st.selectbox("Ceiling Type", CEILING_TYPES, index=CEILING_TYPES.index(d["ceiling_type"]) if d["ceiling_type"] in CEILING_TYPES else 0)
        with col2:
            d["wall_construction"] = st.selectbox("Wall Construction", WALL_TYPES, index=WALL_TYPES.index(d["wall_construction"]) if d["wall_construction"] in WALL_TYPES else 0)

    if "Audio/Video" in systems:
        st.subheader("Audio/Video")
        col1, col2, col3 = st.columns(3)
        with col1:
            d["speaker_qty"] = st.number_input("Speaker Quantity", min_value=0, step=1, value=int(d["speaker_qty"]))
        with col2:
            d["audio_zones"] = st.number_input("Audio Zones", min_value=0, step=1, value=int(d["audio_zones"]))
        with col3:
            d["amp_mixer_required"] = st.checkbox("Amplifier / Mixer Requirement", value=d["amp_mixer_required"])

        col1, col2 = st.columns(2)
        with col1:
            d["display_qty"] = st.number_input("Display / Television Quantity", min_value=0, step=1, value=int(d["display_qty"]))
        with col2:
            d["hdmi_extension_qty"] = st.number_input("HDMI Extension Requirements (qty)", min_value=0, step=1, value=int(d["hdmi_extension_qty"]))

        d["mounting_notes"] = st.text_area("Mounting Requirements / Notes", value=d["mounting_notes"])
