# TAP Buddy - Comprehensive LLM Context & Architecture Document

> **CRITICAL INSTRUCTION TO AI ASSISTANTS:** You are reading the universal context file for the `tap_buddy` application. This document contains the exact architecture, database schema, workflow logic, and current environment state. **Read this entire document before answering questions, generating code, or planning changes.**

---

## 1. Executive Summary
**TAP Buddy** is a custom Frappe/ERPNext application engineered to orchestrate high-volume, dynamic WhatsApp messaging campaigns. It serves as a middleware layer that connects an internal database of schools, students, and groups to **Glific** (a WhatsApp Business Solution Provider API). 

The primary capabilities include:
- Executing batch messaging to thousands of individuals and WhatsApp groups.
- Dynamically resolving variables (context) for WhatsApp Flows using raw SQL queries.
- Receiving and processing asynchronous delivery receipts (Sent, Delivered, Read, Failed) via webhooks.

---

## 2. Current Environment & Repository State
* **Baseline Synchronization:** The local repository is currently a **100% byte-for-byte replica** of the production VM.
* **Active Branch:** `release/flow-library-v2`
* **Commit SHA:** `08ef520d9c58edba38142a7146f88d4b697f423d`
* **Active Hotfixes:** The production VM (and this local repo) is running several uncommitted, untracked hotfix scripts located in `apps/tap_buddy/tap_buddy/services/` (e.g., `check_flows.py`, `live_uat.py`, `deploy_master_flows.py`, and JSON artifacts in `generated_flows/`). **These must not be deleted or ignored.**
* **Current Blocker (Known Issue):** A major error currently plaguing the system is `"DocType WhatsApp Group not found"`. The `WhatsApp Group` DocType is referenced in the code (as a Link field target) but is missing from the Frappe schema. **Constraint:** You are NOT allowed to create this DocType or modify the schema without explicit permission, as you are currently in an investigation phase.

---

## 3. Core Dependencies & External APIs
### Glific API (GraphQL)
Glific handles the actual WhatsApp communication. `tap_buddy` relies on Glific for:
1. **Authentication:** Uses JWT tokens (stored in `TAP Buddy Settings`) to authenticate. Tokens expire and are refreshed dynamically.
2. **Sending Messages:** Triggers standard HSMs (Highly Structured Messages) or Interactive WhatsApp Flows using the `sendTemplateMessage` GraphQL mutation.
3. **Webhooks:** Glific pushes delivery statuses to `tap_buddy` either directly or via BigQuery routines.

---

## 4. Database Schema (Frappe DocTypes)
The application relies heavily on standard and custom Frappe DocTypes. 

### A. Configuration & Logs
* **`TAP Buddy Settings` (Single):** Stores `glific_api_url`, `glific_token` (JWT password field), and `glific_access_token`. 
* **`Message Log`:** The most critical audit table.
  - Fields: `campaign` (Link), `school` (Link), `phone_number` (Data), `message` (Text), `status` (Select: Sent, Delivered, Read, Failed), `provider_message_id` (Data - maps to Glific's ID), `sent_at` (Datetime).

### B. Campaign Execution
* **`TAP Campaign`:** The master document for a messaging blast.
  - Fields: `campaign_name` (Data), `status` (Select: Draft, Scheduled, Completed, Failed), `send_date` (Datetime), `target_audience` (Select/JSON), `flow_id` (Data - maps to Glific flow).
* **`Campaign Recipient`:** Child table or linked DocType tracking individual targets for a Campaign.
  - Fields: `campaign` (Link), `recipient_type` (Select: Individual, Group), `phone_number` / `group_id`, `status` (Sent/Failed).

### C. Entities (Target Audience)
* **`School`:** Educational institutions. Has fields like `school_name` and `whatsapp_number`.
* **`WhatsApp Group` (CURRENTLY MISSING):** Designed to store metadata for groups (e.g., PTA groups, teacher groups). Phone numbers typically end in `@g.us` (the standard WhatsApp group JID format).

---

## 5. Codebase Architecture Deep Dive
The application is structured into discrete modules within `apps/tap_buddy/tap_buddy/`.

### A. `services/` (Core Logic)
* `glific_client.py`: The GraphQL API wrapper. Manages the HTTP requests, handles 401 Unauthorized errors (token refreshes), and executes `send_message()` and `trigger_flow()` mutations.
* `flow_sync.py`: Periodically queries Glific to download and synchronize the latest WhatsApp Flow definitions (parameters, IDs) into the local Frappe database.
* `campaign_generation.py`: The engine that takes a `TAP Campaign`, identifies all `Campaign Recipients`, and queues them up for sending.

### B. `dynamic_context/` (The Intelligence Engine)
Before a flow is sent to a recipient, the template variables (e.g., student name, attendance score) must be resolved.
* `providers/data.py`: Executes raw SQL queries to fetch the required data for a recipient.
* `sql/tvfs/`: Contains the actual raw SQL files. For example, `get_engagement_context_v1.sql` fetches engagement metrics for a user, while `get_onboarding_context_v1.sql` fetches welcome info.
* `flow_registry.json`: The mapping file. It defines standard flows (e.g., `builtin_priority`, `builtin_feedback`) and specifies what fields are required, their default values, and regex validations. It dictates how the output of the SQL TVFS maps to the Glific API parameters.

### C. `api/` (Endpoints)
* `glific_bq_webhook.py`: A whitelisted endpoint (`@frappe.whitelist(allow_guest=True)`). Glific sends HTTP POST requests here containing message delivery receipts. The script extracts the `provider_message_id` and the new `status`, then updates the corresponding `Message Log` record.

### D. `tasks/` (Scheduled Jobs)
* `scheduler.py`: Contains functions mapped to `hooks.py` cron jobs. It polls for scheduled `TAP Campaigns` and triggers them, and it handles data synchronization (e.g., LMS students).

---

## 6. WGAS (WhatsApp Group Automation System)
The **WGAS** is a newly engineered subsystem specifically designed to target WhatsApp Groups rather than individuals.

**The Workflow:**
1. **Targeting:** A campaign selects a list of `WhatsApp Group` records (using group JIDs `...-...@g.us`).
2. **Context Resolution:** The `dynamic_context` module runs specialized SQL queries for groups (e.g., `get_announcements_context_v1.sql`, `get_celebratory_context_v1.sql`) to fetch aggregate group data, since standard individual student metrics don't apply.
3. **Dispatch:** The `glific_client.py` sends the flow to the group ID.
4. **Logging:** A `Message Log` is created for the group. 
*Note:* Webhook tracking for group messages can behave differently than individual messages, and the system relies on `provider_message_id`.

---

## 7. How to Write Code for this Repository
When instructed to write or modify code in this repository, strictly adhere to the following:
1. **Frappe Best Practices:** Use `frappe.get_doc()`, `frappe.db.sql()`, and standard ORM methods where possible.
2. **No Arbitrary Schema Changes:** Never suggest running `bench new-doctype` or adding fields via `custom_field.py` unless explicitly approved.
3. **Error Handling:** External calls to Glific must use robust try/except blocks and handle circuit breakers or token expirations gracefully.
4. **Testing:** The user utilizes Pytest heavily (configured in `cypress/e2e/` or `tests/`).
5. **Pathing:** All absolute paths should start from `/Users/blackstar/dev/client/tap-bench/`. All app code is in `apps/tap_buddy/tap_buddy/`.

---
**End of Context Document.**
