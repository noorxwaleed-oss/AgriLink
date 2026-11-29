# 🌾 AgriLink

> **AgriLink**: AgriLink is a digital platform for food and agricultural products designed to simplify and streamline these complex trade processes. Rather than simply listing products, AgriLink uses agentic workflow to handle the heavy lifting across every stage of a transaction. 

---

## ✨ Overview

AgriLink connects **producers and exporters** with **buyers and importers**. Instead of relying on layers of intermediaries, a team of specialized AI agents handles each step of a deal: verification, product listing, supplier matching, requirements checking, pricing, and delivery follow-up. A supervisor agent checks every result before it runs, and a human approves the sensitive decisions.

This repository contains two things:

1. **The vision** for running the whole platform with AI (see `docs/AgriLink_Platform.pdf`).
2. **A working model** of one function: the **Market-Entry Requirements Checker**. You enter a product and a destination (EU or US), and it lists the documents and registrations typically required, flags anything missing, explains each result, and marks what needs human review.

> ⚠️ Every output about customs, labelling, or pricing is a **draft for review**, not a final or approved result.

---

## ⚡ Key Features

- **🤖 Multi-agent workflow**: six agents cover the deal from onboarding to delivery.
- **✅ Requirements checker (working model)**: product + destination → required documents, with each item marked *Provided*, *Missing*, or *Needs human review*.
- **🧾 Explainable results**: every requirement shows the rule behind it and its source. The AI explains the result; it does not invent it.
- **🛡️ Supervisor checks**: format, rule, confidence, and range checks before any result is shown.
- **🙋 Human in the loop**: uncertain or incomplete cases are flagged for human review.
- **🧩 Graceful error handling**: missing or incorrect input never crashes the app; it explains the problem and asks for a correction.
- **📜 Full audit log**: each result is logged with its source, input, and output (sensitive data masked, no keys or secrets).

---

## 🏗️ System Architecture

### Platform vision: the seven agents

| # | Agent | Task |
|---|---|---|
| 1 | **Onboarding & Verification** | Checks company data and documents at sign-up |
| 2 | **Compliance** | Finds required and missing documents for a destination |
| 3 | **Deal & Payment** | Follows the deal from offer to delivery |
| 4 | **Quality Check** | examines product information and photos to identify possible quality concerns |
| 5 | **Dispute Assistant** | If the buyer reports damage, shortage, delay, or another delivery problem, the Dispute Assistant collects and organizes the relevant evidence. |
| 6 | **Regulatory Watch** | Monitors official sources and proposes rule updates |
| 7 | **Supervisor / Auditor** | Reviews every agent's output and stops doubtful results |

**Deal flow:** Sign-up → Onboarding → Listing → Matching → Compliance → Pricing → Deal & Payment → Delivery, with the Supervisor checking each handoff.

**Human approval is always required for:** signing contracts, releasing payments, rejecting shipments, and any result the Supervisor flags.

📄 The full vision and diagram are in `docs/AgriLink_Platform.pdf`.


## ✅ Project Status

**Complete**
- AgriLink platform vision covering the eight-agent workflow from onboarding to delivery. 
- Working Streamlit interface for the Market-Entry Requirements Checker. 
- Validation of missing and incorrect input without crashing.
- Versioned synthetic rules base for selected product forms and destinations.
- Risk-level assignment: Low, Medium, High, or Blocked.
- Human-review flags for missing high-risk documents and expired certificates.
  
**Not complete**
- The rules are synthetic demonstration data, not verified official customs rules.
- The prototype currently uses structured form fields rather than a full natural-language Intake Agent.
- The AI explanation is currently demonstrated mainly in English, not fully implemented in Arabic, English, and French.
- Uploaded PDF or image document analysis is not implemented.
- The system does not verify whether certificates are authentic with official authorities.
- The full Supervisor Agent is represented by validation and risk checks, but not yet as a separate agent module.
- There is no real human-review dashboard or admin queue.

**With more time**
-Replace synthetic rules with verified official rules for selected products and destinations.
- Add source URLs, effective dates, review dates, rule owners, and approval status to every rule.
- Build a natural-language Intake Agent that extracts structured trade data from user requests.
- Add PDF and image document upload with OCR and document-field extraction.
- Add document cross-checking for names, products, quantities, dates, and certificate status.
- Create an admin human-review dashboard with approve, reject, request-more-information, and pause actions.
- Add automated tests and task-specific benchmark results for different models.

---

