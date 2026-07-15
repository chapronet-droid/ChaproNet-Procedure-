# ChaproNet Estimator - Phase 1 (Onsite Quoting Tool)

## Overview

A Python + Streamlit application that walks a salesperson or technician through a
standardized site survey (client/property, systems, CCTV, access control/intercom,
networking/cabling/AV, installation difficulty, labor, materials, pricing
configuration, and risk) and produces a recommended selling price plus a
professional customer quote and an internal cost/margin report. Estimates are saved
to a local SQLite database so estimated-vs-actual results can be compared after a
project completes.

## Phase 1 Architecture

**Stack:** Python + Streamlit (a session-state-driven wizard) + SQLite (saved
estimates) + JSON config files (editable pricing/labor/materials/risk tables).

**Design principles:**

- **Config-driven, not hardcoded.** Labor hours-per-task, hourly rates, the
  materials catalog, difficulty multipliers, overhead/contingency/margin defaults,
  and risk scoring all live in `data/*.json`. Pricing is retuned by editing plain
  JSON — never by touching calculation code.
- **Pure calculation layer.** All math (labor cost, materials cost, difficulty
  adjustment, overhead, contingency, margin ladder, risk score) lives in plain
  Python functions with no Streamlit dependency, so it is independently testable
  and reusable.
- **Clear cost/customer separation.** The customer-facing quote generator only
  ever receives a final price plus scope/quantity information — it has no access
  to unit costs, labor rates, or margins. The internal report is a separate
  generator with full cost visibility. This is enforced structurally (two
  different functions), not by a "hide costs" flag.
- **One SQLite table, JSON-blob detail + flat summary columns.** Full survey
  detail is stored as JSON per estimate so nothing is lost; the fields needed for
  sorting/reporting (client, address, revenue, cost, margin, actual vs. estimated)
  are also flat columns.

**One deliberate Phase 1 simplification:** the installation-difficulty multiplier
is the **maximum** multiplier among all conditions present at the site (e.g., if
both "Drywall" and "Concrete" are checked, the harder one - concrete - governs the
whole job), rather than compounding every condition multiplicatively. This mirrors
how estimators actually reason about a job and avoids unrealistic stacked
multipliers. It is a single, clearly labeled function
(`calculate_difficulty_multiplier` in `app/modules/calculations.py`) if the
approach should change later.

## Folder Structure

```
ChaproNet_OS/
├── requirements.txt
├── data/                        <- Every editable number lives here as plain JSON
│   ├── labor_rates.json         <- hourly rates + hours-per-task units
│   ├── materials_catalog.json   <- equipment catalog
│   ├── difficulty_multipliers.json
│   ├── pricing_config.json      <- markup/overhead/margin/fee defaults
│   ├── risk_config.json         <- risk questions, weights, thresholds
│   └── estimates.db             <- SQLite database (created on first run)
├── output/                      <- Saved customer quotes / internal reports (.txt)
└── app/
    ├── main.py                  <- Streamlit entrypoint - run this file
    ├── modules/                 <- Pure Python calculation logic (no Streamlit code)
    │   ├── config_loader.py
    │   ├── labor.py
    │   ├── materials.py
    │   ├── risk.py
    │   ├── calculations.py      <- core pricing formula
    │   ├── validation.py
    │   ├── db.py
    │   ├── estimate_engine.py   <- wires all of the above together
    │   ├── quote_generator.py   <- customer-facing document
    │   └── internal_report.py   <- internal-facing document
    ├── ui/                      <- One file per wizard section (Streamlit widgets)
    │   ├── section_client.py
    │   ├── section_systems.py
    │   ├── section_cctv.py
    │   ├── section_access.py
    │   ├── section_network.py
    │   ├── section_difficulty.py
    │   ├── section_labor.py
    │   ├── section_materials.py
    │   ├── section_pricing_config.py
    │   ├── section_risk.py
    │   ├── section_output.py
    │   ├── section_quote.py
    │   ├── section_internal.py
    │   └── section_saved.py
    └── tests/
        ├── test_pricing.py      <- 3 sample-project pricing tests
        └── test_ui_smoke.py     <- clicks through all 14 sections (Streamlit AppTest)
```

## Pricing Formula (Section 9)

```
Direct Cost = Materials Cost + Internal Labor Cost + Subcontractor Cost
              + Equipment Rental + Permits + Travel + Shipping
              + Other Direct Costs + Mobilization Fee

Adjusted Direct Cost = Direct Cost x Installation Difficulty Multiplier

Subtotal Before Profit = Adjusted Direct Cost + Overhead Allocation + Contingency

Recommended Selling Price = Subtotal Before Profit / (1 - Target Gross Margin)
```

- **Markup vs. margin:** Material markup is a cost-plus percentage applied to
  materials cost before the overall project margin is applied. Gross margin is
  `(Selling Price - Cost) / Selling Price`. Margin is capped below 100% (default
  ceiling 60%, configurable) so the formula can never divide by zero or go negative.
- **Minimum / Target / Premium price ladder:** minimum price uses the company's
  minimum acceptable margin; target price uses the target margin; premium price is
  the target price plus a configurable premium adder (schedule/complexity/warranty
  premium).
- **Risk-driven contingency:** each risk question contributes a weight to a score;
  the score buckets into Low/Medium/High/Very High, which recommends a contingency
  percentage (editable). Very High risk flags the estimate for management review.

## Windows Installation

1. Install Python 3.11+ from https://www.python.org/downloads/ (check "Add Python
   to PATH" during install).
2. Open PowerShell and navigate to the project folder:
   ```
   cd "C:\Users\TylerChapron\OneDrive - Diversity Wireless Partners\Documents\ChaproNet_OS"
   ```
3. Create a virtual environment:
   ```
   python -m venv .venv
   ```
4. Install the required packages:
   ```
   .venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
   The SQLite database is created automatically the first time the app runs.

## Starting the Application

```
.venv\Scripts\python.exe -m streamlit run app\main.py
```
Opens in the default browser at `http://localhost:8501`. Stop with `Ctrl+C` in the
terminal.

## How to Update Equipment Prices and Labor Units

No Python code changes are needed to change pricing. Edit the relevant file in
`data/` with any text editor:

- **Materials/equipment prices** - `data/materials_catalog.json`. Each item has
  `unit_cost`, `default_markup` (e.g. `0.25` = 25%), and `selling_price`
  (`unit_cost x (1 + default_markup)`, kept in sync manually).
- **Labor hours per task** - `data/labor_rates.json`, under `"task_hours"`.
- **Hourly rates** - same file, under `"hourly_rates"`.
- **Difficulty multipliers** - `data/difficulty_multipliers.json`.
- **Overhead / contingency / margin / fees** - `data/pricing_config.json` (also
  editable per-estimate in Section 9 of the app).
- **Risk questions and weights** - `data/risk_config.json`.

Materials can also be added to the catalog directly from the app (Section 8 has an
"Add Custom Item" form with a "save to catalog" checkbox).

## Testing

- `app/tests/test_pricing.py` - runs three realistic sample projects (small retail
  CCTV, occupied-office access control + intercom, large warehouse
  CCTV/networking/cabling) through the full pricing formula with sanity assertions.
- `app/tests/test_ui_smoke.py` - uses Streamlit's official `AppTest` framework to
  click through all 14 wizard sections and fails on any unhandled exception.

```
.venv\Scripts\python.exe app\tests\test_pricing.py
.venv\Scripts\python.exe app\tests\test_ui_smoke.py
```

Both currently pass with no errors or assertion failures.

## Known Phase 1 Limitations

- No PDF export - quotes/internal reports are plain text (`.txt`), viewable and
  downloadable in-app or saved to `output/`.
- No multi-user login - single-workstation tool for Phase 1.
- No estimate re-editing from the UI after save (Section 14 records actual
  cost/hours/final price on a saved estimate, but does not reopen the full wizard
  against a saved record).
