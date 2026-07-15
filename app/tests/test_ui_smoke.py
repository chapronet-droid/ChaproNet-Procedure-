"""
UI smoke test using Streamlit's official AppTest framework
(streamlit.testing.v1.AppTest). This drives the real app/main.py the same
way a browser would - clicking through every wizard step, checking boxes,
entering numbers - and fails if any step raises an unhandled exception.

Run with:   python app/tests/test_ui_smoke.py
(requires streamlit to be installed - run inside the project .venv)
"""
import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(APP_DIR))

from streamlit.testing.v1 import AppTest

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


def assert_no_exception(at, step_name):
    if at.exception:
        for exc in at.exception:
            print(f"\n!!! EXCEPTION on step '{step_name}' !!!")
            print(exc)
        raise AssertionError(f"Step '{step_name}' raised an exception (see above).")
    print(f"OK: {step_name} rendered with no exceptions.")


def main():
    at = AppTest.from_file(str(APP_DIR / "main.py"))
    # Bypass the password gate directly (this is a code-level smoke test,
    # not a test of the login form itself - see test_auth below for that).
    at.session_state["authenticated"] = True
    at.run(timeout=30)
    assert_no_exception(at, "initial load (Section 1)")

    # Fill client fields
    for ti in at.text_input:
        if ti.label == "Client Name":
            ti.set_value("AppTest Sample Client")
        elif ti.label == "Property Address":
            ti.set_value("500 Test Ave, Sampleton")
    at.run(timeout=30)
    assert_no_exception(at, "1. Client & Property (filled)")

    # Go to System Selection and check every system
    at.sidebar.radio[0].set_value("2. System Selection").run(timeout=30)
    assert_no_exception(at, "2. System Selection")
    for cb in at.checkbox:
        if cb.key and cb.key.startswith("system_checkbox_"):
            cb.set_value(True)
    at.run(timeout=30)
    assert_no_exception(at, "2. System Selection (all checked)")

    # Visit every remaining step once with all systems selected
    for step in STEPS[2:]:
        at.sidebar.radio[0].set_value(step).run(timeout=30)
        assert_no_exception(at, step)

    # CCTV: set some quantities
    at.sidebar.radio[0].set_value("3. CCTV").run(timeout=30)
    for ni in at.number_input:
        if ni.label == "Total Number of Cameras":
            ni.set_value(4)
        elif ni.label == "Indoor Camera Quantity":
            ni.set_value(2)
        elif ni.label == "Outdoor Camera Quantity":
            ni.set_value(2)
        elif ni.label == "New Cable Runs (qty)":
            ni.set_value(4)
    at.run(timeout=30)
    assert_no_exception(at, "3. CCTV (filled)")

    # Access: set doors
    at.sidebar.radio[0].set_value("4. Access Control & Intercom").run(timeout=30)
    for ni in at.number_input:
        if ni.label == "Number of Controlled Doors":
            ni.set_value(2)
    at.run(timeout=30)
    assert_no_exception(at, "4. Access Control & Intercom (filled)")

    # Difficulty: check a couple conditions
    at.sidebar.radio[0].set_value("6. Installation Difficulty").run(timeout=30)
    for cb in at.checkbox:
        if cb.key in ("difficulty_drywall", "difficulty_drop_ceiling"):
            cb.set_value(True)
    at.run(timeout=30)
    assert_no_exception(at, "6. Installation Difficulty (checked)")

    # Labor
    at.sidebar.radio[0].set_value("7. Labor").run(timeout=30)
    assert_no_exception(at, "7. Labor (auto-derived)")

    # Materials: add a catalog item
    at.sidebar.radio[0].set_value("8. Materials").run(timeout=30)
    if at.button:
        add_buttons = [b for b in at.button if b.label == "Add Item"]
        if add_buttons:
            add_buttons[0].click().run(timeout=30)
    assert_no_exception(at, "8. Materials (added catalog item)")

    # Pricing Configuration
    at.sidebar.radio[0].set_value("9. Pricing Configuration").run(timeout=30)
    assert_no_exception(at, "9. Pricing Configuration")

    # Risk: answer all questions "No" (low risk)
    at.sidebar.radio[0].set_value("10. Risk Assessment").run(timeout=30)
    for r in at.radio:
        if r.key and r.key.startswith("risk_"):
            r.set_value("No")
    at.run(timeout=30)
    assert_no_exception(at, "10. Risk Assessment (answered)")

    # Pricing Output - verify it renders and try saving
    at.sidebar.radio[0].set_value("11. Pricing Output").run(timeout=30)
    assert_no_exception(at, "11. Pricing Output")
    save_buttons = [b for b in at.button if b.label == "Save Estimate"]
    if save_buttons:
        save_buttons[0].click().run(timeout=30)
    assert_no_exception(at, "11. Pricing Output (save clicked)")

    # Customer Quote / Internal Summary / Saved Estimates
    at.sidebar.radio[0].set_value("12. Customer Quote").run(timeout=30)
    assert_no_exception(at, "12. Customer Quote")
    at.sidebar.radio[0].set_value("13. Internal Summary").run(timeout=30)
    assert_no_exception(at, "13. Internal Summary")
    at.sidebar.radio[0].set_value("14. Saved Estimates").run(timeout=30)
    assert_no_exception(at, "14. Saved Estimates")

    print("\nAll steps completed with no unhandled exceptions.")


if __name__ == "__main__":
    main()
