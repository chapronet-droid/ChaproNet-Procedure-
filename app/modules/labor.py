"""
Labor hour and labor cost calculations.

Task hours (hours-per-unit for camera installs, cable runs, door installs,
etc.) come from data/labor_rates.json so the company can retune them
without editing code. This module turns "quantities of work" into
total hours and total dollars.
"""
from dataclasses import dataclass, field


@dataclass
class LaborResult:
    task_hours_breakdown: dict          # {task_key: hours}
    total_task_hours: float
    lead_hours: float
    helper_hours: float
    pm_hours: float
    electrician_hours: float
    locksmith_hours: float
    travel_hours: float
    crew_size: int
    estimated_project_days: float
    role_cost_breakdown: dict           # {role: dollars}
    total_labor_cost: float
    mobilization_fee: float


def derive_task_quantities(estimate: dict) -> dict:
    """
    Auto-derives labor task quantities from the CCTV/Access/Network section
    answers so the estimator doesn't have to re-enter counts already
    captured earlier in the survey. The Labor section shows these as
    editable defaults - the estimator can always override before pricing.
    This is a Phase 1 heuristic mapping; adjust freely if task definitions change.
    """
    cctv = estimate.get("cctv", {})
    access = estimate.get("access_intercom", {})
    network = estimate.get("network_av", {})
    systems = estimate.get("systems_selected", [])
    q = {}

    def add(key, amount):
        if amount:
            q[key] = q.get(key, 0) + amount

    if "CCTV" in systems:
        add("camera_installation", cctv.get("num_cameras", 0))
        add("camera_replacement", cctv.get("existing_cameras_removed_qty", 0))
        add("new_cable_run", cctv.get("new_cable_runs", 0))
        add("existing_cable_testing", cctv.get("existing_wiring_reused_qty", 0))
        if cctv.get("conduit_required"):
            add("conduit_installation", cctv.get("conduit_run_qty", 0))
        if cctv.get("recorder_type"):
            add("recorder_installation", 1)
        add("system_programming", 1)
        if cctv.get("remote_viewing_required"):
            add("remote_viewing_setup", 1)
        add("user_training", 1)
        add("labeling_and_documentation", 1)
        if cctv.get("existing_cameras_removed_qty", 0) or cctv.get("lift_required"):
            add("demolition_and_cleanup", 1)

    if "Access Control" in systems:
        add("access_control_door_installation", access.get("num_doors", 0))
        add("electric_strike_installation", access.get("new_lock_strike_qty", 0))
        add("maglock_installation", access.get("maglock_qty", 0))
        if access.get("door_frame_cutting_qty"):
            add("door_frame_modification", access.get("door_frame_cutting_qty", 0))
        add("system_programming", 1)
        add("user_training", 1)
        add("labeling_and_documentation", 1)

    if "Intercom" in systems:
        add("intercom_installation", access.get("intercom_station_qty", 0) + access.get("indoor_station_qty", 0))
        add("system_programming", 1)

    if "Networking/Wi-Fi" in systems or "Structured Cabling" in systems:
        add("data_drop_installation", network.get("num_data_drops", 0))
        add("access_point_installation", network.get("access_point_qty", 0))
        if network.get("rack_required"):
            add("rack_installation", 1)
        add("system_programming", 1)
        add("labeling_and_documentation", 1)

    if "Audio/Video" in systems:
        add("speaker_installation", network.get("speaker_qty", 0))
        add("display_mounting", network.get("display_qty", 0))

    if "Service or Repair" in systems:
        add("existing_cable_testing", 1)
        add("demolition_and_cleanup", 1)

    return q


def calculate_task_hours(task_quantities: dict, long_cable_runs: int, labor_rates: dict) -> dict:
    """task_quantities: {task_key: quantity}. Returns hours per task key."""
    hours_table = labor_rates["task_hours"]
    breakdown = {}
    for task_key, qty in task_quantities.items():
        if qty and task_key in hours_table:
            breakdown[task_key] = round(qty * hours_table[task_key], 2)

    if long_cable_runs:
        extra = long_cable_runs * labor_rates.get("long_cable_run_extra_hours", 0.0)
        breakdown["long_cable_run_extra"] = round(extra, 2)

    return breakdown


def calculate_labor(
    task_quantities: dict,
    long_cable_runs: int,
    pm_hours_override,
    electrician_hours: float,
    locksmith_hours: float,
    travel_hours,
    crew_size,
    labor_rates: dict,
    mobilization_fee,
) -> LaborResult:
    """
    Combines task-based hours with role assignment and hourly rates to
    produce total labor hours/cost. Lead/helper split and PM hours default
    from labor_rates.json config but can be overridden by the estimator.
    """
    rates = labor_rates["hourly_rates"]
    crew_defaults = labor_rates["crew_defaults"]

    task_hours_breakdown = calculate_task_hours(task_quantities, long_cable_runs, labor_rates)
    total_task_hours = round(sum(task_hours_breakdown.values()), 2)

    lead_split = crew_defaults.get("lead_helper_split_pct", 0.5)
    lead_hours = round(total_task_hours * lead_split, 2)
    helper_hours = round(total_task_hours - lead_hours, 2)

    if pm_hours_override is None:
        pm_hours = round(total_task_hours * crew_defaults.get("pm_hours_pct_of_task_hours", 0.10), 2)
    else:
        pm_hours = round(pm_hours_override, 2)

    if travel_hours is None:
        travel_hours = crew_defaults.get("default_travel_hours", 1.0)

    if crew_size is None or crew_size < 1:
        crew_size = crew_defaults.get("default_crew_size", 2)

    hours_per_day = crew_defaults.get("hours_per_day", 8)
    estimated_project_days = round(total_task_hours / (crew_size * hours_per_day), 2) if crew_size else 0.0

    role_cost_breakdown = {
        "lead_technician": round(lead_hours * rates["lead_technician"], 2),
        "helper": round(helper_hours * rates["helper"], 2),
        "project_manager": round(pm_hours * rates["project_manager"], 2),
        "electrician": round((electrician_hours or 0) * rates["electrician"], 2),
        "locksmith": round((locksmith_hours or 0) * rates["locksmith"], 2),
        "travel": round(travel_hours * rates["lead_technician"], 2),
    }
    total_labor_cost = round(sum(role_cost_breakdown.values()), 2)

    if mobilization_fee is None:
        mobilization_fee = labor_rates.get("mobilization_charge", 0.0)

    return LaborResult(
        task_hours_breakdown=task_hours_breakdown,
        total_task_hours=total_task_hours,
        lead_hours=lead_hours,
        helper_hours=helper_hours,
        pm_hours=pm_hours,
        electrician_hours=electrician_hours or 0,
        locksmith_hours=locksmith_hours or 0,
        travel_hours=travel_hours,
        crew_size=crew_size,
        estimated_project_days=estimated_project_days,
        role_cost_breakdown=role_cost_breakdown,
        total_labor_cost=total_labor_cost,
        mobilization_fee=round(mobilization_fee, 2),
    )
