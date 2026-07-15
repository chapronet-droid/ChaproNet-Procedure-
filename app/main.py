"""
ChaproNet Telecom Circle - Onsite Estimating Application (Phase 1 MVP)

Entry point for the Streamlit app. This file:
  1. Puts the app/ directory on sys.path so "modules" and "ui" import cleanly.
  2. Initializes the SQLite database.
  3. Defines the default shape of a new estimate (st.session_state.estimate).
  4. Renders a sidebar wizard so the estimator can step through Sections 1-14.

Run with:   streamlit run app/main.py
"""
import sys
from datetime import date
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(APP_DIR))

import streamlit as st

from modules.db import init_db
from modules.auth import require_password

st.set_page_config(page_title="ChaproNet Estimator", layout="wide")

require_password()

init_db()

# ---------------------------------------------------------------------------
# Default estimate shape. Every UI section reads/writes into this dict via
# st.session_state.estimate. Adding a new field anywhere just means adding a
# key here with a sensible default, then referencing it in the matching
# ui/section_*.py file.
# ---------------------------------------------------------------------------
def default_estimate() -> dict:
    return {
        "client": {
            "client_name": "",
            "company_name": "",
            "address": "",
            "phone": "",
            "email": "",
            "property_type": "Commercial Office",
            "num_floors": 1,
            "building_size_sqft": 0,
            "occupied_status": "Occupied",
            "project_type": "New Installation",
            "preferred_completion_date": date.today(),
            "work_hour_restrictions": "",
            "parking_restrictions": "",
        },
        "systems_selected": [],
        "cctv": {
            "num_cameras": 0, "indoor_qty": 0, "outdoor_qty": 0,
            "camera_type": "Dome", "resolution": "4MP",
            "audio_required": False, "night_vision_required": True, "analytics_required": False,
            "recorder_type": "NVR", "recorder_channels": 8, "storage_duration_days": 30,
            "monitor_required": False, "remote_viewing_required": True,
            "existing_cameras_removed_qty": 0, "existing_wiring_reused_qty": 0,
            "new_cable_runs": 0, "avg_cable_length_ft": 100, "long_cable_run_qty": 0,
            "conduit_required": False, "conduit_run_qty": 0, "lift_required": False,
            "network_equipment_required": False, "power_supply_notes": "",
            "cellular_internet_required": False,
        },
        "access_intercom": {
            "num_doors": 0, "door_material": "Hollow Metal", "door_frame_condition": "Good",
            "existing_lock_type": "Mechanical", "new_lock_strike_qty": 0, "maglock_qty": 0,
            "rex_device_qty": 0, "door_contact_qty": 0, "push_to_exit_qty": 0,
            "intercom_station_qty": 0, "mobile_app_calling": False, "indoor_station_qty": 0,
            "num_tenants_users": 0, "credential_qty": 0, "cloud_subscription": False,
            "fire_alarm_integration": False, "electrician_required": False,
            "door_frame_cutting_qty": 0, "locksmith_required": False,
            "new_power_supply_qty": 0, "backup_battery_required": False,
            "cable_distance_ft": 0, "conduit_required": False,
        },
        "network_av": {
            "num_data_drops": 0, "cable_category": "Cat6", "avg_cable_length_ft": 100,
            "patch_panel_required": False, "rack_required": False, "poe_switch_required": False,
            "access_point_qty": 0, "internet_service_required": False, "fiber_required": False,
            "ceiling_type": "Drop Ceiling", "wall_construction": "Drywall",
            "speaker_qty": 0, "audio_zones": 1, "amp_mixer_required": False,
            "display_qty": 0, "mounting_notes": "", "hdmi_extension_qty": 0,
        },
        "difficulty": {"selected_conditions": []},
        "labor": {
            "task_quantity_overrides": {},   # only populated when estimator overrides an auto-derived value
            "pm_hours_override": None, "electrician_hours": 0.0, "locksmith_hours": 0.0,
            "travel_hours": None, "crew_size": None, "mobilization_fee": None,
        },
        "materials": {"line_items": []},
        "direct_cost_extras": {
            "subcontractor_cost": 0.0, "equipment_rental": 0.0, "permits": 0.0,
            "travel": 0.0, "shipping": 0.0, "other_direct_costs": 0.0,
        },
        "pricing_overrides": {},   # filled from data/pricing_config.json on first load, editable per-estimate
        "risk": {"answers": {}, "contingency_override": None},
        "quote_extras": {
            "exclusions": "", "assumptions": "", "warranty_text": "",
            "payment_schedule_text": "", "optional_upgrades_text": "", "project_schedule_text": "",
        },
        "notes": "",
        "approval_status": "Draft",
    }


if "estimate" not in st.session_state:
    st.session_state.estimate = default_estimate()

if "estimate_number" not in st.session_state:
    st.session_state.estimate_number = None  # assigned when saved

# ---------------------------------------------------------------------------
# Sidebar navigation
# ---------------------------------------------------------------------------
STEPS = [
    "1. Client & Property",
    "2. System Selection",
    "3. CCTV",
    "4. Access Control & Intercom",
    "5. Networking, Cabling & AV",
    "6. Installation Difficulty",
    "7. Labor",
    "8. Materials",
    "9. Pricing Configuration",
    "10. Risk Assessment",
    "11. Pricing Output",
    "12. Customer Quote",
    "13. Internal Summary",
    "14. Saved Estimates",
]

st.sidebar.title("ChaproNet Estimator")
if st.session_state.estimate["client"]["client_name"]:
    st.sidebar.caption(f"Editing: {st.session_state.estimate['client']['client_name']}")
step = st.sidebar.radio("Step", STEPS, key="nav_step")

if st.sidebar.button("Start New Estimate", width="stretch"):
    st.session_state.estimate = default_estimate()
    st.session_state.estimate_number = None
    st.rerun()

st.sidebar.divider()
if st.sidebar.button("Log Out"):
    st.session_state.authenticated = False
    st.rerun()
st.sidebar.caption("ChaproNet Telecom Circle - Phase 1 Estimating Tool")

st.title(step)

# ---------------------------------------------------------------------------
# Dispatch to the matching section module
# ---------------------------------------------------------------------------
if step == "1. Client & Property":
    from ui import section_client
    section_client.render()
elif step == "2. System Selection":
    from ui import section_systems
    section_systems.render()
elif step == "3. CCTV":
    from ui import section_cctv
    section_cctv.render()
elif step == "4. Access Control & Intercom":
    from ui import section_access
    section_access.render()
elif step == "5. Networking, Cabling & AV":
    from ui import section_network
    section_network.render()
elif step == "6. Installation Difficulty":
    from ui import section_difficulty
    section_difficulty.render()
elif step == "7. Labor":
    from ui import section_labor
    section_labor.render()
elif step == "8. Materials":
    from ui import section_materials
    section_materials.render()
elif step == "9. Pricing Configuration":
    from ui import section_pricing_config
    section_pricing_config.render()
elif step == "10. Risk Assessment":
    from ui import section_risk
    section_risk.render()
elif step == "11. Pricing Output":
    from ui import section_output
    section_output.render()
elif step == "12. Customer Quote":
    from ui import section_quote
    section_quote.render()
elif step == "13. Internal Summary":
    from ui import section_internal
    section_internal.render()
elif step == "14. Saved Estimates":
    from ui import section_saved
    section_saved.render()
