"""
Internal estimate summary (Section 13) - full cost/margin visibility for
office/management use only. Never share this document with a customer.
"""
from datetime import date


def _fmt(amount) -> str:
    if amount is None:
        return "-"
    return f"${amount:,.2f}"


def _pct(value) -> str:
    if value is None:
        return "-"
    return f"{value:.1%}"


def generate_internal_report(
    estimate: dict,
    estimate_number: str,
    pricing_result,
    labor_result,
    materials_result,
    risk_result,
    warnings: list,
) -> str:
    client = estimate.get("client", {})
    dc = pricing_result.direct_cost

    parts = []
    parts.append("=" * 70)
    parts.append("INTERNAL ESTIMATE SUMMARY - DO NOT SHARE WITH CUSTOMER")
    parts.append("=" * 70)
    parts.append(f"Estimate Number: {estimate_number}")
    parts.append(f"Date Generated:  {date.today().strftime('%B %d, %Y')}")
    parts.append(f"Approval Status: {estimate.get('approval_status', 'Draft')}")
    parts.append("")
    parts.append(f"Client:   {client.get('client_name', '')}  ({client.get('company_name', '')})")
    parts.append(f"Address:  {client.get('address', '')}")
    parts.append(f"Systems:  {', '.join(estimate.get('systems_selected', []))}")
    parts.append("")

    parts.append("DIRECT COST BREAKDOWN")
    parts.append("-" * 70)
    parts.append(f"  Materials Cost (marked up):     {_fmt(dc.materials_cost)}")
    parts.append(f"  Internal Labor Cost:             {_fmt(dc.internal_labor_cost)}")
    parts.append(f"  Subcontractor Cost:              {_fmt(dc.subcontractor_cost)}")
    parts.append(f"  Equipment Rental:                {_fmt(dc.equipment_rental)}")
    parts.append(f"  Permits:                         {_fmt(dc.permits)}")
    parts.append(f"  Travel:                          {_fmt(dc.travel)}")
    parts.append(f"  Shipping:                        {_fmt(dc.shipping)}")
    parts.append(f"  Other Direct Costs:               {_fmt(dc.other_direct_costs)}")
    parts.append(f"  Mobilization Fee:                 {_fmt(dc.mobilization_fee)}")
    parts.append(f"  TOTAL DIRECT COST:                {_fmt(dc.total)}")
    parts.append("")

    parts.append("LABOR CALCULATION")
    parts.append("-" * 70)
    for task, hours in labor_result.task_hours_breakdown.items():
        parts.append(f"  {task}: {hours} hrs")
    parts.append(f"  Total Task Hours:        {labor_result.total_task_hours}")
    parts.append(f"  Lead Tech Hours:         {labor_result.lead_hours}  -> {_fmt(labor_result.role_cost_breakdown['lead_technician'])}")
    parts.append(f"  Helper Hours:            {labor_result.helper_hours}  -> {_fmt(labor_result.role_cost_breakdown['helper'])}")
    parts.append(f"  PM Hours:                {labor_result.pm_hours}  -> {_fmt(labor_result.role_cost_breakdown['project_manager'])}")
    parts.append(f"  Electrician Hours:       {labor_result.electrician_hours}  -> {_fmt(labor_result.role_cost_breakdown['electrician'])}")
    parts.append(f"  Locksmith Hours:         {labor_result.locksmith_hours}  -> {_fmt(labor_result.role_cost_breakdown['locksmith'])}")
    parts.append(f"  Travel Hours:            {labor_result.travel_hours}  -> {_fmt(labor_result.role_cost_breakdown['travel'])}")
    parts.append(f"  Crew Size:               {labor_result.crew_size}")
    parts.append(f"  Estimated Project Days:  {labor_result.estimated_project_days}")
    parts.append(f"  TOTAL LABOR COST:        {_fmt(labor_result.total_labor_cost)}")
    parts.append("")

    parts.append("MATERIALS DETAIL")
    parts.append("-" * 70)
    for item in materials_result.line_items:
        parts.append(
            f"  {item.get('name')}: qty {item.get('quantity')} x {_fmt(item.get('unit_cost'))} "
            f"(markup {_pct(item.get('effective_markup'))}) = {_fmt(item.get('marked_up_cost'))}"
        )
    parts.append(f"  Total Raw Material Cost:       {_fmt(materials_result.total_raw_cost)}")
    parts.append(f"  Total Marked-Up Material Cost: {_fmt(materials_result.total_marked_up_cost)}")
    parts.append("")

    parts.append("DIFFICULTY / OVERHEAD / CONTINGENCY")
    parts.append("-" * 70)
    parts.append(f"  Installation Difficulty Multiplier: {pricing_result.difficulty_multiplier}x")
    parts.append(f"  Adjusted Direct Cost:                {_fmt(pricing_result.adjusted_direct_cost)}")
    parts.append(f"  Overhead ({_pct(pricing_result.overhead_pct)}):                {_fmt(pricing_result.overhead_amount)}")
    parts.append(f"  Contingency ({_pct(pricing_result.contingency_pct)}):             {_fmt(pricing_result.contingency_amount)}")
    parts.append(f"  SUBTOTAL BEFORE PROFIT:              {_fmt(pricing_result.subtotal_before_profit)}")
    parts.append("")

    parts.append("MARGIN / PRICE LADDER")
    parts.append("-" * 70)
    parts.append(f"  Minimum Margin:  {_pct(pricing_result.minimum_margin_pct)}  -> Minimum Price:  {_fmt(pricing_result.minimum_price)}")
    parts.append(f"  Target Margin:   {_pct(pricing_result.target_margin_pct)}  -> Target Price:   {_fmt(pricing_result.target_price)}")
    parts.append(f"  Premium Adder:   {_pct(pricing_result.premium_adder_pct)}  -> Premium Price:  {_fmt(pricing_result.premium_price)}")
    parts.append(f"  Gross Profit $ (at target):  {_fmt(pricing_result.gross_profit_dollars)}")
    parts.append(f"  Gross Margin % (at target):  {_pct(pricing_result.gross_margin_pct)}")
    parts.append(f"  Sales Commission:            {_fmt(pricing_result.commission_amount)}")
    parts.append(f"  Payment Processing Fee:      {_fmt(pricing_result.payment_processing_fee_amount)}")
    parts.append(f"  NET PROFIT AFTER FEES:       {_fmt(pricing_result.net_profit_after_fees)}")
    parts.append("")

    parts.append("RISK ASSESSMENT")
    parts.append("-" * 70)
    parts.append(f"  Risk Score: {risk_result.score} / {risk_result.max_possible_score}")
    parts.append(f"  Risk Level: {risk_result.level}")
    parts.append(f"  Recommended Contingency: {_pct(risk_result.recommended_contingency_pct)}")
    parts.append(f"  Requires Management Review: {'YES' if risk_result.requires_management_review else 'No'}")
    parts.append("")

    if warnings:
        parts.append("WARNINGS")
        parts.append("-" * 70)
        for w in warnings:
            parts.append(f"  ! {w}")
        parts.append("")

    if estimate.get("notes"):
        parts.append("NOTES")
        parts.append("-" * 70)
        parts.append(estimate.get("notes"))
        parts.append("")

    parts.append("=" * 70)
    return "\n".join(parts)
