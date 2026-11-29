# AgriLink Compliance Agent Prototype

A small, working market-entry requirements checker for the AgriLink food and agriculture platform.

## What it demonstrates

1. Collects structured trade data from a user.
2. Validates incomplete and incorrect inputs without crashing.
3. Applies a versioned ruleset to determine required documents.
4. Compares required documents with documents provided by the user.
5. Uses an AI model to explain the result, highlight uncertainty, and suggest the next action.
6. Flags high-risk or uncertain cases for human review.
7. Records an audit log with the source, input, output, and timestamp.

## Important scope boundary

This is a decision-support prototype, not final customs, legal, food-safety, or import advice. Its rules are synthetic demonstration data. Every requirement is labelled with a source and rule version. In a production system, the rules would be maintained from verified official sources and changes would require human approval.

## Run locally

```bash
cd AgriLink_Compliance_Prototype
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Add an OpenAI-compatible API key and base URL to .env if you want live AI explanations.
streamlit run app.py
```

Then open the local URL printed by Streamlit.

The app also works without an API key. In that case it uses a transparent fallback explanation, so the rule engine and validation can still be demonstrated.

## AI configuration

The app reads these values from `.env`:

- `OPENAI_API_KEY`
- `OPENAI_API_BASE` (optional; defaults to `https://api.openai.com/v1`)
- `AGRI_LINK_MODEL` (optional; defaults to `gpt-6-luna`)

Do not commit `.env` or any API key. The included `.gitignore` protects it.

## Suggested live demo

### Case 1: valid but incomplete documents

- Product: Fresh tomatoes
- Origin: Morocco
- Destination: France
- Organic: No
- Documents: Commercial invoice, Packing list

Expected: the app marks the invoice and packing list as provided, the phytosanitary certificate as missing, and gives a draft recommendation.

### Case 2: incomplete input

Leave Product form empty.

Expected: the app explains that it needs Fresh, Frozen, Dried, or Processed before it can check requirements.

### Case 3: human-review case

- Organic: Yes
- Documents: Organic certificate (expired)

Expected: the app flags the expired certificate and routes the case to human review.

## Architecture

```text
User form
  -> Input validation
  -> Deterministic rules engine
  -> Document comparison
  -> Risk and human-review gate
  -> AI explanation layer
  -> Audit log
```

The AI does not invent the checklist. It explains the structured result produced by the rules engine. This is the key safety design choice for a real trade platform.
