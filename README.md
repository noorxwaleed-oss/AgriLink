# 🌾 AgriLink

> **AgriLink**: AgriLink is a digital platform for food and agricultural products designed to simplify and streamline these complex trade processes. Rather than simply listing products, AgriLink uses agentic workflow to handle the heavy lifting across every stage of a transaction. 

---

## ✨ Overview

AgriLink connects **producers and exporters** with **buyers and importers**. Instead of relying on layers of intermediaries, a team of specialized AI agents handles each step of a deal: verification, product listing, supplier matching, requirements checking, pricing, and delivery follow-up. A supervisor agent checks every result before it runs, and a human approves the sensitive decisions.

This repository contains two things:

1. **The vision** for running the whole platform with AI (see `docs/`).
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

### Platform vision: the six agents

| # | Agent | Task |
|---|---|---|
| 1 | **Onboarding & Verification** | Checks company data and documents at sign-up |
| 2 | **Compliance** | Finds required and missing documents for a destination |
| 3 | **Deal & Payment** | Follows the deal from offer to delivery |
| 4 | **Quality Check** | examines product information and photos to identify possible quality concerns |
| 5 | **Regulatory Watch** | Monitors official sources and proposes rule updates |
| 6 | **Supervisor / Auditor** | Reviews every agent's output and stops doubtful results |

**Deal flow:** Sign-up → Onboarding → Listing → Matching → Compliance → Pricing → Deal & Payment → Delivery, with the Supervisor checking each handoff.

**Human approval is always required for:** signing contracts, releasing payments, rejecting shipments, and any result the Supervisor flags.

📄 The full vision and diagram are in `docs/AgriLink_Vision.pdf`.


## ✅ Project Status

**Complete**
- *AgriLink platform vision covering the eight-agent workflow from onboarding to delivery. *
- *Working Streamlit interface for the Market-Entry Requirements Checker. *
Structured input collection for product, product form, origin, destination, quantity, organic status, and available documents.
Validation of missing and incorrect input without crashing.
Versioned synthetic rules base for selected product forms and destinations.
Document comparison with Provided, Missing, and human-review results.
Risk-level assignment: Low, Medium, High, or Blocked.
Human-review flags for missing high-risk documents and expired certificates.
AI explanation layer for structured compliance results.
Rule-grounded design: the AI explains the result but does not create the requirements.
**Not complete**
- *(list honestly what is missing or simplified)*

**With more time**
- Cover more products and destinations, with every rule verified against its official source.
- Add the other agents (Matching, Pricing & Logistics) as working models.
- Add a Human-review screen for the admin.
- Add automatic checks that rules are still up to date.

---

