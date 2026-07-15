"""
Materials line-item calculations.

Each line item is either pulled from the data/materials_catalog.json
catalog or entered manually on the fly. "Materials Cost" as used in the
Section 9 pricing formula is the marked-up cost (unit cost x (1 + markup)),
which is a separate lever from the overall gross margin applied later in
calculations.py. This keeps "markup" (cost-plus on materials) and "margin"
(profit as a percentage of final selling price) clearly distinct, per the
Phase 1 spec.
"""
from dataclasses import dataclass


@dataclass
class MaterialsResult:
    line_items: list            # each item dict, enriched with computed fields
    total_raw_cost: float       # sum(unit_cost * qty), no markup
    total_marked_up_cost: float  # sum(unit_cost * qty * (1 + markup)), used as Direct Cost input
    has_missing_cost: bool      # True if any line item has unit_cost <= 0


def calculate_materials(line_items: list, default_markup_pct: float) -> MaterialsResult:
    """
    line_items: list of dicts with keys:
        name, category, manufacturer, model, unit_cost, quantity,
        vendor, notes, markup_override (optional, float or None)
    """
    enriched = []
    total_raw = 0.0
    total_marked_up = 0.0
    has_missing_cost = False

    for item in line_items:
        qty = item.get("quantity", 0) or 0
        unit_cost = item.get("unit_cost", 0) or 0
        markup = item.get("markup_override")
        if markup is None:
            markup = default_markup_pct

        if unit_cost <= 0:
            has_missing_cost = True

        raw_cost = round(qty * unit_cost, 2)
        marked_up_cost = round(raw_cost * (1 + markup), 2)

        enriched_item = dict(item)
        enriched_item["raw_cost"] = raw_cost
        enriched_item["marked_up_cost"] = marked_up_cost
        enriched_item["effective_markup"] = markup
        enriched.append(enriched_item)

        total_raw += raw_cost
        total_marked_up += marked_up_cost

    return MaterialsResult(
        line_items=enriched,
        total_raw_cost=round(total_raw, 2),
        total_marked_up_cost=round(total_marked_up, 2),
        has_missing_cost=has_missing_cost,
    )
