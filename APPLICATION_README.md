# TAP Buddy

## Executive Summary
**TAP Buddy** is a specialized, asynchronous Frappe middleware application designed to automate communication between Learning Management Systems (LMS) and Glific (WhatsApp Business API). 

**Business Problem:** Educational organizations need to reliably dispatch complex, personalized WhatsApp notifications (campaigns, assignment reminders, group announcements) to students and parents based on events originating in an external LMS. 

**High-Level Architecture:** TAP Buddy constantly ingests LMS events (via webhooks and polling) and synchronizes entities (Schools, Students). It allows administrators to create targeted "Campaigns." A minutely scheduler processes these campaigns, dynamically resolves recipient HSM (Highly Structured Message) templates, and robustly dispatches them via the Glific API while managing rate limits, failures, and token rotations.

---

## Core Features

### LMS Integration
- **Student & School Sync**: Synchronizes the hierarchical LMS data model into local Frappe tables for targeting.
- **Batch Sync**: Maps students to logical groups for segment-based messaging.
- **Assignment Polling**: Periodically queries the LMS for pending tasks to trigger automated reminder campaigns.
- **Automation Engine**: Translates raw LMS Webhook payloads (e.g., "Student Enrolled") into actionable message events.
- **Token Rotation**: Securely refreshes and manages expiring LMS integration keys.

### WhatsApp Messaging
- **Templates**: Syncs approved HSM templates from Glific into Frappe.
- **HSMs**: Dynamically injects context (e.g., student name, dates) into WhatsApp-approved message templates prior to dispatch.
- **Campaigns**: Powerful scheduling engine allowing for immediate or scheduled mass-dispatch to filtered recipients.
- **Delivery Tracking**: Asynchronously records API successes, `message_id`s, and timestamps via `Message Log`.
- **Retry Handling**: Automatically detects transient failures (e.g., HTTP 429) and re-queues dispatches.
- **Failure Handling**: Identifies terminal errors (e.g., Invalid Phone Number) and short-circuits retries to conserve API quotas.

### WhatsApp Group Collections
- **Group Sync Architecture**: Communicates via GraphQL to fetch Glific WhatsApp Groups and their parent "Collections."
- **Collection Sync Architecture**: Idempotently upserts Collections into local custom DocTypes and rebuilds Many-to-Many mapping relationships.
- **Browser UI**: A Vue.js Single Page Application (SPA) providing administrators a clean interface to view and manually sync Collections and Groups.
- **Campaign Targeting**: Allows campaigns to select an entire "Collection" rather than individual students.
- **Group Dispatch Flow**: Resolves all underlying WhatsApp Groups mapped to a Collection and dispatches the message directly to the Group IDs.
- **Limitation (`sendMessageInWaGroup`)**: Glific's current architecture strictly limits group messaging support depending on the underlying WhatsApp Business API provider restrictions.

### Scheduler
- **Scheduled Jobs**: Minutely, Hourly, and Daily cron jobs orchestrate the entire platform.
- **Cron Frequencies**: 
  - `*/1` - Active Campaign triggers.
  - `*/5` - Webhook processing.
  - `0,30` - Retry sweeps.
  - `Daily` - Group Collection background syncs.
- **Worker Responsibilities**: Separates tasks into `short`, `default`, and `long` RQ queues to prevent LMS ingestion from blocking critical WhatsApp message dispatches.

### Security
- **Secret Management**: Passwords, Webhook Secrets, and API Tokens are stored using Frappe's native encrypted `Password` fields.
- **Token Lifecycle**: Glific access tokens are automatically refreshed upon `401 Unauthorized` responses without dropping the current message payload.
- **Authentication Architecture**: Endpoints are strictly whitelisted and secured by API Keys or Frappe Session cookies.
- **Encryption Strategy**: Standard Frappe AES encryption for sensitive configuration blocks.

### Reliability
- **Circuit Breakers**: `terminal_failure` flags permanently halt processing for fundamentally broken records.
- **Deduplication**: `idempotency_key` generation prevents duplicate messages across concurrent worker threads.
- **Distributed Locks**: Background jobs utilize Frappe's caching layer to prevent overlapping syncs.
- **Idempotency**: All Upsert operations (LMS and Glific) are designed to safely overwrite existing data without creating duplicates.

---

## Installation Guide

### Existing Production Bench (Supported)
TAP Buddy is designed to run on Frappe v16+.
1. Ensure your Frappe bench is initialized.
2. Clone the app: `bench get-app tap_buddy`
3. Install onto the site: `bench --site tapbuddy.local install-app tap_buddy`
4. Migrate: `bench --site tapbuddy.local migrate`
5. Enable Schedulers: `bench --site tapbuddy.local enable-scheduler`

### New Developer Setup
Ensure you have Python 3.11+ and Node 18+ installed. 
Follow the standard `bench init` flow, but do not execute any Docker containers unless for isolated reference. 

### Docker Reference Deployment (Reference Only)
> [!WARNING]
> **Custom DocTypes Portability Limitation**
> TAP Buddy currently implements the `WhatsApp Group` features using database-managed custom DocTypes (`custom=1`). These JSON definitions are not tracked in Git. 
> 
> Therefore, **attempting a fresh installation on a brand-new Docker container will fail** with a `DoesNotExistError`. 
> 
> You **must** restore a database dump from the Production environment into your local environment before the application will boot successfully.

Refer to `apps/tap_buddy/deployment/README.md` for Docker reference architectures.

---

## Developer Onboarding Guide

### 1. Repository Structure Walkthrough
- `apps/tap_buddy/`: The root directory of the application.
- `services/`: Core Python business logic (e.g., `glific_client.py`, `group_collection_sync.py`, `recipients.py`).
- `api/`: Whitelisted Frappe endpoints consumed by webhooks and the Vue SPA.
- `tasks/`: Scheduled jobs, specifically `scheduler.py` which orchestrates cron events.
- `doctype/`: JSON schema definitions for standard database tables.
- `page/`: Standard Frappe pages.
- `deployment/`: Docker reference assets and recovery guidelines.
- `docs/`: In-depth architectural documentation.

### 2. First-Day Developer Checklist
- [ ] **Install dependencies**: `bench get-app tap_buddy`
- [ ] **Configure environment variables**: Setup `site_config.json` with your DB credentials.
- [ ] **Verify database connectivity**: Confirm Postgres `psql` access.
- [ ] **Verify Redis connectivity**: Confirm Cache, Queue, and SocketIO are active.
- [ ] **Verify scheduler**: Run `bench --site [site] doctor` to ensure workers are alive.
- [ ] **Verify LMS integration**: Trigger a manual student sync.
- [ ] **Verify Glific integration**: Trigger a manual "Sync with Glific" from the UI.

### 3. Common Development Commands
- `bench start` - Boot the web server and background workers.
- `bench migrate` - Apply schema changes.
- `bench build` - Compile Vue/JS assets.
- `bench restart` - Restart Gunicorn workers.
- `bench clear-cache` - Flush Redis caches.
- `bench execute [module.path]` - Run a specific Python function instantly.
- `bench console` - Open an interactive Python shell with the Frappe context loaded.

### 4. Common Debugging Commands
- **View Worker Logs**: `tail -f logs/worker.log`
- **View Web Logs**: `tail -f logs/web.error.log`
- **Check RQ Queues**: `bench --site [site] doctor`

### 5. How to Trace a Campaign End-to-End
1. **Creation**: Look at `TAP Campaign` doctype.
2. **Trigger**: Trace `scheduler.py -> trigger_scheduled_campaigns()`.
3. **Resolution**: Trace `recipients.py -> _create_dispatch_attempt()`.
4. **Dispatch**: Trace `glific_client.py -> send_whatsapp_message()`.
5. **Logging**: Trace `Message Log` creation in `recipients.py`.

### 6. How to Trace a WhatsApp Group Sync End-to-End
1. **Trigger**: User clicks "Sync" in `whatsapp_browser.py`.
2. **Execution**: Enqueues `group_collection_sync.py -> sync_collections_and_groups()`.
3. **GraphQL Fetch**: Calls `glific_client.py -> get_group_collections()`.
4. **Upsert**: Modifies `WhatsApp Group Collection` and rebuilds `WhatsApp Group Collection Mapping`.

### 7. How to Safely Deploy Changes
1. Push your branch.
2. SSH into the production server.
3. `cd tap-bench`
4. `bench update --patch` (Automatically pulls, migrates, builds, and restarts).

### 8. Release Checklist
- [ ] Run `bench migrate` locally to test schema changes.
- [ ] Ensure no custom DocTypes were inadvertently created without being exported via fixtures.
- [ ] Verify `bench build` succeeds.
- [ ] Back up the production database before `bench update`.

### 9. Rollback Checklist
- [ ] Check `logs/worker.log` for immediate stack traces.
- [ ] Restore the pre-deployment database dump using `bench --site [site] restore [dump.sql.gz]`.
- [ ] Run `git revert` or checkout the previous stable commit on the server.
- [ ] `bench restart`.

---

## Operational Runbooks

### Glific Failure Recovery
- **Symptom**: All messages failing.
- **Cause**: Invalid Token.
- **Resolution**: The system automatically attempts a `401` refresh. If that fails, manually update `TAP Buddy Settings` with a fresh `glific_token` generated from the Glific dashboard.

### LMS Failure Recovery
- **Symptom**: Student syncs throwing HTTP timeouts.
- **Resolution**: Check the LMS Base URL in `LMS Integration Settings`. Restart background workers (`bench restart`) if the LMS API was briefly offline to clear stale HTTP connections.

### Scheduler Recovery
- **Symptom**: Campaigns stuck in "Processing" indefinitely.
- **Resolution**: Run `bench doctor`. If workers are dead, restart supervisor/bench. The internal `_sweep_stale_processing_recipients` cron will automatically recover stuck messages within 45 minutes.

### Campaign Failure Recovery
- **Symptom**: Specific recipients marked as "Failed".
- **Resolution**: Check `Dispatch Attempt` logs for the specific `error_message`. If transient, the system will retry automatically. If terminal (e.g., Invalid Phone), correct the phone number in the underlying `Student` record and duplicate the campaign.

### WhatsApp Group Sync Recovery
- **Symptom**: New groups not appearing in the Frappe UI.
- **Resolution**: Click "Manual Sync". Check `worker.log` for GraphQL parsing errors.

---

## Backup & Recovery
Due to limitations regarding custom DocTypes, the production database is the ultimate source of truth. 

**Backups**: You must take daily automated backups using `bench backup --with-files`. 
**Disaster Recovery**: Refer explicitly to `apps/tap_buddy/deployment/backup_and_recovery.md` for exact restoration commands.
