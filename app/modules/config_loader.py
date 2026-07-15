"""
Loads and saves the editable JSON configuration files that live in /data.

These files are the "knobs" of the estimating system: labor rates, the
materials catalog, difficulty multipliers, pricing defaults, and risk
scoring rules. Nothing in this file contains business numbers itself -
it only knows how to read/write the JSON files on disk. See docs/README.md
for instructions on editing these values without touching any code.
"""
import json
from pathlib import Path

# Project root is two levels up from this file (app/modules/config_loader.py -> app -> root)
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
DATA_DIR = PROJECT_ROOT / "data"

LABOR_RATES_FILE = DATA_DIR / "labor_rates.json"
MATERIALS_CATALOG_FILE = DATA_DIR / "materials_catalog.json"
DIFFICULTY_FILE = DATA_DIR / "difficulty_multipliers.json"
PRICING_CONFIG_FILE = DATA_DIR / "pricing_config.json"
RISK_CONFIG_FILE = DATA_DIR / "risk_config.json"


def _load_json(path: Path):
    if not path.exists():
        raise FileNotFoundError(
            f"Required configuration file is missing: {path}. "
            "Restore it from the data/ folder before continuing."
        )
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_json(path: Path, data) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def load_labor_rates() -> dict:
    return _load_json(LABOR_RATES_FILE)


def load_materials_catalog() -> list:
    return _load_json(MATERIALS_CATALOG_FILE)


def save_materials_catalog(catalog: list) -> None:
    _save_json(MATERIALS_CATALOG_FILE, catalog)


def load_difficulty_multipliers() -> dict:
    return _load_json(DIFFICULTY_FILE)


def load_pricing_config() -> dict:
    return _load_json(PRICING_CONFIG_FILE)


def load_risk_config() -> dict:
    return _load_json(RISK_CONFIG_FILE)
