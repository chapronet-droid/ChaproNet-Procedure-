"""
Section 8: Materials.

Line items can be pulled from data/materials_catalog.json or added
manually when an item isn't in the catalog. Internal costs (unit cost,
markup) are visible here for the estimator but are never passed to the
customer-facing quote generator.
"""
import streamlit as st

from modules.config_loader import load_materials_catalog, load_pricing_config
from modules.materials import calculate_materials

CATEGORIES = ["CCTV", "Access Control", "Intercom", "Structured Cabling", "Networking", "Audio/Video", "Other"]


def render():
    catalog = load_materials_catalog()
    pricing_config = load_pricing_config()
    line_items = st.session_state.estimate["materials"]["line_items"]

    st.subheader("Add From Catalog")
    catalog_labels = [f"{item['name']} ({item['manufacturer']} {item['model']}) - ${item['unit_cost']:.2f}" for item in catalog]
    col1, col2, col3 = st.columns([3, 1, 1])
    with col1:
        chosen_idx = st.selectbox(
            "Catalog Item", range(len(catalog)), format_func=lambda i: catalog_labels[i] if catalog else "No items",
            disabled=not catalog,
        )
    with col2:
        qty = st.number_input("Quantity", min_value=1, step=1, value=1, key="catalog_qty")
    with col3:
        st.write("")
        st.write("")
        if st.button("Add Item", disabled=not catalog):
            item = dict(catalog[chosen_idx])
            item["quantity"] = qty
            item["markup_override"] = None
            line_items.append(item)
            st.rerun()

    with st.expander("Add Custom Item (not in catalog)"):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Item Name", key="custom_name")
            category = st.selectbox("Category", CATEGORIES, key="custom_category")
            manufacturer = st.text_input("Manufacturer", key="custom_manufacturer")
            model = st.text_input("Model", key="custom_model")
        with col2:
            unit_cost = st.number_input("Unit Cost ($)", min_value=0.0, step=1.0, key="custom_unit_cost")
            custom_qty = st.number_input("Quantity", min_value=1, step=1, value=1, key="custom_qty")
            vendor = st.text_input("Vendor", key="custom_vendor")
            notes = st.text_input("Notes", key="custom_notes")
        save_to_catalog = st.checkbox("Also save this item to the shared catalog for future estimates", key="custom_save_catalog")

        if st.button("Add Custom Item"):
            if not name or unit_cost <= 0:
                st.error("Item name and a unit cost greater than $0 are required.")
            else:
                new_item = {
                    "name": name, "category": category, "manufacturer": manufacturer, "model": model,
                    "unit_cost": unit_cost, "default_markup": pricing_config["material_markup_pct"],
                    "selling_price": round(unit_cost * (1 + pricing_config["material_markup_pct"]), 2),
                    "vendor": vendor, "notes": notes,
                }
                line_items.append(dict(new_item, quantity=custom_qty, markup_override=None))
                if save_to_catalog:
                    from modules.config_loader import save_materials_catalog
                    catalog.append(new_item)
                    save_materials_catalog(catalog)
                    st.success(f"Added '{name}' to the estimate and saved it to the shared catalog.")
                else:
                    st.success(f"Added '{name}' to the estimate.")
                st.rerun()

    st.divider()
    st.subheader("Materials on This Estimate")
    if not line_items:
        st.info("No materials added yet.")
    else:
        for i, item in enumerate(line_items):
            col1, col2, col3, col4, col5 = st.columns([3, 1, 1, 1, 1])
            col1.write(f"**{item['name']}** ({item.get('manufacturer', '')} {item.get('model', '')})")
            col2.write(f"Qty: {item.get('quantity', 0)}")
            col3.write(f"Unit: ${item.get('unit_cost', 0):.2f}")
            markup = item.get("markup_override") if item.get("markup_override") is not None else pricing_config["material_markup_pct"]
            col4.write(f"Markup: {markup:.0%}")
            if col5.button("Remove", key=f"remove_material_{i}"):
                line_items.pop(i)
                st.rerun()

    materials_result = calculate_materials(line_items, pricing_config["material_markup_pct"])

    st.divider()
    col1, col2 = st.columns(2)
    col1.metric("Total Raw Material Cost", f"${materials_result.total_raw_cost:,.2f}")
    col2.metric("Total Marked-Up Material Cost", f"${materials_result.total_marked_up_cost:,.2f}")

    if materials_result.has_missing_cost:
        st.warning("One or more materials has no unit cost entered.")
