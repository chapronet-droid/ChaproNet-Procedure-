"""
Sanity tests for the pricing engine, exercised against three realistic
sample projects. Run directly with:

    python app/tests/test_pricing.py

Each sample project prints its full calculation breakdown so the numbers
can be sanity-checked by an estimator, plus a handful of assertions catch
regressions in the pricing formula (division-by-zero guards, price
ordering, margin math).
"""
import sys
from pathlib import Path

# Make "modules" importable when running this file directly (app/ is the package root).
APP_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(APP_DIR))

from modules import config_loader
from modules.labor import calculate_labor
from modules.materials import calculate_materials
from modules.risk import calculate_risk
from modules.calculations import (
    calculate_difficulty_multiplier,
    calculate_direct_cost,
    calculate_pricing,
    apply_minimum_service_charge,
    generate_warnings,
)


def run_project(name: str, systems, materials_items, task_quantities, long_cable_runs,
                 labor_overrides, difficulty_conditions, risk_answers, direct_cost_extras):
    labor_rates = config_loader.load_labor_rates()
    difficulty_config = config_loader.load_difficulty_multipliers()
    pricing_config = config_loader.load_pricing_config()
    risk_config = config_loader.load_risk_config()

    materials_result = calculate_materials(materials_items, pricing_config["material_markup_pct"])

    labor_result = calculate_labor(
        task_quantities=task_quantities,
        long_cable_runs=long_cable_runs,
        pm_hours_override=labor_overrides.get("pm_hours_override"),
        electrician_hours=labor_overrides.get("electrician_hours", 0),
        locksmith_hours=labor_overrides.get("locksmith_hours", 0),
        travel_hours=labor_overrides.get("travel_hours"),
        crew_size=labor_overrides.get("crew_size"),
        labor_rates=labor_rates,
        mobilization_fee=labor_overrides.get("mobilization_fee"),
    )

    difficulty_multiplier = calculate_difficulty_multiplier(difficulty_conditions, difficulty_config)

    direct_cost = calculate_direct_cost(
        materials_cost=materials_result.total_marked_up_cost,
        internal_labor_cost=labor_result.total_labor_cost,
        subcontractor_cost=direct_cost_extras.get("subcontractor_cost", 0),
        equipment_rental=direct_cost_extras.get("equipment_rental", 0),
        permits=direct_cost_extras.get("permits", 0),
        travel=direct_cost_extras.get("travel", 0),
        shipping=direct_cost_extras.get("shipping", 0),
        other_direct_costs=direct_cost_extras.get("other_direct_costs", 0),
        mobilization_fee=labor_result.mobilization_fee,
    )

    risk_result = calculate_risk(risk_answers, risk_config)

    pricing_result = calculate_pricing(
        direct_cost=direct_cost,
        difficulty_multiplier=difficulty_multiplier,
        overhead_pct=pricing_config["overhead_pct"],
        contingency_pct=risk_result.recommended_contingency_pct,
        minimum_margin_pct=pricing_config["minimum_gross_margin_pct"],
        target_margin_pct=pricing_config["target_gross_margin_pct"],
        premium_adder_pct=pricing_config["premium_price_adder_pct"],
        sales_commission_pct=pricing_config["sales_commission_pct"],
        payment_processing_fee_pct=pricing_config["payment_processing_fee_pct"],
        max_allowed_margin_pct=pricing_config["max_allowed_gross_margin_pct"],
    )
    pricing_result = apply_minimum_service_charge(pricing_result, pricing_config["minimum_service_charge"])

    warnings = generate_warnings(
        pricing=pricing_result,
        materials_has_missing_cost=materials_result.has_missing_cost,
        total_labor_hours=labor_result.total_task_hours,
        systems_selected=systems,
        risk_level=risk_result.level,
        risk_unanswered_keys=risk_result.unanswered_keys,
        subcontractor_flags=direct_cost_extras.get("subcontractor_flags", {}),
    )

    # --- Sanity assertions (catch regressions in the pricing formula) ---
    assert direct_cost.total > 0, "Direct cost should be positive"
    assert pricing_result.adjusted_direct_cost == round(direct_cost.total * difficulty_multiplier, 2)
    assert pricing_result.minimum_price <= pricing_result.target_price, "Minimum price should not exceed target price"
    assert pricing_result.target_price <= pricing_result.premium_price, "Target price should not exceed premium price"
    assert abs(pricing_result.gross_margin_pct - pricing_result.target_margin_pct) < 0.001, "Gross margin should equal target margin at target price"

    # --- Print results ---
    print("=" * 78)
    print(f"SAMPLE PROJECT: {name}")
    print("=" * 78)
    print(f"Systems: {', '.join(systems)}")
    print(f"Difficulty conditions: {', '.join(difficulty_conditions) or 'none'}  -> multiplier {difficulty_multiplier}x")
    print(f"Risk score: {risk_result.score}/{risk_result.max_possible_score}  -> level {risk_result.level} "
          f"(contingency {risk_result.recommended_contingency_pct:.0%})")
    print("-" * 78)
    print(f"Materials cost (marked up):  ${materials_result.total_marked_up_cost:,.2f}")
    print(f"Internal labor cost:         ${labor_result.total_labor_cost:,.2f}  ({labor_result.total_task_hours} task hrs, "
          f"{labor_result.estimated_project_days} est. days, crew of {labor_result.crew_size})")
    print(f"Mobilization fee:            ${labor_result.mobilization_fee:,.2f}")
    print(f"TOTAL DIRECT COST:           ${direct_cost.total:,.2f}")
    print(f"Adjusted direct cost:        ${pricing_result.adjusted_direct_cost:,.2f}")
    print(f"Overhead:                    ${pricing_result.overhead_amount:,.2f}")
    print(f"Contingency:                 ${pricing_result.contingency_amount:,.2f}")
    print(f"SUBTOTAL BEFORE PROFIT:      ${pricing_result.subtotal_before_profit:,.2f}")
    print("-" * 78)
    print(f"MINIMUM PRICE  ({pricing_result.minimum_margin_pct:.0%} margin):  ${pricing_result.minimum_price:,.2f}")
    print(f"TARGET PRICE   ({pricing_result.target_margin_pct:.0%} margin):  ${pricing_result.target_price:,.2f}")
    print(f"PREMIUM PRICE  (+{pricing_result.premium_adder_pct:.0%}):        ${pricing_result.premium_price:,.2f}")
    print(f"Gross profit $ at target:    ${pricing_result.gross_profit_dollars:,.2f}")
    print(f"Net profit after fees:       ${pricing_result.net_profit_after_fees:,.2f}")
    if warnings:
        print("-" * 78)
        print("WARNINGS:")
        for w in warnings:
            print(f"  ! {w}")
    print()

    return pricing_result


def sample_project_1_small_cctv():
    materials = [
        {"name": "4MP IP Dome Camera", "category": "CCTV", "unit_cost": 95.00, "quantity": 2, "vendor": "ADI Global"},
        {"name": "4MP IP Bullet Camera", "category": "CCTV", "unit_cost": 89.00, "quantity": 2, "vendor": "ADI Global"},
        {"name": "8-Channel NVR w/ PoE", "category": "CCTV", "unit_cost": 320.00, "quantity": 1, "vendor": "ADI Global"},
        {"name": "2TB Surveillance HDD", "category": "CCTV", "unit_cost": 95.00, "quantity": 1, "vendor": "ADI Global"},
    ]
    task_quantities = {
        "camera_installation": 4,
        "new_cable_run": 4,
        "recorder_installation": 1,
        "system_programming": 1,
        "remote_viewing_setup": 1,
        "labeling_and_documentation": 1,
    }
    risk_answers = {
        "cable_pathway_confirmed": "Yes",
        "equipment_accessible": "Yes",
        "electrical_power_available": "Yes",
        "internet_service_active": "Yes",
        "permits_required": "No",
        "asbestos_suspected": "No",
        "drawings_available": "Yes",
        "after_hours_required": "No",
        "other_trades_involved": "No",
        "patching_painting_required": "No",
        "weather_may_affect": "No",
        "unknown_wiring_conditions": "No",
    }
    return run_project(
        name="Small Retail CCTV Install (4 cameras)",
        systems=["CCTV"],
        materials_items=materials,
        task_quantities=task_quantities,
        long_cable_runs=0,
        labor_overrides={"crew_size": 2},
        difficulty_conditions=["drop_ceiling"],
        risk_answers=risk_answers,
        direct_cost_extras={},
    )


def sample_project_2_access_intercom():
    materials = [
        {"name": "Electric Strike", "category": "Access Control", "unit_cost": 110.00, "quantity": 3, "vendor": "ADI Global"},
        {"name": "Door Contact (recessed)", "category": "Access Control", "unit_cost": 12.00, "quantity": 3, "vendor": "ADI Global"},
        {"name": "Request-to-Exit Sensor", "category": "Access Control", "unit_cost": 45.00, "quantity": 3, "vendor": "ADI Global"},
        {"name": "Access Control Panel (2-door)", "category": "Access Control", "unit_cost": 280.00, "quantity": 2, "vendor": "ADI Global"},
        {"name": "Card Reader (prox)", "category": "Access Control", "unit_cost": 95.00, "quantity": 3, "vendor": "ADI Global"},
        {"name": "Access Credential (card)", "category": "Access Control", "unit_cost": 3.50, "quantity": 40, "vendor": "ADI Global"},
        {"name": "IP Video Intercom Station (door)", "category": "Intercom", "unit_cost": 650.00, "quantity": 1, "vendor": "ADI Global"},
        {"name": "12V Power Supply w/ Battery Backup", "category": "Access Control", "unit_cost": 165.00, "quantity": 2, "vendor": "ADI Global"},
    ]
    task_quantities = {
        "access_control_door_installation": 3,
        "electric_strike_installation": 3,
        "intercom_installation": 1,
        "system_programming": 1,
        "user_training": 1,
        "labeling_and_documentation": 1,
    }
    risk_answers = {
        "cable_pathway_confirmed": "Yes",
        "equipment_accessible": "Yes",
        "electrical_power_available": "Yes",
        "internet_service_active": "Yes",
        "permits_required": "No",
        "asbestos_suspected": "No",
        "drawings_available": "No",
        "after_hours_required": "Yes",
        "other_trades_involved": "No",
        "patching_painting_required": "Yes",
        "weather_may_affect": "No",
        "unknown_wiring_conditions": "No",
    }
    return run_project(
        name="Occupied Office - Access Control + Intercom (3 doors)",
        systems=["Access Control", "Intercom"],
        materials_items=materials,
        task_quantities=task_quantities,
        long_cable_runs=0,
        labor_overrides={"crew_size": 2, "electrician_hours": 2, "locksmith_hours": 1},
        difficulty_conditions=["drywall", "finished_occupied_property", "overnight_work"],
        risk_answers=risk_answers,
        direct_cost_extras={"subcontractor_flags": {"electrician_required": True, "electrician_hours": 2}},
    )


def sample_project_3_large_mixed_warehouse():
    materials = [
        {"name": "4MP IP Dome Camera", "category": "CCTV", "unit_cost": 95.00, "quantity": 6, "vendor": "ADI Global"},
        {"name": "4MP IP Bullet Camera", "category": "CCTV", "unit_cost": 89.00, "quantity": 10, "vendor": "ADI Global"},
        {"name": "16-Channel NVR w/ PoE", "category": "CCTV", "unit_cost": 480.00, "quantity": 1, "vendor": "ADI Global"},
        {"name": "4TB Surveillance HDD", "category": "CCTV", "unit_cost": 95.00, "quantity": 2, "vendor": "ADI Global"},
        {"name": "Cat6 Cable (1000ft box)", "category": "Structured Cabling", "unit_cost": 145.00, "quantity": 4, "vendor": "Graybar"},
        {"name": "Cat6 Data Jack + Faceplate", "category": "Structured Cabling", "unit_cost": 8.50, "quantity": 20, "vendor": "Graybar"},
        {"name": "24-Port Patch Panel", "category": "Structured Cabling", "unit_cost": 65.00, "quantity": 1, "vendor": "Graybar"},
        {"name": "12U Wall-Mount Network Rack", "category": "Networking", "unit_cost": 210.00, "quantity": 1, "vendor": "Graybar"},
        {"name": "24-Port PoE+ Switch", "category": "Networking", "unit_cost": 620.00, "quantity": 1, "vendor": "Ubiquiti"},
        {"name": "WiFi 6 Access Point", "category": "Networking", "unit_cost": 145.00, "quantity": 4, "vendor": "Ubiquiti"},
    ]
    task_quantities = {
        "camera_installation": 16,
        "new_cable_run": 16,
        "conduit_installation": 8,
        "recorder_installation": 1,
        "system_programming": 1,
        "remote_viewing_setup": 1,
        "data_drop_installation": 20,
        "access_point_installation": 4,
        "rack_installation": 1,
        "user_training": 1,
        "demolition_and_cleanup": 1,
        "labeling_and_documentation": 2,
    }
    risk_answers = {
        "cable_pathway_confirmed": "No",
        "equipment_accessible": "No",
        "electrical_power_available": "Yes",
        "internet_service_active": "No",
        "permits_required": "Yes",
        "asbestos_suspected": "No",
        "drawings_available": "No",
        "after_hours_required": "No",
        "other_trades_involved": "Yes",
        "patching_painting_required": "No",
        "weather_may_affect": "No",
        "unknown_wiring_conditions": "Yes",
    }
    return run_project(
        name="Large Warehouse - CCTV + Networking + Cabling (16 cameras)",
        systems=["CCTV", "Networking/Wi-Fi", "Structured Cabling"],
        materials_items=materials,
        task_quantities=task_quantities,
        long_cable_runs=6,
        labor_overrides={"crew_size": 3},
        difficulty_conditions=["concrete", "high_ceilings", "limited_access"],
        risk_answers=risk_answers,
        direct_cost_extras={
            "equipment_rental": 450.00,   # scissor lift rental for high ceilings
            "permits": 200.00,
        },
    )


if __name__ == "__main__":
    sample_project_1_small_cctv()
    sample_project_2_access_intercom()
    sample_project_3_large_mixed_warehouse()
    print("All sample projects calculated successfully with no assertion failures.")
