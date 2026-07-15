"""
Customer-facing quote summary (Section 12).

IMPORTANT: this generator only ever receives a single final price plus
scope/quantity information. It must never be given unit costs, labor
rates, materials cost, markup, overhead, or margin - those live only in
internal_report.py. Keeping the two generators separate (rather than one
generator with a "hide costs" flag) makes it structurally impossible to
accidentally leak internal numbers onto a customer document.
"""
from datetime import date


DEFAULT_EXCLUSIONS = (
    "Structural, electrical panel upgrades, or general contracting work not explicitly listed above.\n"
    "Patching, painting, or drywall/ceiling repair beyond small penetrations required for our own installation.\n"
    "Permit fees, unless specifically listed as included.\n"
    "Relocation of existing utilities, furniture, or IT equipment not related to this scope.\n"
    "Any equipment, licensing, or cabling not explicitly listed in this proposal."
)

DEFAULT_ASSUMPTIONS = (
    "Site has accessible electrical power and network connectivity where required.\n"
    "Cable pathways are open and accessible unless a site condition noted otherwise during survey.\n"
    "Client will provide reasonable access to the property during agreed working hours.\n"
    "Pricing assumes work is completed in a single continuous mobilization unless noted."
)

DEFAULT_WARRANTY = (
    "All installed equipment is covered by the manufacturer's warranty. ChaproNet Telecom Circle "
    "provides a 1-year labor warranty on workmanship from the date of substantial completion."
)

DEFAULT_PAYMENT_SCHEDULE = (
    "50% deposit due upon signed acceptance of this proposal.\n"
    "40% due upon substantial completion of the installation.\n"
    "10% due upon final walkthrough and client sign-off."
)


def _format_currency(amount: float) -> str:
    return f"${amount:,.2f}"


def _build_scope_lines(estimate: dict) -> list:
    """Builds human-readable scope bullets from the selected systems' quantities."""
    lines = []
    cctv = estimate.get("cctv") or {}
    access = estimate.get("access_intercom") or {}
    network = estimate.get("network_av") or {}

    if "CCTV" in estimate.get("systems_selected", []):
        total_cams = cctv.get("num_cameras", 0)
        if total_cams:
            lines.append(
                f"Install ({total_cams}) IP security camera(s) - "
                f"{cctv.get('indoor_qty', 0)} indoor / {cctv.get('outdoor_qty', 0)} outdoor, "
                f"{cctv.get('resolution', 'standard resolution')}."
            )
        if cctv.get("recorder_type"):
            lines.append(
                f"Provide and configure ({cctv.get('recorder_channels', '')}-channel) "
                f"{cctv.get('recorder_type')} with {cctv.get('storage_duration_days', '')} days of storage."
            )
        if cctv.get("remote_viewing_required"):
            lines.append("Configure secure remote viewing for authorized users.")
        if cctv.get("monitor_required"):
            lines.append("Install dedicated monitoring display.")

    if "Access Control" in estimate.get("systems_selected", []) or "Intercom" in estimate.get("systems_selected", []):
        doors = access.get("num_doors", 0)
        if doors:
            lines.append(f"Install access control on ({doors}) door(s), including credential readers and locking hardware.")
        if access.get("intercom_station"):
            lines.append("Install video intercom station(s) with mobile app calling capability." if access.get("mobile_app_calling") else "Install intercom station(s).")
        if access.get("credential_qty"):
            lines.append(f"Provide ({access.get('credential_qty')}) access credentials.")

    if "Structured Cabling" in estimate.get("systems_selected", []) or "Networking/Wi-Fi" in estimate.get("systems_selected", []):
        drops = network.get("num_data_drops", 0)
        if drops:
            lines.append(f"Install ({drops}) {network.get('cable_category', 'Cat6')} structured cabling data drop(s).")
        if network.get("access_point_qty"):
            lines.append(f"Install ({network.get('access_point_qty')}) wireless access point(s).")
        if network.get("rack_required"):
            lines.append("Provide and install network rack and patch panel(s).")

    if "Audio/Video" in estimate.get("systems_selected", []):
        if network.get("speaker_qty"):
            lines.append(f"Install ({network.get('speaker_qty')}) speaker(s) across ({network.get('audio_zones', 1)}) audio zone(s).")
        if network.get("display_qty"):
            lines.append(f"Mount and connect ({network.get('display_qty')}) display(s)/television(s).")

    if "Service or Repair" in estimate.get("systems_selected", []):
        lines.append("Diagnose and repair existing system components as identified during the site survey.")

    if not lines:
        lines.append("Scope of work to be finalized based on site survey.")

    return lines


def _build_equipment_quantities(materials_line_items: list) -> list:
    """Equipment quantities only - no cost/price data included."""
    lines = []
    for item in materials_line_items:
        qty = item.get("quantity", 0)
        if qty:
            lines.append(f"  - {item.get('name', 'Item')}: qty {qty}")
    return lines


def generate_customer_quote(
    estimate: dict,
    materials_line_items: list,
    recommended_price: float,
    exclusions: str = None,
    assumptions: str = None,
    warranty_text: str = None,
    payment_schedule_text: str = None,
    optional_upgrades_text: str = None,
    project_schedule_text: str = None,
) -> str:
    client = estimate.get("client", {})
    systems = estimate.get("systems_selected", [])

    scope_lines = _build_scope_lines(estimate)
    equipment_lines = _build_equipment_quantities(materials_line_items)

    schedule_text = project_schedule_text or (
        f"Target completion: {client.get('preferred_completion_date', 'to be scheduled')}. "
        f"Final schedule confirmed upon signed acceptance."
    )

    parts = []
    parts.append("=" * 70)
    parts.append("CHAPRONET TELECOM CIRCLE - PROJECT PROPOSAL")
    parts.append("=" * 70)
    parts.append(f"Date: {date.today().strftime('%B %d, %Y')}")
    parts.append("")
    parts.append(f"Project Title: {', '.join(systems) if systems else 'Low-Voltage Systems Installation'} - {client.get('property_type', '')}")
    parts.append("")
    parts.append("CLIENT INFORMATION")
    parts.append("-" * 70)
    parts.append(f"Client:    {client.get('client_name', '')}")
    if client.get("company_name"):
        parts.append(f"Company:   {client.get('company_name', '')}")
    parts.append(f"Phone:     {client.get('phone', '')}")
    parts.append(f"Email:     {client.get('email', '')}")
    parts.append("")
    parts.append("PROPERTY LOCATION")
    parts.append("-" * 70)
    parts.append(client.get("address", ""))
    parts.append("")
    parts.append("SCOPE OF WORK")
    parts.append("-" * 70)
    for line in scope_lines:
        parts.append(f"  - {line}")
    parts.append("")
    if equipment_lines:
        parts.append("EQUIPMENT QUANTITIES")
        parts.append("-" * 70)
        parts.extend(equipment_lines)
        parts.append("")
    parts.append("INSTALLATION DESCRIPTION")
    parts.append("-" * 70)
    parts.append(
        "Our technicians will install, configure, and test all listed equipment in accordance with "
        "manufacturer specifications and industry best practices. All cabling will be labeled and "
        "documented at completion."
    )
    parts.append("")
    parts.append("EXCLUSIONS")
    parts.append("-" * 70)
    parts.append(exclusions or DEFAULT_EXCLUSIONS)
    parts.append("")
    parts.append("ASSUMPTIONS")
    parts.append("-" * 70)
    parts.append(assumptions or DEFAULT_ASSUMPTIONS)
    parts.append("")
    parts.append("PROJECT SCHEDULE")
    parts.append("-" * 70)
    parts.append(schedule_text)
    parts.append("")
    parts.append("WARRANTY")
    parts.append("-" * 70)
    parts.append(warranty_text or DEFAULT_WARRANTY)
    parts.append("")
    parts.append("PAYMENT SCHEDULE")
    parts.append("-" * 70)
    parts.append(payment_schedule_text or DEFAULT_PAYMENT_SCHEDULE)
    parts.append("")
    if optional_upgrades_text:
        parts.append("OPTIONAL UPGRADES")
        parts.append("-" * 70)
        parts.append(optional_upgrades_text)
        parts.append("")
    parts.append("RECOMMENDED SELLING PRICE")
    parts.append("-" * 70)
    parts.append(f"Total Project Investment: {_format_currency(recommended_price)}")
    parts.append("")
    parts.append("=" * 70)
    parts.append("Thank you for the opportunity to earn your business.")
    parts.append("=" * 70)

    return "\n".join(parts)
