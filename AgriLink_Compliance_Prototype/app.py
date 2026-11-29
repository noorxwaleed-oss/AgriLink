from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import streamlit as st
from dotenv import load_dotenv

from compliance_engine import build_audit_record, run_rules

load_dotenv()
BASE_DIR = Path(__file__).resolve().parent
AUDIT_PATH = BASE_DIR / "agri_link_audit.jsonl"

st.set_page_config(page_title="AgriLink Compliance Agent", page_icon="🌾", layout="wide")

st.title("AgriLink Compliance Agent")
st.caption("Market-entry requirements checker — draft decision support, not final customs or legal advice")

with st.sidebar:
    st.header("How the agent works")
    st.markdown("""
    1. Collect structured trade data.
    2. Validate incomplete or incorrect input.
    3. Apply the versioned ruleset.
    4. Compare requirements with provided documents.
    5. Assign risk and human-review status.
    6. Use AI to explain the structured result.
    7. Save a masked audit record.
    """)
    st.info("The AI explains the rules result; it does not invent the checklist.")

if "last_record" not in st.session_state:
    st.session_state.last_record = None

with st.form("compliance_form"):
    st.subheader("1. Collect trade information")
    col1, col2, col3 = st.columns(3)
    with col1:
        product = st.text_input("Product", value="Fresh tomatoes")
        product_form = st.selectbox("Product form", ["Fresh", "Frozen", "Dried", "Processed", ""])
        origin = st.selectbox("Origin country", ["Morocco", "Egypt", "Kenya", "Spain", ""])
    with col2:
        destination = st.selectbox("Destination market", ["France", "Germany", "Netherlands", "United States", ""])
        quantity = st.number_input("Quantity (kg)", min_value=-10000.0, value=1000.0, step=100.0)
        organic = st.checkbox("Product is declared organic")
    with col3:
        document_options = [
            "Commercial invoice",
            "Packing list",
            "Phytosanitary certificate",
            "Cold-chain record",
            "Importer entry information",
            "Ingredient and allergen statement",
            "Organic certificate",
            "Organic certificate (expired)",
        ]
        documents = st.multiselect("Documents currently available", document_options, default=["Commercial invoice", "Packing list"])
        st.write("The available-document list is intentionally explicit for a reliable demo.")

    submitted = st.form_submit_button("Run Compliance Agent", type="primary", use_container_width=True)

if submitted:
    data: dict[str, Any] = {
        "product": product,
        "product_form": product_form,
        "origin": origin,
        "destination": destination,
        "quantity": quantity,
        "organic": organic,
        "documents": documents,
    }
    result = run_rules(data)

    explanation = ""
    ai_used = False
    if result["status"] == "completed":
        try:
            from openai import OpenAI

            api_key = os.getenv("OPENAI_API_KEY", "").strip()
            if api_key:
                base_url = os.getenv("OPENAI_API_BASE", "").strip()
                client = OpenAI(api_key=api_key, base_url=base_url) if base_url else OpenAI(api_key=api_key)
                model = os.getenv("AGRI_LINK_MODEL", "gpt-6-luna")
                prompt = {
                    "trade_input": data,
                    "structured_rules_result": result,
                    "instruction": "Explain this draft compliance result for a platform reviewer in plain English. Do not add requirements that are absent from the structured result. Mention missing data, risk, human-review reasons, and the next action. State clearly that this is not final legal or customs advice.",
                }
                response = client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": "You are the explanation layer of a food-trade compliance workflow. Use only the supplied structured result."},
                        {"role": "user", "content": json.dumps(prompt, ensure_ascii=False)},
                    ],
                    max_completion_tokens=500,
                    extra_body={"reasoning": {"effort": "low"}},
                )
                explanation = response.choices[0].message.content or ""
                ai_used = True
        except Exception as exc:
            explanation = f"AI explanation unavailable, so the transparent fallback was used. Technical note: {type(exc).__name__}."

    if not explanation:
        if result["status"] != "completed":
            explanation = "The agent cannot run the checklist yet. Correct the input problems above, then run it again."
        else:
            missing = ", ".join(result["missing_documents"]) or "none"
            explanation = (
                f"The rules engine found {len(result['requirements'])} requirement(s). "
                f"Missing: {missing}. Risk level: {result['risk_level']}. "
                + ("Human review is required before the transaction moves forward." if result["human_review"] else "No high-risk exception was detected by this prototype ruleset.")
                + " This is a draft decision-support result, not final customs, legal, or food-safety advice."
            )

    record = build_audit_record(data, result, explanation, ai_used)
    with AUDIT_PATH.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    st.session_state.last_record = record

record = st.session_state.last_record
if record:
    result = record["rules_result"]
    st.divider()
    st.subheader("2. Agent result")
    if result["status"] == "input_correction_required":
        st.error("Input correction required")
        for error in result["errors"]:
            st.write(f"- {error}")
        st.info("The workflow stopped safely instead of guessing.")
    else:
        metric1, metric2, metric3 = st.columns(3)
        metric1.metric("Risk level", result["risk_level"].upper())
        metric2.metric("Requirements", len(result["requirements"]))
        metric3.metric("Human review", "YES" if result["human_review"] else "NO")

        st.markdown("### Requirement checklist")
        st.dataframe(result["requirements"], use_container_width=True, hide_index=True)
        left, right = st.columns(2)
        with left:
            st.markdown("### Missing documents")
            st.write(result["missing_documents"] or "None detected")
            st.markdown("### Human-review reasons")
            st.write(result["needs_human_review"] or "No exception detected")
        with right:
            st.markdown("### Sources and rule version")
            st.write(result["sources"])
            st.write(f"Ruleset: {result['ruleset_version']} — reviewed {result['rules_last_reviewed']}")

    st.markdown("### AI explanation")
    st.write(record["ai_explanation"])
    st.caption(f"AI explanation used: {'Yes' if record['ai_used'] else 'No — transparent fallback'}")

    with st.expander("Audit record"):
        st.json(record)

st.divider()
st.warning("All customs, labelling, pricing, and market-entry outputs are drafts for review. The prototype rules are synthetic demonstration data and must not be used to clear a real shipment.")
