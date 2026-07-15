"""
Orchestrates the full pricing calculation for an in-progress estimate.

This is the single place that wires materials + labor + difficulty + risk
into the Section 9 pricing formula, so section_output.py, section_quote.py,
section_internal.py, and the "save estimate" action all get identical
numbers instead of each re-implementing the same sequence of calls.
"""
from modules.config_loader import load_labor_rates, load_difficulty_multipliers, load_pricing_config, load_risk_config
from modules.labor import derive_task_quantities, calculate_labor
from modules.materials import calculate_materials
from modules.risk import calculate_risk
from modules.calculations import (
    calculate_difficulty_multiplier,
    calculate_direct_cost,
    calculate_pricing,
    apply_minimum_service_charge,
    generate_warnings,
)


def compute_full_pricing(estimate: dict) -> dict:
    labor_rates = load_labor_rates()
    difficulty_config = load_difficulty_multipliers()
    risk_config = load_risk_config()

    # Company-wide defaults, with any per-estimate overrides from Section 9 layered on top.
    pricing_config = load_pricing_config()
    pricing_config.update(estimate.get("pricing_overrides") or {})

    materials_result = calculate_materials(
        estimate["materials"]["line_items"], pricing_config["material_markup_pct"]
    )

    derived_tasks = derive_task_quantities(estimate)
    task_quantities = dict(derived_tasks)
    task_quantities.update(estimate["labor"]["task_quantity_overrides"])
    long_cable_runs = estimate["cctv"].get("long_cable_run_qty", 0)

    labor_state = estimate["labor"]
    labor_result = calculate_labor(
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

    difficulty_multiplier = calculate_difficulty_multiplier(
        estimate["difficulty"]["selected_conditions"], difficulty_config
    )

    extras = estimate["direct_cost_extras"]
    direct_cost = calculate_direct_cost(
        materials_cost=materials_result.total_marked_up_cost,
        internal_labor_cost=labor_result.total_labor_cost,
        subcontractor_cost=extras["subcontractor_cost"],
        equipment_rental=extras["equipment_rental"],
        permits=extras["permits"],
        travel=extras["travel"],
        shipping=extras["shipping"],
        other_direct_costs=extras["other_direct_costs"],
        mobilization_fee=labor_result.mobilization_fee,
    )

    risk_result = calculate_risk(estimate["risk"]["answers"], risk_config)
    contingency_override = estimate["risk"]["contingency_override"]
    contingency_pct = contingency_override if contingency_override is not None else risk_result.recommended_contingency_pct

    pricing_result = calculate_pricing(
        direct_cost=direct_cost,
        difficulty_multiplier=difficulty_multiplier,
        overhead_pct=pricing_config["overhead_pct"],
        contingency_pct=contingency_pct,
        minimum_margin_pct=pricing_config["minimum_gross_margin_pct"],
        target_margin_pct=pricing_config["target_gross_margin_pct"],
        premium_adder_pct=pricing_config["premium_price_adder_pct"],
        sales_commission_pct=pricing_config["sales_commission_pct"],
        payment_processing_fee_pct=pricing_config["payment_processing_fee_pct"],
        max_allowed_margin_pct=pricing_config["max_allowed_gross_margin_pct"],
    )
    pricing_result = apply_minimum_service_charge(pricing_result, pricing_config["minimum_service_charge"])

    access = estimate["access_intercom"]
    subcontractor_flags = {
        "electrician_required": access.get("electrician_required", False),
        "electrician_hours": labor_state["electrician_hours"],
        "locksmith_required": access.get("locksmith_required", False),
        "locksmith_hours": labor_state["locksmith_hours"],
    }

    warnings = generate_warnings(
        pricing=pricing_result,
        materials_has_missing_cost=materials_result.has_missing_cost,
        total_labor_hours=labor_result.total_task_hours,
        systems_selected=estimate["systems_selected"],
        risk_level=risk_result.level,
        risk_unanswered_keys=risk_result.unanswered_keys,
        subcontractor_flags=subcontractor_flags,
    )

    return {
        "materials_result": materials_result,
        "labor_result": labor_result,
        "difficulty_multiplier": difficulty_multiplier,
        "direct_cost": direct_cost,
        "pricing_result": pricing_result,
        "risk_result": risk_result,
        "warnings": warnings,
        "pricing_config": pricing_config,
    }
