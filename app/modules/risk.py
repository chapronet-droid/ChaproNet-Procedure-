"""
Risk scoring.

Each risk question in data/risk_config.json contributes its weight to the
score only when answered the "risky" way (risk_if_answer). The total score
is bucketed into Low/Medium/High/Very High, which drives a recommended
contingency percentage that the estimator can still override.
"""
from dataclasses import dataclass


@dataclass
class RiskResult:
    score: int
    max_possible_score: int
    level: str                      # Low, Medium, High, Very High
    recommended_contingency_pct: float
    requires_management_review: bool
    unanswered_keys: list


def calculate_risk(answers: dict, risk_config: dict) -> RiskResult:
    questions = risk_config["questions"]
    thresholds = risk_config["thresholds"]
    contingency_by_level = risk_config["contingency_by_level"]

    score = 0
    max_possible = 0
    unanswered = []

    for q in questions:
        max_possible += q["weight"]
        answer = answers.get(q["key"])
        if answer is None:
            unanswered.append(q["key"])
            continue
        if answer == q["risk_if_answer"]:
            score += q["weight"]

    if score <= thresholds["low_max"]:
        level = "Low"
    elif score <= thresholds["medium_max"]:
        level = "Medium"
    elif score <= thresholds["high_max"]:
        level = "High"
    else:
        level = "Very High"

    return RiskResult(
        score=score,
        max_possible_score=max_possible,
        level=level,
        recommended_contingency_pct=contingency_by_level[level],
        requires_management_review=(level == "Very High"),
        unanswered_keys=unanswered,
    )
