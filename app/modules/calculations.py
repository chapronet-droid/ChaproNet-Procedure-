"""
Core pricing engine - implements the Section 9 pricing formula:

    Direct Cost = Materials Cost + Internal Labor Cost + Subcontractor Cost
                  + Equipment Rental + Permits + Travel + Shipping
                  + Other Direct Costs + Mobilization Fee

    Adjusted Direct Cost = Direct Cost x Installation Difficulty Multiplier

    Subtotal Before Profit = Adjusted Direct Cost + Overhead Allocation
                              + Contingency

    Recommended Selling Price = Subtotal Before Profit / (1 - Target Gross Margin)

Phase 1 simplification (see docs/README.md): when multiple installation
difficulty conditions are selected (Section 6), the single Installation
Difficulty Multiplier used above is the MAXIMUM multiplier among the
selected conditions, not a compounded product of all of them. This mirrors
how estimators reason about a job ("what's the worst condition here") and
avoids unrealistic stacked multipliers.
"""
from dataclasses import dataclass, field

from modules.validation import validate_margin_pct, validate_margin_ordering


@dataclass
class DirectCostBreakdown:
    materials_cost: float
    internal_labor_cost: float
    subcontractor_cost: float
    equipment_rental: float
    permits: float
    travel: float
    shipping: float
    other_direct_costs: float
    mobilization_fee: float
    total: float


@dataclass
class PricingResult:
    direct_cost: DirectCostBreakdown
    difficulty_multiplier: float
    adjusted_direct_cost: float
    overhead_pct: float
    overhead_amount: float
    contingency_pct: float
    contingency_amount: float
    subtotal_before_profit: float
    minimum_margin_pct: float
    target_margin_pct: float
    premium_adder_pct: float
    minimum_price: float
    target_price: float
    premium_price: float
    gross_profit_dollars: float
    gross_margin_pct: float
    commission_amount: float
    payment_processing_fee_amount: float
    net_profit_after_fees: float
    margin_warnings: list


def calculate_difficulty_multiplier(selected_condition_keys: list, difficulty_config: dict) -> float:
    """Overall multiplier = the max multiplier among selected conditions (see module docstring)."""
    conditions = difficulty_config["conditions"]
    if not selected_condition_keys:
        return 1.00
    multipliers = [conditions[key]["multiplier"] for key in selected_condition_keys if key in conditions]
    return max(multipliers) if multipliers else 1.00


def calculate_direct_cost(
    materials_cost: float,
    internal_labor_cost: float,
    subcontractor_cost: float = 0.0,
    equipment_rental: float = 0.0,
    permits: float = 0.0,
    travel: float = 0.0,
    shipping: float = 0.0,
    other_direct_costs: float = 0.0,
    mobilization_fee: float = 0.0,
) -> DirectCostBreakdown:
    total = (
        materials_cost
        + internal_labor_cost
        + subcontractor_cost
        + equipment_rental
        + permits
        + travel
        + shipping
        + other_direct_costs
        + mobilization_fee
    )
    return DirectCostBreakdown(
        materials_cost=round(materials_cost, 2),
        internal_labor_cost=round(internal_labor_cost, 2),
        subcontractor_cost=round(subcontractor_cost, 2),
        equipment_rental=round(equipment_rental, 2),
        permits=round(permits, 2),
        travel=round(travel, 2),
        shipping=round(shipping, 2),
        other_direct_costs=round(other_direct_costs, 2),
        mobilization_fee=round(mobilization_fee, 2),
        total=round(total, 2),
    )


def calculate_pricing(
    direct_cost: DirectCostBreakdown,
    difficulty_multiplier: float,
    overhead_pct: float,
    contingency_pct: float,
    minimum_margin_pct: float,
    target_margin_pct: float,
    premium_adder_pct: float,
    sales_commission_pct: float,
    payment_processing_fee_pct: float,
    max_allowed_margin_pct: float = 0.60,
) -> PricingResult:
    # Guard the formula against mathematically invalid margins (>=100% or above the configured ceiling).
    validate_margin_pct(minimum_margin_pct, max_allowed_margin_pct, label="Minimum acceptable gross margin")
    validate_margin_pct(target_margin_pct, max_allowed_margin_pct, label="Target gross margin")
    margin_warnings = validate_margin_ordering(minimum_margin_pct, target_margin_pct)

    adjusted_direct_cost = round(direct_cost.total * difficulty_multiplier, 2)
    overhead_amount = round(adjusted_direct_cost * overhead_pct, 2)
    contingency_amount = round(adjusted_direct_cost * contingency_pct, 2)
    subtotal_before_profit = round(adjusted_direct_cost + overhead_amount + contingency_amount, 2)

    minimum_price = round(subtotal_before_profit / (1 - minimum_margin_pct), 2)
    target_price = round(subtotal_before_profit / (1 - target_margin_pct), 2)
    premium_price = round(target_price * (1 + premium_adder_pct), 2)

    gross_profit_dollars = round(target_price - subtotal_before_profit, 2)
    gross_margin_pct = round(gross_profit_dollars / target_price, 4) if target_price else 0.0

    commission_amount = round(target_price * sales_commission_pct, 2)
    payment_processing_fee_amount = round(target_price * payment_processing_fee_pct, 2)
    net_profit_after_fees = round(gross_profit_dollars - commission_amount - payment_processing_fee_amount, 2)

    return PricingResult(
        direct_cost=direct_cost,
        difficulty_multiplier=difficulty_multiplier,
        adjusted_direct_cost=adjusted_direct_cost,
        overhead_pct=overhead_pct,
        overhead_amount=overhead_amount,
        contingency_pct=contingency_pct,
        contingency_amount=contingency_amount,
        subtotal_before_profit=subtotal_before_profit,
        minimum_margin_pct=minimum_margin_pct,
        target_margin_pct=target_margin_pct,
        premium_adder_pct=premium_adder_pct,
        minimum_price=minimum_price,
        target_price=target_price,
        premium_price=premium_price,
        gross_profit_dollars=gross_profit_dollars,
        gross_margin_pct=gross_margin_pct,
        commission_amount=commission_amount,
        payment_processing_fee_amount=payment_processing_fee_amount,
        net_profit_after_fees=net_profit_after_fees,
        margin_warnings=margin_warnings,
    )


def apply_minimum_service_charge(pricing: PricingResult, minimum_service_charge: float) -> PricingResult:
    """Floors all three price tiers at the company's minimum service charge."""
    pricing.minimum_price = max(pricing.minimum_price, minimum_service_charge)
    pricing.target_price = max(pricing.target_price, minimum_service_charge)
    pricing.premium_price = max(pricing.premium_price, minimum_service_charge)
    return pricing


def generate_warnings(
    pricing: PricingResult,
    materials_has_missing_cost: bool,
    total_labor_hours: float,
    systems_selected: list,
    risk_level: str,
    risk_unanswered_keys: list,
    subcontractor_flags: dict,
) -> list:
    """
    Section 11 warning rules:
      - gross margin below company minimum
      - labor hours appear too low
      - materials have no cost entered
      - required subcontractors are missing
      - high-risk conditions are present
      - the scope contains unanswered questions
    """
    warnings = list(pricing.margin_warnings)

    if pricing.target_margin_pct < pricing.minimum_margin_pct:
        warnings.append("Target gross margin is below the company's minimum acceptable margin.")

    if systems_selected and total_labor_hours <= 0:
        warnings.append("Labor hours appear too low (zero) for the systems selected. Verify task quantities.")
    elif systems_selected and total_labor_hours < 1:
        warnings.append("Labor hours appear unusually low for the scope selected. Double-check quantities.")

    if materials_has_missing_cost:
        warnings.append("One or more materials line items has no unit cost entered.")

    if subcontractor_flags.get("electrician_required") and not subcontractor_flags.get("electrician_hours"):
        warnings.append("Electrician was flagged as required but no electrician hours/cost were entered.")
    if subcontractor_flags.get("locksmith_required") and not subcontractor_flags.get("locksmith_hours"):
        warnings.append("Locksmith was flagged as required but no locksmith hours/cost were entered.")

    if risk_level in ("High", "Very High"):
        warnings.append(f"High-risk conditions present (risk level: {risk_level}). Review contingency before quoting.")
    if risk_level == "Very High":
        warnings.append("Risk level is Very High - this estimate requires management review before it is sent.")

    if risk_unanswered_keys:
        warnings.append(f"{len(risk_unanswered_keys)} risk question(s) were left unanswered.")

    return warnings
