from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent
RULES_PATH = BASE_DIR / "rules.json"


def load_rules() -> dict[str, Any]:
    return json.loads(RULES_PATH.read_text(encoding="utf-8"))


def validate_input(data: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    required = ["product", "product_form", "origin", "destination"]
    for field in required:
        if not str(data.get(field, "")).strip():
            errors.append(f"{field.replace('_', ' ').title()} is required.")
    quantity = data.get("quantity")
    try:
        quantity_value = float(quantity)
        if quantity_value <= 0:
            errors.append("Quantity must be greater than zero.")
    except (TypeError, ValueError):
        errors.append("Quantity must be a positive number.")
    if data.get("destination") == data.get("origin") and data.get("origin"):
        errors.append("Origin and destination should not be the same country for an export check.")
    return errors


def find_rule(data: dict[str, Any], ruleset: dict[str, Any]) -> dict[str, Any] | None:
    for rule in ruleset["rules"]:
        if data["product_form"] in rule["product_forms"] and data["destination"] in rule["destinations"]:
            return rule
    return None


def run_rules(data: dict[str, Any]) -> dict[str, Any]:
    ruleset = load_rules()
    errors = validate_input(data)
    if errors:
        return {
            "status": "input_correction_required",
            "human_review": False,
            "risk_level": "blocked",
            "errors": errors,
            "requirements": [],
            "provided_documents": data.get("documents", []),
            "missing_documents": [],
            "needs_human_review": [],
            "sources": [],
            "ruleset_version": ruleset["ruleset_version"],
        }

    rule = find_rule(data, ruleset)
    requirements: list[dict[str, Any]] = []
    sources: list[str] = []
    if rule:
        requirements.extend(rule["requirements"])
        sources.append(f"{rule['id']} ({ruleset['ruleset_version']})")
    else:
        requirements.append({
            "name": "Destination-specific regulatory review",
            "reason": "The prototype does not contain a matching product-form and destination rule.",
            "source": "Prototype coverage boundary",
            "risk": "high",
        })
        sources.append("Prototype coverage boundary")

    if data.get("organic"):
        conditional = ruleset["conditional_requirements"][0]["requirement"]
        requirements.append(conditional)
        sources.append("Conditional organic-claim rule")

    provided = {str(x).strip().lower(): str(x).strip() for x in data.get("documents", []) if str(x).strip()}
    result_requirements: list[dict[str, Any]] = []
    missing: list[str] = []
    human_review: list[str] = []
    for req in requirements:
        key = req["name"].lower()
        provided_match = next((value for norm, value in provided.items() if norm == key or key in norm or norm in key), None)
        status = "Provided" if provided_match else "Missing"
        if not provided_match:
            missing.append(req["name"])
            if req.get("risk") == "high":
                human_review.append(f"Missing high-risk document: {req['name']}")
        result_requirements.append({**req, "status": status, "provided_as": provided_match})

    # Explicitly surface a common exception for an expired certificate entered by the user.
    expired = [doc for doc in data.get("documents", []) if "expired" in str(doc).lower()]
    if expired:
        human_review.append("A provided document is marked expired; authenticity and acceptability require human review.")

    risk = "low"
    if missing:
        risk = "medium"
    if human_review or any(req.get("risk") == "high" and req["status"] == "Missing" for req in result_requirements):
        risk = "high"

    return {
        "status": "completed",
        "human_review": bool(human_review),
        "risk_level": risk,
        "errors": [],
        "requirements": result_requirements,
        "provided_documents": data.get("documents", []),
        "missing_documents": missing,
        "needs_human_review": human_review,
        "sources": sources,
        "ruleset_version": ruleset["ruleset_version"],
        "rules_last_reviewed": ruleset["last_reviewed"],
    }


def build_audit_record(data: dict[str, Any], result: dict[str, Any], explanation: str, ai_used: bool) -> dict[str, Any]:
    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "agent": "AgriLink Compliance Agent",
        "input": data,
        "rules_result": result,
        "ai_explanation": explanation,
        "ai_used": ai_used,
        "sensitive_data_note": "Prototype contains no personal data; production logs must mask sensitive data and secrets.",
    }
