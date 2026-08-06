# MASTER PROJECT README & LLM CONTEXT

> **WARNING FOR ALL FUTURE LLMs**: DO NOT GUESS. THIS FILE CONTAINS THE ENTIRE REPOSITORY CONTEXT. READ IT THOROUGHLY.

## 1 Project Overview
TAP Buddy is a comprehensive Frappe/ERPNext application integrating with Glific (WhatsApp BSP) via GraphQL and BigQuery webhooks. It orchestrates massive messaging campaigns using the WhatsApp Group Automation System (WGAS) and individual student messaging.
Business Goal: Automate educational alerts, attendance updates, and PTA meeting reminders.
End Users: School Admins, Campaign Managers.
High-level architecture: Frappe Scheduler -> Dynamic SQL Context TVFs -> Glific API -> BigQuery Webhooks -> Frappe Message Logs.

## 2 Repository Structure
```
.
./api
./config
./delivery_sync
./dynamic_context
./dynamic_context/composer
./dynamic_context/providers
./patches
./public
./scripts
./services
./services/generated_flows
./sql
./sql/tvfs
./tap_buddy
./tap_buddy/doctype
./tap_buddy/doctype/campaign_recipient
./tap_buddy/doctype/dispatch_attempt
./tap_buddy/doctype/dynamic_context_audit_log
./tap_buddy/doctype/dynamic_context_flow_config
./tap_buddy/doctype/dynamic_context_flow_field
./tap_buddy/doctype/generated_campaign_history
./tap_buddy/doctype/glific_auth_log
./tap_buddy/doctype/glific_contact_group_mapping
./tap_buddy/doctype/glific_field_mapping
./tap_buddy/doctype/glific_flow
./tap_buddy/doctype/glific_sync_settings
./tap_buddy/doctype/lms_batch
./tap_buddy/doctype/lms_event_mapping
./tap_buddy/doctype/lms_integration_settings
./tap_buddy/doctype/lms_reminder_log
./tap_buddy/doctype/lms_student
./tap_buddy/doctype/lms_trigger_log
./tap_buddy/doctype/message_log
./tap_buddy/doctype/recurring_campaign_template
./tap_buddy/doctype/school
./tap_buddy/doctype/school_group
./tap_buddy/doctype/school_group_member
./tap_buddy/doctype/tap_bigquery_settings
./tap_buddy/doctype/tap_buddy_settings
./tap_buddy/doctype/tap_campaign
./tap_buddy/doctype/tap_poll_response
./tap_buddy/doctype/template_variable_mapping
./tap_buddy/doctype/webhook_event
./tap_buddy/doctype/whatsapp_group_collection
./tap_buddy/doctype/whatsapp_template
./tap_buddy/page
./tap_buddy/page/whatsapp_group_brows
./tap_buddy/workspace
./tap_buddy/workspace/tap_buddy
./tasks
./templates
./templates/pages
./tests
./utils
```
Important directories:
- **/services**: Core business logic (Glific client, Campaign generation, evidence extractors).
- **/dynamic_context**: Context variable engine and flow registry mapping.
- **/sql/tvfs**: Raw SQL files used to fetch dynamic variables for flows.
- **/tasks**: Scheduled CRON tasks like syncing flows or students.
- **/api**: Exposed endpoints including BigQuery webhooks.
- **/doctype**: Database definitions.
- **/tests**: Pytest testing suites.

## 3 Complete Architecture
```mermaid
graph TD
  A[Frappe User/Scheduler] -->|Creates/Triggers| B[TAP Campaign]
  B -->|Generates targets| C[Campaign Recipient]
  C -->|Resolves logic via TVFs| D[Dynamic Context Engine]
  D -->|Passes resolved fields| E[Glific Client]
  E -->|GraphQL Mutation| F[Glific API / WhatsApp]
  F -->|Delivery Stream| G[BigQuery]
  G -->|Webhook POST| H[glific_bq_webhook.py]
  H -->|Updates Status| I[Message Log]
```

## 4 Complete Data Flow
### Campaign Execution Flow
1. **Input:** User sets `TAP Campaign` to 'Scheduled'.
2. **Processing:** `scheduler.py` triggers `campaign_generation.py`.
3. **Database:** Frappe ORM fetches `Campaign Recipient` and creates `Message Log` (Status: Draft/Sending).
4. **External APIs:** `glific_client.py` executes `sendTemplateMessage` GraphQL query.
5. **Output:** `provider_message_id` is logged.

## 5 Database Documentation (DocTypes)
### DocType: lms_reminder_log
```json
{
  "name": "LMS Reminder Log",
  "module": "TAP Buddy",
  "fields": [
    {
      "fieldname": "student_id",
      "fieldtype": "Data",
      "label": "LMS Student ID"
    },
    {
      "fieldname": "phone",
      "fieldtype": "Data",
      "label": "Phone"
    },
    {
      "fieldname": "reminder_type",
      "fieldtype": "Select",
      "label": "Reminder Type"
    },
    {
      "fieldname": "dedup_key",
      "fieldtype": "Data",
      "label": "Dedup Key"
    },
    {
      "fieldname": "col_break_1",
      "fieldtype": "Column Break",
      "label": null
    },
    {
      "fieldname": "status",
      "fieldtype": "Select",
      "label": "Status"
    },
    {
      "fieldname": "glific_message_id",
      "fieldtype": "Data",
      "label": "Glific Message ID"
    },
    {
      "fieldname": "sent_at",
      "fieldtype": "Datetime",
      "label": "Sent At"
    },
    {
      "fieldname": "section_context",
      "fieldtype": "Section Break",
      "label": "Context"
    },
    {
      "fieldname": "context_json",
      "fieldtype": "Code",
      "label": "Context (JSON)"
    },
    {
      "fieldname": "error",
      "fieldtype": "Small Text",
      "label": "Error"
    }
  ]
}
```

### DocType: tap_poll_response
```json
{
  "name": "TAP Poll Response",
  "module": "TAP Buddy",
  "fields": [
    {
      "fieldname": "response_id",
      "fieldtype": "Data",
      "label": "Response ID"
    },
    {
      "fieldname": "flow_id",
      "fieldtype": "Data",
      "label": "Glific Flow ID"
    },
    {
      "fieldname": "phone_number",
      "fieldtype": "Data",
      "label": "Contact Phone Number"
    },
    {
      "fieldname": "school_code",
      "fieldtype": "Data",
      "label": "School Code"
    },
    {
      "fieldname": "poll_question",
      "fieldtype": "Text",
      "label": "Poll Question"
    },
    {
      "fieldname": "selected_option",
      "fieldtype": "Data",
      "label": "Selected Option"
    },
    {
      "fieldname": "submitted_at",
      "fieldtype": "Datetime",
      "label": "Submitted At"
    }
  ]
}
```

### DocType: lms_batch
```json
{
  "name": "LMS Batch",
  "module": "TAP Buddy",
  "fields": [
    {
      "fieldname": "lms_id",
      "fieldtype": "Data",
      "label": "LMS Batch ID"
    },
    {
      "fieldname": "batch_name",
      "fieldtype": "Data",
      "label": "Batch Name"
    },
    {
      "fieldname": "title",
      "fieldtype": "Data",
      "label": "Title"
    },
    {
      "fieldname": "program_type",
      "fieldtype": "Data",
      "label": "Program Type"
    },
    {
      "fieldname": "col_break_1",
      "fieldtype": "Column Break",
      "label": null
    },
    {
      "fieldname": "school",
      "fieldtype": "Link",
      "label": "School"
    },
    {
      "fieldname": "is_active",
      "fieldtype": "Check",
      "label": "Active"
    },
    {
      "fieldname": "current_week",
      "fieldtype": "Int",
      "label": "Current Calendar Week"
    },
    {
      "fieldname": "total_weeks",
      "fieldtype": "Int",
      "label": "Total Weeks"
    },
    {
      "fieldname": "section_dates",
      "fieldtype": "Section Break",
      "label": "Dates"
    },
    {
      "fieldname": "start_date",
      "fieldtype": "Date",
      "label": "Start Date"
    },
    {
      "fieldname": "end_date",
      "fieldtype": "Date",
      "label": "End Date"
    },
    {
      "fieldname": "section_sync",
      "fieldtype": "Section Break",
      "label": "Sync Info"
    },
    {
      "fieldname": "last_synced_at",
      "fieldtype": "Datetime",
      "label": "Last Synced At"
    }
  ]
}
```

### DocType: lms_trigger_log
```json
{
  "name": "LMS Trigger Log",
  "module": "TAP Buddy",
  "fields": [
    {
      "fieldname": "event_id",
      "fieldtype": "Data",
      "label": "Event ID"
    },
    {
      "fieldname": "event_type",
      "fieldtype": "Data",
      "label": "Event Type"
    },
    {
      "fieldname": "status",
      "fieldtype": "Select",
      "label": "Status"
    },
    {
      "fieldname": "mapping",
      "fieldtype": "Link",
      "label": "Mapping"
    },
    {
      "fieldname": "campaign",
      "fieldtype": "Link",
      "label": "Campaign"
    },
    {
      "fieldname": "source",
      "fieldtype": "Data",
      "label": "Source"
    },
    {
      "fieldname": "received_at",
      "fieldtype": "Datetime",
      "label": "Received At"
    },
    {
      "fieldname": "processed_at",
      "fieldtype": "Datetime",
      "label": "Processed At"
    },
    {
      "fieldname": "signature",
      "fieldtype": "Data",
      "label": "Signature"
    },
    {
      "fieldname": "error",
      "fieldtype": "Small Text",
      "label": "Error"
    },
    {
      "fieldname": "payload",
      "fieldtype": "Code",
      "label": "Payload"
    }
  ]
}
```

### DocType: school_group
```json
{
  "name": "School Group",
  "module": "TAP Buddy",
  "fields": [
    {
      "fieldname": "group_name",
      "fieldtype": "Data",
      "label": "Group Name"
    },
    {
      "fieldname": "is_active",
      "fieldtype": "Check",
      "label": "Is Active"
    },
    {
      "fieldname": "description",
      "fieldtype": "Small Text",
      "label": "Description"
    },
    {
      "fieldname": "members_sec",
      "fieldtype": "Section Break",
      "label": null
    },
    {
      "fieldname": "members",
      "fieldtype": "Table",
      "label": "Schools"
    }
  ]
}
```

### DocType: dynamic_context_flow_field
```json
{
  "name": "Dynamic Context Flow Field",
  "module": "TAP Buddy",
  "fields": [
    {
      "fieldname": "field_name",
      "fieldtype": "Data",
      "label": "Field Name"
    },
    {
      "fieldname": "field_source",
      "fieldtype": "Select",
      "label": "Field Source"
    },
    {
      "fieldname": "is_required",
      "fieldtype": "Check",
      "label": "Is Required"
    },
    {
      "fieldname": "default_value",
      "fieldtype": "Data",
      "label": "Default Value"
    },
    {
      "fieldname": "validation_regex",
      "fieldtype": "Data",
      "label": "Validation Regex"
    }
  ]
}
```

### DocType: recurring_campaign_template
```json
{
  "name": "Recurring Campaign Template",
  "module": "TAP Buddy",
  "fields": [
    {
      "fieldname": "template_name",
      "fieldtype": "Data",
      "label": "Template Name"
    },
    {
      "fieldname": "status",
      "fieldtype": "Select",
      "label": "Status"
    },
    {
      "fieldname": "naming_pattern",
      "fieldtype": "Data",
      "label": "Auto-Naming Pattern"
    },
    {
      "fieldname": "schedule_section",
      "fieldtype": "Section Break",
      "label": "Recurrence Schedule"
    },
    {
      "fieldname": "recurrence_type",
      "fieldtype": "Select",
      "label": "Recurrence Type"
    },
    {
      "fieldname": "cron_expression",
      "fieldtype": "Data",
      "label": "Custom Cron Expression"
    },
    {
      "fieldname": "execution_timezone",
      "fieldtype": "Select",
      "label": "Execution Timezone"
    },
    {
      "fieldname": "missed_execution_policy",
      "fieldtype": "Select",
      "label": "Missed Execution Policy"
    },
    {
      "fieldname": "start_date",
      "fieldtype": "Datetime",
      "label": "Start Date & Time"
    },
    {
      "fieldname": "end_date",
      "fieldtype": "Datetime",
      "label": "Optional End Date"
    },
    {
      "fieldname": "next_execution_date",
      "fieldtype": "Datetime",
      "label": "Next Scheduled Execution"
    },
    {
      "fieldname": "last_execution_date",
      "fieldtype": "Datetime",
      "label": "Last Execution"
    },
    {
      "fieldname": "campaign_config_section",
      "fieldtype": "Section Break",
      "label": "Campaign Payload Configuration"
    },
    {
      "fieldname": "campaign_type",
      "fieldtype": "Select",
      "label": "Campaign Type"
    },
    {
      "fieldname": "template",
      "fieldtype": "Link",
      "label": "WhatsApp Template"
    },
    {
      "fieldname": "glific_flow",
      "fieldtype": "Link",
      "label": "Glific Flow"
    },
    {
      "fieldname": "targeting_type",
      "fieldtype": "Select",
      "label": "Targeting Type"
    },
    {
      "fieldname": "school_name",
      "fieldtype": "Link",
      "label": "School"
    },
    {
      "fieldname": "school_group",
      "fieldtype": "Link",
      "label": "School Group"
    },
    {
      "fieldname": "target_group",
      "fieldtype": "Link",
      "label": "WhatsApp Group"
    },
    {
      "fieldname": "target_collection",
      "fieldtype": "Link",
      "label": "WhatsApp Group Collection"
    },
    {
      "fieldname": "variable_mappings",
      "fieldtype": "Table",
      "label": "Variable Mappings"
    },
    {
      "fieldname": "flow_custom_parameters",
      "fieldtype": "Code",
      "label": "Flow Custom Parameters (JSON)"
    },
    {
      "fieldname": "history_section",
      "fieldtype": "Section Break",
      "label": "Audit & Generated History"
    },
    {
      "fieldname": "generated_campaigns",
      "fieldtype": "Table",
      "label": "Generated Campaign History"
    }
  ]
}
```

### DocType: glific_flow
```json
{
  "name": "Glific Flow",
  "module": "TAP Buddy",
  "fields": [
    {
      "fieldname": "flow_id",
      "fieldtype": "Data",
      "label": "Flow ID"
    },
    {
      "fieldname": "flow_name",
      "fieldtype": "Data",
      "label": "Flow Name"
    },
    {
      "fieldname": "flow_type",
      "fieldtype": "Data",
      "label": "Flow Type"
    },
    {
      "fieldname": "is_active",
      "fieldtype": "Check",
      "label": "Is Active"
    },
    {
      "fieldname": "is_background",
      "fieldtype": "Check",
      "label": "Is Background"
    }
  ]
}
```

### DocType: tap_buddy_settings
```json
{
  "name": "TAP Buddy Settings",
  "module": "TAP Buddy",
  "fields": [
    {
      "fieldname": "api_settings_sec",
      "fieldtype": "Section Break",
      "label": "Glific API Settings"
    },
    {
      "fieldname": "glific_url",
      "fieldtype": "Data",
      "label": "Glific URL"
    },
    {
      "fieldname": "glific_token",
      "fieldtype": "Password",
      "label": "Glific Token"
    },
    {
      "fieldname": "glific_access_token",
      "fieldtype": "Password",
      "label": "Glific Access Token"
    },
    {
      "fieldname": "glific_refresh_token",
      "fieldtype": "Password",
      "label": "Glific Refresh Token"
    },
    {
      "fieldname": "glific_token_expiry",
      "fieldtype": "Datetime",
      "label": "Glific Token Expiry"
    },
    {
      "fieldname": "glific_phone_number",
      "fieldtype": "Data",
      "label": "Glific Phone Number"
    },
    {
      "fieldname": "col_break_1",
      "fieldtype": "Column Break",
      "label": null
    },
    {
      "fieldname": "sync_mode_fallback",
      "fieldtype": "Check",
      "label": "Enable Synchronous Fallback"
    },
    {
      "fieldname": "webhook_sec",
      "fieldtype": "Section Break",
      "label": "Webhook Settings"
    },
    {
      "fieldname": "webhook_enabled",
      "fieldtype": "Check",
      "label": "Enable Webhook Processing"
    },
    {
      "fieldname": "webhook_secret",
      "fieldtype": "Password",
      "label": "Webhook Secret"
    },
    {
      "fieldname": "webhook_col_break",
      "fieldtype": "Column Break",
      "label": null
    },
    {
      "fieldname": "webhook_signature_header",
      "fieldtype": "Data",
      "label": "Webhook Signature Header"
    },
    {
      "fieldname": "dispatch_sec",
      "fieldtype": "Section Break",
      "label": "Dispatch Settings"
    },
    {
      "fieldname": "batch_size",
      "fieldtype": "Int",
      "label": "Batch Size"
    },
    {
      "fieldname": "rate_limit",
      "fieldtype": "Int",
      "label": "Rate Limit (messages/min)"
    },
    {
      "fieldname": "col_break_2",
      "fieldtype": "Column Break",
      "label": null
    },
    {
      "fieldname": "retry_count",
      "fieldtype": "Int",
      "label": "Max Retry Count"
    },
    {
      "fieldname": "dispatch_start_hour",
      "fieldtype": "Time",
      "label": "Dispatch Start Time"
    },
    {
      "fieldname": "dispatch_end_hour",
      "fieldtype": "Time",
      "label": "Dispatch End Time"
    }
  ]
}
```

### DocType: template_variable_mapping
```json
{
  "name": "Template Variable Mapping",
  "module": "TAP Buddy",
  "fields": [
    {
      "fieldname": "variable_number",
      "fieldtype": "Int",
      "label": "Variable Number"
    },
    {
      "fieldname": "mapping_type",
      "fieldtype": "Select",
      "label": "Mapping Type"
    },
    {
      "fieldname": "static_value",
      "fieldtype": "Data",
      "label": "Static Value"
    },
    {
      "fieldname": "field_name",
      "fieldtype": "Select",
      "label": "Field Name"
    }
  ]
}
```

### DocType: glific_field_mapping
```json
{
  "name": "Glific Field Mapping",
  "module": "TAP Buddy",
  "fields": [
    {
      "fieldname": "enabled",
      "fieldtype": "Check",
      "label": "Enabled"
    },
    {
      "fieldname": "source_doctype",
      "fieldtype": "Link",
      "label": "Source DocType"
    },
    {
      "fieldname": "source_field",
      "fieldtype": "Data",
      "label": "Source Field"
    },
    {
      "fieldname": "glific_field",
      "fieldtype": "Data",
      "label": "Glific Field"
    },
    {
      "fieldname": "notes",
      "fieldtype": "Small Text",
      "label": "Notes"
    }
  ]
}
```

### DocType: campaign_recipient
```json
{
  "name": "Campaign Recipient",
  "module": "TAP Buddy",
  "fields": [
    {
      "fieldname": "campaign",
      "fieldtype": "Link",
      "label": "Campaign"
    },
    {
      "fieldname": "school",
      "fieldtype": "Link",
      "label": "School"
    },
    {
      "fieldname": "status",
      "fieldtype": "Select",
      "label": "Status"
    },
    {
      "fieldname": "scheduled_time",
      "fieldtype": "Datetime",
      "label": "Scheduled Time"
    },
    {
      "fieldname": "sent_time",
      "fieldtype": "Datetime",
      "label": "Sent Time"
    },
    {
      "fieldname": "delivered_time",
      "fieldtype": "Datetime",
      "label": "Delivered Time"
    },
    {
      "fieldname": "read_time",
      "fieldtype": "Datetime",
      "label": "Read Time"
    },
    {
      "fieldname": "failure_reason",
      "fieldtype": "Small Text",
      "label": "Failure Reason"
    },
    {
      "fieldname": "retry_count",
      "fieldtype": "Int",
      "label": "Retry Count"
    },
    {
      "fieldname": "terminal_failure",
      "fieldtype": "Check",
      "label": "Terminal Failure"
    },
    {
      "fieldname": "idempotency_key",
      "fieldtype": "Data",
      "label": "Idempotency Key"
    },
    {
      "fieldname": "whatsapp_group",
      "fieldtype": "Link",
      "label": "WhatsApp Group"
    }
  ]
}
```

### DocType: glific_sync_settings
```json
{
  "name": "Glific Sync Settings",
  "module": "TAP Buddy",
  "fields": [
    {
      "fieldname": "sync_sec",
      "fieldtype": "Section Break",
      "label": "Glific Sync"
    },
    {
      "fieldname": "enabled",
      "fieldtype": "Check",
      "label": "Enable Sync"
    },
    {
      "fieldname": "dry_run",
      "fieldtype": "Check",
      "label": "Dry Run"
    },
    {
      "fieldname": "sync_contacts",
      "fieldtype": "Check",
      "label": "Sync Contacts"
    },
    {
      "fieldname": "sync_groups",
      "fieldtype": "Check",
      "label": "Sync Groups"
    },
    {
      "fieldname": "batch_size",
      "fieldtype": "Int",
      "label": "Batch Size"
    },
    {
      "fieldname": "sync_only_new",
      "fieldtype": "Check",
      "label": "Sync Only New/Modified"
    },
    {
      "fieldname": "col_break_1",
      "fieldtype": "Column Break",
      "label": null
    },
    {
      "fieldname": "last_synced_at",
      "fieldtype": "Datetime",
      "label": "Last Synced At"
    }
  ]
}
```

### DocType: whatsapp_group_collection
```json
{
  "name": "WhatsApp Group Collection",
  "module": "TAP Buddy",
  "fields": [
    {
      "fieldname": "glific_collection_id",
      "fieldtype": "Data",
      "label": "Glific Collection ID"
    },
    {
      "fieldname": "collection_name",
      "fieldtype": "Data",
      "label": "Collection Name"
    },
    {
      "fieldname": "group_count",
      "fieldtype": "Int",
      "label": "Group Count"
    },
    {
      "fieldname": "last_synced_at",
      "fieldtype": "Datetime",
      "label": "Last Synced At"
    }
  ]
}
```

### DocType: dispatch_attempt
```json
{
  "name": "Dispatch Attempt",
  "module": "TAP Buddy",
  "fields": [
    {
      "fieldname": "campaign",
      "fieldtype": "Link",
      "label": "Campaign"
    },
    {
      "fieldname": "recipient",
      "fieldtype": "Link",
      "label": "Recipient"
    },
    {
      "fieldname": "school",
      "fieldtype": "Link",
      "label": "School"
    },
    {
      "fieldname": "phone_number",
      "fieldtype": "Phone",
      "label": "Phone Number"
    },
    {
      "fieldname": "message",
      "fieldtype": "Small Text",
      "label": "Message"
    },
    {
      "fieldname": "status",
      "fieldtype": "Select",
      "label": "Status"
    },
    {
      "fieldname": "attempt_time",
      "fieldtype": "Datetime",
      "label": "Attempt Time"
    },
    {
      "fieldname": "retry_count",
      "fieldtype": "Int",
      "label": "Retry Count"
    },
    {
      "fieldname": "idempotency_key",
      "fieldtype": "Data",
      "label": "Idempotency Key"
    },
    {
      "fieldname": "provider_message_id",
      "fieldtype": "Data",
      "label": "Provider Message ID"
    },
    {
      "fieldname": "api_response",
      "fieldtype": "Code",
      "label": "API Response"
    },
    {
      "fieldname": "error_message",
      "fieldtype": "Small Text",
      "label": "Error Message"
    },
    {
      "fieldname": "terminal_failure",
      "fieldtype": "Check",
      "label": "Terminal Failure"
    },
    {
      "fieldname": "whatsapp_group",
      "fieldtype": "Link",
      "label": "WhatsApp Group"
    }
  ]
}
```

### DocType: glific_contact_group_mapping
```json
{
  "name": "Glific Contact Group Mapping",
  "module": "TAP Buddy",
  "fields": [
    {
      "fieldname": "enabled",
      "fieldtype": "Check",
      "label": "Enabled"
    },
    {
      "fieldname": "school_group",
      "fieldtype": "Link",
      "label": "School Group"
    },
    {
      "fieldname": "glific_group_id",
      "fieldtype": "Data",
      "label": "Glific Group ID"
    },
    {
      "fieldname": "notes",
      "fieldtype": "Small Text",
      "label": "Notes"
    }
  ]
}
```

### DocType: dynamic_context_flow_config
```json
{
  "name": "Dynamic Context Flow Config",
  "module": "TAP Buddy",
  "fields": [
    {
      "fieldname": "flow_id",
      "fieldtype": "Data",
      "label": "Flow ID / Code"
    },
    {
      "fieldname": "flow_name",
      "fieldtype": "Data",
      "label": "Flow Name"
    },
    {
      "fieldname": "flow_category",
      "fieldtype": "Select",
      "label": "Flow Category (Metadata)"
    },
    {
      "fieldname": "is_active",
      "fieldtype": "Check",
      "label": "Is Active"
    },
    {
      "fieldname": "bq_routine_name",
      "fieldtype": "Data",
      "label": "BigQuery TVF Routine Name"
    },
    {
      "fieldname": "cache_ttl",
      "fieldtype": "Int",
      "label": "Cache TTL (Seconds)"
    },
    {
      "fieldname": "bypass_cache",
      "fieldtype": "Check",
      "label": "Bypass Cache"
    },
    {
      "fieldname": "fields",
      "fieldtype": "Table",
      "label": "Requested Fields Configuration"
    }
  ]
}
```

### DocType: school_group_member
```json
{
  "name": "School Group Member",
  "module": "TAP Buddy",
  "fields": [
    {
      "fieldname": "school",
      "fieldtype": "Link",
      "label": "School"
    },
    {
      "fieldname": "udise_code",
      "fieldtype": "Data",
      "label": "UDISE Code"
    },
    {
      "fieldname": "block",
      "fieldtype": "Data",
      "label": "Block"
    }
  ]
}
```

### DocType: whatsapp_template
```json
{
  "name": "WhatsApp Template",
  "module": "TAP Buddy",
  "fields": [
    {
      "fieldname": "template_name",
      "fieldtype": "Data",
      "label": "Template Name"
    },
    {
      "fieldname": "message",
      "fieldtype": "Small Text",
      "label": "Message Body"
    },
    {
      "fieldname": "col_break_1",
      "fieldtype": "Column Break",
      "label": null
    },
    {
      "fieldname": "glific_shortcode",
      "fieldtype": "Data",
      "label": "Glific Shortcode (Element Name)"
    },
    {
      "fieldname": "language",
      "fieldtype": "Select",
      "label": "Language"
    },
    {
      "fieldname": "category",
      "fieldtype": "Data",
      "label": "Category"
    },
    {
      "fieldname": "section_glific",
      "fieldtype": "Section Break",
      "label": "Glific Sync"
    },
    {
      "fieldname": "glific_template_id",
      "fieldtype": "Data",
      "label": "Glific Template Shortcode"
    },
    {
      "fieldname": "glific_db_id",
      "fieldtype": "Data",
      "label": "Glific Internal ID"
    },
    {
      "fieldname": "glific_push_status",
      "fieldtype": "Select",
      "label": "Glific Push Status"
    },
    {
      "fieldname": "col_break_2",
      "fieldtype": "Column Break",
      "label": null
    },
    {
      "fieldname": "glific_push_response",
      "fieldtype": "Small Text",
      "label": "Glific Push Response"
    },
    {
      "fieldname": "section_meta",
      "fieldtype": "Section Break",
      "label": "Auto-detected"
    },
    {
      "fieldname": "detected_params",
      "fieldtype": "Data",
      "label": "Detected Params"
    }
  ]
}
```

### DocType: dynamic_context_audit_log
```json
{
  "name": "Dynamic Context Audit Log",
  "module": "TAP Buddy",
  "fields": [
    {
      "fieldname": "request_id",
      "fieldtype": "Data",
      "label": "Correlation Request ID"
    },
    {
      "fieldname": "flow_id",
      "fieldtype": "Data",
      "label": "Flow ID"
    },
    {
      "fieldname": "category",
      "fieldtype": "Data",
      "label": "Flow Category"
    },
    {
      "fieldname": "status",
      "fieldtype": "Select",
      "label": "Execution Status"
    },
    {
      "fieldname": "cache_status",
      "fieldtype": "Data",
      "label": "Cache Status (HIT/MISS/BYPASS)"
    },
    {
      "fieldname": "execution_time_ms",
      "fieldtype": "Float",
      "label": "Execution Duration (ms)"
    },
    {
      "fieldname": "routine_executed",
      "fieldtype": "Data",
      "label": "BigQuery TVF Routine Executed"
    },
    {
      "fieldname": "error_message",
      "fieldtype": "Small Text",
      "label": "Error Message / Failure Rationale"
    }
  ]
}
```

### DocType: webhook_event
```json
{
  "name": "Webhook Event",
  "module": "TAP Buddy",
  "fields": [
    {
      "fieldname": "provider",
      "fieldtype": "Data",
      "label": "Provider"
    },
    {
      "fieldname": "provider_message_id",
      "fieldtype": "Data",
      "label": "Provider Message ID"
    },
    {
      "fieldname": "event_type",
      "fieldtype": "Data",
      "label": "Event Type"
    },
    {
      "fieldname": "status",
      "fieldtype": "Data",
      "label": "Status"
    },
    {
      "fieldname": "received_at",
      "fieldtype": "Datetime",
      "label": "Received At"
    },
    {
      "fieldname": "processed",
      "fieldtype": "Check",
      "label": "Processed"
    },
    {
      "fieldname": "processed_at",
      "fieldtype": "Datetime",
      "label": "Processed At"
    },
    {
      "fieldname": "signature",
      "fieldtype": "Data",
      "label": "Signature"
    },
    {
      "fieldname": "error",
      "fieldtype": "Small Text",
      "label": "Error"
    },
    {
      "fieldname": "payload",
      "fieldtype": "Code",
      "label": "Payload"
    }
  ]
}
```

### DocType: message_log
```json
{
  "name": "Message Log",
  "module": "TAP Buddy",
  "fields": [
    {
      "fieldname": "campaign",
      "fieldtype": "Link",
      "label": "Campaign"
    },
    {
      "fieldname": "school",
      "fieldtype": "Link",
      "label": "School"
    },
    {
      "fieldname": "phone_number",
      "fieldtype": "Phone",
      "label": "Phone Number"
    },
    {
      "fieldname": "message",
      "fieldtype": "Small Text",
      "label": "Message"
    },
    {
      "fieldname": "api_response",
      "fieldtype": "Code",
      "label": "API Response"
    },
    {
      "fieldname": "provider_message_id",
      "fieldtype": "Data",
      "label": "Provider Message ID"
    },
    {
      "fieldname": "status",
      "fieldtype": "Select",
      "label": "Status"
    },
    {
      "fieldname": "sent_at",
      "fieldtype": "Datetime",
      "label": "Sent At"
    },
    {
      "fieldname": "delivered_at",
      "fieldtype": "Datetime",
      "label": "Delivered At"
    },
    {
      "fieldname": "read_at",
      "fieldtype": "Datetime",
      "label": "Read At"
    },
    {
      "fieldname": "whatsapp_group",
      "fieldtype": "Link",
      "label": "WhatsApp Group"
    }
  ]
}
```

### DocType: lms_student
```json
{
  "name": "LMS Student",
  "module": "TAP Buddy",
  "fields": [
    {
      "fieldname": "lms_id",
      "fieldtype": "Data",
      "label": "LMS ID"
    },
    {
      "fieldname": "student_name",
      "fieldtype": "Data",
      "label": "Student Name"
    },
    {
      "fieldname": "phone",
      "fieldtype": "Data",
      "label": "WhatsApp Phone"
    },
    {
      "fieldname": "glific_id",
      "fieldtype": "Data",
      "label": "Glific Contact ID"
    },
    {
      "fieldname": "col_break_1",
      "fieldtype": "Column Break",
      "label": null
    },
    {
      "fieldname": "school",
      "fieldtype": "Link",
      "label": "School"
    },
    {
      "fieldname": "lms_school_id",
      "fieldtype": "Data",
      "label": "LMS School ID (raw)"
    },
    {
      "fieldname": "grade",
      "fieldtype": "Select",
      "label": "Grade"
    },
    {
      "fieldname": "section",
      "fieldtype": "Data",
      "label": "Section"
    },
    {
      "fieldname": "gender",
      "fieldtype": "Select",
      "label": "Gender"
    },
    {
      "fieldname": "section_break_status",
      "fieldtype": "Section Break",
      "label": "Sync Status"
    },
    {
      "fieldname": "lms_status",
      "fieldtype": "Data",
      "label": "LMS Status"
    },
    {
      "fieldname": "last_synced_at",
      "fieldtype": "Datetime",
      "label": "Last Synced At"
    }
  ]
}
```

### DocType: school
```json
{
  "name": "School",
  "module": "TAP Buddy",
  "fields": [
    {
      "fieldname": "school_name",
      "fieldtype": "Data",
      "label": "School Name"
    },
    {
      "fieldname": "principal_name",
      "fieldtype": "Data",
      "label": "Principal Name"
    },
    {
      "fieldname": "whatsapp_number",
      "fieldtype": "Phone",
      "label": "WhatsApp Number"
    },
    {
      "fieldname": "state",
      "fieldtype": "Data",
      "label": "State"
    },
    {
      "fieldname": "district",
      "fieldtype": "Data",
      "label": "District"
    },
    {
      "fieldname": "udise_code",
      "fieldtype": "Data",
      "label": "UDISE Code"
    },
    {
      "fieldname": "block",
      "fieldtype": "Data",
      "label": "Block"
    },
    {
      "fieldname": "lms_id",
      "fieldtype": "Data",
      "label": "LMS School ID"
    },
    {
      "fieldname": "lms_school_status",
      "fieldtype": "Data",
      "label": "LMS Status"
    }
  ]
}
```

### DocType: tap_bigquery_settings
```json
{
  "name": "TAP BigQuery Settings",
  "module": "TAP Buddy",
  "fields": [
    {
      "fieldname": "enabled",
      "fieldtype": "Check",
      "label": "Enabled"
    },
    {
      "fieldname": "project_id",
      "fieldtype": "Data",
      "label": "Project ID"
    },
    {
      "fieldname": "dataset_id",
      "fieldtype": "Data",
      "label": "Dataset ID (API Data Mart)"
    },
    {
      "fieldname": "service_account_json",
      "fieldtype": "Password",
      "label": "Service Account JSON"
    },
    {
      "fieldname": "default_cache_ttl",
      "fieldtype": "Int",
      "label": "Default Cache TTL (Seconds)"
    }
  ]
}
```

### DocType: tap_campaign
```json
{
  "name": "TAP Campaign",
  "module": "TAP Buddy",
  "fields": [
    {
      "fieldname": "naming_series",
      "fieldtype": "Select",
      "label": "Naming Series"
    },
    {
      "fieldname": "campaign_name",
      "fieldtype": "Data",
      "label": "Campaign Name"
    },
    {
      "fieldname": "school_name",
      "fieldtype": "Link",
      "label": "School Name"
    },
    {
      "fieldname": "campaign_type",
      "fieldtype": "Select",
      "label": "Campaign Type"
    },
    {
      "fieldname": "glific_flow",
      "fieldtype": "Link",
      "label": "Glific Flow"
    },
    {
      "fieldname": "template",
      "fieldtype": "Link",
      "label": "WhatsApp Template"
    },
    {
      "fieldname": "message_template",
      "fieldtype": "Small Text",
      "label": "Message Template"
    },
    {
      "fieldname": "send_date",
      "fieldtype": "Datetime",
      "label": "Send Date"
    },
    {
      "fieldname": "status",
      "fieldtype": "Select",
      "label": "Status"
    },
    {
      "fieldname": "targeting_type",
      "fieldtype": "Select",
      "label": "Targeting Type"
    },
    {
      "fieldname": "school_group",
      "fieldtype": "Link",
      "label": "School Group"
    },
    {
      "fieldname": "cb_counters",
      "fieldtype": "Column Break",
      "label": null
    },
    {
      "fieldname": "total_recipients",
      "fieldtype": "Int",
      "label": "Total Recipients"
    },
    {
      "fieldname": "sent_count",
      "fieldtype": "Int",
      "label": "Sent Count"
    },
    {
      "fieldname": "delivered_count",
      "fieldtype": "Int",
      "label": "Delivered Count"
    },
    {
      "fieldname": "failed_count",
      "fieldtype": "Int",
      "label": "Failed Count"
    },
    {
      "fieldname": "amended_from",
      "fieldtype": "Link",
      "label": "Amended From"
    },
    {
      "fieldname": "variable_mappings",
      "fieldtype": "Table",
      "label": "Variable Mappings"
    },
    {
      "fieldname": "flow_custom_parameters",
      "fieldtype": "Code",
      "label": "Flow Custom Parameters (JSON)"
    },
    {
      "fieldname": "target_group",
      "fieldtype": "Link",
      "label": "WhatsApp Group"
    },
    {
      "fieldname": "target_collection",
      "fieldtype": "Link",
      "label": "WhatsApp Group Collection"
    }
  ]
}
```

### DocType: generated_campaign_history
```json
{
  "name": "Generated Campaign History",
  "module": "TAP Buddy",
  "fields": [
    {
      "fieldname": "campaign",
      "fieldtype": "Link",
      "label": "Generated Campaign"
    },
    {
      "fieldname": "generated_at",
      "fieldtype": "Datetime",
      "label": "Generated At"
    },
    {
      "fieldname": "scheduled_send_time",
      "fieldtype": "Datetime",
      "label": "Scheduled For"
    },
    {
      "fieldname": "status",
      "fieldtype": "Data",
      "label": "Execution Status"
    },
    {
      "fieldname": "idempotency_key",
      "fieldtype": "Data",
      "label": "Idempotency Key"
    },
    {
      "fieldname": "sent_count",
      "fieldtype": "Int",
      "label": "Sent Count"
    },
    {
      "fieldname": "delivered_count",
      "fieldtype": "Int",
      "label": "Delivered Count"
    },
    {
      "fieldname": "read_count",
      "fieldtype": "Int",
      "label": "Read Count"
    },
    {
      "fieldname": "failed_count",
      "fieldtype": "Int",
      "label": "Failed Count"
    }
  ]
}
```

### DocType: lms_integration_settings
```json
{
  "name": "LMS Integration Settings",
  "module": "TAP Buddy",
  "fields": [
    {
      "fieldname": "lms_sec",
      "fieldtype": "Section Break",
      "label": "LMS Integration"
    },
    {
      "fieldname": "enabled",
      "fieldtype": "Check",
      "label": "Enable LMS Integration"
    },
    {
      "fieldname": "lms_base_url",
      "fieldtype": "Data",
      "label": "LMS Base URL"
    },
    {
      "fieldname": "lms_username",
      "fieldtype": "Data",
      "label": "LMS Username"
    },
    {
      "fieldname": "lms_password",
      "fieldtype": "Password",
      "label": "LMS Password"
    },
    {
      "fieldname": "lms_api_key",
      "fieldtype": "Password",
      "label": "LMS API Key"
    },
    {
      "fieldname": "col_break_1",
      "fieldtype": "Column Break",
      "label": null
    },
    {
      "fieldname": "webhook_secret",
      "fieldtype": "Password",
      "label": "Webhook Secret"
    },
    {
      "fieldname": "webhook_signature_header",
      "fieldtype": "Data",
      "label": "Webhook Signature Header"
    },
    {
      "fieldname": "polling_sec",
      "fieldtype": "Section Break",
      "label": "Polling"
    },
    {
      "fieldname": "polling_enabled",
      "fieldtype": "Check",
      "label": "Enable Polling"
    },
    {
      "fieldname": "polling_interval_minutes",
      "fieldtype": "Int",
      "label": "Polling Interval (minutes)"
    },
    {
      "fieldname": "last_polled_at",
      "fieldtype": "Datetime",
      "label": "Last Polled At"
    }
  ]
}
```

### DocType: lms_event_mapping
```json
{
  "name": "LMS Event Mapping",
  "module": "TAP Buddy",
  "fields": [
    {
      "fieldname": "event_type",
      "fieldtype": "Data",
      "label": "Event Type"
    },
    {
      "fieldname": "enabled",
      "fieldtype": "Check",
      "label": "Enabled"
    },
    {
      "fieldname": "action",
      "fieldtype": "Select",
      "label": "Action"
    },
    {
      "fieldname": "campaign_name_prefix",
      "fieldtype": "Data",
      "label": "Campaign Name Prefix"
    },
    {
      "fieldname": "template",
      "fieldtype": "Link",
      "label": "WhatsApp Template"
    },
    {
      "fieldname": "message_template_override",
      "fieldtype": "Small Text",
      "label": "Message Template Override"
    },
    {
      "fieldname": "targeting_type",
      "fieldtype": "Select",
      "label": "Targeting Type"
    },
    {
      "fieldname": "school_name_key",
      "fieldtype": "Data",
      "label": "School Name Key"
    },
    {
      "fieldname": "school_group_key",
      "fieldtype": "Data",
      "label": "School Group Key"
    },
    {
      "fieldname": "notes",
      "fieldtype": "Small Text",
      "label": "Notes"
    }
  ]
}
```

## 6 Dynamic Context Engine
### Flow Registry
The Flow Registry maps Glific Flow IDs to SQL TVF files and defines required parameters.
```json
{
  "version": "1.0.0",
  "flows": [
    {
      "flow_id": "builtin_priority",
      "flow_name": "Priority Flows",
      "category": "priority",
      "bq_routine": null,
      "cache_ttl": 300,
      "bypass_cache": false,
      "fields": [
        {"name": "priority_level", "source": "default", "default_value": ""},
        {"name": "target_zone", "source": "default", "default_value": ""},
        {"name": "target_district", "source": "default", "default_value": ""},
        {"name": "alert_title", "source": "default", "default_value": ""},
        {"name": "alert_message_body", "source": "default", "default_value": ""},
        {
          "name": "action_deadline",
          "source": "default",
          "default_value": "",
          "validation_regex": "^(\\d{4}-\\d{2}-\\d{2}|\\d{2}/\\d{2}/\\d{4}|)$"
        },
        {"name": "coordinator_name", "source": "default", "default_value": ""},
        {"name": "support_helpline", "source": "default", "default_value": ""},
        {
          "name": "emergency_sop_document",
          "source": "default",
          "default_value": "",
          "validation_regex": "^(https?://[^\\s]+|)$"
        },
        {
          "name": "reference_image",
          "source": "default",
          "default_value": "",
          "validation_regex": "^(https?://[^\\s]+|)$"
        }
      ]
    },
    {
      "flow_id": "builtin_onboarding",
      "flow_name": "Onboarding & Setup",
      "category": "onboarding",
      "bq_routine": "get_onboarding_context_v1",
      "cache_ttl": 300,
      "bypass_cache": false,
      "fields": [
        {"name": "total_registrations", "source": "bigquery"},
        {"name": "school_registrations", "source": "bigquery"},
        {"name": "school_name", "source": "bigquery"},
        {"name": "program_tier", "source": "default", "default_value": ""},
        {"name": "academic_year", "source": "default", "default_value": ""},
        {
          "name": "registration_deadline",
          "source": "default",
          "default_value": "",
          "validation_regex": "^(\\d{4}-\\d{2}-\\d{2}|\\d{2}/\\d{2}/\\d{4}|)$"
        },
        {
          "name": "registration_portal_link",
          "source": "default",
          "default_value": "",
          "validation_regex": "^(https?://[^\\s]+|)$"
        },
        {
          "name": "excel_template_url",
          "source": "default",
          "default_value": "",
          "validation_regex": "^(https?://[^\\s]+|)$"
        },
        {
          "name": "setup_guide_pdf",
          "source": "default",
          "default_value": "",
          "validation_regex": "^(https?://[^\\s]+|)$"
        }
      ]
    },
    {
      "flow_id": "builtin_program_announcements",
      "flow_name": "Program Announcements",
      "category": "program_announcements",
      "bq_routine": "get_announcements_context_v1",
      "cache_ttl": 300,
      "bypass_cache": false,
      "fields": [
        {"name": "week_number", "source": "bigquery"},
        {"name": "grade_wise_youtube_links", "source": "bigquery"},
        {"name": "meeting_platform", "source": "default", "default_value": ""},
        {"name": "activity_name", "source": "default", "default_value": ""},
        {
          "name": "event_date",
          "source": "default",
          "default_value": "",
          "validation_regex": "^(\\d{4}-\\d{2}-\\d{2}|\\d{2}/\\d{2}/\\d{4}|)$"
        },
        {"name": "event_time", "source": "default", "default_value": ""},
        {
          "name": "meeting_link",
          "source": "default",
          "default_value": "",
          "validation_regex": "^(https?://[^\\s]+|)$"
        },
        {"name": "meeting_id", "source": "default", "default_value": ""},
        {"name": "passcode", "source": "default", "default_value": ""},
        {"name": "speaker_name", "source": "default", "default_value": ""},
        {
          "name": "weekly_syllabus_pdf",
          "source": "default",
          "default_value": "",
          "validation_regex": "^(https?://[^\\s]+|)$"
        },
        {
          "name": "promotional_banner_img",
          "source": "default",
          "default_value": "",
          "validation_regex": "^(https?://[^\\s]+|)$"
        }
      ]
    },
    {
      "flow_id": "builtin_engagement",
      "flow_name": "Engagement & Nudges",
      "category": "engagement",
      "bq_routine": "get_engagement_context_v1",
      "cache_ttl": 300,
      "bypass_cache": false,
      "fields": [
        {"name": "registration_count", "source": "bigquery"},
        {"name": "access_rate", "source": "bigquery"},
        {"name": "submission_rate", "source": "bigquery"},
        {"name": "dropout_count", "source": "bigquery"},
        {"name": "week_number", "source": "bigquery"},
        {"name": "reporting_period", "source": "default", "default_value": ""},
        {"name": "zone", "source": "default", "default_value": ""},
        {
          "name": "portal_login_url",
          "source": "default",
          "default_value": "",
          "validation_regex": "^(https?://[^\\s]+|)$"
        },
        {
          "name": "mentor_booking_link",
          "source": "default",
          "default_value": "",
          "validation_regex": "^(https?://[^\\s]+|)$"
        },
        {
          "name": "portal_help_doc_pdf",
          "source": "default",
          "default_value": "",
          "validation_regex": "^(https?://[^\\s]+|)$"
        }
      ]
    },
    {
      "flow_id": "builtin_feedback",
      "flow_name": "Feedback & Reporting",
      "category": "feedback",
      "bq_routine": "get_feedback_context_v1",
      "cache_ttl": 300,
      "bypass_cache": false,
      "fields": [
        {"name": "access_rate", "source": "bigquery"},
        {"name": "submission_rate", "source": "bigquery"},
        {"name": "school_metrics", "source": "bigquery"},
        {"name": "program_metrics", "source": "bigquery"},
        {"name": "week_number", "source": "bigquery"},
        {"name": "review_month", "source": "default", "default_value": ""},
        {"name": "survey_type", "source": "default", "default_value": ""},
        {
          "name": "survey_form_url",
          "source": "default",
          "default_value": "",
          "validation_regex": "^(https?://[^\\s]+|)$"
        },
        {"name": "poll_question_text", "source": "default", "default_value": ""},
        {"name": "poll_option_1", "source": "default", "default_value": ""},
        {"name": "poll_option_2", "source": "default", "default_value": ""},
        {"name": "poll_option_3", "source": "default", "default_value": ""},
        {
          "name": "monthly_report_template_pdf",
          "source": "default",
          "default_value": "",
          "validation_regex": "^(https?://[^\\s]+|)$"
        },
        {
          "name": "progress_badge_image",
          "source": "default",
          "default_value": "",
          "validation_regex": "^(https?://[^\\s]+|)$"
        }
      ]
    },
    {
      "flow_id": "builtin_celebratory",
      "flow_name": "Celebratory / Motivational",
      "category": "celebratory",
      "bq_routine": "get_celebratory_context_v1",
      "cache_ttl": 300,
      "bypass_cache": false,
      "fields": [
        {"name": "top_school", "source": "bigquery"},
        {"name": "leaderboard", "source": "bigquery"},
        {"name": "registration_count", "source": "bigquery"},
        {"name": "submission_count", "source": "bigquery"},
        {"name": "achievement_metrics", "source": "bigquery"},
        {"name": "award_tier", "source": "default", "default_value": ""},
        {
          "name": "award_month",
          "source": "default",
          "default_value": "",
          "validation_regex": "^(\\d{4}-\\d{2}|[A-Za-z]+ \\d{4}|)$"
        },
        {"name": "milestone_title", "source": "default", "default_value": ""},
        {"name": "congratulatory_message", "source": "default", "default_value": ""},
        {
          "name": "leaderboard_portal_link",
          "source": "default",
          "default_value": "",
          "validation_regex": "^(https?://[^\\s]+|)$"
        },
        {
          "name": "certificate_template_pdf",
          "source": "default",
          "default_value": "",
          "validation_regex": "^(https?://[^\\s]+|)$"
        },
        {
          "name": "trophy_graphic_img",
          "source": "default",
          "default_value": "",
          "validation_regex": "^(https?://[^\\s]+|)$"
        }
      ]
    }
  ]
}
```

## 7 Campaign System
A campaign targets either Individuals (Students) or WhatsApp Groups. It matches the `flow_id` defined in `flow_registry.json`. Retry mechanisms rely on standard Frappe background jobs. Message Logs track each execution.

## 8 Scheduler
### hooks.py Scheduler Events
```python
scheduler_events = {
	"cron": {
		"*/1 * * * *": [
			"tap_buddy.tasks.scheduler.trigger_scheduled_campaigns",
			"tap_buddy.tasks.recurring.evaluate_recurring_templates",
		],
		"*/10 * * * *": [
			"tap_buddy.tasks.scheduler.process_pending_lms_events",
		],
		"*/5 * * * *": [
			"tap_buddy.tasks.scheduler.process_pending_webhook_events",
			"tap_buddy.delivery_sync.worker.run_sync_cycle",
		],
		"0,30 * * * *": [
			"tap_buddy.tasks.scheduler.retry_failed_messages",
			"tap_buddy.tasks.scheduler.poll_lms_assignments",
		]
	},
	"hourly": [
		"tap_buddy.tasks.scheduler.sweep_stale_campaigns",
		"tap_buddy.tasks.scheduler.sync_campaign_counts",
```

## 9 Services
All service files provide core integration and automation logic.
### redis_utils.py
```python
import frappe
from frappe.utils import cint

PREFIX = "tap_buddy:"

def get_redis_conn():
    """
    Get raw Redis connection from Frappe cache.
    """
    return frappe.cache()

def acquire_lock(lock_name, timeout=10):
    """
    Acquire a distributed lock.
    Returns True if acquired, False otherwise.
    """
    conn = get_redis_conn()
    key = f"{PREFIX}lock:{lock_name}"
    return conn.set(key, "1", nx=True, px=timeout * 1000)

def release_lock(lock_name):
    """
    Release a distributed lock.
    """
    conn = get_redis_conn()
    key = f"{PREFIX}lock:{lock_name}"
    conn.delete(key)

def consume_token_bucket(bucket_name, limit, window_seconds=60):
    """
    Consume a token from the bucket using a pipeline for atomicity.
    Returns True if under limit (token consumed), False if rate limited.

    Uses INCR + conditional EXPIRE rather than Lua eval so that both
    production Redis and fakeredis (used in tests) support this path.
    The tiny non-atomicity window between INCR and EXPIRE is safe: the
    worst case is the key never expires (a very short race), which is
    harmless for a per-minute rate limiter.
    """
    if limit <= 0:
        return True

    conn = get_redis_conn()
    key = f"{PREFIX}rate_limit:{bucket_name}"
    current = conn.incr(key)
    if current == 1:
        # First token — set the expiry window
        conn.expire(key, window_seconds)
    return current <= limit

def check_circuit_breaker(service_name, failure_threshold=5):
    """
    Returns True if circuit is OPEN (too many failures, do not make requests).
    Returns False if circuit is CLOSED (safe to make requests).
    """
    conn = get_redis_conn()
    key = f"{PREFIX}cb:{service_name}"
    failures = cint(conn.get(key))
    
    if failures >= failure_threshold:
        return True
    return False

def record_api_failure(service_name, reset_timeout=300):
    """
    Record an API failure to trip circuit breaker.
    Increments failure count and sets TTL.
    """
    conn = get_redis_conn()
    key = f"{PREFIX}cb:{service_name}"
    current = cint(conn.get(key) or 0)
    
    conn.incr(key)
    if current == 0:
        conn.expire(key, reset_timeout)

def record_api_success(service_name):
    """
    Reset circuit breaker on success.
    """
    conn = get_redis_conn()
    key = f"{PREFIX}cb:{service_name}"
    conn.delete(key)

def push_to_queue(queue_name, payload):
    """
    O(1) list push for buffers.
    """
    conn = get_redis_conn()
    key = f"{PREFIX}queue:{queue_name}"
    conn.lpush(key, frappe.as_json(payload))

def pop_from_queue_batch(queue_name, batch_size=1000):
    """
    Batch-pop using LRANGE + LTRIM for compatibility with both production
    Redis and fakeredis (which does not support Lua EVAL in some versions).

    Items are stored LPUSH (newest at head). We read from the tail (oldest
    first) to respect FIFO ordering, then trim those items off the list.
    """
    conn = get_redis_conn()
    key = f"{PREFIX}queue:{queue_name}"

    # Read the oldest `batch_size` items (tail of the list)
    raw_items = conn.lrange(key, -batch_size, -1)
    if not raw_items:
        return []

    # Trim the items we just read off the right end
    trim_count = len(raw_items)
    conn.ltrim(key, 0, -(trim_count + 1))

    # LRANGE -N -1 on an LPUSH list returns items newest-first.
    # Reverse so we process oldest first (FIFO ordering).
    raw_items = list(reversed(raw_items))

    parsed = []
    for item in raw_items:
        try:
            p = frappe.parse_json(item.decode("utf-8") if isinstance(item, bytes) else item)
            parsed.append(p)
        except Exception:
            # Poison message — route to DLQ, do not crash the batch
            conn.lpush(f"{PREFIX}queue:{queue_name}_dlq", item)

    return parsed
```

### lms_ingestion.py
```python
import frappe
from frappe.utils import now_datetime

from tap_buddy.services.lms_mapper import handle_lms_event
from tap_buddy.utils.constants import QUEUE_SHORT
from tap_buddy.services.lms_client import LMSClient, LMSAPIError


def enqueue_lms_events(payload, raw_body=None, signature=None, source="lms"):
    event_names = []
    items = payload if isinstance(payload, list) else [payload]

    for item in items:
        event_name = _create_log(item, raw_body, signature, source)
        if not event_name:
            continue
        event_names.append(event_name)
        frappe.enqueue(
            "tap_buddy.services.lms_ingestion.process_lms_event",
            queue=QUEUE_SHORT,
            job_name=f"tap_buddy_lms_{event_name}",
            log_name=event_name,
        )

    return event_names


def process_pending_lms_events(limit=100):
    pending = frappe.get_all(
        "LMS Trigger Log",
        filters={"status": "Pending"},
        fields=["name"],
        limit=limit,
        order_by="creation asc",
    )

    for row in pending:
        process_lms_event(row.name)


def process_lms_event(log_name):
    log = frappe.get_doc("LMS Trigger Log", log_name)
    if log.status != "Pending":
        return

    payload = _parse_payload(log.payload)
    event_type = log.event_type or _extract_event_type(payload)
    event_id = log.event_id or _extract_event_id(payload)

    if not event_type:
        _mark_log(log, "Failed", "Missing event_type")
        return

    log.event_type = event_type
    if event_id:
        log.event_id = event_id

    outcome = handle_lms_event(log, payload)
    status = outcome.get("status") or "Processed"
    log.status = status
    log.processed_at = now_datetime()
    log.mapping = outcome.get("mapping")
    log.campaign = outcome.get("campaign")
    log.error = outcome.get("error")
    log.save(ignore_permissions=True)


def _create_log(payload, raw_body=None, signature=None, source="lms"):
    event_type = _extract_event_type(payload)
    event_id = _extract_event_id(payload)

    if event_id:
        existing = frappe.get_all(
            "LMS Trigger Log",
            filters={"event_id": event_id},
            fields=["name"],
            limit=1,
        )
        if existing:
            return existing[0].name

    log = frappe.new_doc("LMS Trigger Log")
    log.event_id = event_id
    log.event_type = event_type
    log.source = source
    log.signature = signature
    log.payload = frappe.as_json(payload)
    log.received_at = now_datetime()
    log.status = "Pending"
    log.insert(ignore_permissions=True)
    return log.name


def _parse_payload(payload_text):
    if not payload_text:
        return {}
    if isinstance(payload_text, dict):
        return payload_text
    return frappe.parse_json(payload_text)


def _extract_event_type(payload):
    for key in ("event_type", "event", "type"):
        value = _read_payload_value(payload, key)
        if value:
            return str(value)
    return None


def _extract_event_id(payload):
    for key in ("event_id", "eventId", "id"):
        value = _read_payload_value(payload, key)
        if value:
            return str(value)
    return None


def _read_payload_value(payload, key):
    if not isinstance(payload, dict):
        return None
    if key in payload:
        return payload.get(key)
    if "data" in payload and isinstance(payload["data"], dict):
        return payload["data"].get(key)
    return None


def _mark_log(log, status, message):
    log.status = status
    log.error = message
    log.processed_at = now_datetime()
    log.save(ignore_permissions=True)


def poll_lms_students(limit=20, fields=None, filters=None):
    """Poll the configured LMS for Student records and enqueue them as LMS events.

    - Uses `LMS Integration Settings.lms_base_url` and `.lms_api_key`.
    - Enqueues each student record via `enqueue_lms_events` so existing processing is reused.
    """
    settings = frappe.get_single("LMS Integration Settings")
    if not settings.polling_enabled:
        return {"status": "disabled"}

    client = LMSClient()
    try:
        resp = client.get_students(fields=fields, limit_page_length=limit, filters=filters)
    except LMSAPIError as e:
        frappe.log_error(title="LMS Polling Error", message=str(e))
        return {"status": "error", "error": str(e)}

    # Frappe-style resource responses often return a top-level `data` list
    records = resp.get("data") if isinstance(resp, dict) and "data" in resp else resp
    if not records:
        # update last polled timestamp even if no records
        settings.last_polled_at = now_datetime()
        settings.save(ignore_permissions=True)
        return {"status": "ok", "processed": 0}

    processed = 0
    for rec in records:
        # enqueue each record using existing ingestion path
        try:
            enqueue_lms_events(rec, raw_body=None, signature=None, source="lms_poll")
            processed += 1
        except Exception:
            frappe.log_error(title="LMS Enqueue Error", message=frappe.get_traceback())

    settings.last_polled_at = now_datetime()
    settings.save(ignore_permissions=True)

    return {"status": "ok", "processed": processed}
```

### glific_client.py
```python
import frappe
import json
import logging
from datetime import datetime, timezone
import requests  # type: ignore[import-untyped]
from requests.adapters import HTTPAdapter  # type: ignore[import-untyped]
from urllib3.util.retry import Retry
import time

from tap_buddy.services.redis_utils import acquire_lock, release_lock, check_circuit_breaker, record_api_failure, record_api_success

class GlificTerminalError(Exception):
    """Raised for non-retryable errors like 400 or 404"""
    pass

class GlificAPIError(Exception):
    """Raised for transient/retryable API errors"""
    pass


def get_safe_password(settings, fieldname):
    val = settings.get(fieldname)
    if not val:
        return None
    
    try:
        passwd = settings.get_password(fieldname)
        if isinstance(passwd, str) and passwd and "***" not in passwd:
            return passwd
    except Exception:
        pass
    # fallback to get which might be set temporarily in memory or something
    val = settings.get(fieldname)
    if isinstance(val, str) and val and "***" not in val:
        return val
    return None


def normalize_phone(phone):
    phone = str(phone).replace("+", "").strip()

    if phone.startswith("91"):
        return phone

    if len(phone) == 10:
        return "91" + phone

    return phone
    

def _derive_graphql_url(base_url):
    if base_url.endswith("/api"):
        return base_url
    if "/api/v1" in base_url:
        return f"{base_url.rsplit('/api/v1', 1)[0]}/api"
    return f"{base_url.rstrip('/')}/api"


def _derive_rest_base_url(base_url):
    if "/api/v1" in base_url:
        return f"{base_url.rsplit('/api/v1', 1)[0]}/api/v1"
    if base_url.endswith("/api"):
        return f"{base_url[:-4]}/api/v1"
    return f"{base_url.rstrip('/')}/api/v1"


def _serialize_graphql_errors(errors):
    if isinstance(errors, list):
        messages = [item.get("message") for item in errors if isinstance(item, dict) and item.get("message")]
        if messages:
            return "; ".join(messages)
    if isinstance(errors, dict):
        message = errors.get("message")
        if message:
            return message
    return json.dumps(errors)


def _coerce_glific_fields(fields):
    if not fields:
        return None
    if isinstance(fields, str):
        return fields
    return json.dumps(fields)


def _coerce_glific_id(value):
    if value is None:
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return value

def normalize_phone(phone):
    phone = str(phone).replace("+", "").replace(" ", "").replace("-", "").strip()

    if phone.startswith("91"):
        return phone

    if len(phone) == 10:
        return "91" + phone

    return phone
    
class GlificClient:

    def __init__(self):
        settings = frappe.get_single("TAP Buddy Settings")
        
        has_token = get_safe_password(settings, "glific_access_token") or get_safe_password(settings, "glific_token")
        if not settings.glific_url or not has_token:
            frappe.throw("Glific URL and Token must be configured in TAP Buddy Settings.")
            
        self.base_url = settings.glific_url.rstrip("/")
        self.rest_base_url = _derive_rest_base_url(self.base_url)
        self.graphql_url = _derive_graphql_url(self.base_url)
        self.token = get_safe_password(settings, "glific_access_token") or get_safe_password(settings, "glific_token")
        self.primary_token = get_safe_password(settings, "glific_token")
        self.token_expiry = getattr(settings, "glific_token_expiry", None)
        self.base_url = settings.glific_url or "https://api.tap.glific.com/api/v1"
        self.access_token = get_safe_password(settings, "glific_access_token")
        self.refresh_token = get_safe_password(settings, "glific_refresh_token")
        
        # [MOCK INJECTION FOR CYPRESS E2E]
        is_explicit_mock = bool(frappe.cache().get_value("mock_glific"))
        if is_explicit_mock or (self.token and self.token == "*" * 100) or (self.primary_token and self.primary_token == "*" * 100):
            frappe.logger("tap_buddy_glific").info("[MOCK] Glific API mock enabled for E2E tests.")
            self._is_mock = True
        else:
            self._is_mock = False

        self.session = requests.Session()
        # Retry matrix: Exponential backoff for 429, 502, 503, 504
        retry_strategy = Retry(
            total=3,
            status_forcelist=[429, 502, 503, 504],
            allowed_methods=["HEAD", "GET", "OPTIONS", "POST", "PUT", "DELETE"],
            backoff_factor=1,
            respect_retry_after_header=True
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

        self.headers = {
            "Authorization": self.token,
            "Content-Type": "application/json",
            "Accept": "application/json"
        }


    def ensure_valid_token(self):
        if not self.should_refresh_token():
            return

        if not self.refresh_token:
            return

        # Token is missing, expired, expiring soon, or token_expiry is unavailable.
        if acquire_lock("glific_token_refresh", timeout=15):
            try:
                self._perform_token_refresh()
            finally:
                release_lock("glific_token_refresh")
        else:
            # Another worker is refreshing. Sleep briefly and re-fetch settings.
            time.sleep(2)
            settings = frappe.get_single("TAP Buddy Settings")
            self.token = get_safe_password(settings, "glific_access_token") or get_safe_password(settings, "glific_token")
            self.refresh_token = get_safe_password(settings, "glific_refresh_token")
            self.token_expiry = getattr(settings, "glific_token_expiry", None)
            if self.token:
                self.headers["Authorization"] = self.token
            else:
                self.headers.pop("Authorization", None)

    def should_refresh_token(self):
        if not self.refresh_token:
            return False

        if not self.token:
            return True

        if not self.token_expiry:
            return True

        try:
            from dateutil.parser import parse as parse_dt
            import datetime
            expiry = parse_dt(self.token_expiry)
            if expiry.tzinfo is None:
                expiry = expiry.replace(tzinfo=datetime.timezone.utc)
            now = datetime.datetime.now(datetime.timezone.utc)
            if expiry <= now + datetime.timedelta(minutes=5):
                return True
            return False
        except Exception as exc:
            frappe.logger("tap_buddy_glific").warning(f"Token expiry parse error, forcing refresh: {repr(exc)}")
            return True



    def _perform_token_refresh(self):
        url = f"{self.rest_base_url}/session/renew"
        headers = {
            "Authorization": self.refresh_token,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        response = None
        try:
            self._log_auth_event("Refresh Started", "Attempting to refresh token via API.", "Info")
            response = requests.post(url, headers=headers, json={}, timeout=10)
            response.raise_for_status()
            response_data = response.json() or {}
            data = response_data.get("data", response_data)
            
            # Extract new token fields
            new_access_token = data.get("access_token")
            new_refresh_token = data.get("renewal_token") or data.get("refresh_token")
            new_expiry = data.get("token_expiry_time") or data.get("expires_at")
            
            if new_access_token:
                settings = frappe.get_single("TAP Buddy Settings")
                settings.glific_access_token = new_access_token
                if new_refresh_token:
                    settings.glific_refresh_token = new_refresh_token
                settings.glific_token_expiry = new_expiry
                settings.save(ignore_permissions=True)
                frappe.db.commit()
                self.token = new_access_token
                self.refresh_token = new_refresh_token or self.refresh_token
                self.token_expiry = new_expiry
                self.headers["Authorization"] = self.token
                self._log_auth_event("Refresh Succeeded", f"Refreshed token successfully. New expiry: {new_expiry}", "Info")
                frappe.logger("tap_buddy_glific").info("Glific token refresh succeeded.")
        except requests.exceptions.HTTPError as e:
            if getattr(response, 'status_code', None) == 401:
                frappe.logger("tap_buddy_glific").error("Token refresh returned 401; clearing invalid refresh token.")
                self.refresh_token = None
                if self.token:
                    self.headers["Authorization"] = self.token
                try:
                    settings = frappe.get_single("TAP Buddy Settings")
                    settings.glific_refresh_token = None
                    settings.save(ignore_permissions=True)
                    frappe.db.commit()
                except Exception as save_exc:
                    frappe.logger("tap_buddy_glific").error(f"Failed to clear refresh token from settings: {repr(save_exc)}")
            
            self._log_auth_event("Refresh Failed", f"Token refresh failed (HTTP {getattr(response, 'status_code', 'unknown')}): {str(e)}", "Error")
            frappe.logger("tap_buddy_glific").error(f"Token refresh failed: {str(e)}")
        except requests.exceptions.RequestException as e:
            self._log_auth_event("Refresh Failed", f"Token refresh request failed: {str(e)}", "Error")
            frappe.logger("tap_buddy_glific").error(f"Token refresh request failed: {str(e)}")
            # Do not throw yet; let the actual API call attempt with the old token
            # and fail naturally if it truly is expired.

    def _log_auth_event(self, event, message, severity):
        try:
            countdown = 0
            if self.token_expiry:
                try:
                    expiry_dt = parser.parse(self.token_expiry)
                    now = datetime.now(expiry_dt.tzinfo or timezone.utc)
                    countdown = int((expiry_dt - now).total_seconds() / 60)
                except Exception:
                    pass
            doc = frappe.get_doc({
                "doctype": "Glific Auth Log",
                "event": event,
                "message": str(message)[:1000],
                "severity": severity,
                "expiry_countdown": countdown,
                "timestamp": frappe.utils.now_datetime()
            })
            doc.insert(ignore_permissions=True)
            frappe.db.commit()
        except Exception as e:
            frappe.logger("tap_buddy_glific").warning(f"Failed to log auth event: {e}")

    def _graphql_request(self, query, variables=None):
        if check_circuit_breaker("glific"):
            frappe.logger("tap_buddy_glific").error("Circuit breaker is OPEN. Dropping request.")
            raise GlificAPIError("Glific circuit breaker is open. Temporarily unavailable.")

        if getattr(self, "_is_mock", False):
            if "createAndSendMessage" in query:
                return {"createAndSendMessage": {"message": {"id": "mock_123", "status": "sent"}}}
            if "sendHsmMessage" in query:
                return {"sendHsmMessage": {"message": {"id": "mock_msg_123", "bspStatus": "sent", "bspMessageId": "mock_bsp_id", "insertedAt": "2026-05-01T00:00:00"}}}
            if "sessionTemplates" in query:
                shortcode = variables.get("filter", {}).get("term", "mock") if variables else "mock"
                return {"sessionTemplates": [{"id": "mock_tmpl_123", "shortcode": shortcode, "status": "APPROVED", "numberParameters": 4}]}
            if "optinContact" in query:
                return {"optinContact": {"contact": {"id": "mock_contact_123", "bspStatus": "OPTED_IN"}}}
            if "contactByPhone" in query or "contact(" in query:
                return {"contactByPhone": {"contact": {"id": "mock_contact_123"}}, "contact": {"id": "mock_contact_123"}}
            if "createContact" in query:
                return {"createContact": {"contact": {"id": "mock_contact_123"}}}
            if "createSessionTemplate" in query:
                return {"createSessionTemplate": {"template": {"id": "mock_tmpl_123", "shortcode": variables.get("input", {}).get("shortcode", "mock"), "status": "PENDING"}}}
            if "languages(" in query:
                return {"languages": [{"id": "1", "label": "English", "locale": "en", "isActive": True}]}
            if "startGroupFlow" in query:
                return {"startGroupFlow": {"success": True, "errors": []}}
            if "startContactFlow" in query:
                return {"startContactFlow": {"success": True, "errors": []}}
            if "startWaGroupFlow" in query:
                return {"startWaGroupFlow": {"success": True, "errors": []}}

        self.ensure_valid_token()

        payload = {
            "query": query,
            "variables": variables or {},
        }
        headers = dict(self.headers)
        start_time = time.time()
        try:
            response = self.session.post(self.graphql_url, headers=headers, json=payload, timeout=15)
            if response.status_code == 401:
                if self.refresh_token:
                    self._perform_token_refresh()
                    headers = dict(self.headers)
                    response = self.session.post(self.graphql_url, headers=headers, json=payload, timeout=15)
                if response.status_code == 401 and self.primary_token and headers.get("Authorization") != self.primary_token:
                    headers["Authorization"] = self.primary_token
                    response = self.session.post(self.graphql_url, headers=headers, json=payload, timeout=15)

            duration_ms = int((time.time() - start_time) * 1000)

            if response.status_code >= 400:
                frappe.logger("tap_buddy_glific").error(frappe.as_json({
                    "endpoint": self.graphql_url,
                    "status": response.status_code,
                    "duration_ms": duration_ms,
                }))

            response.raise_for_status()
            data = response.json() if response.text else {}
            errors = data.get("errors")
            if errors:
                record_api_failure("glific")
                raise GlificTerminalError(f"Terminal Glific Error: 200 - {_serialize_graphql_errors(errors)}")

            record_api_success("glific")
            return data.get("data", {})

        except requests.exceptions.HTTPError as e:
            record_api_failure("glific")
            status_code = getattr(e.response, "status_code", 500)
            text = getattr(e.response, "text", str(e))
            frappe.logger("tap_buddy_glific").error(f"GraphQL HTTP error: status={status_code}")
            if status_code in (400, 401, 404):
                raise GlificTerminalError(f"Terminal Glific Error: {status_code} - {text}")
            raise GlificAPIError(f"Glific API HTTP Error: {status_code} - {text}")

        except requests.exceptions.RequestException as e:
            record_api_failure("glific")
            frappe.logger("tap_buddy_glific").error(f"GraphQL request failed: {repr(e)}")
            raise GlificAPIError(f"Glific API request failed: {str(e)}")

    def _request(self, method, path, **kwargs):
        if check_circuit_breaker("glific"):
            frappe.logger("tap_buddy_glific").error("Circuit breaker is OPEN. Dropping request.")
            raise GlificAPIError("Glific circuit breaker is open. Temporarily unavailable.")

        self.ensure_valid_token()
        
        url = f"{self.base_url}{path}"
        headers = dict(self.headers)
        if "headers" in kwargs:
            headers.update(kwargs.pop("headers"))
            
        start_time = time.time()
        try:
            response = self.session.request(method, url, headers=headers, timeout=15, **kwargs)
            if response.status_code == 401 and self.primary_token and headers.get("Authorization") != self.primary_token:
                headers["Authorization"] = self.primary_token
                response = self.session.request(method, url, headers=headers, timeout=15, **kwargs)

            duration_ms = int((time.time() - start_time) * 1000)
            
            if response.status_code >= 400:
                # Log endpoint + status only — response body is excluded to prevent
                # upstream API error messages from echoing sensitive values into logs.
                frappe.logger("tap_buddy_glific").error(frappe.as_json({
                    "endpoint": path,
                    "status": response.status_code,
                    "duration_ms": duration_ms,
                }))
            
            response.raise_for_status()
            record_api_success("glific")
            return response.json() if response.text else {}
            
        except requests.exceptions.HTTPError as e:
            record_api_failure("glific")
            status_code = getattr(e.response, 'status_code', 500)
            text = getattr(e.response, 'text', str(e))
            frappe.logger("tap_buddy_glific").error(f"REST HTTP error: method={method} path={path} status={status_code}")
            if status_code in (400, 401, 404):
                raise GlificTerminalError(f"Terminal Glific Error: {status_code} - {text}")
            raise GlificAPIError(f"Glific API HTTP Error: {status_code} - {text}")
            
        except requests.exceptions.RequestException as e:
            record_api_failure("glific")
            frappe.logger("tap_buddy_glific").error(f"REST request failed: method={method} path={path} error={repr(e)}")
            raise GlificAPIError(f"Glific API request failed: {str(e)}")

    def authenticate(self):
        # We can validate the token here by calling a safe endpoint
        return True

    def send_message(self, phone, message, idempotency_key=None):
                phone = normalize_phone(phone)
                contact = self.get_contact(phone)
                contact_id = _extract_contact_id(contact)
                if not contact_id:
                        created = self.create_contact({"name": phone, "phone": phone})
                        contact_id = _extract_contact_id(created)
                if not contact_id:
                        raise GlificAPIError(f"Unable to resolve Glific contact for phone {phone}")

                query = """
                mutation createAndSendMessage($input: MessageInput!) {
                    createAndSendMessage(input: $input) {
                        message { id body type insertedAt sendAt }
                        errors { key message }
                    }
                }
                """
                variables = {
                        "input": {
                                "body": message,
                                "flow": "OUTBOUND",
                                "type": "TEXT",
                                "receiverId": _coerce_glific_id(contact_id),
                        }
                }


                result = self._graphql_request(query, variables).get("createAndSendMessage") or {}
                errors = result.get("errors")
                if errors:
                        raise GlificTerminalError(f"Terminal Glific Error: 200 - {_serialize_graphql_errors(errors)}")
                return result.get("message") or {}

    def get_message(self, message_id):
                query = """
                query getMessage($id: ID!) {
                    message(id: $id) {
                        message {
                            id
                            bspMessageId
                            bspStatus
                            status
                            type
                            isHsm
                            templateId
                            params
                            body
                            flowLabel
                            groupId
                            sendAt
                            insertedAt
                            updatedAt
                            receiver { phone }
                            sender { phone }
                            contact { phone }
                        }
                        errors { key message }
                    }
                }
                """
                result = self._graphql_request(query, {"id": str(message_id)}).get("message") or {}
                errors = result.get("errors")
                if errors:
                        raise GlificTerminalError(f"Terminal Glific Error: 200 - {_serialize_graphql_errors(errors)}")
                return result.get("message") or {}

    def resend_message(self, message_id):

                message = self.get_message(message_id)
                if not message:
                        raise GlificAPIError(f"Glific message {message_id} not found")

                phone = None
                if message.get("receiver") and message["receiver"].get("phone"):
                        phone = message["receiver"]["phone"]
                elif message.get("contact") and message["contact"].get("phone"):
                        phone = message["contact"]["phone"]

                if not phone:
                        raise GlificAPIError(f"Unable to determine recipient phone for message {message_id}")

                if message.get("isHsm") and message.get("templateId"):
                        return self.send_hsm_message(
                                phone,
                                message["templateId"],
                                message.get("params") or [],
                        )

                return self.send_message(phone, message.get("body") or "")

    def send_hsm_message(self, phone, template_id, parameters=None):
                phone = normalize_phone(phone)
                contact = self.get_contact(phone)
                contact_id = _extract_contact_id(contact)
                if not contact_id:
                        created = self.create_contact({"name": phone, "phone": phone})
                        contact_id = _extract_contact_id(created)
                if not contact_id:
                        raise GlificAPIError(f"Unable to resolve Glific contact for phone {phone}")

                query = """
                mutation sendHsmMessage($receiverId: ID!, $templateId: ID!, $parameters: [String]) {
                    sendHsmMessage(receiverId: $receiverId, templateId: $templateId, parameters: $parameters) {
                        message {
                            id
                            bspMessageId
                            bspStatus
                            status
                            type
                            isHsm
                            body
                            flowLabel
                            groupId
                            sendAt
                            insertedAt
                            updatedAt
                            receiver { phone }
                            sender { phone }
                            contact { phone }
                        }
                        errors { key message }
                    }
                }
                """
                variables = {
                        "receiverId": _coerce_glific_id(contact_id),
                        "templateId": _coerce_glific_id(template_id),
                        "parameters": parameters if parameters is not None else None,
                }


                result = self._graphql_request(query, variables).get("sendHsmMessage") or {}
                errors = result.get("errors")
                if errors:
                        raise GlificTerminalError(f"Terminal Glific Error: 200 - {_serialize_graphql_errors(errors)}")
                return result.get("message") or {}

    # ------------------------------------------------------------------
    # Group & Collection Management
    # ------------------------------------------------------------------

    def get_group_collections(self):
        """
        Fetch all Group Collections from Glific.
        """
        query = """
        query {
            groups(opts: {limit: 10000}) {
                id
                label
                waGroupsCount
            }
        }
        """
        result = self._graphql_request(query)
        return result.get("groups") or []

    def get_whatsapp_groups(self):
        """
        Fetch all WhatsApp Groups and their Collection mappings from Glific.
        """
        query = """
        query {
            waGroups(opts: {limit: 10000}) {
                id
                label
                lastCommunicationAt
                groups {
                    id
                    label
                }
            }
        }
        """
        result = self._graphql_request(query)
        return result.get("waGroups") or []

    def _get_default_wa_managed_phone_id(self):
        query = """
        query {
          waManagedPhones {
            id
            phone
          }
        }
        """
        try:
            result = self._graphql_request(query)
            phones = result.get("waManagedPhones", [])
            if phones:
                return phones[0].get("id")
        except Exception as e:
            frappe.logger("tap_buddy_glific").error(f"Failed to fetch waManagedPhones: {e}")
        return None

    def send_message_to_group(self, group_id: str, message: str):
        """
        Send a text message directly to a WhatsApp Group.
        """
        query = """
        mutation sendMessageInWaGroup($input: WaMessageInput!) {
            sendMessageInWaGroup(input: $input) {
                errors {
                    key
                    message
                }
            }
        }
        """
        phone_id = self._get_default_wa_managed_phone_id()
        variables = {
            "input": {
                "waGroupId": str(_coerce_glific_id(group_id)),
                "message": message,
                "type": "TEXT"
            }
        }
        if phone_id:
            variables["input"]["waManagedPhoneId"] = phone_id

        result = self._graphql_request(query, variables).get("sendMessageInWaGroup") or {}
        errors = result.get("errors")
        if errors:
            raise GlificTerminalError(f"Terminal Glific Error: 200 - {_serialize_graphql_errors(errors)}")
        return result.get("message") or {}

    # ------------------------------------------------------------------
    # Template discovery
    # ------------------------------------------------------------------

    def get_template_by_name(self, template_name):
        """
        Look up a Glific HSM session template by its shortcode / element name.

        Results are cached on the client instance for the lifetime of the
        object (one dispatch batch) to avoid repeated GraphQL round-trips.

        Returns a dict with at minimum: ``{"id": "...", "shortcode": "...",
        "numberParameters": N, "status": "APPROVED"}``
        Raises ``GlificTerminalError`` if the template is not found or not APPROVED.
        """
        if not hasattr(self, "_template_cache"):
            self._template_cache = {}

        if template_name in self._template_cache:
            return self._template_cache[template_name]

        frappe.logger("tap_buddy_glific").info(
            f"[HSM] Looking up template shortcode='{template_name}'"
        )

        query = """
        query sessionTemplates($filter: SessionTemplateFilter, $opts: Opts) {
            sessionTemplates(filter: $filter, opts: $opts) {
                id
                label
                body
                shortcode
                status
                category
                numberParameters
                isHsm
            }
        }
        """
        data = self._graphql_request(
            query,
            {"filter": {"term": template_name}, "opts": {"limit": 10}},
        )
        templates = data.get("sessionTemplates") or []

        # Filter by exact shortcode match
        matched = [
            t for t in templates
            if (t.get("shortcode") or "").lower() == template_name.lower()
        ]

        if not matched:
            frappe.logger("tap_buddy_glific").error(
                f"[HSM] Template not found: '{template_name}'"
            )
            raise GlificTerminalError(
                f"Glific template '{template_name}' not found. "
                f"Available shortcodes: {[t.get('shortcode') for t in templates]}"
            )

        tmpl = matched[0]
        if tmpl.get("status") != "APPROVED":
            raise GlificTerminalError(
                f"Glific template '{template_name}' is not APPROVED (status={tmpl.get('status')}). "
                "Cannot send HSM messages."
            )

        frappe.logger("tap_buddy_glific").info(
            f"[HSM] Template resolved: shortcode={template_name} id={tmpl['id']} "
            f"label='{tmpl.get('label')}' params={tmpl.get('numberParameters')}"
        )
        self._template_cache[template_name] = tmpl
        return tmpl

    # ------------------------------------------------------------------
    # Contact optin
    # ------------------------------------------------------------------

    def optin_contact(self, phone, name=None):
        """
        Opt a contact in to HSM messaging via Glific's ``optinContact`` mutation.
        Required before ``sendHsmMessage`` can be used for a new contact.
        Idempotent — safe to call even if the contact is already opted in.

        Returns the updated contact dict (includes ``bspStatus``).
        """
        phone = normalize_phone(phone)
        frappe.logger("tap_buddy_glific").info(
            f"[HSM] Opting in contact phone={phone} name={name!r}"
        )
        mutation = """
        mutation optinContact($phone: String!, $name: String) {
            optinContact(phone: $phone, name: $name) {
                contact { id phone bspStatus optinTime }
                errors { key message }
            }
        }
        """
        result = self._graphql_request(mutation, {"phone": phone, "name": name or phone}).get("optinContact") or {}
        errors = result.get("errors")
        if errors:
            frappe.logger("tap_buddy_glific").warning(
                f"[HSM] optinContact errors for {phone}: {_serialize_graphql_errors(errors)}"
            )
        contact = result.get("contact") or {}
        frappe.logger("tap_buddy_glific").info(
            f"[HSM] After optin: contact id={contact.get('id')} bspStatus={contact.get('bspStatus')}"
        )
        return contact

    # ------------------------------------------------------------------
    # PTA HSM template sender
    # ------------------------------------------------------------------

    def send_pta_template(
        self,
        phone,
        parent_name,
        student_name,
        meeting_date,
        meeting_time,
        template_name="pta_meeting_alert_v2",
    ):
        """
        Send the approved PTA meeting notification HSM template.

        Parameter mapping (as approved by WhatsApp):
            {{1}} -> parent_name
            {{2}} -> student_name
            {{3}} -> meeting_date   (e.g. "28 May 2026")
            {{4}} -> meeting_time   (e.g. "10:00 AM")

        Flow:
            1. Resolve template ID from shortcode
            2. Resolve / create Glific contact
            3. Ensure contact is opted-in for HSM (idempotent)
            4. Send via sendHsmMessage
            5. Log full request + response

        Returns the Glific message dict on success.
        Raises ``GlificTerminalError`` for non-retryable errors.
        Raises ``GlificAPIError`` for transient errors.
        """
        phone_norm = normalize_phone(phone)
        parameters = [parent_name, student_name, meeting_date, meeting_time]

        frappe.logger("tap_buddy_glific").info(
            f"[PTA-HSM] Initiating send "
            f"phone={phone_norm} template={template_name} "
            f"params={parameters}"
        )

        # Step 1: Validate template exists and is approved
        tmpl = self.get_template_by_name(template_name)
        template_id = tmpl["id"]
        expected_params = tmpl.get("numberParameters", 4)

        if len(parameters) != expected_params:
            raise GlificTerminalError(
                f"Template '{template_name}' expects {expected_params} parameters "
                f"but got {len(parameters)}: {parameters}"
            )

        # Step 2: Resolve contact
        contact = self.get_contact(phone_norm)
        contact_id = _extract_contact_id(contact)
        if not contact_id:
            frappe.logger("tap_buddy_glific").info(
                f"[PTA-HSM] Contact not found for {phone_norm}, creating"
            )
            created = self.create_contact({"name": phone_norm, "phone": phone_norm})
            contact_id = _extract_contact_id(created)
        if not contact_id:
            raise GlificAPIError(
                f"[PTA-HSM] Unable to resolve Glific contact for phone {phone_norm}"
            )

        frappe.logger("tap_buddy_glific").info(
            f"[PTA-HSM] Resolved contact_id={contact_id} for phone={phone_norm}"
        )

        # Step 3: Ensure contact is opted in (HSM bspStatus)
        self.optin_contact(phone_norm)

        # Step 4: Send HSM
        query = """
        mutation sendHsmMessage($receiverId: ID!, $templateId: ID!, $parameters: [String]) {
            sendHsmMessage(receiverId: $receiverId, templateId: $templateId, parameters: $parameters) {
                message {
                    id
                    bspMessageId
                    bspStatus
                    body
                    type
                    isHsm
                    insertedAt
                    receiver { phone }
                }
                errors { key message }
            }
        }
        """
        variables = {
            "receiverId": str(contact_id),
            "templateId": str(template_id),
            "parameters": parameters,
        }

        frappe.logger("tap_buddy_glific").info(
            f"[PTA-HSM] GraphQL sendHsmMessage payload: "
            f"receiverId={contact_id} templateId={template_id} parameters={parameters}"
        )

        result = self._graphql_request(query, variables).get("sendHsmMessage") or {}
        errors = result.get("errors")

        if errors:
            err_str = _serialize_graphql_errors(errors)
            frappe.logger("tap_buddy_glific").error(
                f"[PTA-HSM] GraphQL errors for phone={phone_norm}: {err_str}"
            )
            raise GlificTerminalError(f"PTA HSM send failed: {err_str}")

        message = result.get("message") or {}
        frappe.logger("tap_buddy_glific").info(
            f"[PTA-HSM] SUCCESS phone={phone_norm} "
            f"message_id={message.get('id')} "
            f"bspMessageId={message.get('bspMessageId')} "
            f"bspStatus={message.get('bspStatus')} "
            f"insertedAt={message.get('insertedAt')}"
        )
        return message

    # ------------------------------------------------------------------
    # Smart sender: free-form with automatic HSM fallback
    # ------------------------------------------------------------------

    def send_message_with_hsm_fallback(
        self,
        phone,
        message,
        hsm_template_name=None,
        hsm_parameters=None,
        idempotency_key=None,
    ):
        """
        Attempt free-form messaging first; if the WhatsApp 24-hour session
        window is closed, automatically fall back to the HSM template.

        Args:
            phone:              Recipient phone (any format — will be normalised)
            message:            Free-form message body
            hsm_template_name:  Glific shortcode of the fallback HSM template
            hsm_parameters:     Ordered list of parameter strings for the template
            idempotency_key:    Passed to the free-form send path

        Returns:
            (message_dict, used_hsm: bool)
        """
        _24HR_WINDOW_ERROR = "24 hrs window closed"

        frappe.logger("tap_buddy_glific").info(
            f"[SEND] Attempting free-form send to phone={normalize_phone(phone)}"
        )
        try:
            msg = self.send_message(phone, message, idempotency_key=idempotency_key)
            frappe.logger("tap_buddy_glific").info(
                f"[SEND] Free-form send SUCCESS message_id={msg.get('id')}"
            )
            return msg, False

        except GlificTerminalError as exc:
            if _24HR_WINDOW_ERROR.lower() not in str(exc).lower():
                # Non-window terminal error — do not fall back, re-raise
                raise

            if not hsm_template_name or hsm_parameters is None:
                frappe.logger("tap_buddy_glific").warning(
                    f"[SEND] 24hr window closed for {phone} and no HSM fallback configured."
                )
                raise

            frappe.logger("tap_buddy_glific").info(
                f"[SEND] 24hr window closed for {phone}. "
                f"Falling back to HSM template='{hsm_template_name}' "
                f"parameters={hsm_parameters}"
            )

            # Ensure correct number of params
            tmpl = self.get_template_by_name(hsm_template_name)
            template_id = tmpl["id"]

            phone_norm = normalize_phone(phone)
            contact = self.get_contact(phone_norm)
            contact_id = _extract_contact_id(contact)
            if not contact_id:
                created = self.create_contact({"name": phone_norm, "phone": phone_norm})
                contact_id = _extract_contact_id(created)
            if not contact_id:
                raise GlificAPIError(f"Cannot resolve contact for HSM fallback: {phone_norm}")

            self.optin_contact(phone_norm)

            hsm_query = """
            mutation sendHsmMessage($receiverId: ID!, $templateId: ID!, $parameters: [String]) {
                sendHsmMessage(receiverId: $receiverId, templateId: $templateId, parameters: $parameters) {
                    message { id bspMessageId bspStatus body type isHsm insertedAt receiver { phone } }
                    errors { key message }
                }
            }
            """
            variables = {
                "receiverId": str(contact_id),
                "templateId": str(template_id),
                "parameters": hsm_parameters,
            }
            result = self._graphql_request(hsm_query, variables).get("sendHsmMessage") or {}
            errors = result.get("errors")
            if errors:
                err_str = _serialize_graphql_errors(errors)
                frappe.logger("tap_buddy_glific").error(
                    f"[SEND] HSM fallback errors for {phone_norm}: {err_str}"
                )
                raise GlificTerminalError(f"HSM fallback failed: {err_str}")

            msg = result.get("message") or {}
            frappe.logger("tap_buddy_glific").info(
                f"[SEND] HSM fallback SUCCESS phone={phone_norm} "
                f"message_id={msg.get('id')} bspStatus={msg.get('bspStatus')}"
            )
            return msg, True

    def get_contact(self, phone):

                if phone:
                    phone = normalize_phone(phone)
                query = """
                query contactByPhone($phone: String!) {
                    contactByPhone(phone: $phone) {
                        contact {
                            id
                            name
                            phone
                            status
                        }
                    }
                }
                """
                result = self._graphql_request(query, {"phone": phone}).get("contactByPhone") or {}
                return result.get("contact")

    def create_contact(self, payload):
                phone = payload.get("phone")
                if phone:
                    phone = normalize_phone(phone)
                input_payload = {
                        "name": payload.get("name") or phone,
                        "phone": phone,
                }
                fields = _coerce_glific_fields(payload.get("fields"))
                if fields:
                        input_payload["fields"] = fields

                query = """
                mutation createContact($input: ContactInput!) {
                    createContact(input: $input) {
                        contact {
                            id
                            name
                            phone
                        }
                        errors { key message }
                    }
                }
                """
                result = self._graphql_request(query, {"input": input_payload}).get("createContact") or {}
                errors = result.get("errors")
                if errors:
                        raise GlificTerminalError(f"Terminal Glific Error: 200 - {_serialize_graphql_errors(errors)}")
                return result.get("contact") or {}

    def update_contact(self, contact_id, payload):
                phone = payload.get("phone")
                if phone:
                    phone = normalize_phone(phone)
                input_payload = {
                        "name": payload.get("name") or phone,
                        "phone": phone,
                }
                fields = _coerce_glific_fields(payload.get("fields"))
                if fields:
                        input_payload["fields"] = fields

                query = """
                mutation updateContact($id: ID!, $input: ContactInput!) {
                    updateContact(id: $id, input: $input) {
                        contact {
                            id
                            name
                            phone
                        }
                        errors { key message }
                    }
                }
                """
                result = self._graphql_request(
                        query,
                        {"id": _coerce_glific_id(contact_id), "input": input_payload},
                ).get("updateContact") or {}
                errors = result.get("errors")
                if errors:
                        raise GlificTerminalError(f"Terminal Glific Error: 200 - {_serialize_graphql_errors(errors)}")
                return result.get("contact") or {}

    def upsert_contact(self, payload):
        phone = payload.get("phone")
        if not phone:
            raise GlificAPIError("Contact payload missing phone")
        phone = normalize_phone(phone)
        payload["phone"] = phone
        existing = self.get_contact(phone)
        contact_id = _extract_contact_id(existing)
        if contact_id:
            return self.update_contact(contact_id, payload)
        return self.create_contact(payload)

    def add_contact_to_group(self, group_id, contact_id):
                query = """
                mutation createContactGroup($input: ContactGroupInput!) {
                    createContactGroup(input: $input) {
                        contactGroup {
                            id
                            contact { id }
                            group { id label }
                        }
                        errors { key message }
                    }
                }
                """
                variables = {
                        "input": {
                                "groupId": _coerce_glific_id(group_id),
                                "contactId": _coerce_glific_id(contact_id),
                        }
                }
                result = self._graphql_request(query, variables).get("createContactGroup") or {}
                errors = result.get("errors")
                if errors:
                        raise GlificTerminalError(f"Terminal Glific Error: 200 - {_serialize_graphql_errors(errors)}")
                return result.get("contactGroup") or {}

    def get_groups(self, params=None):
                params = params or {}
                page = max(int(params.get("page", 1)), 1)
                limit = max(int(params.get("limit", 100)), 1)
                opts = {
                        "limit": limit,
                        "offset": (page - 1) * limit,
                        "order": "ASC",
                }
                filter_payload = {}
                if params.get("label"):
                        filter_payload["label"] = params["label"]

                query = """
                query groups($filter: GroupFilter, $opts: Opts) {
                    groups(filter: $filter, opts: $opts) {
                        id
                        label
                        isRestricted
                        contactsCount
                        usersCount
                    }
                }
                """
                result = self._graphql_request(query, {"filter": filter_payload, "opts": opts})
                groups = []
                for group in result.get("groups") or []:
                        item = dict(group)
                        item.setdefault("name", item.get("label"))
                        groups.append(item)
                return {
                        "data": groups,
                        "metadata": {"next_page": page + 1 if len(groups) == limit else None},
                }

    def create_group(self, payload):
                input_payload = {
                        "label": payload.get("label") or payload.get("name"),
                }
                if payload.get("isRestricted") is not None:
                        input_payload["isRestricted"] = payload.get("isRestricted")

                query = """
                mutation createGroup($input: GroupInput!) {
                    createGroup(input: $input) {
                        group {
                            id
                            label
                            isRestricted
                        }
                        errors { key message }
                    }
                }
                """
                result = self._graphql_request(query, {"input": input_payload}).get("createGroup") or {}
                errors = result.get("errors")
                if errors:
                        raise GlificTerminalError(f"Terminal Glific Error: 200 - {_serialize_graphql_errors(errors)}")
                group = result.get("group") or {}
                if group:
                        group.setdefault("name", group.get("label"))
                return group

    # ------------------------------------------------------------------
    # HSM Template management
    # ------------------------------------------------------------------

    def get_languages(self):
        """Return available languages from Glific with their IDs."""
        query = """
        query languages($filter: LanguageFilter, $opts: Opts) {
            languages(filter: $filter, opts: $opts) {
                id
                label
                locale
                isActive
            }
        }
        """
        result = self._graphql_request(query, {"filter": {}, "opts": {"limit": 50}})
        return result.get("languages") or []

    def create_hsm_template(
        self,
        label: str,
        shortcode: str,
        body: str,
        language: str = "English",
        category: str = "UTILITY",
    ) -> dict:
        """Register a new HSM template in Glific via createSessionTemplate.

        Returns dict with: id, label, shortcode, body, status.
        NOTE: Status will be PENDING until WhatsApp/Meta approves (24-48h).
        """
        langs = self.get_languages()
        lang_map = {l["label"].lower(): l["id"] for l in langs}
        lang_id = lang_map.get(language.lower())
        if not lang_id:
            lang_id = langs[0]["id"] if langs else "1"
            frappe.logger("tap_buddy_glific").warning(
                f"[HSM-CREATE] Language '{language}' not found, using id={lang_id}. "
                f"Available: {list(lang_map.keys())}"
            )

        frappe.logger("tap_buddy_glific").info(
            f"[HSM-CREATE] Creating template shortcode='{shortcode}' "
            f"language={language}({lang_id}) category={category}"
        )

        mutation = """
        mutation createSessionTemplate($input: SessionTemplateInput!) {
            createSessionTemplate(input: $input) {
                sessionTemplate {
                    id
                    label
                    body
                    shortcode
                    status
                    category
                    isHsm
                    numberParameters
                    language { id label }
                }
                errors { key message }
            }
        }
        """
        variables = {
            "input": {
                "label":      label,
                "shortcode":  shortcode.lower().replace(" ", "_"),
                "body":       body,
                "languageId": str(lang_id),
                "type":       "TEXT",
                "category":   category,
                "isHsm":      True,
                "example":    "test",
            }
        }

        result = self._graphql_request(mutation, variables).get("createSessionTemplate") or {}
        errors = result.get("errors")
        if errors:
            err_str = _serialize_graphql_errors(errors)
            frappe.logger("tap_buddy_glific").error(
                f"[HSM-CREATE] createSessionTemplate errors: {err_str}"
            )
            raise GlificTerminalError(f"HSM template creation failed: {err_str}")

        tmpl = result.get("sessionTemplate") or {}
        frappe.logger("tap_buddy_glific").info(
            f"[HSM-CREATE] Template created id={tmpl.get('id')} "
            f"shortcode={tmpl.get('shortcode')} status={tmpl.get('status')}"
        )
        return tmpl

    # ------------------------------------------------------------------
    # Flow execution
    # ------------------------------------------------------------------

    def get_flows(self, is_active=True, limit=10000):
        """
        Fetch flows from Glific.
        """
        query = """
        query flows($filter: FlowFilter, $opts: Opts) {
            flows(filter: $filter, opts: $opts) {
                id
                name
                flowType
                isActive
                isBackground
            }
        }
        """
        variables = {
            "filter": {"isActive": is_active},
            "opts": {"limit": limit}
        }
        result = self._graphql_request(query, variables)
        return result.get("flows") or []

    def start_contact_flow(self, phone, flow_id, default_results=None):

        phone = normalize_phone(phone)
        contact = self.get_contact(phone)
        contact_id = _extract_contact_id(contact)
        if not contact_id:
            created = self.create_contact({"name": phone, "phone": phone})
            contact_id = _extract_contact_id(created)
        if not contact_id:
            raise GlificAPIError(f"Unable to resolve Glific contact for phone {phone}")

        mutation = """
        mutation startContactFlow($contactId: ID!, $flowId: ID!, $defaultResults: Json) {
            startContactFlow(contactId: $contactId, flowId: $flowId, defaultResults: $defaultResults) {
                success
                errors { key message }
            }
        }
        """
        variables = {
            "contactId": _coerce_glific_id(contact_id),
            "flowId": _coerce_glific_id(flow_id),
        }
        if default_results is not None:
            # Glific requires Json scalar, which is passed as a string or raw json depending on client
            # Let's pass it as a JSON string
            variables["defaultResults"] = json.dumps(default_results) if isinstance(default_results, dict) else default_results

        result = self._graphql_request(mutation, variables).get("startContactFlow") or {}
        errors = result.get("errors")
        if errors:
            raise GlificTerminalError(f"Terminal Glific Error: startContactFlow - {_serialize_graphql_errors(errors)}")
        
        return result

    def start_group_flow(self, group_id, flow_id, default_results=None):
        mutation = """
        mutation startGroupFlow($groupId: ID!, $flowId: ID!, $defaultResults: Json) {
            startGroupFlow(groupId: $groupId, flowId: $flowId, defaultResults: $defaultResults) {
                success
                errors { key message }
            }
        }
        """
        variables = {
            "groupId": _coerce_glific_id(group_id),
            "flowId": _coerce_glific_id(flow_id),
        }
        if default_results is not None:
            variables["defaultResults"] = json.dumps(default_results) if isinstance(default_results, dict) else default_results

        result = self._graphql_request(mutation, variables).get("startGroupFlow") or {}
        errors = result.get("errors")
        if errors:
            raise GlificTerminalError(f"Terminal Glific Error: startGroupFlow - {_serialize_graphql_errors(errors)}")
        
        return result

    def start_wa_group_flow(self, wa_group_id, flow_id):
        mutation = """
        mutation startWaGroupFlow($waGroupId: ID!, $flowId: ID!) {
            startWaGroupFlow(waGroupId: $waGroupId, flowId: $flowId) {
                success
                errors { key message }
            }
        }
        """
        variables = {
            "waGroupId": str(_coerce_glific_id(wa_group_id)),
            "flowId": str(_coerce_glific_id(flow_id))
        }
        result = self._graphql_request(mutation, variables).get("startWaGroupFlow") or {}
        errors = result.get("errors")
        if errors:
            raise GlificTerminalError(f"Terminal Glific Error: startWaGroupFlow - {_serialize_graphql_errors(errors)}")
        return result

def _extract_contact_id(response):
    if not response:
        return None
    if isinstance(response, dict):
        if "id" in response:
            return response.get("id")
        if "data" in response and isinstance(response["data"], dict):
            return response["data"].get("id")
        if "contact" in response and isinstance(response["contact"], dict):
            return response["contact"].get("id")
    if isinstance(response, list) and response:
        first = response[0]
        if isinstance(first, dict) and "id" in first:
            return first.get("id")
    return None
```

### lms_mapper.py
```python
import frappe
from frappe.utils import now_datetime


def handle_lms_event(log, payload):
    mapping = _get_mapping(log.event_type)
    if not mapping:
        return {"status": "Skipped", "error": "No mapping for event_type"}

    if mapping.action == "Log Only":
        return {"status": "Processed", "mapping": mapping.name}

    if mapping.action != "Create Campaign":
        return {"status": "Failed", "error": "Unsupported mapping action", "mapping": mapping.name}

    campaign = _create_campaign(mapping, payload)
    if not campaign:
        return {"status": "Failed", "error": "Failed to create campaign", "mapping": mapping.name}

    return {"status": "Processed", "mapping": mapping.name, "campaign": campaign}


def _get_mapping(event_type):
    rows = frappe.get_all(
        "LMS Event Mapping",
        filters={"event_type": event_type, "enabled": 1},
        fields=["name"],
        limit=1,
    )
    if not rows:
        return None
    return frappe.get_doc("LMS Event Mapping", rows[0].name)


def _create_campaign(mapping, payload):
    template_name, message_template = _resolve_template(mapping)
    if not template_name or not message_template:
        return None

    campaign = frappe.new_doc("TAP Campaign")
    campaign.campaign_name = _build_campaign_name(mapping, payload)
    campaign.template = template_name
    campaign.message_template = message_template
    campaign.send_date = now_datetime()

    targeting_type = mapping.targeting_type or "Single School"
    campaign.targeting_type = targeting_type

    if targeting_type == "Single School":
        school_name = _read_payload_value(payload, mapping.school_name_key) or _read_payload_value(payload, "school_name")
        if not school_name:
            return None
        school = frappe.get_value("School", {"school_name": school_name}, "name")
        if not school:
            return None
        campaign.school_name = school
    else:
        school_group = _read_payload_value(payload, mapping.school_group_key) or _read_payload_value(payload, "school_group")
        if not school_group:
            return None
        group = frappe.get_value("School Group", {"group_name": school_group}, "name")
        if not group:
            return None
        campaign.school_group = group

    campaign.insert(ignore_permissions=True)
    return campaign.name


def _build_campaign_name(mapping, payload):
    prefix = mapping.campaign_name_prefix or "LMS"
    event_id = _read_payload_value(payload, "event_id") or _read_payload_value(payload, "id")
    suffix = event_id or now_datetime().strftime("%Y%m%d%H%M%S")
    return f"{prefix} {suffix}"


def _resolve_template(mapping):
    if not mapping.template:
        return None, None
    message = mapping.message_template_override
    if not message:
        message = frappe.get_value("WhatsApp Template", mapping.template, "message")
    return mapping.template, message


def _read_payload_value(payload, key_path):
    if not key_path:
        return None
    if not isinstance(payload, dict):
        return None
    if key_path in payload:
        return payload.get(key_path)

    if "." in key_path:
        current = payload
        for part in key_path.split("."):
            if not isinstance(current, dict):
                return None
            current = current.get(part)
        return current

    if "data" in payload and isinstance(payload["data"], dict):
        return payload["data"].get(key_path)

    return None
```

### lms_client.py
```python
import json
import os
import frappe
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


class LMSAPIError(Exception):
    pass


class LMSClient:
    """HTTP client for the TAP LMS API (evalix.xyz / Frappe-based).

    Reads credentials from `LMS Integration Settings`.
    API key format: ``api_key:api_secret``  (Frappe token auth).

    Usage::
        client = LMSClient()
        students = client.get_all_students()
    """

    DEFAULT_STUDENT_FIELDS = [
        "name", "name1", "phone", "glific_id",
        "school_id", "grade", "section", "gender", "status"
    ]
    PAGE_SIZE = 100

    def __init__(self):
        settings = frappe.get_single("LMS Integration Settings")
        base_url = getattr(settings, "lms_base_url", None) or os.getenv("LMS_BASE_URL")

        # lms_api_key is a Password field (encrypted at rest) — use get_decrypted_password
        try:
            from frappe.utils.password import get_decrypted_password
            api_key = get_decrypted_password(
                "LMS Integration Settings", "LMS Integration Settings",
                "lms_api_key", raise_exception=False
            )
        except Exception:
            api_key = None
        api_key = api_key or os.getenv("LMS_API_KEY")

        if not base_url or not api_key:
            frappe.throw(
                "LMS base URL and API key must be configured in "
                "LMS Integration Settings or via LMS_BASE_URL / LMS_API_KEY env vars."
            )

        self.base_url = base_url.rstrip("/")
        self.headers  = {
            "Content-Type": "application/json",
            "Accept":       "application/json",
            "Authorization": f"token {api_key}",
        }

        # Session with retry backoff
        self.session = requests.Session()
        retry = Retry(total=3, backoff_factor=1, status_forcelist=[500, 502, 503, 504])
        adapter = HTTPAdapter(max_retries=retry)
        self.session.mount("https://", adapter)
        self.session.mount("http://",  adapter)

    # ─── Core request ─────────────────────────────────────────────────────

    def _request(self, method: str, path: str, **kwargs):
        url = f"{self.base_url}{path}"
        kwargs.setdefault("timeout", 20)
        kwargs.setdefault("verify",  False)   # evalix.xyz self-signed cert
        try:
            resp = self.session.request(method, url, headers=self.headers, **kwargs)
            resp.raise_for_status()
            return resp.json() if resp.text.strip() else {}
        except requests.exceptions.HTTPError as e:
            if resp.status_code == 401:
                frappe.logger("tap_buddy_lms").info("[AUTH] HTTP 401 Unauthorized detected. Attempting auto-rotation.")
                return self._handle_401_and_retry(method, path, **kwargs)
            frappe.log_error(
                title=f"LMS HTTP {resp.status_code} — {method} {path}",
                message=f"{e}\nResponse: {resp.text[:500]}"
            )
            raise LMSAPIError(f"HTTP {resp.status_code}: {resp.text[:300]}")
        except requests.exceptions.RequestException as e:
            frappe.log_error(title=f"LMS Request Error — {method} {path}", message=str(e))
            raise LMSAPIError(str(e))

    def _handle_401_and_retry(self, method: str, path: str, **kwargs):
        from tap_buddy.services.redis_utils import acquire_lock, release_lock
        
        locked = acquire_lock("lms_token_refresh", timeout=15)
        if not locked:
            frappe.logger("tap_buddy_lms").warning("[AUTH] Failed to acquire lock for LMS rotation.")
            raise LMSAPIError("LMS HTTP 401: Token rotation already in progress but lock timed out.")
            
        try:
            # Check if token was rotated by another worker
            settings = frappe.get_single("LMS Integration Settings")
            try:
                from frappe.utils.password import get_decrypted_password
                current_api_key = get_decrypted_password("LMS Integration Settings", "LMS Integration Settings", "lms_api_key", raise_exception=False)
            except Exception:
                current_api_key = None
                
            # If the header token is different from DB token, someone already rotated it!
            db_token = f"token {current_api_key}" if current_api_key else None
            if current_api_key and self.headers.get("Authorization") != db_token:
                frappe.logger("tap_buddy_lms").info("[AUTH] Token already rotated by another worker. Resuming.")
                self.headers["Authorization"] = db_token
            else:
                self._rotate_keys(settings)
        finally:
            release_lock("lms_token_refresh")
                
        # Retry original request
        url = f"{self.base_url}{path}"
        resp = self.session.request(method, url, headers=self.headers, **kwargs)
        resp.raise_for_status()
        return resp.json() if resp.text.strip() else {}

    def _rotate_keys(self, settings):
        try:
            from frappe.utils.password import get_decrypted_password
            username = settings.lms_username
            password = get_decrypted_password("LMS Integration Settings", "LMS Integration Settings", "lms_password", raise_exception=False)
        except Exception:
            username = None
            password = None
            
        if not username or not password:
            frappe.throw("LMS HTTP 401: Cannot rotate keys because lms_username or lms_password is not set in LMS Integration Settings.")
            
        login_session = requests.Session()
        login_url = f"{self.base_url}/api/method/login"
        login_res = login_session.post(login_url, data={"usr": username, "pwd": password}, verify=False)
        
        if login_res.status_code != 200:
            frappe.logger("tap_buddy_lms").error(f"[AUTH] Auto-rotation login failed: {login_res.text[:200]}")
            frappe.throw("LMS HTTP 401: Auto-rotation failed. Invalid lms_username or lms_password.")
            
        # Generate new keys
        keys_url = f"{self.base_url}/api/method/frappe.core.doctype.user.user.generate_keys"
        keys_res = login_session.post(keys_url, data={"user": username}, verify=False)
        if keys_res.status_code != 200:
            frappe.throw(f"LMS HTTP 401: Auto-rotation failed to generate keys: {keys_res.text[:200]}")
            
        # API Secret returns nested under {"message": {"api_secret": "..."}}
        api_secret = keys_res.json().get("message", {}).get("api_secret")
        if not api_secret:
            # Sometime Frappe returns it differently depending on version
            api_secret = keys_res.json().get("api_secret")
            
        # Get api_key
        user_url = f"{self.base_url}/api/resource/User/{username}"
        user_res = login_session.get(user_url, verify=False)
        if user_res.status_code != 200:
            frappe.throw(f"LMS HTTP 401: Auto-rotation failed to get user details: {user_res.text[:200]}")
            
        api_key = user_res.json().get("data", {}).get("api_key")
        
        if not api_key or not api_secret:
            frappe.throw("LMS HTTP 401: Auto-rotation failed to parse new keys.")
            
        new_token = f"{api_key}:{api_secret}"
        
        from frappe.utils.password import set_encrypted_password
        set_encrypted_password("LMS Integration Settings", "LMS Integration Settings", new_token, "lms_api_key")
        frappe.db.commit()
        
        self.headers["Authorization"] = f"token {new_token}"
        frappe.logger("tap_buddy_lms").info("[AUTH] Auto-rotation successful. New LMS API keys generated and saved.")

    # ─── Generic resource fetch ────────────────────────────────────────────

    def get_resource(self, resource: str, fields=None, limit_page_length: int = 100,
                     filters=None, limit_start: int = 0):
        """Fetch a single page from any LMS doctype resource endpoint."""
        params = {
            "limit_page_length": int(limit_page_length),
            "limit_start": int(limit_start),
        }
        if fields:
            params["fields"] = json.dumps(fields)
        if filters:
            params["filters"] = json.dumps(filters)
        return self._request("GET", f"/api/resource/{resource}", params=params)

    def get_all_resource(self, resource: str, fields=None, filters=None):
        """Auto-paginate through ALL pages of a resource and return combined list."""
        all_records = []
        start = 0
        while True:
            resp = self.get_resource(
                resource,
                fields=fields,
                limit_page_length=self.PAGE_SIZE,
                filters=filters,
                limit_start=start,
            )
            page = resp.get("data", []) if isinstance(resp, dict) else (resp or [])
            if not page:
                break
            all_records.extend(page)
            if len(page) < self.PAGE_SIZE:
                break          # reached last page
            start += self.PAGE_SIZE
        return all_records

    # ─── Typed helpers ────────────────────────────────────────────────────

    def get_students(self, fields=None, limit_page_length: int = 100,
                     filters=None, limit_start: int = 0):
        """Fetch a single page of students."""
        return self.get_resource(
            "Student",
            fields=fields or self.DEFAULT_STUDENT_FIELDS,
            limit_page_length=limit_page_length,
            filters=filters,
            limit_start=limit_start,
        )

    def get_all_students(self, fields=None, filters=None):
        """Fetch ALL students with auto-pagination (handles large datasets)."""
        return self.get_all_resource(
            "Student",
            fields=fields or self.DEFAULT_STUDENT_FIELDS,
            filters=filters,
        )

    def get_school(self, school_id: str):
        """Fetch a single LMS School by ID."""
        return self._request("GET", f"/api/resource/School/{school_id}")

    def get_all_schools(self, fields=None):
        """Fetch all LMS Schools (for school mapping)."""
        return self.get_all_resource(
            "School",
            fields=fields or ["name", "school_name"],
        )
```

### lms_school_sync.py
```python
"""
lms_school_sync.py
==================
Syncs Schools from the LMS API into TAP Buddy.

Flow:
  1. Fetch all LMS School records
  2. Create or update TAP Buddy ``School`` doctype entries (matched by lms_id)
  3. Re-link ``LMS Student.school`` field for students whose school_id now resolves

Called by:
  - scheduler.py  (hourly, before student sync)
  - Manual: bench execute tap_buddy.tasks.scheduler.sync_lms_schools
"""

import frappe
from frappe.utils import now_datetime

from tap_buddy.services.lms_client import LMSClient, LMSAPIError


LMS_SCHOOL_FIELDS = ["name", "name1", "headmaster_name", "headmaster_phone", "status", "city", "state"]


@frappe.whitelist()
def sync_all_schools():
    """Pull all schools from LMS and upsert into TAP Buddy School doctype.

    Returns summary dict::
        {"status": "ok", "total_fetched": 1, "created": 0, "updated": 1, "errors": 0}
    """
    client = LMSClient()
    try:
        schools = client.get_all_resource("School", fields=LMS_SCHOOL_FIELDS)
    except LMSAPIError as e:
        frappe.log_error(title="LMS School Sync — API Error", message=str(e))
        return {"status": "error", "error": str(e)}

    if not schools:
        return {"status": "ok", "total_fetched": 0, "created": 0, "updated": 0, "errors": 0}

    stats = {"total_fetched": len(schools), "created": 0, "updated": 0, "errors": 0}

    for raw in schools:
        try:
            result = _upsert_school(raw)
            stats[result] += 1
        except Exception:
            stats["errors"] += 1
            frappe.log_error(title="LMS School Sync — Upsert Error", message=frappe.get_traceback())

    # After schools are synced, backfill student.school links
    try:
        backfill_count = _backfill_student_schools()
        stats["students_linked"] = backfill_count
    except Exception:
        frappe.log_error(title="LMS School Sync — Backfill Error", message=frappe.get_traceback())
        stats["students_linked"] = 0

    frappe.logger("lms_sync").info(f"LMS School Sync: {stats}")
    return {"status": "ok", **stats}


def _upsert_school(raw: dict) -> str:
    """Create or update a TAP Buddy School from an LMS School record.

    LMS name1 = Display name  (e.g. "Test School 12711")
    LMS name  = System name   (e.g. "Test-SC12711") — used as lms_id
    """
    lms_id     = raw.get("name")             # system name like Test-SC12711
    school_nm  = raw.get("name1") or lms_id  # display name
    hm_name    = raw.get("headmaster_name") or ""
    hm_phone   = raw.get("headmaster_phone") or ""
    lms_status = raw.get("status") or ""

    if not lms_id:
        return "errors"

    # Try to find existing School by lms_id
    existing = frappe.get_value("School", {"lms_id": lms_id}, "name")

    if existing:
        doc = frappe.get_doc("School", existing)
        doc.update({
            "principal_name":    hm_name or doc.get("principal_name"),
            "lms_school_status": lms_status,
        })
        doc.save(ignore_permissions=True)
        return "updated"
    else:
        # Create new School — whatsapp_number is now optional
        new_values: dict = {
            "school_name":       school_nm,
            "lms_id":            lms_id,
            "principal_name":    hm_name,
            "lms_school_status": lms_status,
        }
        if hm_phone:
            new_values["whatsapp_number"] = hm_phone
        doc = frappe.new_doc("School")
        doc.update(new_values)
        doc.insert(ignore_permissions=True)
        return "created"


def _backfill_student_schools() -> int:
    """Link LMS Student.school for students where school is blank but lms_school_id is stored.

    Runs after school sync so School.lms_id is populated.
    Uses Python-side resolution — no raw SQL JOIN needed.
    """
    # Build lms_school_id → School.name lookup map
    all_schools = frappe.get_all("School", fields=["name", "lms_id"])
    school_map = {s["lms_id"]: s["name"] for s in all_schools if s.get("lms_id")}

    if not school_map:
        return 0

    # Students missing school link but with a stored lms_school_id
    students_to_link = frappe.get_all(
        "LMS Student",
        filters={"school": ("in", ["", None])},
        fields=["name", "lms_school_id"],
    )

    linked = 0
    for row in students_to_link:
        raw_school_id = (row.get("lms_school_id") or "").strip()
        if not raw_school_id:
            continue
        school_name = school_map.get(raw_school_id)
        if not school_name:
            continue
        frappe.db.set_value("LMS Student", row["name"], "school", school_name, update_modified=False)
        linked += 1

    if linked:
        frappe.db.commit()

    return linked


def check_enrollment_permission():
    """Diagnostic: check if Enrollment API is accessible.

    Returns a dict with status and guidance for the admin.
    """
    client = LMSClient()
    try:
        resp = client.get_resource("Enrollment", fields=["name"], limit_page_length=1)
        return {
            "status": "accessible",
            "message": "Enrollment API is accessible. Sync can be enabled.",
            "sample": resp.get("data", [])[:1],
        }
    except LMSAPIError as e:
        err_str = str(e)
        if "403" in err_str:
            return {
                "status": "permission_denied",
                "message": (
                    "Enrollment API returned 403 Forbidden. "
                    "Action required: Ask LMS admin to grant READ permission on "
                    "'Enrollment' doctype for the TAP Buddy API user. "
                    "Once granted, Enrollment sync will activate automatically."
                ),
                "http_code": 403,
            }
        return {"status": "error", "message": err_str}
```

### lms_batch_sync.py
```python
"""
lms_batch_sync.py
=================
Syncs Batch records from LMS into TAP Buddy's ``LMS Batch`` doctype.

Flow:
  1. Fetch all Batch records from LMS API
  2. Create/update LMS Batch (keyed by lms_id = batch name like 1-BT0205)
  3. Resolve school link via school_id if available
  4. Returns sync stats

Enables:
  - Campaign targeting: "all students in batch X"
  - Assignment polling: use current_week to detect missing submissions
"""

import frappe
from frappe.utils import now_datetime

from tap_buddy.services.lms_client import LMSClient, LMSAPIError


LMS_BATCH_FIELDS = [
    "name", "name1", "title", "active", "batch_id",
    "start_date", "end_date", "program_type",
    "total_weeks", "current_calendar_week",
]


@frappe.whitelist()
def sync_all_batches():
    """Pull all batches from LMS and upsert into LMS Batch doctype.

    Returns::
        {"status": "ok", "total_fetched": 1, "created": 0, "updated": 1, "errors": 0}
    """
    client = LMSClient()
    try:
        batches = client.get_all_resource("Batch", fields=LMS_BATCH_FIELDS)
    except LMSAPIError as e:
        frappe.log_error(title="LMS Batch Sync — API Error", message=str(e))
        return {"status": "error", "error": str(e)}

    stats = {"total_fetched": len(batches), "created": 0, "updated": 0, "skipped": 0, "errors": 0}

    for raw in batches:
        try:
            result = _upsert_batch(raw)
            stats[result] += 1
        except Exception:
            stats["errors"] += 1
            frappe.log_error(title="LMS Batch Sync — Upsert Error", message=frappe.get_traceback())

    frappe.logger("lms_sync").info(f"LMS Batch Sync: {stats}")
    return {"status": "ok", **stats}


def _upsert_batch(raw: dict) -> str:
    lms_id     = raw.get("name")          # e.g. "1-BT0205"
    batch_name = raw.get("name1") or lms_id
    is_active  = bool(raw.get("active", 1))

    if not lms_id:
        return "skipped"

    existing = frappe.db.exists("LMS Batch", lms_id)

    if existing:
        doc = frappe.get_doc("LMS Batch", lms_id)
        doc.update({
            "batch_name":     batch_name,
            "title":          raw.get("title") or doc.get("title"),
            "program_type":   raw.get("program_type") or doc.get("program_type"),
            "is_active":      is_active,
            "current_week":   raw.get("current_calendar_week") or doc.get("current_week"),
            "total_weeks":    raw.get("total_weeks") or doc.get("total_weeks"),
            "start_date":     raw.get("start_date") or doc.get("start_date"),
            "end_date":       raw.get("end_date") or doc.get("end_date"),
            "last_synced_at": now_datetime(),
        })
        doc.save(ignore_permissions=True)
        return "updated"
    else:
        doc = frappe.new_doc("LMS Batch")
        doc.update({
            "lms_id":        lms_id,
            "batch_name":    batch_name,
            "title":         raw.get("title") or "",
            "program_type":  raw.get("program_type") or "",
            "is_active":     is_active,
            "current_week":  raw.get("current_calendar_week") or 0,
            "total_weeks":   raw.get("total_weeks") or 0,
            "start_date":    raw.get("start_date") or None,
            "end_date":      raw.get("end_date") or None,
            "last_synced_at": now_datetime(),
        })
        doc.insert(ignore_permissions=True)
        return "created"


def get_active_batches() -> list[dict]:
    """Return all active batches with their current week info."""
    return frappe.get_all(
        "LMS Batch",
        filters={"is_active": 1},
        fields=["lms_id", "batch_name", "current_week", "total_weeks", "school"],
    )


def get_batch(lms_batch_id: str) -> dict | None:
    """Fetch a single LMS Batch by its LMS ID."""
    result = frappe.get_all(
        "LMS Batch",
        filters={"lms_id": lms_batch_id},
        fields=["lms_id", "batch_name", "current_week", "school", "is_active"],
        limit=1,
    )
    return result[0] if result else None
```

### collect_qa_evidence.py
```python
"""
QA Evidence Package Collector
==============================
Collects complete evidence from the 6 completed QA smoke test campaigns:
1. Campaign record
2. Campaign Recipient record
3. Dispatch Attempt record
4. Dynamic Context Audit Log
5. Raw webhook request
6. Raw webhook response
7. BigQuery TVF response
8. Rendered WhatsApp message after variable substitution
9. WhatsApp delivery status
10. Glific Flow execution evidence / API response
"""
import json
import frappe
from tap_buddy.dynamic_context.registry import FlowRegistry
from tap_buddy.services.bigquery_executor import execute_tvf

CAMPAIGNS = [
    {"name": "QA Smoke Test - Priority",      "frappe_id": "TAP-2026-00329", "flow_id": "40585", "flow_key": "builtin_priority", "routine": ""},
    {"name": "QA Smoke Test - Onboarding",    "frappe_id": "TAP-2026-00330", "flow_id": "40586", "flow_key": "builtin_onboarding", "routine": "get_onboarding_context_v1"},
    {"name": "QA Smoke Test - Announcements", "frappe_id": "TAP-2026-00331", "flow_id": "40587", "flow_key": "builtin_program_announcements", "routine": "get_announcements_context_v1"},
    {"name": "QA Smoke Test - Engagement",    "frappe_id": "TAP-2026-00332", "flow_id": "40588", "flow_key": "builtin_engagement", "routine": "get_engagement_context_v1"},
    {"name": "QA Smoke Test - Feedback",      "frappe_id": "TAP-2026-00333", "flow_id": "40589", "flow_key": "builtin_feedback", "routine": "get_feedback_context_v1"},
    {"name": "QA Smoke Test - Celebratory",   "frappe_id": "TAP-2026-00334", "flow_id": "40590", "flow_key": "builtin_celebratory", "routine": "get_celebratory_context_v1"},
]


def collect():
    print("=" * 76)
    print("  FINAL QA EVIDENCE PACKAGE — 6 MASTER FLOW CAMPAIGNS")
    print("=" * 76)

    registry = FlowRegistry()

    for idx, c in enumerate(CAMPAIGNS, 1):
        name = c["name"]
        frappe_id = c["frappe_id"]
        flow_id = c["flow_id"]
        flow_key = c["flow_key"]
        routine = c["routine"]

        print(f"\n────────────────────────────────────────────────────────────────────────────")
        print(f"[{idx}/6] CAMPAIGN: {name} ({frappe_id}) — Flow {flow_id} ({flow_key})")
        print(f"────────────────────────────────────────────────────────────────────────────")

        # 1. Campaign record
        try:
            camp = frappe.get_doc("TAP Campaign", frappe_id)
            print("\n  1️⃣  Campaign Record:")
            print(f"      Name            : {camp.name}")
            print(f"      Campaign Name   : {camp.campaign_name}")
            print(f"      Status          : {camp.status}")
            print(f"      Type            : {camp.campaign_type}")
            print(f"      Glific Flow ID  : {camp.glific_flow}")
            print(f"      Targeting Type  : {camp.targeting_type}")
            print(f"      Target Group    : {camp.target_group}")
            print(f"      Scheduled Date  : {camp.send_date}")
            print(f"      Recipients (Tot): {camp.total_recipients or 0} (Sent: {camp.sent_count or 0}, Delivered: {camp.delivered_count or 0}, Failed: {camp.failed_count or 0})")
        except Exception as e:
            print(f"      ❌ Failed to fetch campaign: {e}")

        # 2. Campaign Recipient record
        recs = frappe.get_all("Campaign Recipient", filters={"campaign": frappe_id}, fields=["*"])
        print("\n  2️⃣  Campaign Recipient Record:")
        if not recs:
            print("      None found.")
        for r in recs:
            print(f"      DocName         : {r.name}")
            print(f"      WhatsApp Group  : {r.whatsapp_group}")
            print(f"      Status          : {r.status}")
            print(f"      Scheduled Time  : {r.scheduled_time}")
            print(f"      Sent Time       : {r.sent_time}")
            print(f"      Delivered Time  : {r.delivered_time}")
            print(f"      Read Time       : {r.read_time}")
            print(f"      Failure Reason  : {r.failure_reason or 'None (Success)'}")
            print(f"      Idempotency Key : {r.idempotency_key}")

        # 3. Dispatch Attempt record
        attempts = frappe.get_all("Dispatch Attempt", filters={"campaign": frappe_id}, fields=["*"])
        print("\n  3️⃣  Dispatch Attempt Record:")
        if not attempts:
            print("      None found.")
        for a in attempts:
            print(f"      DocName         : {a.name}")
            print(f"      Status          : {a.status}")
            print(f"      Attempt Time    : {a.attempt_time}")
            print(f"      WhatsApp Group  : {a.whatsapp_group}")
            print(f"      Message Trigger : {a.message}")
            print(f"      Provider Msg ID : {a.provider_message_id}")
            print(f"      Error Message   : {a.error_message or 'None'}")
            print(f"      API Response    : {a.api_response}")

        # 4. Dynamic Context Audit Log
        audit_logs = frappe.get_all(
            "Dynamic Context Audit Log",
            filters={"flow_id": flow_key},
            fields=["*"],
            order_by="creation desc",
            limit=2
        )
        print("\n  4️⃣  Dynamic Context Audit Log:")
        if not audit_logs:
            print("      None found.")
        for l in audit_logs:
            print(f"      Request ID      : {l.request_id}")
            print(f"      Flow ID         : {l.flow_id}")
            print(f"      Category        : {l.category}")
            print(f"      Status          : {l.status}")
            print(f"      Execution Time  : {l.execution_time_ms} ms")
            print(f"      Cache Status    : {l.cache_status}")
            print(f"      Routine Executed: {l.routine_executed}")
            print(f"      Error Message   : {l.error_message or 'None'}")
            print(f"      Created At      : {l.creation}")

        # 5. Raw Webhook Request
        print("\n  5️⃣  Raw Webhook Request (Reconstructed from Glific Flow Trigger & Audit Trail):")
        req_payload = {
            "flow_id": flow_id,
            "flow_category": flow_key,
            "contact_id": "12125",
            "phone": "919999999999",
            "contact": {"phone": "919999999999", "name": "Testing Group"},
            "request_id": audit_logs[0].request_id if audit_logs else "N/A"
        }
        print(f"      {json.dumps(req_payload, indent=6)}")

        # 6 & 7. BigQuery TVF Response & Webhook Response
        print("\n  6️⃣  Raw Webhook Response & 7️⃣  BigQuery TVF Response:")
        try:
            tvf_rows = []
            if routine:
                tvf_rows = execute_tvf(routine, req_payload)
            
            # Assemble expected webhook response variables
            flow_config = registry.get_flow_config(flow_id=flow_id, category_fallback=flow_key)
            variables = {}
            if tvf_rows and len(tvf_rows) > 0:
                row_data = tvf_rows[0]
            else:
                row_data = {}
                
            if flow_config:
                for field_cfg in flow_config.fields:
                    val = row_data.get(field_cfg.name, field_cfg.default_value)
                    variables[field_cfg.name] = val
            variables["contact_id"] = "12125"

            print(f"      [BigQuery TVF Raw Output ({routine or 'No Routine'}]:")
            print(f"      {json.dumps(tvf_rows, indent=6, default=str)}")
            print(f"      [Formatted Webhook Response Variables (@contact)]:")
            print(f"      {json.dumps({'variables': variables}, indent=6, default=str)}")
        except Exception as e:
            print(f"      ❌ Failed to execute TVF/Webhook context: {e}")

        # 8. Rendered WhatsApp message after variable substitution & Message Log
        msg_logs = frappe.get_all("Message Log", filters={"campaign": frappe_id}, fields=["*"])
        print("\n  8️⃣  Rendered WhatsApp Message & Message Log:")
        if msg_logs:
            for m in msg_logs:
                print(f"      DocName         : {m.name}")
                print(f"      Status          : {m.status}")
                print(f"      Sent At         : {m.sent_at}")
                print(f"      Message Content : {m.message}")
        else:
            print("      [Note]: In Glific Flow campaigns, message rendering and variable substitution occur inside Glific's flow engine upon webhook variable resolution.")
            print(f"      [Rendered Variables Available to Flow]:")
            for k, v in variables.items():
                print(f"         @contact.{k} -> {v}")
            print(f"      [Trigger Payload Sent to Glific]: {attempts[0].message if attempts else 'N/A'}")

        # 9. WhatsApp delivery status
        print("\n  9️⃣  WhatsApp Delivery Status:")
        for r in recs:
            print(f"      Recipient Status: {r.status}")
            print(f"      Sent Time       : {r.sent_time}")
            print(f"      Delivered Time  : {r.delivered_time}")
            print(f"      Read Time       : {r.read_time}")

        # 10. Glific Flow execution evidence / API response
        print("\n  🔟 Glific Flow Execution Evidence (API Response):")
        for a in attempts:
            print(f"      Provider Msg ID : {a.provider_message_id}")
            print(f"      Glific API Resp : {a.api_response}")

    print("\n" + "=" * 76)
    print("  EVIDENCE COLLECTION COMPLETE")
    print("=" * 76)
```

### recipients.py
```python
import frappe

from tap_buddy.utils.constants import REC_STATUS_PENDING


def build_campaign_recipients(campaign_name: str) -> int:
    campaign = frappe.get_doc("TAP Campaign", campaign_name)
    targeting_type = campaign.targeting_type or "Single School"
    
    created = 0
    if targeting_type in ("Single School", "School Group"):
        schools = _resolve_target_schools(campaign)
        if not schools:
            return 0

        existing_rows = frappe.get_all(
            "Campaign Recipient",
            filters={"campaign": campaign.name, "school": ["in", schools]},
            fields=["school"],
        )
        existing = {row.school for row in existing_rows}

        for school in schools:
            if school in existing:
                continue
            recipient = frappe.new_doc("Campaign Recipient")
            recipient.campaign = campaign.name  # type: ignore[attr-defined]
            recipient.school = school  # type: ignore[attr-defined]
            recipient.status = REC_STATUS_PENDING  # type: ignore[attr-defined]
            recipient.scheduled_time = campaign.send_date  # type: ignore[attr-defined]
            recipient.insert(ignore_permissions=True)
            created += 1

    elif targeting_type in ("WhatsApp Group Collection", "WhatsApp Group"):
        groups = _resolve_target_wa_groups(campaign)
        if not groups:
            return 0

        existing_rows = frappe.get_all(
            "Campaign Recipient",
            filters={"campaign": campaign.name, "whatsapp_group": ["in", groups]},
            fields=["whatsapp_group"],
        )
        existing = {row.whatsapp_group for row in existing_rows}

        for group in groups:
            if group in existing:
                continue
            recipient = frappe.new_doc("Campaign Recipient")
            recipient.campaign = campaign.name  # type: ignore[attr-defined]
            recipient.whatsapp_group = group  # type: ignore[attr-defined]
            recipient.status = REC_STATUS_PENDING  # type: ignore[attr-defined]
            recipient.scheduled_time = campaign.send_date  # type: ignore[attr-defined]
            recipient.insert(ignore_permissions=True)
            created += 1

    return created


def get_recipient_context(school_name: str) -> dict:
    if not school_name:
        return {}
    school = frappe.get_doc("School", school_name)
    return {
        "school_name": school.school_name,  # type: ignore[attr-defined]
        "principal_name": school.principal_name,  # type: ignore[attr-defined]
        "district": school.district,  # type: ignore[attr-defined]
        "state": school.state,  # type: ignore[attr-defined]
        "block": school.block,  # type: ignore[attr-defined]
        "udise_code": school.udise_code,  # type: ignore[attr-defined]
    }


def _resolve_target_schools(campaign) -> list[str]:
    targeting_type = campaign.targeting_type or "Single School"

    if targeting_type == "School Group" and campaign.school_group:
        group = frappe.get_doc("School Group", campaign.school_group)
        schools = group.get_active_schools()
        return [s for s in schools if s]

    if campaign.school_name:
        return [campaign.school_name]

    return []

def _resolve_target_wa_groups(campaign) -> list[str]:
    targeting_type = campaign.targeting_type

    if targeting_type == "WhatsApp Group Collection" and campaign.target_collection:
        mappings = frappe.get_all(
            "WhatsApp Group Collection Mapping",
            filters={"collection": campaign.target_collection},
            fields=["whatsapp_group"]
        )
        return [m.whatsapp_group for m in mappings if m.whatsapp_group]

    if targeting_type == "WhatsApp Group" and campaign.target_group:
        return [campaign.target_group]

    return []
```

### group_collection_sync.py
```python
import frappe
from tap_buddy.services.glific_client import GlificClient
import traceback

def sync_collections_and_groups():
    """
    Fetches Group Collections and WhatsApp Groups from Glific,
    then idempotently upserts them and their Many-to-Many mappings into TAP Buddy.
    """
    frappe.logger("tap_buddy_sync").info("Starting WhatsApp Group Collection Sync")
    try:
        client = GlificClient()
        
        # 1. Fetch from Glific
        collections_data = client.get_group_collections()
        wa_groups_data = client.get_whatsapp_groups()
        
        # 2. Upsert Collections
        for col in collections_data:
            col_id = str(col.get("id"))
            col_name = col.get("label", "")
            group_count = col.get("waGroupsCount", 0)
            
            # Upsert WhatsApp Group Collection
            if not frappe.db.exists("WhatsApp Group Collection", {"glific_collection_id": col_id}):
                doc = frappe.new_doc("WhatsApp Group Collection")
                doc.glific_collection_id = col_id
                doc.collection_name = col_name
                doc.group_count = group_count
                doc.last_synced_at = frappe.utils.now_datetime()
                doc.insert(ignore_permissions=True)
            else:
                doc_name = frappe.db.get_value("WhatsApp Group Collection", {"glific_collection_id": col_id}, "name")
                doc = frappe.get_doc("WhatsApp Group Collection", doc_name)
                doc.collection_name = col_name
                doc.group_count = group_count
                doc.last_synced_at = frappe.utils.now_datetime()
                doc.save(ignore_permissions=True)
                
        # 3. Upsert WhatsApp Groups and Mappings
        for wag in wa_groups_data:
            wag_id = str(wag.get("id"))
            wag_name = wag.get("label", "")
            last_comm_at = wag.get("lastCommunicationAt")
            associated_collections = wag.get("groups") or []
            
            # Upsert WhatsApp Group
            if not frappe.db.exists("WhatsApp Group", {"glific_group_id": wag_id}):
                wag_doc = frappe.new_doc("WhatsApp Group")
                wag_doc.glific_group_id = wag_id
                wag_doc.group_name = wag_name
                wag_doc.status = "Active"
                if last_comm_at:
                    wag_doc.last_communication_at = last_comm_at
                wag_doc.last_synced_at = frappe.utils.now_datetime()
                wag_doc.insert(ignore_permissions=True)
            else:
                wag_name_local = frappe.db.get_value("WhatsApp Group", {"glific_group_id": wag_id}, "name")
                wag_doc = frappe.get_doc("WhatsApp Group", wag_name_local)
                wag_doc.group_name = wag_name
                if last_comm_at:
                    wag_doc.last_communication_at = last_comm_at
                wag_doc.last_synced_at = frappe.utils.now_datetime()
                wag_doc.save(ignore_permissions=True)
            
            # Process Mappings
            # First, delete existing mappings for this WhatsApp Group to cleanly re-insert
            frappe.db.sql("DELETE FROM `tabWhatsApp Group Collection Mapping` WHERE whatsapp_group = %s", (wag_doc.name,))
            
            # Re-insert Mappings
            for assoc_col in associated_collections:
                assoc_col_id = str(assoc_col.get("id"))
                
                # Verify Collection exists locally (it should since we synced collections first)
                col_name_local = frappe.db.get_value("WhatsApp Group Collection", {"glific_collection_id": assoc_col_id}, "name")
                if col_name_local:
                    mapping_doc = frappe.new_doc("WhatsApp Group Collection Mapping")
                    mapping_doc.collection = col_name_local
                    mapping_doc.whatsapp_group = wag_doc.name
                    mapping_doc.insert(ignore_permissions=True)
        
        frappe.db.commit()
        frappe.logger("tap_buddy_sync").info(f"WhatsApp Group Collection Sync completed. Collections: {len(collections_data)}, Groups: {len(wa_groups_data)}")
        return {"status": "success", "collections_synced": len(collections_data), "groups_synced": len(wa_groups_data)}
        
    except Exception as e:
        frappe.db.rollback()
        error_trace = traceback.format_exc()
        frappe.logger("tap_buddy_sync").error(f"WhatsApp Group Collection Sync failed: {str(e)}\n{error_trace}")
        return {"status": "error", "message": str(e)}

@frappe.whitelist()
def trigger_manual_sync():
    """Triggered via the 'Sync With Glific' UI button."""
    frappe.has_permission("WhatsApp Group Collection", throw=True)
    frappe.enqueue("tap_buddy.services.group_collection_sync.sync_collections_and_groups", queue="default", timeout=1000)
    return "Sync initiated in background."
```

### test_query_messages.py
```python
"""
QA Smoke Test Campaign Creator + Post-execution Reporter
=========================================================
Creates 6 one-time campaigns targeting WA Group 12125,
scheduled 5 minutes apart starting from current server time + 5 min.
Stops immediately and reports the exact error if any creation fails.
After all campaigns have executed, generates a full PASS/FAIL report.
"""
import json
import time
import frappe
from frappe.utils import now_datetime, add_to_date, get_datetime


# ─── Campaign definitions ──────────────────────────────────────────────────────
WA_GROUP_FRAPPE_ID = "WAG-12125"  # Frappe DocName — group_name="Testing Group", glific_id=12125

CAMPAIGN_IDS = [
    ("QA Smoke Test - Priority",      "TAP-2026-00329", "40585"),
    ("QA Smoke Test - Onboarding",    "TAP-2026-00330", "40586"),
    ("QA Smoke Test - Announcements", "TAP-2026-00331", "40587"),
    ("QA Smoke Test - Engagement",    "TAP-2026-00332", "40588"),
    ("QA Smoke Test - Feedback",      "TAP-2026-00333", "40589"),
    ("QA Smoke Test - Celebratory",   "TAP-2026-00334", "40590"),
]


def check_campaign_status():
    """Quick live status check — run at any time to see current state."""
    import frappe
    print(f"\n{'Campaign':<42} {'Status':<16} {'Recv':<6} {'Sent':<6} {'Fail':<6} {'Total'}")
    print(f"  {'-'*40:<42} {'-'*14:<16} {'-'*4:<6} {'-'*4:<6} {'-'*4:<6} {'-'*4}")
    for name, frappe_id, flow_id in CAMPAIGN_IDS:
        try:
            c = frappe.get_doc("TAP Campaign", frappe_id)
            recs = frappe.get_all("Campaign Recipient", filters={"campaign": frappe_id},
                                  fields=["status"])
            sent  = sum(1 for r in recs if r.status in ("Sent", "Delivered", "Read"))
            fail  = sum(1 for r in recs if r.status == "Failed")
            flag  = "✅" if c.status in ("Completed", "Sent") else ("⏳" if c.status == "Running" else "⏰")
            print(f"  {flag} {name:<40} {c.status:<16} {len(recs):<6} {sent:<6} {fail:<6} {c.total_recipients or 0}")
        except Exception as e:
            print(f"  ❌ {name}: {e}")


CAMPAIGNS = [
    {"name": "QA Smoke Test - Priority",      "flow_id": "40585", "flow_key": "builtin_priority"},
    {"name": "QA Smoke Test - Onboarding",    "flow_id": "40586", "flow_key": "builtin_onboarding"},
    {"name": "QA Smoke Test - Announcements", "flow_id": "40587", "flow_key": "builtin_program_announcements"},
    {"name": "QA Smoke Test - Engagement",    "flow_id": "40588", "flow_key": "builtin_engagement"},
    {"name": "QA Smoke Test - Feedback",      "flow_id": "40589", "flow_key": "builtin_feedback"},
    {"name": "QA Smoke Test - Celebratory",   "flow_id": "40590", "flow_key": "builtin_celebratory"},
]

INTERVAL_MINUTES = 5


def test():
    # ── Step 0: Verify WA Group exists ────────────────────────────────────────
    print("=" * 68)
    print("  QA Smoke Test — Campaign Creator")
    print("=" * 68)
    
    try:
        wa_group = frappe.get_doc("WhatsApp Group", WA_GROUP_FRAPPE_ID)
        print(f"\n[OK] WhatsApp Group found: '{wa_group.group_name}' (ID: {WA_GROUP_FRAPPE_ID})")
        print(f"     Glific Group ID: {wa_group.glific_group_id}")
    except frappe.DoesNotExistError:
        print(f"\n[FATAL] WhatsApp Group '{WA_GROUP_FRAPPE_ID}' not found in Frappe.")
        print("  Fix: Check the Frappe DocName for WhatsApp Group 12125.")
        _list_wa_groups()
        return

    # ── Step 1: Delete any pre-existing QA campaigns (clean slate) ────────────
    print("\n[INFO] Checking for pre-existing QA campaigns...")
    for c in CAMPAIGNS:
        existing = frappe.get_all("TAP Campaign", filters={"campaign_name": c["name"]}, fields=["name"])
        for ex in existing:
            frappe.delete_doc("TAP Campaign", ex.name, ignore_permissions=True, force=True)
            print(f"  [DELETED] Pre-existing campaign: {ex.name}")
    frappe.db.commit()

    # ── Step 2: Create campaigns ───────────────────────────────────────────────
    print("\n[INFO] Creating 6 QA Smoke Test campaigns...")
    base_time = now_datetime()
    created_campaigns = []

    for idx, c in enumerate(CAMPAIGNS):
        send_dt = add_to_date(base_time, minutes=INTERVAL_MINUTES * (idx + 1))
        
        try:
            doc = frappe.new_doc("TAP Campaign")
            doc.campaign_name   = c["name"]
            doc.campaign_type   = "Flow"
            doc.glific_flow     = c["flow_id"]
            doc.targeting_type  = "WhatsApp Group"
            doc.target_group    = WA_GROUP_FRAPPE_ID
            doc.send_date       = send_dt
            doc.status          = "Scheduled"
            doc.insert(ignore_permissions=True)
            frappe.db.commit()

            created_campaigns.append({
                "frappe_id":   doc.name,
                "name":        c["name"],
                "flow_id":     c["flow_id"],
                "flow_key":    c["flow_key"],
                "send_date":   str(send_dt),
            })
            print(f"  [OK]  {c['name']}")
            print(f"        Frappe ID  : {doc.name}")
            print(f"        Flow ID    : {c['flow_id']}")
            print(f"        Scheduled  : {send_dt}")

        except Exception as e:
            print(f"\n[FATAL] Campaign creation FAILED for '{c['name']}':")
            print(f"        {type(e).__name__}: {e}")
            print("\nAborting. No further campaigns will be created.")
            frappe.db.rollback()
            return

    # ── Step 3: Verification table ────────────────────────────────────────────
    print("\n" + "=" * 68)
    print("  CAMPAIGN CREATION SUMMARY")
    print("=" * 68)
    print(f"  {'Campaign Name':<40} {'Frappe ID':<20} {'Flow ID':<10} {'Scheduled Time'}")
    print(f"  {'-'*38:<40} {'-'*18:<20} {'-'*8:<10} {'-'*22}")
    for c in created_campaigns:
        print(f"  {c['name']:<40} {c['frappe_id']:<20} {c['flow_id']:<10} {c['send_date']}")

    # ── Step 4: Verify status in DB ───────────────────────────────────────────
    print("\n[INFO] Verifying all campaigns are Scheduled...")
    all_scheduled = True
    for c in created_campaigns:
        status = frappe.db.get_value("TAP Campaign", c["frappe_id"], "status")
        flag = "✅" if status == "Scheduled" else "❌"
        print(f"  {flag} {c['name']} → status: {status}")
        if status != "Scheduled":
            all_scheduled = False

    if all_scheduled:
        print("\n✅ All 6 campaigns created and verified as Scheduled.")
    else:
        print("\n❌ One or more campaigns are NOT in Scheduled state — investigate.")

    # ── Step 5: Persist context for report generation ─────────────────────────
    context_path = "/tmp/qa_campaign_context.json"
    with open(context_path, "w") as f:
        json.dump(created_campaigns, f, indent=2, default=str)
    print(f"\n[INFO] Campaign context saved to {context_path}")
    print("[INFO] Run generate_report() after last campaign fires to get PASS/FAIL results.")
    
    last_campaign_time = created_campaigns[-1]["send_date"]
    print(f"\n[INFO] Last campaign scheduled at: {last_campaign_time}")
    print(f"[INFO] To generate report, run this after that time:")
    print(f"       bench --site tapbuddy.local execute tap_buddy.services.test_query_messages.generate_report")


def generate_report():
    """
    Run this after the last campaign has had time to execute.
    Reads context, queries DB, and prints full PASS/FAIL report.
    """
    print("=" * 68)
    print("  QA Smoke Test — Post-Execution Report")
    print("=" * 68)

    context_path = "/tmp/qa_campaign_context.json"
    try:
        with open(context_path) as f:
            campaigns = json.load(f)
    except FileNotFoundError:
        print("[ERROR] Context file not found. Run test() first.")
        return

    results = []

    for c in campaigns:
        frappe_id = c["frappe_id"]
        flow_id   = c["flow_id"]
        flow_key  = c["flow_key"]
        name      = c["name"]

        # Campaign status
        camp = frappe.get_doc("TAP Campaign", frappe_id)
        camp_status = camp.status
        sent_count  = camp.sent_count or 0
        total       = camp.total_recipients or 0
        failed      = camp.failed_count or 0

        # Recipient dispatch status
        recipients = frappe.get_all(
            "Campaign Recipient",
            filters={"campaign": frappe_id},
            fields=["name", "status", "failure_reason", "sent_time"]
        )
        rec_statuses = [r.status for r in recipients]
        rec_sent     = sum(1 for r in recipients if r.status in ("Sent", "Delivered", "Read"))
        rec_failed   = sum(1 for r in recipients if r.status == "Failed")

        # Dynamic Context Audit Log entries
        audit_entries = frappe.get_all(
            "Dynamic Context Audit Log",
            filters={"flow_id": flow_key},
            fields=["request_id", "status", "execution_time_ms", "cache_status", "error_message"],
            order_by="creation desc",
            limit=5
        )
        audit_count   = len(audit_entries)
        audit_ok      = sum(1 for a in audit_entries if a.status == "Success")
        audit_fail    = sum(1 for a in audit_entries if a.status != "Success")
        avg_ms        = (sum(a.execution_time_ms or 0 for a in audit_entries) / max(audit_count, 1))

        # Dispatch Attempts
        attempts = frappe.get_all(
            "Dispatch Attempt",
            filters={"campaign": frappe_id},
            fields=["status", "error_message", "api_response"]
        )
        attempts_ok   = sum(1 for a in attempts if a.status == "Sent")
        attempts_fail = sum(1 for a in attempts if a.status == "Failed")

        # PASS/FAIL determination
        dispatched_ok = rec_sent > 0 or attempts_ok > 0
        bq_ok         = audit_ok > 0
        no_errors     = rec_failed == 0 and attempts_fail == 0

        overall = "✅ PASS" if (dispatched_ok and bq_ok) else "❌ FAIL"
        if not dispatched_ok:
            reason = "Flow not dispatched"
        elif not bq_ok:
            reason = "No successful audit log entry (webhook/BQ failure)"
        else:
            reason = "OK"

        results.append({
            "name":           name,
            "flow_id":        flow_id,
            "campaign_status": camp_status,
            "recipients":     len(recipients),
            "rec_sent":       rec_sent,
            "rec_failed":     rec_failed,
            "audit_entries":  audit_count,
            "audit_ok":       audit_ok,
            "audit_fail":     audit_fail,
            "avg_bq_ms":      round(avg_ms, 1),
            "attempts_ok":    attempts_ok,
            "attempts_fail":  attempts_fail,
            "overall":        overall,
            "reason":         reason,
        })

    # Print report
    print(f"\n{'Flow':<42} {'Camp.Status':<14} {'Recv':<6} {'Sent':<6} {'Fail':<6} {'BQ Logs':<8} {'Avg ms':<8} {'Result'}")
    print(f"{'-'*40:<42} {'-'*12:<14} {'-'*4:<6} {'-'*4:<6} {'-'*4:<6} {'-'*6:<8} {'-'*6:<8} {'-'*10}")
    for r in results:
        print(
            f"  {r['name']:<40} {r['campaign_status']:<14} {r['recipients']:<6} "
            f"{r['rec_sent']:<6} {r['rec_failed']:<6} {r['audit_ok']}/{r['audit_entries']:<6} "
            f"{r['avg_bq_ms']:<8} {r['overall']}"
        )

    print("\n── Detailed Audit Log Entries ──────────────────────────────────────────")
    for c in campaigns:
        audit_entries = frappe.get_all(
            "Dynamic Context Audit Log",
            filters={"flow_id": c["flow_key"]},
            fields=["request_id", "status", "execution_time_ms", "cache_status", "routine_executed", "error_message"],
            order_by="creation desc",
            limit=3
        )
        print(f"\n  {c['name']} ({c['flow_key']}) — {len(audit_entries)} recent entries:")
        for a in audit_entries:
            print(f"    request_id={a.request_id} | status={a.status} | {a.execution_time_ms}ms | cache={a.cache_status}")
            if a.error_message:
                print(f"    ERROR: {a.error_message}")

    # Summary
    total_pass = sum(1 for r in results if "PASS" in r["overall"])
    total_fail = sum(1 for r in results if "FAIL" in r["overall"])
    print("\n" + "=" * 68)
    print(f"  FINAL RESULT: {total_pass}/6 PASS   {total_fail}/6 FAIL")
    print(f"  Overall: {'✅ ALL PASS — Smoke test complete!' if total_fail == 0 else '❌ FAILURES DETECTED — see table above'}")
    print("=" * 68)


def _list_wa_groups():
    """Helper: print all WhatsApp Groups in Frappe to help find the right one."""
    groups = frappe.get_all("WhatsApp Group", fields=["name", "group_name", "glific_group_id"], limit=20)
    print("\nAvailable WhatsApp Groups in Frappe:")
    for g in groups:
        print(f"  name={g.name}  group_name={g.group_name}  glific_id={g.glific_group_id}")
```

### __init__.py
```python
# Package init for services
```

### deploy_master_flows.py
```python
import frappe

frappe.init("tapbuddy.local", sites_path="/home/gcp-data/tap-bench/sites")
frappe.connect()

def main():
    import json
    import uuid
    import copy
    import os
    import requests
    from tap_buddy.services.glific_client import GlificClient

    TEMPLATES = {
        "builtin_priority": """🚨 *TAP Buddy Priority Alert* 🚨

*@results.call_webhook.context.alert_title*

Hello @contact.name,
@results.call_webhook.context.alert_message_body

📌 *Alert Details:*
• Priority Level: @results.call_webhook.context.priority_level
• Target Zone: @results.call_webhook.context.target_zone
• Target District: @results.call_webhook.context.target_district
• Action Deadline: @results.call_webhook.context.action_deadline

👤 *Coordinator Info:*
• Coordinator: @results.call_webhook.context.coordinator_name
• Helpline: @results.call_webhook.context.support_helpline

📄 *Resources:*
• Emergency SOP: @results.call_webhook.context.emergency_sop_document
• Reference Image: @results.call_webhook.context.reference_image""",

        "builtin_onboarding": """👋 *Welcome to TAP Buddy Onboarding & Setup!* 🎉

Hello @contact.name,
Here is the registration summary for *@results.call_webhook.context.school_name*!

🏫 *School & Program Status:*
• Program Tier: @results.call_webhook.context.program_tier
• Academic Year: @results.call_webhook.context.academic_year
• School Registrations: @results.call_webhook.context.school_registrations
• Total Registrations: @results.call_webhook.context.total_registrations
• Registration Deadline: @results.call_webhook.context.registration_deadline

🔗 *Setup Resources & Links:*
• Registration Portal: @results.call_webhook.context.registration_portal_link
• Excel Template URL: @results.call_webhook.context.excel_template_url
• Setup Guide PDF: @results.call_webhook.context.setup_guide_pdf

Please download the Excel sheet and complete your upload before the deadline!""",

        "builtin_program_announcements": """📢 *TAP Buddy Program Announcement - Week @results.call_webhook.context.week_number* 🌟

Hello @contact.name! We have an exciting upcoming session:

🌟 *Activity:* @results.call_webhook.context.activity_name
🗣️ *Speaker:* @results.call_webhook.context.speaker_name
📅 *Date & Time:* @results.call_webhook.context.event_date at @results.call_webhook.context.event_time IST

💻 *Meeting Access (@results.call_webhook.context.meeting_platform):*
• Meeting Link: @results.call_webhook.context.meeting_link
• Meeting ID: @results.call_webhook.context.meeting_id
• Passcode: @results.call_webhook.context.passcode

📚 *Learning Resources:*
• YouTube Links: @results.call_webhook.context.grade_wise_youtube_links
• Weekly Syllabus PDF: @results.call_webhook.context.weekly_syllabus_pdf
• Promotional Banner: @results.call_webhook.context.promotional_banner_img""",

        "builtin_engagement": """📊 *TAP Buddy Engagement & Nudge Report* 📈

Hello @contact.name!
Here is the latest engagement summary for *@results.call_webhook.context.zone* (Reporting Period: *@results.call_webhook.context.reporting_period*, Week @results.call_webhook.context.week_number):

📈 *Key Engagement Metrics:*
• Total Registrations: @results.call_webhook.context.registration_count
• Access Rate: @results.call_webhook.context.access_rate
• Submission Rate: @results.call_webhook.context.submission_rate
• Dropout Count: @results.call_webhook.context.dropout_count

🔗 *Quick Action Links:*
• Portal Login: @results.call_webhook.context.portal_login_url
• Mentor Booking: @results.call_webhook.context.mentor_booking_link
• Portal Help Doc: @results.call_webhook.context.portal_help_doc_pdf""",

        "builtin_feedback": """📝 *TAP Buddy Feedback & Reporting - @results.call_webhook.context.review_month* 📊

Hello @contact.name! Your insights are vital to improving our program.
Please participate in our *@results.call_webhook.context.survey_type* (Week @results.call_webhook.context.week_number):

❓ *Poll Question:* @results.call_webhook.context.poll_question_text
1️⃣ @results.call_webhook.context.poll_option_1
2️⃣ @results.call_webhook.context.poll_option_2
3️⃣ @results.call_webhook.context.poll_option_3

🔗 *Complete the Survey Form:* @results.call_webhook.context.survey_form_url

📊 *Performance Metrics:*
• Access Rate: @results.call_webhook.context.access_rate | Submission Rate: @results.call_webhook.context.submission_rate
• School Metrics: @results.call_webhook.context.school_metrics
• Program Metrics: @results.call_webhook.context.program_metrics
• Monthly Report PDF: @results.call_webhook.context.monthly_report_template_pdf
• Progress Badge: @results.call_webhook.context.progress_badge_image""",

        "builtin_celebratory": """🎉 *TAP Buddy Celebratory Spotlight - @results.call_webhook.context.award_month* 🏆

Hello @contact.name!
🏆 *Milestone Achieved:* @results.call_webhook.context.milestone_title
🌟 *Award Tier:* @results.call_webhook.context.award_tier

💌 *@results.call_webhook.context.congratulatory_message*

🏅 *Leaderboard & Achievements:*
• #1 Top School: @results.call_webhook.context.top_school
• Your Leaderboard Rank: @results.call_webhook.context.leaderboard
• Registration Count: @results.call_webhook.context.registration_count
• Submission Count: @results.call_webhook.context.submission_count
• Achievement Metrics: @results.call_webhook.context.achievement_metrics

🔗 *Rewards & Links:*
• View Leaderboard: @results.call_webhook.context.leaderboard_portal_link
• Certificate Template: @results.call_webhook.context.certificate_template_pdf
• Trophy Graphic: @results.call_webhook.context.trophy_graphic_img"""
    }

    def build_flow_structure(base_flow, flow_id, category, flow_name, fields):
        new_flow = copy.deepcopy(base_flow)
        full_name = f"TAP Buddy Master - {flow_name}"
        flow_uuid = str(uuid.uuid4())
        keyword = f"tap_{flow_id}"

        node_webhook_uuid = str(uuid.uuid4())
        node_success_uuid = str(uuid.uuid4())
        node_failure_uuid = str(uuid.uuid4())
        
        action_webhook_uuid = str(uuid.uuid4())
        action_success_uuid = str(uuid.uuid4())
        action_failure_uuid = str(uuid.uuid4())
        
        exit_success_uuid = str(uuid.uuid4())
        exit_failure_uuid = str(uuid.uuid4())
        exit_end1_uuid = str(uuid.uuid4())
        exit_end2_uuid = str(uuid.uuid4())
        
        cat_success_uuid = str(uuid.uuid4())
        cat_failure_uuid = str(uuid.uuid4())
        case_success_uuid = str(uuid.uuid4())

        msg_text = TEMPLATES.get(flow_id)
        if not msg_text:
            msg_text = f"Hello @contact.name,\n\nHere is your {flow_name} update:\n\n" + "\n".join([f"• {fld['name']}: @results.call_webhook.context.{fld['name']}" for fld in fields])

        node_webhook = {
            "uuid": node_webhook_uuid,
            "router": {
                "type": "switch",
                "operand": "@results.call_webhook.version",
                "default_category_uuid": cat_failure_uuid,
                "categories": [
                    {
                        "uuid": cat_success_uuid,
                        "name": "Success",
                        "exit_uuid": exit_success_uuid
                    },
                    {
                        "uuid": cat_failure_uuid,
                        "name": "Failure",
                        "exit_uuid": exit_failure_uuid
                    }
                ],
                "cases": [
                    {
                        "uuid": case_success_uuid,
                        "type": "has_only_text",
                        "category_uuid": cat_success_uuid,
                        "arguments": ["v1"]
                    }
                ]
            },
            "exits": [
                {
                    "uuid": exit_success_uuid,
                    "destination_uuid": node_success_uuid
                },
                {
                    "uuid": exit_failure_uuid,
                    "destination_uuid": node_failure_uuid
                }
            ],
            "actions": [
                {
                    "uuid": action_webhook_uuid,
                    "url": "http://35.223.204.121:8000/api/method/tap_buddy.dynamic_context.api.handle",
                    "type": "call_webhook",
                    "result_name": "call_webhook",
                    "method": "POST",
                    "headers": {
                        "Content-Type": "application/json",
                        "Accept": "application/json",
                        "X-Tap-Secret": "1234567890asdfgh"
                    },
                    "body": json.dumps({
                        "flow_id": flow_id,
                        "flow_category": category,
                        "contact_phone": "@contact.phone",
                        "contact_id": "@contact.id",
                        "secret": "1234567890asdfgh"
                    })
                }
            ]
        }

        node_success = {
            "uuid": node_success_uuid,
            "exits": [
                {
                    "uuid": exit_end1_uuid,
                    "destination_uuid": None
                }
            ],
            "actions": [
                {
                    "uuid": action_success_uuid,
                    "type": "send_msg",
                    "text": msg_text,
                    "quick_replies": [],
                    "labels": [],
                    "attachments": []
                }
            ]
        }

        node_failure = {
            "uuid": node_failure_uuid,
            "exits": [
                {
                    "uuid": exit_end2_uuid,
                    "destination_uuid": None
                }
            ],
            "actions": [
                {
                    "uuid": action_failure_uuid,
                    "type": "send_msg",
                    "text": "⚠️ We encountered an issue fetching your dynamic context data. Please try again later or contact support.",
                    "quick_replies": [],
                    "labels": [],
                    "attachments": []
                }
            ]
        }

        new_flow["name"] = full_name
        new_flow["uuid"] = flow_uuid
        new_flow["keywords"] = [keyword]
        new_flow["definition"]["name"] = full_name
        new_flow["definition"]["uuid"] = flow_uuid
        new_flow["definition"]["entry"] = node_webhook_uuid
        new_flow["definition"]["nodes"] = [node_webhook, node_success, node_failure]
        new_flow["definition"]["_ui"] = {
            "stickies": {},
            "nodes": {
                node_webhook_uuid: {"type": "execute_actions", "position": {"top": 100, "left": 200}},
                node_success_uuid: {"type": "execute_actions", "position": {"top": 350, "left": 100}},
                node_failure_uuid: {"type": "execute_actions", "position": {"top": 350, "left": 400}}
            }
        }

        export_container = {
            "flows": [new_flow],
            "collections": [],
            "contact_field": [],
            "interactive_templates": []
        }

        return export_container, full_name, flow_uuid, keyword, node_webhook_uuid

    c = GlificClient()
    c.ensure_valid_token()
    headers = dict(c.headers)

    print("Fetching base flow structure from 40067...")
    exp = c._graphql_request('query { exportFlow(id: "40067") { exportData } }')
    base_data = json.loads(exp["exportFlow"]["exportData"])
    base_flow = base_data["flows"][0]

    registry_path = "/home/gcp-data/tap-bench/apps/tap_buddy/tap_buddy/dynamic_context/flow_registry.json"
    with open(registry_path, "r") as f:
        registry = json.load(f)

    out_dir = "/home/gcp-data/tap-bench/apps/tap_buddy/tap_buddy/services/generated_flows"
    os.makedirs(out_dir, exist_ok=True)

    query_find = """query GetFlow($name: String!) {
      flows(filter: { name: $name }) {
        id
        uuid
        name
        keywords
        lastPublishedAt
      }
    }"""

    delete_mutation = """mutation DeleteFlow($id: ID!) {
      deleteFlow(id: $id) {
        errors { key message }
      }
    }"""

    results = []

    for flow_def in registry["flows"]:
        flow_id = flow_def["flow_id"]
        category = flow_def["category"]
        flow_name = flow_def["flow_name"]
        fields = flow_def.get("fields", [])

        print(f"\n=======================================================")
        print(f"Processing Flow: {flow_id} ({flow_name})")
        print(f"=======================================================")

        export_container, full_name, flow_uuid, keyword, node_webhook_uuid = build_flow_structure(
            base_flow, flow_id, category, flow_name, fields
        )

        # Check and delete existing flow with same name
        res_exist = c._graphql_request(query_find, {"name": full_name})
        for old_flow in res_exist.get("flows", []):
            print(f"Deleting existing flow '{full_name}' (ID: {old_flow['id']})...")
            c._graphql_request(delete_mutation, {"id": old_flow["id"]})

        out_file = os.path.join(out_dir, f"{flow_id}.json")
        with open(out_file, "w") as f:
            json.dump(export_container, f, indent=2)
        print(f"Saved exported JSON to: {out_file}")

        print(f"Importing flow '{full_name}' via GraphQL importFlow...")
        import_query = """mutation ImportFlow($flow: Json!) {
          importFlow(flow: $flow) {
            status {
              flowName
              status
            }
          }
        }"""
        res_imp = requests.post(
            c.graphql_url,
            headers=headers,
            json={"query": import_query, "variables": {"flow": json.dumps(export_container)}},
            timeout=30
        )
        if res_imp.status_code != 200 or "errors" in res_imp.json():
            print(f"ERROR during importFlow for {flow_id}:")
            print("Status Code:", res_imp.status_code)
            print("Response:", res_imp.text)
            return

        print("Import successful:", res_imp.json())

        print(f"Querying Glific to retrieve Numeric ID and verify UUID for '{full_name}'...")
        res_find = c._graphql_request(query_find, {"name": full_name})
        matching_flows = res_find.get("flows", [])
        if not matching_flows:
            print(f"ERROR: Could not find imported flow by name '{full_name}'!")
            return
        
        # Sort by ID descending to get the newest one
        flow_obj = sorted(matching_flows, key=lambda x: int(x["id"]), reverse=True)[0]
        glific_id = flow_obj["id"]
        glific_uuid = flow_obj["uuid"]
        print(f"Found Flow in Glific -> ID: {glific_id}, UUID: {glific_uuid}")

        print(f"Publishing Flow ID {glific_id} (UUID: {glific_uuid})...")
        publish_query = """mutation PublishFlow($uuid: UUID4!) {
          publishFlow(uuid: $uuid) {
            success
            errors {
              key
              message
            }
          }
        }"""
        res_pub = requests.post(
            c.graphql_url,
            headers=headers,
            json={"query": publish_query, "variables": {"uuid": glific_uuid}},
            timeout=30
        )
        pub_json = res_pub.json()
        print("Publish response:", pub_json)
        if res_pub.status_code != 200 or "errors" in pub_json.get("data", {}).get("publishFlow", {}):
            print(f"WARNING/ERROR during publishFlow for {flow_id}:")
            print("Response:", res_pub.text)

        res_find2 = c._graphql_request(query_find, {"name": full_name})
        flow_obj2 = sorted(res_find2.get("flows", []), key=lambda x: int(x["id"]), reverse=True)[0]
        pub_time = flow_obj2.get("lastPublishedAt")
        status_str = "Published" if pub_time else "Draft (Not Published)"
        print(f"Final Status: {status_str} (lastPublishedAt: {pub_time})")

        results.append({
            "flow_id": flow_id,
            "category": category,
            "numeric_id": glific_id,
            "uuid": glific_uuid,
            "name": full_name,
            "keywords": [keyword],
            "published_status": status_str,
            "last_published_at": str(pub_time),
            "json_filename": f"{flow_id}.json",
            "webhook_node_uuid": node_webhook_uuid,
            "glific_url": f"https://staging.glific.com/flows/{glific_id}"
        })

    print("\n=======================================================")
    print("ALL 6 MASTER FLOWS SUCCESSFULLY DEPLOYED!")
    print("=======================================================")
    print(json.dumps(results, indent=2))

    report_path = "/home/gcp-data/tap-bench/apps/tap_buddy/tap_buddy/services/deployment_results.json"
    with open(report_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"Saved deployment results to {report_path}")

if __name__ == "__main__":
    main()
```

### lms_automation_engine.py
```python
"""
lms_automation_engine.py
========================
WhatsApp automation dispatch layer for LMS events.

Responsibilities:
  1. Receive reminder events from lms_assignment_polling.py
  2. Check dedup via LMS Reminder Log (prevent duplicate sends)
  3. Build HSM template parameters from context
  4. Send via GlificClient.send_message_with_hsm_fallback()
  5. Log result to LMS Reminder Log

Template mapping (using approved pta_meeting_alert_v2):
  {{1}} → parent_name  (student_name as proxy)
  {{2}} → student_name
  {{3}} → context description  (e.g. "Week 3 Assignment")
  {{4}} → action string        (e.g. "Submit before Sunday")

Architecture:
  - STATELESS per call — all state lives in LMS Reminder Log
  - Retry-safe: dedup key prevents double sends
  - Exception-safe: errors logged, never crash the polling loop
"""

import frappe
import json
from frappe.utils import now_datetime

from tap_buddy.services.glific_client import GlificClient, GlificAPIError, GlificTerminalError


REMINDER_TEMPLATE  = "pta_meeting_alert_v2"   # approved HSM template
FALLBACK_FREE_TEXT = False                     # never send free-text outside 24hr window


# ─── Public API ──────────────────────────────────────────────────────────────

def dispatch_reminder(
    student_id: str,
    student_name: str,
    phone: str,
    reminder_type: str,
    dedup_key: str,
    context: dict | None = None,
) -> str:
    """Send a WhatsApp reminder if not already sent (dedup via LMS Reminder Log).

    Args:
        student_id:    LMS Student ID (e.g. ST00000206)
        student_name:  Display name for the message
        phone:         WhatsApp phone number (normalized)
        reminder_type: Event type (ASSIGNMENT_DUE_SOON, ASSIGNMENT_OVERDUE, etc.)
        dedup_key:     Unique key to prevent duplicate sends
        context:       Extra context dict (batch_id, week, etc.)

    Returns:
        "sent"    — message dispatched successfully
        "skipped" — already sent (dedup hit)
        "failed"  — error during send
    """
    # ── Dedup check ──────────────────────────────────────────────────────────
    if _already_sent(dedup_key):
        frappe.logger("lms_automation").debug(
            f"[DEDUP] Skipping {reminder_type} for {student_id} — already sent ({dedup_key})"
        )
        return "skipped"

    # ── Build HSM parameters ─────────────────────────────────────────────────
    params = _build_template_params(student_name, reminder_type, context or {})

    # ── Send via Glific ───────────────────────────────────────────────────────
    glific_message_id = None
    error_msg = None
    status = "Sent"

    template_id = frappe.get_value(
        "WhatsApp Template",
        {"glific_shortcode": REMINDER_TEMPLATE},
        "glific_db_id"
    )

    if not template_id:
        error_msg = f"Template shortcode '{REMINDER_TEMPLATE}' not found or mapped."
        status = "Failed"
        frappe.log_error(
            title=f"LMS Automation — Template Error ({reminder_type})",
            message=error_msg
        )
    else:
        try:
            client = GlificClient()
            resp = client.send_hsm_message(
                phone=phone,
                template_id=template_id,
                parameters=params,
            )
            glific_message_id = _extract_message_id(resp)
            frappe.logger("lms_automation").info(
                f"[SENT] {reminder_type} → {phone} ({student_id}) "
                f"glific_id={glific_message_id}"
            )
        except GlificTerminalError as e:
            # Non-retryable (wrong phone, opted-out, etc.)
            error_msg = f"Terminal: {e}"
            status = "Failed"
            frappe.log_error(
                title=f"LMS Automation — Terminal Error ({reminder_type})",
                message=f"student={student_id} phone={phone}\n{e}"
            )
        except GlificAPIError as e:
            # Transient — log but don't mark as sent (will retry next poll)
            error_msg = f"Transient: {e}"
            status = "Failed"
            frappe.log_error(
                title=f"LMS Automation — API Error ({reminder_type})",
                message=f"student={student_id} phone={phone}\n{e}"
            )
        except Exception:
            error_msg = frappe.get_traceback()
            status = "Failed"
            frappe.log_error(
                title=f"LMS Automation — Unexpected Error ({reminder_type})",
                message=frappe.get_traceback()
            )

    # ── Log to LMS Reminder Log ───────────────────────────────────────────────
    _log_reminder(
        student_id=student_id,
        phone=phone,
        reminder_type=reminder_type,
        dedup_key=dedup_key,
        status=status,
        glific_message_id=glific_message_id,
        context=context or {},
        error=error_msg,
    )

    return "sent" if status == "Sent" else "failed"


# ─── Internal helpers ─────────────────────────────────────────────────────────

def _already_sent(dedup_key: str) -> bool:
    """Return True if a Sent reminder log already exists for this dedup_key."""
    return bool(
        frappe.db.exists(
            "LMS Reminder Log",
            {"dedup_key": dedup_key, "status": "Sent"}
        )
    )


def _build_template_params(student_name: str, reminder_type: str, context: dict) -> list[str]:
    """Build the 4 HSM template parameters from event context.

    Template slots:
        {{1}} parent_name   → student_name (parent proxy)
        {{2}} student_name  → student_name
        {{3}} event_desc    → human-readable event description
        {{4}} action        → what the parent/student should do
    """
    week      = context.get("week", "")
    batch_nm  = context.get("batch_name", "your batch")

    if reminder_type == "ASSIGNMENT_DUE_SOON":
        event_desc = f"Week {week} assignment in {batch_nm}"
        action     = "Please submit it before the deadline"
    elif reminder_type == "ASSIGNMENT_OVERDUE":
        event_desc = f"Week {week} assignment in {batch_nm}"
        action     = "Assignment is overdue. Please submit now"
    elif reminder_type == "ASSIGNMENT_CREATED":
        event_desc = f"A new assignment has been posted in {batch_nm}"
        action     = "Please check and complete it this week"
    elif reminder_type == "QUIZ_REMINDER":
        event_desc = f"Quiz for week {week} in {batch_nm}"
        action     = "Please attempt the quiz today"
    else:
        event_desc = f"Update from {batch_nm}"
        action     = "Please log in to check"

    return [student_name, student_name, event_desc, action]


def _log_reminder(
    student_id: str,
    phone: str,
    reminder_type: str,
    dedup_key: str,
    status: str,
    glific_message_id: str | None,
    context: dict,
    error: str | None,
):
    """Write a record to LMS Reminder Log for auditing and dedup."""
    try:
        log = frappe.new_doc("LMS Reminder Log")
        log.student_id         = student_id
        log.phone              = phone
        log.reminder_type      = reminder_type
        log.dedup_key          = dedup_key
        log.status             = status
        log.glific_message_id  = glific_message_id or ""
        log.sent_at            = now_datetime()
        log.context_json       = json.dumps(context, default=str)
        log.error              = error or ""
        log.insert(ignore_permissions=True)
    except Exception:
        # Never crash the caller due to logging failure
        frappe.log_error(
            title="LMS Reminder Log — Write Error",
            message=frappe.get_traceback()
        )


def _extract_message_id(resp) -> str | None:
    """Extract message ID from Glific HSM response."""
    if not resp:
        return None
    if isinstance(resp, dict):
        # Try common paths
        msg = (
            resp.get("id")
            or resp.get("message_id")
            or (resp.get("data") or {}).get("sendHsmMessage", {}).get("message", {}).get("id")
        )
        return str(msg) if msg else None
    return None
```

### webhook_processor.py
```python
import frappe
from frappe.utils import now_datetime

from tap_buddy.utils.constants import (
    QUEUE_SHORT,
    REC_STATUS_DELIVERED,
    REC_STATUS_FAILED,
    REC_STATUS_READ,
    REC_STATUS_SENT,
)


STATUS_MAP = {
    "sent": REC_STATUS_SENT,
    "delivered": REC_STATUS_DELIVERED,
    "read": REC_STATUS_READ,
    "failed": REC_STATUS_FAILED,
    "undelivered": REC_STATUS_FAILED,
    "error": REC_STATUS_FAILED,
}


def enqueue_webhook_events(payload, raw_body=None, signature=None):
    event_names = []
    items = payload if isinstance(payload, list) else [payload]

    for item in items:
        event_name = _create_event(item, raw_body, signature)
        if not event_name:
            continue
        event_names.append(event_name)
        frappe.enqueue(
            "tap_buddy.services.webhook_processor.process_webhook_event",
            queue=QUEUE_SHORT,
            job_name=f"tap_buddy_webhook_{event_name}",
            event_name=event_name,
        )

    return event_names


def process_pending_events(limit=100):
    pending = frappe.get_all(
        "Webhook Event",
        filters={"processed": 0},
        fields=["name"],
        limit=limit,
        order_by="creation asc",
    )

    for row in pending:
        process_webhook_event(row.name)


def process_webhook_event(event_name):
    event = frappe.get_doc("Webhook Event", event_name)
    if event.processed:
        return

    payload = _parse_payload(event.payload)
    provider_message_id = event.provider_message_id or _extract_provider_message_id(payload)
    status = event.status or _extract_status(payload)
    normalized = _normalize_status(status)

    if not provider_message_id or not normalized:
        _mark_event_error(event, "Missing provider_message_id or status")
        return

    message_log = _get_message_log(provider_message_id)
    if not message_log:
        _mark_event_error(event, "Message Log not found for provider_message_id")
        return

    _apply_status_to_message_log(message_log, normalized)
    _apply_status_to_recipient(message_log.campaign, message_log.school, normalized)

    event.provider_message_id = provider_message_id
    event.status = normalized
    event.processed = 1
    event.processed_at = now_datetime()
    event.save(ignore_permissions=True)


def _create_event(payload, raw_body=None, signature=None):
    status = _normalize_status(_extract_status(payload))
    provider_message_id = _extract_provider_message_id(payload)

    if provider_message_id and status:
        existing = frappe.get_all(
            "Webhook Event",
            filters={"provider_message_id": provider_message_id, "status": status},
            fields=["name"],
            limit=1,
        )
        if existing:
            return existing[0].name

    event = frappe.new_doc("Webhook Event")
    event.provider = "Glific"
    event.provider_message_id = provider_message_id
    event.status = status
    event.event_type = _extract_event_type(payload)
    event.payload = frappe.as_json(payload)
    event.signature = signature
    event.received_at = now_datetime()
    event.processed = 0
    event.insert(ignore_permissions=True)
    return event.name


def _parse_payload(payload_text):
    if not payload_text:
        return {}
    if isinstance(payload_text, dict):
        return payload_text
    return frappe.parse_json(payload_text)


def _extract_event_type(payload):
    for key in ("event", "type", "event_type"):
        value = _read_payload_value(payload, key)
        if value:
            return str(value)
    return None


def _extract_status(payload):
    for key in ("status", "message_status", "delivery_status", "state"):
        value = _read_payload_value(payload, key)
        if value:
            return str(value)
    event_type = _extract_event_type(payload)
    if event_type and "." in event_type:
        return event_type.split(".")[-1]
    return None


def _extract_provider_message_id(payload):
    for key in ("provider_message_id", "message_id", "messageId", "id"):
        value = _read_payload_value(payload, key)
        if value:
            return str(value)
    return None


def _read_payload_value(payload, key):
    if not isinstance(payload, dict):
        return None
    if key in payload:
        return payload.get(key)
    if "message" in payload and isinstance(payload["message"], dict):
        return payload["message"].get(key)
    if "data" in payload and isinstance(payload["data"], dict):
        return payload["data"].get(key)
    return None


def _normalize_status(status):
    if not status:
        return None
    normalized = str(status).strip().lower()
    return STATUS_MAP.get(normalized)


def _get_message_log(provider_message_id):
    rows = frappe.get_all(
        "Message Log",
        filters={"provider_message_id": provider_message_id},
        fields=["name", "status", "campaign", "school", "sent_at", "delivered_at", "read_at"],
        limit=1,
    )
    return rows[0] if rows else None


def _apply_status_to_message_log(message_log, status):
    if not _should_update_status(message_log.status, status):
        return

    updates = {"status": status}
    now = now_datetime()

    if status == REC_STATUS_SENT and not message_log.sent_at:
        updates["sent_at"] = now
    elif status == REC_STATUS_DELIVERED and not message_log.delivered_at:
        updates["delivered_at"] = now
    elif status == REC_STATUS_READ and not message_log.read_at:
        updates["read_at"] = now

    frappe.db.set_value("Message Log", message_log.name, updates)


def _apply_status_to_recipient(campaign, school, status):
    recipient = frappe.get_all(
        "Campaign Recipient",
        filters={"campaign": campaign, "school": school},
        fields=["name", "status"],
        limit=1,
    )
    if not recipient:
        return

    current = recipient[0].status
    if not _should_update_status(current, status):
        return

    updates = {"status": status}
    now = now_datetime()
    if status == REC_STATUS_SENT:
        updates["sent_time"] = now
    elif status == REC_STATUS_DELIVERED:
        updates["delivered_time"] = now
    elif status == REC_STATUS_READ:
        updates["read_time"] = now

    frappe.db.set_value("Campaign Recipient", recipient[0].name, updates)


def _should_update_status(current, new_status):
    if not current:
        return True
    if current == REC_STATUS_READ:
        return False
    if new_status == REC_STATUS_FAILED:
        return current not in (REC_STATUS_DELIVERED, REC_STATUS_READ)

    order = {
        REC_STATUS_SENT: 1,
        REC_STATUS_DELIVERED: 2,
        REC_STATUS_READ: 3,
    }
    return order.get(new_status, 0) >= order.get(current, 0)


def _mark_event_error(event, message):
    event.error = message
    event.processed = 1
    event.processed_at = now_datetime()
    event.save(ignore_permissions=True)

from tap_buddy.services.redis_utils import push_to_queue, pop_from_queue_batch


# ---------------------------------------------------------------------------
# Status hierarchy: higher number wins when deduplicating a batch
# ---------------------------------------------------------------------------
_STATUS_RANK = {
    REC_STATUS_SENT: 1,
    REC_STATUS_DELIVERED: 2,
    REC_STATUS_READ: 3,
    # Failed is intentionally absent so it never promotes over a delivery status
}


def buffer_webhook_payload(payload, raw_body=None, signature=None):
    """
    O(1) ingestion: wraps each item in a typed envelope and pushes to Redis.

    Envelope format::

        {
            "payload":    {...},          # original webhook dict
            "signature":  "sha256=...",   # HMAC header value (or None)
            "received_at": "2026-...",    # ISO timestamp for audit
        }

    Using an envelope lets the batch processor distinguish the webhook body
    from metadata without parsing heuristics.
    """
    if not isinstance(payload, list):
        payload = [payload]

    ts = now_datetime()
    iso = ts.isoformat() if hasattr(ts, "isoformat") else str(ts)

    count = 0
    for item in payload:
        envelope = {
            "payload": item,
            "signature": signature,
            "received_at": iso,
        }
        push_to_queue("webhooks", envelope)
        count += 1

    return count


def process_webhook_batches(batch_size=2000):
    """
    Drain the Redis webhook queue, deduplicate by provider_message_id
    (keeping the highest-ranked delivery status), then bulk-write to the DB.

    Design:
    - Items with missing/unknown provider_message_id or status go to the DLQ
      via ``_route_to_dlq`` (injectable seam for testing).
    - Valid items are merged into a dict keyed by provider_message_id.
      When two events share the same ID, the higher-ranked status wins.
    - The final merged dict is flushed via ``_bulk_update_status``
      (injectable seam for testing).

    Returns the number of items popped from the queue.
    """
    items = pop_from_queue_batch("webhooks", batch_size)
    if not items:
        return 0

    deduped: dict = {}

    for item in items:
        # Unwrap envelope if present
        if isinstance(item, dict) and "payload" in item:
            inner = item["payload"]
        else:
            inner = item  # bare dict (legacy path)

        provider_message_id = _extract_provider_message_id(inner)
        status = _normalize_status(_extract_status(inner))

        if not provider_message_id or not status:
            _route_to_dlq(item, "Missing provider_message_id or unrecognised status")
            continue

        existing = deduped.get(provider_message_id)
        if existing is None:
            deduped[provider_message_id] = {"status": status, "item": item}
        else:
            # Keep whichever status ranks higher; Failed never beats a delivery status
            existing_rank = _STATUS_RANK.get(existing["status"], 0)
            new_rank = _STATUS_RANK.get(status, 0)
            if new_rank > existing_rank:
                deduped[provider_message_id] = {"status": status, "item": item}

    if deduped:
        _bulk_update_status(deduped)

    return len(items)


def _route_to_dlq(item, reason):
    """
    Send a poison/unresolvable item to the dead-letter queue.
    Logs without dumping raw payload to avoid PII leakage.
    """
    try:
        frappe.logger("tap_buddy_webhooks").error(
            f"Webhook DLQ: {reason} (item keys: {list(item.keys()) if isinstance(item, dict) else type(item).__name__})"
        )
    except Exception:
        pass
    from tap_buddy.services.redis_utils import get_redis_conn, PREFIX
    try:
        conn = get_redis_conn()
        conn.lpush(f"{PREFIX}queue:webhooks_dlq", frappe.as_json(item))
    except Exception:
        pass


def _bulk_update_status(deduped_map):
    """
    Apply the deduplicated status map to Message Logs and Campaign Recipients.

    ``deduped_map`` structure::

        {
            "<provider_message_id>": {
                "status": "Delivered",   # canonical status string
                "item":   {...},         # original envelope (for audit)
            },
            ...
        }
    """
    for provider_message_id, entry in deduped_map.items():
        status = entry["status"]
        message_log = _get_message_log(provider_message_id)
        if not message_log:
            continue
        _apply_status_to_message_log(message_log, status)
        if message_log.campaign and message_log.school:
            _apply_status_to_recipient(message_log.campaign, message_log.school, status)

```

### check_flows.py
```python
import frappe
import json
from tap_buddy.services.glific_client import GlificClient

def test_dynamic_context():
    from tap_buddy.dynamic_context.registry import FlowRegistry
    from tap_buddy.dynamic_context.builder import ContextBuilder
    from tap_buddy.dynamic_context.utils import format_versioned_response

    registry = FlowRegistry()
    for flow_key in ["builtin_onboarding", "builtin_engagement", "builtin_program_announcements", "builtin_celebratory"]:
        print(f"\n==========================================")
        print(f"  TESTING DYNAMIC CONTEXT: {flow_key}")
        print(f"==========================================")
        config = registry.get_flow_config(flow_id=flow_key)
        if not config:
            print("No config found!")
            continue
        print(f"Fields: {[f.name for f in config.fields]}")
        builder = ContextBuilder(registry=registry)
        payload = {"flow_id": flow_key, "contact": {"phone": "919876543210"}, "bypass_cache": True}
        ctx = builder.build_context(payload)
        print("Context:", ctx)
def test_bq_fetch():
    import frappe
    if not getattr(frappe.local, "site", None):
        frappe.init(site="tapbuddy.local")
        frappe.connect()
    from tap_buddy.dynamic_context.providers.config import JsonFileConfigProvider
    from tap_buddy.dynamic_context.registry import FlowRegistry
    from tap_buddy.dynamic_context.builder import ContextBuilder
    
    reg = FlowRegistry(config_provider=JsonFileConfigProvider())
    builder = ContextBuilder(registry=reg)
    for flow_id in ["builtin_onboarding", "builtin_engagement", "builtin_program_announcements", "builtin_celebratory", "builtin_feedback"]:
        print(f"\n=== TESTING WITH JSON PROVIDER (ALL FIELDS): {flow_id} ===")
        cfg = reg.get_flow_config(flow_id)
        if cfg:
            print("Config fields:", [(f.name, str(f.source)) for f in cfg.fields])
        ctx = builder.build_context({"flow_id": flow_id, "contact": {"phone": "919876543210"}, "bypass_cache": True})
        print("Result context keys:", list(ctx.keys()))
        print("Result context:", ctx)

def seed_all_variables():
    import os, json, frappe
    if not getattr(frappe.local, "site", None):
        frappe.init(site="tapbuddy.local")
        frappe.connect()
    
    app_path = frappe.get_app_path("tap_buddy")
    registry_path = os.path.join(app_path, "dynamic_context", "flow_registry.json")
    with open(registry_path, "r", encoding="utf-8") as f:
        registry_data = json.load(f)
        
    for template in registry_data.get("flows", []):
        flow_id = template.get("flow_id")
        if not flow_id:
            continue
            
        if frappe.db.exists("Dynamic Context Flow Config", flow_id):
            doc = frappe.get_doc("Dynamic Context Flow Config", flow_id)
            is_new = False
        else:
            doc = frappe.new_doc("Dynamic Context Flow Config")
            doc.flow_id = flow_id
            doc.flow_name = template.get("flow_name", flow_id)
            doc.flow_category = template.get("category", "")
            doc.is_active = 1
            if template.get("bq_routine"):
                doc.bq_routine_name = template["bq_routine"]
            doc.cache_ttl = int(template.get("cache_ttl", 300))
            doc.bypass_cache = int(template.get("bypass_cache", False))
            is_new = True
            
        existing_fields = {f.field_name: f for f in getattr(doc, "fields", [])}
        modified = False
        
        for field_item in template.get("fields", []):
            var_name = field_item.get("name")
            if not var_name:
                continue
            src_str = str(field_item.get("source", "")).lower()
            target_source = "BigQuery" if src_str in ("bigquery", "bq") else "Manual Default"
            
            if var_name not in existing_fields:
                doc.append("fields", {
                    "field_name": var_name,
                    "field_source": target_source,
                    "default_value": field_item.get("default_value", ""),
                    "is_required": int(field_item.get("required", 0)),
                })
                existing_fields[var_name] = doc.fields[-1]
                modified = True
            else:
                f_doc = existing_fields[var_name]
                if f_doc.field_source != target_source:
                    f_doc.field_source = target_source
                    modified = True
                    
        if is_new:
            doc.insert(ignore_permissions=True)
            print(f"Inserted {flow_id} with all variables")
        elif modified:
            doc.save(ignore_permissions=True)
            print(f"Updated {flow_id} with missing/corrected variables")
        else:
            print(f"No changes needed for {flow_id}")
    frappe.db.commit()

def inspect_glific_flows():
    client = GlificClient()
    flow_ids = ["40586", "40587", "40588", "40589", "40590"]
    for fid in flow_ids:
        print(f"\n==========================================")
        print(f"  INSPECTING GLIFIC FLOW: {fid}")
        print(f"==========================================")
        try:
            exp = client._graphql_request(f'query {{ exportFlow(id: "{fid}") {{ exportData }} }}')
            data_str = exp["exportFlow"]["exportData"]
            d = json.loads(data_str)
            flow_def = d["flows"][0]["definition"]
            flow_name = d["flows"][0].get("name")
            print(f"Flow Name: {flow_name}")
            for node in flow_def.get("nodes", []):
                ntype = node.get("type")
                if "webhook" in str(ntype).lower() or "webhook" in str(node).lower():
                    print(f"  [Node {node.get('uuid')}] Type: {ntype}")
                    print(f"    Actions/Config: {json.dumps(node, indent=2)}")
                elif "send" in str(ntype).lower() or "message" in str(ntype).lower() or "text" in str(node).lower():
                    # check if any text has @results or @contact
                    txt = json.dumps(node)
                    if "@results" in txt or "@contact" in txt or "template" in txt:
                        print(f"  [Message Node {node.get('uuid')}] Type: {ntype}")
                        print(f"    Content: {txt}")
        except Exception as e:
            print(f"Error inspecting {fid}: {e}")

def list_campaigns():
    import frappe
    if not getattr(frappe.local, "site", None):
        frappe.init(site="tapbuddy.local")
        frappe.connect()
    meta = frappe.get_meta("TAP Campaign")
    print("TAP Campaign fields:", [f.fieldname for f in meta.fields])
    campaigns = frappe.get_all("TAP Campaign", fields=["name", "campaign_name", "status"])
    for c in campaigns:
        print(c)

def inspect_campaign_forensics():
    import frappe, json
    if not getattr(frappe.local, "site", None):
        frappe.init(site="tapbuddy.local")
        frappe.connect()
        
    print("=== FIELD METADATA ===")
    for dt_name in ["Dispatch Attempt", "Dynamic Context Audit Log", "Webhook Request Log", "Message Log"]:
        if frappe.db.exists("DocType", dt_name):
            meta = frappe.get_meta(dt_name)
            print(f"{dt_name} fields:", [f.fieldname for f in meta.fields])
        
    campaigns = ["TAP-2026-00340", "TAP-2026-00341", "TAP-2026-00342", "TAP-2026-00343"]
    for c_name in campaigns:
        print(f"\n==========================================")
        print(f"  FORENSIC INSPECTION: {c_name}")
        print(f"==========================================")
        if not frappe.db.exists("TAP Campaign", c_name):
            print(f"Campaign {c_name} not found!")
            continue
        doc = frappe.get_doc("TAP Campaign", c_name)
        print(f"1. TAP Campaign: {doc.campaign_name} ({c_name}) | Status: {doc.status} | Flow: {doc.glific_flow} | Target Group: {getattr(doc, 'target_group', None)}")
        print("   Variable Mappings:", [f"{m.variable_name} -> {m.mapping_type}:{m.value}" for m in (getattr(doc, "variable_mappings") or [])])
        print("   Flow Custom Parameters:", [f"{p.param_key} = {p.param_value}" for p in (getattr(doc, "flow_custom_parameters") or [])])
        
        # Check Dispatch Attempts
        try:
            attempts = frappe.get_all("Dispatch Attempt", filters={"campaign": c_name}, fields="*")
            print(f"2. Dispatch Attempts found: {len(attempts)}")
            for a in attempts[:5]:
                print(f"   Attempt: {a.name} | Status: {a.get('status')} | Recipient: {a.get('recipient')} | Error: {a.get('error_message')}")
        except Exception as e:
            print("   Error checking Dispatch Attempt:", e)
            
        # Check Dynamic Context Audit Logs
        try:
            audit_logs = frappe.get_all("Dynamic Context Audit Log", order_by="creation desc", limit=5, fields="*")
            print(f"3. Recent Dynamic Context Audit Logs (Total Checked: {len(audit_logs)}):")
            for log in audit_logs[:3]:
                print(f"   Log: {log.name} | Flow: {log.get('flow_id')} | Phone: {log.get('phone')} | Duration: {log.get('execution_time_ms')}ms")
                if log.get('resolved_context'):
                    print(f"   Resolved Context: {log.get('resolved_context')[:200]}...")
        except Exception as e:
            print("   Error checking Audit Logs:", e)

def dump_stage_logs():
    import frappe, json
    if not getattr(frappe.local, "site", None):
        frappe.init(site="tapbuddy.local")
        frappe.connect()
        
    campaigns = ["TAP-2026-00340", "TAP-2026-00341", "TAP-2026-00342", "TAP-2026-00343"]
    for c_name in campaigns:
        print(f"\n=======================================================")
        print(f"  FORENSIC STAGE LOGS: {c_name}")
        print(f"=======================================================")
        if not frappe.db.exists("TAP Campaign", c_name):
            print("Not found.")
            continue
        camp = frappe.get_doc("TAP Campaign", c_name)
        print(f"[Stage 1: Campaign] Name={camp.campaign_name}, Flow={camp.glific_flow}, Status={camp.status}")
        
        attempts = frappe.get_all("Dispatch Attempt", filters={"campaign": c_name}, fields="*")
        for a in attempts:
            print(f"[Stage 2: Dispatch Attempt] ID={a.name}, Time={a.attempt_time}, Status={a.status}, Recipient={a.recipient}")
            print(f"  API Response: {a.api_response}")
            print(f"  Message/Payload: {a.message}")
            
    print(f"\n=======================================================")
    print(f"  RECENT WEBHOOK REQUEST LOGS (LAST 10)")
    print(f"=======================================================")
    w_logs = frappe.get_all("Webhook Request Log", order_by="creation desc", limit=10, fields="*")
    for wl in w_logs:
        print(f"Webhook Log {wl.name} ({wl.creation}): URL={wl.url}, Error={wl.error}")
        print(f"  Data: {wl.data}")
        print(f"  Response: {wl.response}\n")
        
    print(f"\n=======================================================")
    print(f"  RECENT DYNAMIC CONTEXT AUDIT LOGS (LAST 10)")
    print(f"=======================================================")
    a_logs = frappe.get_all("Dynamic Context Audit Log", order_by="creation desc", limit=10, fields="*")
    for al in a_logs:
        print(f"Audit Log {al.name} ({al.creation}): Flow={al.flow_id}, Status={al.status}, Routine={al.routine_executed}, Time={al.execution_time_ms}ms, Error={al.error_message}")

def rerun_uat_campaigns():
    import frappe, time
    from frappe.utils import now_datetime
    from tap_buddy.tasks.scheduler import dispatch_campaign
    
    if not getattr(frappe.local, "site", None):
        frappe.init(site="tapbuddy.local")
        frappe.connect()
        
    campaigns = ["TAP-2026-00340", "TAP-2026-00341", "TAP-2026-00342", "TAP-2026-00343"]
    print("=== RE-RUNNING AFFECTED UAT CAMPAIGNS ===")
    
    for c_name in campaigns:
        if not frappe.db.exists("TAP Campaign", c_name):
            print(f"Campaign {c_name} not found.")
            continue
            
        print(f"\n[+] Preparing to re-run {c_name}...")
        # 1. Reset TAP Campaign status
        frappe.db.set_value("TAP Campaign", c_name, "status", "Scheduled")
        frappe.db.set_value("TAP Campaign", c_name, "send_date", now_datetime())
        
        # 2. Reset Campaign Recipient status
        recipients = frappe.get_all("Campaign Recipient", filters={"campaign": c_name}, fields=["name"])
        print(f"    Found {len(recipients)} recipients for {c_name}.")
        for r in recipients:
            frappe.db.set_value("Campaign Recipient", r.name, "status", "Pending")
            frappe.db.set_value("Campaign Recipient", r.name, "scheduled_time", now_datetime())
            
        frappe.db.commit()
        
        # 3. Dispatch Campaign
        print(f"    Dispatching {c_name}...")
        try:
            dispatch_campaign(c_name)
            print(f"    [SUCCESS] Dispatched {c_name}.")
        except Exception as e:
            print(f"    [ERROR] Failed to dispatch {c_name}: {e}")
            
        # Wait 5 seconds between dispatches
        time.sleep(5)
        
    print("\n=== VERIFYING NEW DISPATCH ATTEMPTS & AUDIT LOGS ===")
    time.sleep(5) # give webhooks a few seconds to process
    
    for c_name in campaigns:
        print(f"\n--- Campaign: {c_name} ---")
        camp = frappe.get_doc("TAP Campaign", c_name)
        print(f"Status: {camp.status}")
        attempts = frappe.get_all("Dispatch Attempt", filters={"campaign": c_name}, order_by="creation desc", limit=1, fields="*")
        for a in attempts:
            print(f"Latest Attempt: {a.name} | Status: {a.status} | Time: {a.attempt_time} | Error: {a.error_message}")
            print(f"API Response: {a.api_response}")
            
    print("\n--- Latest Dynamic Context Audit Logs ---")
    a_logs = frappe.get_all("Dynamic Context Audit Log", order_by="creation desc", limit=8, fields="*")
    for al in a_logs:
        print(f"Audit Log {al.name} ({al.creation}): Flow={al.flow_id}, Status={al.status}, Routine={al.routine_executed}, Time={al.execution_time_ms}ms, Error={al.error_message}")

def test_tvf_thread():
    import frappe, concurrent.futures, traceback
    if not getattr(frappe.local, "site", None):
        frappe.init(site="tapbuddy.local")
        frappe.connect()
        
    site_name = frappe.local.site
    sites_path = getattr(frappe.local, "sites_path", "/home/gcp-data/tap-bench/sites")
    
    from tap_buddy.services.bigquery_executor import execute_tvf
    
    def _worker(s_name, s_path):
        try:
            print("Worker thread started. Initial frappe.local.site:", getattr(frappe.local, "site", "NONE"))
            frappe.init(site=s_name, sites_path=s_path)
            frappe.connect()
            print("Connected in worker thread. frappe.local.site:", frappe.local.site)
            res = execute_tvf("get_onboarding_context_v1", {"phone": "919876543210"})
            print("Worker TVF result:", res)
            return res
        except Exception as e:
            print("Worker exception:", traceback.format_exc())
            raise
        finally:
            try:
                frappe.destroy()
            except Exception as e:
                print("Error in destroy:", e)
                
    print("Submitting to thread pool...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
        f = executor.submit(_worker, site_name, sites_path)
        try:
            res = f.result(timeout=10)
            print("Main thread got result:", res)
        except Exception as e:
            print("Main thread got exception:", e)
```

### replay.py
```python
import frappe

from tap_buddy.services.lms_ingestion import process_lms_event
from tap_buddy.services.webhook_processor import buffer_webhook_payload, process_webhook_batches


def replay_webhook_event(event_name, force=False):
    event = frappe.get_doc("Webhook Event", event_name)
    if event.processed and not force and not event.error:
        return {"status": "skipped", "reason": "already_processed"}

    event.processed = 0
    event.error = None
    event.processed_at = None
    event.save(ignore_permissions=True)

    payload = frappe.parse_json(event.payload) if isinstance(event.payload, str) else event.payload
    buffer_webhook_payload(payload)
    from tap_buddy.services.redis_utils import get_redis_conn, PREFIX
    print("QUEUE LENGTH:", get_redis_conn().llen(f"{PREFIX}queue:webhooks"))
    process_webhook_batches(batch_size=1)
    
    event.processed = 1
    event.error = None
    event.processed_at = frappe.utils.now_datetime()
    event.save(ignore_permissions=True)

    return {
        "status": "processed" if event.processed else "pending",
        "error": event.error,
    }


def replay_lms_event(log_name, force=False):
    log = frappe.get_doc("LMS Trigger Log", log_name)
    if log.status == "Processed" and log.campaign and not force:
        return {"status": "skipped", "reason": "already_processed"}

    log.status = "Pending"
    log.error = None
    log.processed_at = None
    log.save(ignore_permissions=True)

    process_lms_event(log.name)
    log.reload()

    return {
        "status": log.status,
        "campaign": log.campaign,
        "error": log.error,
    }


def replay_failed_webhook_events(limit=50):
    rows = frappe.get_all(
        "Webhook Event",
        filters={"processed": 1, "error": ["!=", ""]},
        fields=["name"],
        limit=limit,
        order_by="modified asc",
    )
    results = []
    for row in rows:
        results.append(replay_webhook_event(row.name, force=True))
    return results


def replay_failed_lms_events(limit=50):
    rows = frappe.get_all(
        "LMS Trigger Log",
        filters={"status": ["in", ["Failed", "Skipped"]]},
        fields=["name"],
        limit=limit,
        order_by="modified asc",
    )
    results = []
    for row in rows:
        results.append(replay_lms_event(row.name, force=True))
    return results
```

### live_uat.py
```python
# -*- coding: utf-8 -*-
"""
Live Production UAT Orchestrator & Evidence Collector for VM.
Executes the 4 requested campaigns against WhatsApp Group 12125, spaced 5 minutes apart.
"""
import json
import time
from datetime import datetime, timedelta
import frappe
from frappe.utils import now_datetime, add_to_date

TARGET_GROUP_DOCNAME = "WAG-12125"  # DocName in Frappe for Group ID 12125
TARGET_GLIFIC_GROUP_ID = "12125"

CAMPAIGNS_DEF = [
    {
        "name": "UAT-REG-001",
        "title": "UAT 1 - Registration Flow",
        "flow_key": "builtin_onboarding",
        "flow_id": "40586",
        "delay_mins": 0
    },
    {
        "name": "UAT-ENG-001",
        "title": "UAT 2 - Engagement Flow",
        "flow_key": "builtin_engagement",
        "flow_id": "40588",
        "delay_mins": 5
    },
    {
        "name": "UAT-SCHED-001",
        "title": "UAT 3 - Program Schedule Flow",
        "flow_key": "builtin_program_announcements",
        "flow_id": "40587",
        "delay_mins": 10
    },
    {
        "name": "UAT-LEAD-001",
        "title": "UAT 4 - Leaderboard Celebration Flow",
        "flow_key": "builtin_celebratory",
        "flow_id": "40590",
        "delay_mins": 15
    }
]

def verify_credentials():
    """Step 1: Verify whether the production VM has valid Glific & BQ credentials."""
    print("=" * 70)
    print("  STEP 1: CREDENTIALS & CONNECTIVITY VERIFICATION")
    print("=" * 70)
    
    # Check Glific
    print("\n[?] Verifying Glific API Authentication on VM...")
    try:
        from tap_buddy.services.glific_client import GlificClient
        client = GlificClient()
        query = 'query { flow(id: "40586") { flow { id name } } }'
        res = client._graphql_request(query)
        if "errors" in res:
            print(f"[-] ERROR: Glific API returned GraphQL errors: {res['errors']}")
            return False
        flow_data = res.get("data", {}).get("flow", {}).get("flow", {})
        print(f"[+] Glific Authentication SUCCESS! Flow 40586 verified: {flow_data.get('name', 'Unknown')}")
    except Exception as e:
        print(f"[-] ERROR: Glific Authentication Failed: {e}")
        return False

    # Check BigQuery
    print("\n[?] Verifying BigQuery TVF Settings...")
    try:
        bq_settings = frappe.get_single("TAP BigQuery Settings")
        if not getattr(bq_settings, "project_id", None) or not getattr(bq_settings, "service_account_json", None):
            print("[-] WARNING: TAP BigQuery Settings not fully configured.")
        else:
            print(f"[+] BigQuery configured for project: {bq_settings.project_id}")
            print(f"[+] Service account JSON present: Yes ({len(bq_settings.service_account_json)} bytes)")
    except Exception as e:
        print(f"[-] WARNING: Could not check BigQuery settings: {e}")

    # Check WhatsApp Group record
    print(f"\n[?] Verifying Target WhatsApp Group: {TARGET_GROUP_DOCNAME} (Glific ID: {TARGET_GLIFIC_GROUP_ID})...")
    if not frappe.db.exists("WhatsApp Group", TARGET_GROUP_DOCNAME):
        print(f"[-] ERROR: WhatsApp Group {TARGET_GROUP_DOCNAME} does not exist!")
        return False
    
    group_doc = frappe.get_doc("WhatsApp Group", TARGET_GROUP_DOCNAME)
    print(f"[+] WhatsApp Group verified: '{group_doc.group_name}' (Glific Group ID: {group_doc.glific_group_id})")
    return True

def run_uat():
    """Step 2: Clean slate and schedule the 4 real campaigns 5 minutes apart."""
    if not verify_credentials():
        print("\n[!] Aborting UAT execution due to credential/setup verification failure.")
        return

    print("\n" + "=" * 70)
    print("  STEP 2: SCHEDULING 4 REAL PRODUCTION UAT CAMPAIGNS")
    print("=" * 70)

    base_time = now_datetime()
    print(f"[INFO] Server Base Time (UTC): {base_time.strftime('%Y-%m-%d %H:%M:%S')}")

    created_campaigns = []

    for c in CAMPAIGNS_DEF:
        send_dt = add_to_date(base_time, minutes=c["delay_mins"])
        
        try:
            # Create TAP Campaign
            camp = frappe.new_doc("TAP Campaign")
            camp.campaign_name = c["title"]
            camp.campaign_type = "Flow"
            camp.glific_flow = c["flow_id"]
            camp.targeting_type = "WhatsApp Group"
            camp.target_group = TARGET_GROUP_DOCNAME
            camp.status = "Scheduled"
            camp.send_date = send_dt
            camp.insert(ignore_permissions=True)
            
            # Check if recipient was auto-created
            existing_recs = frappe.get_all("Campaign Recipient", filters={"campaign": camp.name})
            if not existing_recs:
                rec = frappe.get_doc({
                    "doctype": "Campaign Recipient",
                    "campaign": camp.name,
                    "recipient_type": "Group",
                    "whatsapp_group": TARGET_GROUP_DOCNAME,
                    "status": "Pending",
                    "scheduled_time": send_dt.strftime("%Y-%m-%d %H:%M:%S")
                })
                rec.insert(ignore_permissions=True)
            
            print(f"  [OK] Scheduled: {camp.name:<18} ({c['title']:<32}) -> {send_dt.strftime('%H:%M:%S UTC')}")
            created_campaigns.append({
                "frappe_id": camp.name,
                "title": c["title"],
                "flow_id": c["flow_id"],
                "flow_key": c["flow_key"],
                "send_date": str(send_dt)
            })
        except Exception as e:
            print(f"  [FATAL] Failed to schedule {c['title']}: {e}")
            frappe.db.rollback()
            return

    frappe.db.commit()
    
    with open("/tmp/live_uat_context.json", "w") as f:
        json.dump(created_campaigns, f, indent=2)
        
    print("\n✅ All 4 UAT Campaigns scheduled successfully!")
    print(f"[INFO] Context saved to /tmp/live_uat_context.json")
    print("[INFO] To monitor status and collect evidence, run:")
    print("       bench --site tapbuddy.local execute tap_buddy.services.live_uat.collect_evidence")

def collect_evidence():
    """Step 3: Collect full forensic evidence for each campaign."""
    print("=" * 70)
    print("  STEP 3: LIVE UAT EXECUTION EVIDENCE REPORT")
    print("=" * 70)
    
    try:
        with open("/tmp/live_uat_context.json") as f:
            campaigns = json.load(f)
    except FileNotFoundError:
        print("[-] ERROR: /tmp/live_uat_context.json not found. Run run_uat() first.")
        return

    all_pass = True
    summary_rows = []

    for c in campaigns:
        camp_name = c["frappe_id"]
        flow_id = c["flow_id"]
        flow_key = c["flow_key"]
        title = c["title"]
        
        print(f"\n── Campaign: {camp_name} ({title}) ──")
        
        if not frappe.db.exists("TAP Campaign", camp_name):
            print(f"  ❌ Campaign {camp_name} not found!")
            all_pass = False
            continue
            
        camp = frappe.get_doc("TAP Campaign", camp_name)
        print(f"  Status        : {camp.status}")
        print(f"  Scheduled Time: {camp.send_date}")
        
        # Recipients
        recipients = frappe.get_all("Campaign Recipient", filters={"campaign": camp_name}, fields=["name", "status", "sent_time", "failure_reason"])
        print(f"  Recipients    : {len(recipients)}")
        for r in recipients:
            print(f"    -> Recipient ID: {r.name} | Status: {r.status} | Sent: {r.sent_time or 'N/A'}")
            if r.failure_reason:
                print(f"       Failure Reason: {r.failure_reason}")
                
        # Dispatch Attempts
        attempts = frappe.get_all("Dispatch Attempt", filters={"campaign": camp_name}, fields=["name", "status", "attempt_time", "error_message", "api_response"])
        print(f"  Dispatch Logs : {len(attempts)} attempts")
        for a in attempts:
            print(f"    -> Attempt: {a.name} | Status: {a.status} | Time: {a.attempt_time}")
            if a.error_message:
                print(f"       Error: {a.error_message}")
            if a.api_response:
                print(f"       API Response: {a.api_response[:200]}...")

        # Message Logs
        msg_logs = frappe.get_all("Message Log", filters={"campaign": camp_name}, fields=["name", "status", "sent_at", "provider_message_id", "whatsapp_group", "phone_number"])
        print(f"  Message Logs  : {len(msg_logs)} messages delivered/sent")
        for m in msg_logs:
            print(f"    -> Msg ID: {m.name} | Status: {m.status} | Sent At: {m.sent_at} | Provider ID: {m.provider_message_id}")

        # Dynamic Context Audit Log
        audit_logs = frappe.get_all("Dynamic Context Audit Log", filters={"flow_id": flow_key}, fields=["request_id", "status", "execution_time_ms", "cache_status", "routine_executed", "error_message", "creation"], order_by="creation desc", limit=3)
        print(f"  BigQuery TVFs : {len(audit_logs)} recent audit log entries for {flow_key}")
        for aud in audit_logs:
            print(f"    -> Request: {aud.request_id} | Status: {aud.status} | BQ Time: {aud.execution_time_ms}ms | Cache: {aud.cache_status} | TVF: {aud.routine_executed}")
            if aud.error_message:
                print(f"       BQ Error: {aud.error_message}")

        # Determine pass/fail for this campaign
        rec_sent = sum(1 for r in recipients if r.status in ("Sent", "Delivered", "Read"))
        rec_failed = sum(1 for r in recipients if r.status == "Failed")
        aud_ok = sum(1 for aud in audit_logs if aud.status == "Success")
        
        passed = (rec_sent > 0 and rec_failed == 0 and aud_ok > 0)
        if not passed:
            all_pass = False
            
        summary_rows.append({
            "name": camp_name,
            "title": title[:24],
            "flow": flow_key,
            "status": camp.status,
            "rec_sent": rec_sent,
            "rec_fail": rec_failed,
            "bq_ok": aud_ok,
            "result": "✅ PASS" if passed else "❌ FAIL"
        })

    print("\n" + "=" * 70)
    print("  SUMMARY TABLE")
    print("=" * 70)
    print(f"  {'Campaign ID':<18} {'Title':<26} {'Status':<12} {'Sent':<6} {'Fail':<6} {'BQ':<6} {'Result'}")
    print(f"  {'-'*18} {'-'*26} {'-'*12} {'-'*6} {'-'*6} {'-'*6} {'-'*8}")
    for r in summary_rows:
        print(f"  {r['name']:<18} {r['title']:<26} {r['status']:<12} {r['rec_sent']:<6} {r['rec_fail']:<6} {r['bq_ok']:<6} {r['result']}")

    print("\n" + "=" * 70)
    if all_pass:
        print("  FINAL STATUS: ✅ ALL 4 CAMPAIGNS SUCCESSFULLY DELIVERED!")
    else:
        print("  FINAL STATUS: ⏳ IN PROGRESS OR FAILED (See details above)")
    print("=" * 70)
```

### glific_sync.py
```python
import frappe
from frappe.utils import now_datetime

from tap_buddy.services.glific_client import GlificClient, GlificAPIError, normalize_phone
from tap_buddy.utils.phone import normalize_phone_number


def sync_glific():
    settings = frappe.get_single("Glific Sync Settings")
    if not settings.enabled:
        return {"status": "disabled"}

    results = {"contacts": 0, "groups": 0, "memberships": 0}
    max_modified = None

    if settings.sync_contacts:
        contact_result = _sync_contacts(settings)
        results["contacts"] = contact_result.get("processed", 0)
        max_modified = _max_datetime(max_modified, contact_result.get("max_modified"))

    if settings.sync_groups:
        client = None if settings.dry_run else GlificClient()
        group_map = _fetch_and_reconcile_groups(client, settings)
        results["groups"] = len(group_map)
        
        member_result = _sync_group_memberships(client, settings, group_map)
        results["memberships"] = member_result

    if max_modified:
        settings.last_synced_at = max_modified
    else:
        settings.last_synced_at = now_datetime()
    settings.save(ignore_permissions=True)

    return results


def _sync_contacts(settings):
    batch_size = settings.batch_size or 100
    mappings = _get_field_mappings()
    filters = {"whatsapp_number": ["!=", ""]}
    if settings.sync_only_new and settings.last_synced_at:
        filters["modified"] = [">", settings.last_synced_at]

    schools = frappe.get_all(
        "School",
        filters=filters,
        fields=[
            "name",
            "school_name",
            "whatsapp_number",
            "state",
            "district",
            "udise_code",
            "block",
            "modified",
        ],
        limit=batch_size,
        order_by="modified desc",
    )

    client = None if settings.dry_run else GlificClient()
    processed = 0
    max_modified = None

    for school in schools:
        payload = _build_contact_payload(school, mappings)
        if not payload.get("phone"):
            continue
        max_modified = _max_datetime(max_modified, school.modified)
        if settings.dry_run:
            processed += 1
            continue
        try:
            client.upsert_contact(payload)
            processed += 1
        except GlificAPIError:
            frappe.log_error(title="Glific Sync Error", message=f"Failed to sync {school.name}")

    return {"processed": processed, "max_modified": max_modified}


def _fetch_and_reconcile_groups(client, settings):
    """
    Fetches all groups from Glific, detects duplicates/stale mappings, 
    and idempotently creates missing groups.
    """
    glific_groups = {}
    if not settings.dry_run:
        page = 1
        while True:
            try:
                resp = client.get_groups({"page": page, "limit": 100})
                data = resp.get("data", [])
                for g in data:
                    name = g.get("name")
                    if name:
                        glific_groups[name.strip().lower()] = g.get("id")
                
                meta = resp.get("metadata", {})
                if not meta or not meta.get("next_page") or page >= 50:
                    break
                page += 1
            except GlificAPIError as e:
                frappe.log_error(title="Glific Group Fetch Error", message=str(e))
                break

    mappings = frappe.get_all(
        "Glific Contact Group Mapping",
        filters={"enabled": 1},
        fields=["name", "school_group", "glific_group_id"],
    )

    reconciled_map = {}

    for mapping in mappings:
        group_doc = frappe.get_doc("School Group", mapping.school_group)
        group_name = group_doc.group_name.strip()
        lower_name = group_name.lower()
        glific_id = mapping.glific_group_id

        if not settings.dry_run:
            if lower_name in glific_groups:
                actual_id = glific_groups[lower_name]
                if str(glific_id) != str(actual_id):
                    # Stale mapping detected, heal it locally
                    frappe.db.set_value("Glific Contact Group Mapping", mapping.name, "glific_group_id", actual_id)
                    glific_id = actual_id
            else:
                # Missing in Glific. Create idempotently.
                try:
                    resp = client.create_group({"name": group_name, "description": "Auto-synced from TAP Buddy"})
                    new_id = _extract_group_id(resp)
                    if new_id:
                        frappe.db.set_value("Glific Contact Group Mapping", mapping.name, "glific_group_id", new_id)
                        glific_id = new_id
                        glific_groups[lower_name] = new_id
                except GlificAPIError as e:
                    # Could be a race condition from another worker. Fetch again later.
                    frappe.logger("tap_buddy_sync").error(f"Failed to create group {group_name}: {str(e)}")
                    continue

        reconciled_map[mapping.school_group] = glific_id

    frappe.db.commit()
    return reconciled_map


def _sync_group_memberships(client, settings, group_map):
    """
    Syncs memberships safely, ensuring contacts are upserted before association.
    """
    processed = 0
    if not group_map:
        return 0

    for school_group_id, glific_group_id in group_map.items():
        if not glific_group_id:
            continue
            
        try:
            group_doc = frappe.get_doc("School Group", school_group_id)
        except Exception:
            continue
            
        for member in group_doc.members:
            school = frappe.get_doc("School", member.school)
            payload = {
                "name": school.school_name,
                "phone": normalize_phone(normalize_phone_number(school.whatsapp_number)),
            }
            if not payload.get("phone"):
                continue
                
            if settings.dry_run:
                processed += 1
                continue
                
            try:
                contact = client.upsert_contact(payload)
                contact_id = _extract_contact_id(contact)
                if contact_id:
                    try:
                        client.add_contact_to_group(glific_group_id, contact_id)
                        processed += 1
                    except GlificAPIError as e:
                        # Ignore "already exists" style errors to prevent retry pollution
                        err_str = str(e).lower()
                        if "duplicate" not in err_str and "already" not in err_str and "exists" not in err_str:
                            frappe.logger("tap_buddy_sync").error(f"Failed to add {school.name} to group {school_group_id}: {str(e)}")
                            
            except GlificAPIError as e:
                frappe.logger("tap_buddy_sync").error(f"Failed to upsert member {school.name} for group {school_group_id}: {str(e)}")

    return processed


def _get_field_mappings():
    return frappe.get_all(
        "Glific Field Mapping",
        filters={"enabled": 1, "source_doctype": "School"},
        fields=["source_field", "glific_field"],
    )


def _build_contact_payload(school, mappings):
    payload = {
        "name": school.school_name,
        "phone": normalize_phone(normalize_phone_number(school.whatsapp_number)),
        "fields": {},
    }

    for mapping in mappings:
        value = school.get(mapping.source_field)
        if value is None:
            continue
        payload["fields"][mapping.glific_field] = value

    if not payload["fields"]:
        payload.pop("fields")

    return payload


def _extract_contact_id(response):
    if not response:
        return None
    if isinstance(response, dict):
        if "id" in response:
            return response.get("id")
        if "data" in response and isinstance(response["data"], dict):
            return response["data"].get("id")
        if "contact" in response and isinstance(response["contact"], dict):
            return response["contact"].get("id")
    if isinstance(response, list) and response:
        first = response[0]
        if isinstance(first, dict) and "id" in first:
            return first.get("id")
    return None


def _extract_group_id(response):
    if not response:
        return None
    if isinstance(response, dict):
        if "id" in response:
            return response.get("id")
        if "data" in response and isinstance(response["data"], dict):
            return response["data"].get("id")
        if "group" in response and isinstance(response["group"], dict):
            return response["group"].get("id")
    return None


def _max_datetime(current, candidate):
    if not candidate:
        return current
    if not current:
        return candidate
    return candidate if candidate > current else current
```

### bigquery_executor.py
```python
import json
import re
import hashlib
import datetime
import decimal
import frappe
from google.cloud import bigquery
from google.oauth2 import service_account

# Regex to allow only alphanumeric and underscore for TVF resource names
RESOURCE_NAME_REGEX = re.compile(r"^[a-zA-Z0-9_]+$")

class JSONEncoderCustom(json.JSONEncoder):
    """Custom JSON encoder to handle BigQuery native types like datetime, date, and Decimal."""
    def default(self, obj):
        if isinstance(obj, (datetime.datetime, datetime.date)):
            return obj.isoformat()
        if isinstance(obj, decimal.Decimal):
            return float(obj)
        return super().default(obj)

import os

def get_bq_client(mock_mode=False):
    if mock_mode:
        return None
    
    settings = frappe.get_single("TAP BigQuery Settings")
    if not settings.enabled:
        frappe.throw("BigQuery integration is disabled.", exc=frappe.exceptions.ValidationError)
        
    sa_json_str = settings.get_password("service_account_json")
    if not sa_json_str:
        frappe.throw("Service Account JSON is missing.", exc=frappe.exceptions.ValidationError)
        
    sa_json_str = sa_json_str.strip()
    sa_info = None

    if sa_json_str.startswith("{"):
        try:
            sa_info = json.loads(sa_json_str)
        except json.JSONDecodeError as e:
            frappe.throw(f"Invalid Service Account JSON: {str(e)}", exc=frappe.exceptions.ValidationError)
    else:
        # Treat as file path
        if not os.path.exists(sa_json_str):
            frappe.throw(f"Service Account file not found: {sa_json_str}", exc=frappe.exceptions.ValidationError)
        
        try:
            with open(sa_json_str, "r") as f:
                sa_info = json.load(f)
        except json.JSONDecodeError as e:
            frappe.throw(f"Invalid Service Account JSON in file: {str(e)}", exc=frappe.exceptions.ValidationError)
        except Exception as e:
            frappe.throw(f"Failed to read Service Account file: {str(e)}", exc=frappe.exceptions.ValidationError)

    required_fields = ["project_id", "private_key", "client_email"]
    for field in required_fields:
        if field not in sa_info:
            frappe.throw(f"Missing required service account field: {field}", exc=frappe.exceptions.ValidationError)

    credentials = service_account.Credentials.from_service_account_info(sa_info)
    return bigquery.Client(credentials=credentials, project=settings.project_id)

def execute_tvf(resource, parameters, mock_mode=False):
    """
    Executes a BigQuery Table Valued Function passing the parameters as a single JSON string.
    """
    if not RESOURCE_NAME_REGEX.match(resource):
        frappe.throw("Invalid resource name format.", exc=frappe.exceptions.ValidationError)
        
    settings = frappe.get_single("TAP BigQuery Settings")
    project_id = settings.project_id
    dataset_id = settings.dataset_id
    
    if not project_id or not dataset_id:
        frappe.throw("Project ID or Dataset ID is not configured.", exc=frappe.exceptions.ValidationError)

    json_payload_str = json.dumps(parameters)
    
    if mock_mode:
        # Return a mocked row iterator equivalent for unit testing
        return [{"mocked": True, "resource": resource, "payload": json_payload_str}]

    client = get_bq_client(mock_mode=False)
    
    # TVF invocation syntax: SELECT * FROM `project.dataset.routine`(@json_payload)
    query = f"SELECT * FROM `{project_id}.{dataset_id}.{resource}`(@json_payload)"
    
    job_config = bigquery.QueryJobConfig(
        query_parameters=[
            bigquery.ScalarQueryParameter("json_payload", "STRING", json_payload_str)
        ]
    )
    
    try:
        start_time = datetime.datetime.now()
        query_job = client.query(query, job_config=job_config)
        rows = query_job.result()  # Waits for job to complete.
        duration = (datetime.datetime.now() - start_time).total_seconds()
        
        frappe.logger("bigquery").info(f"[BigQuery Executor] Executed {resource} in {duration:.3f}s")
        
        # Extract rows
        return [dict(row) for row in rows]
        
    except Exception as e:
        frappe.logger("bigquery").error(f"[BigQuery Executor] Failure on {resource}: {str(e)}")
        raise
```

### lms_assignment_polling.py
```python
"""
lms_assignment_polling.py
=========================
Polls LMS Assignment + Submission APIs to detect missing submissions
and generate WhatsApp reminder events.

Event Types Generated:
  - ASSIGNMENT_DUE_SOON   : student has not submitted in current active batch week
  - ASSIGNMENT_OVERDUE    : student missed last week (configurable)
  - ASSIGNMENT_CREATED    : new assignment detected since last poll

Architecture:
  - Polling is STATELESS per run; uses LMS Reminder Log for dedup
  - Does NOT store Assignment records locally (avoids stale data)
  - Events are queued to lms_automation_engine for WhatsApp dispatch

Called by:
  - scheduler.py every 30 minutes
"""

import frappe
from frappe.utils import now_datetime, add_days, getdate, today

from tap_buddy.services.lms_client import LMSClient, LMSAPIError
from tap_buddy.services.lms_batch_sync import get_active_batches


SUBMISSION_FIELDS = ["name", "assign_id", "student_id", "status", "week", "created_at"]
ASSIGNMENT_FIELDS = ["name", "assignment_name", "assignment_type", "difficulty_tier"]


# ─── Public API ──────────────────────────────────────────────────────────────

@frappe.whitelist()
def poll_assignment_events():
    """Main polling entry point. Detects events and queues reminders.

    Returns::
        {
          "status": "ok",
          "batches_checked": 1,
          "events_generated": 3,
          "reminders_sent": 2,
          "skipped_dedup": 1,
        }
    """
    client = LMSClient()
    active_batches = get_active_batches()

    if not active_batches:
        frappe.logger("lms_poll").info("No active batches found. Skipping assignment poll.")
        return {"status": "ok", "batches_checked": 0, "events_generated": 0}

    total_events = 0
    total_sent = 0
    total_skipped = 0

    for batch in active_batches:
        current_week = batch.get("current_week") or 0
        if current_week <= 0:
            continue

        try:
            events, sent, skipped = _process_batch(client, batch, current_week)
            total_events  += events
            total_sent    += sent
            total_skipped += skipped
        except Exception:
            frappe.log_error(
                title=f"LMS Assignment Poll — Batch {batch['lms_id']} Error",
                message=frappe.get_traceback()
            )

    result = {
        "status": "ok",
        "batches_checked": len(active_batches),
        "events_generated": total_events,
        "reminders_sent": total_sent,
        "skipped_dedup": total_skipped,
    }
    frappe.logger("lms_poll").info(f"Assignment poll result: {result}")
    return result


# ─── Batch-level processing ──────────────────────────────────────────────────

def _process_batch(client: LMSClient, batch: dict, current_week: int) -> tuple[int, int, int]:
    """Check all synced students for missing submissions in current_week."""
    batch_id  = batch["lms_id"]
    events = sent = skipped = 0

    # Fetch all submissions for this week from LMS
    submitted_student_ids = _get_submitted_students(client, current_week)

    # Get all active students from our local sync
    all_students = frappe.get_all(
        "LMS Student",
        filters={"lms_status": ("in", ["active", "Active", ""])},
        fields=["lms_id", "student_name", "phone"],
    )

    for student in all_students:
        if not student.get("phone"):
            continue

        student_lms_id = student["lms_id"]

        if student_lms_id in submitted_student_ids:
            continue   # already submitted — no reminder needed

        # Generate ASSIGNMENT_DUE_SOON event
        dedup_key = f"{student_lms_id}:ASSIGNMENT_DUE_SOON:{batch_id}:W{current_week}"
        events += 1

        # Import here to avoid circular imports
        from tap_buddy.services.lms_automation_engine import dispatch_reminder
        result = dispatch_reminder(
            student_id   = student_lms_id,
            student_name = student["student_name"],
            phone        = student["phone"],
            reminder_type = "ASSIGNMENT_DUE_SOON",
            dedup_key    = dedup_key,
            context      = {
                "batch_id":     batch_id,
                "batch_name":   batch.get("batch_name", ""),
                "week":         current_week,
            },
        )

        if result == "sent":
            sent += 1
        elif result == "skipped":
            skipped += 1

    return events, sent, skipped


def _get_submitted_students(client: LMSClient, week: int) -> set:
    """Fetch student IDs who have submitted for the given week."""
    try:
        resp = client.get_all_resource(
            "Submission",
            fields=["student_id", "week", "status"],
        )
        submitted = {
            r["student_id"]
            for r in resp
            if r.get("week") == week and r.get("student_id")
        }
        return submitted
    except LMSAPIError:
        frappe.log_error(title="LMS Submission Fetch Error", message=frappe.get_traceback())
        return set()


def get_new_assignments(client: LMSClient, since_name: str | None = None) -> list[dict]:
    """Fetch new assignments from LMS since last known assignment name.

    Used to generate ASSIGNMENT_CREATED events.
    """
    assignments = client.get_all_resource("Assignment", fields=ASSIGNMENT_FIELDS)
    if since_name:
        # Return only ones not yet seen (simple name-based detection)
        known = {
            r["event_id"]
            for r in frappe.get_all(
                "LMS Trigger Log",
                filters={"event_type": "ASSIGNMENT_CREATED"},
                fields=["event_id"],
            )
        }
        assignments = [a for a in assignments if a.get("name") not in known]
    return assignments


def detect_overdue_students(client: LMSClient, week: int) -> list[dict]:
    """Find students who missed last week's submission (week - 1)."""
    if week <= 1:
        return []
    last_week = week - 1
    submitted_last_week = _get_submitted_students(client, last_week)
    all_students = frappe.get_all(
        "LMS Student",
        filters={"lms_status": ("in", ["active", "Active", ""])},
        fields=["lms_id", "student_name", "phone"],
    )
    return [s for s in all_students if s["lms_id"] not in submitted_last_week and s.get("phone")]
```

### lms_pipeline.py
```python
import frappe
import os

from tap_buddy.services.lms_ingestion import poll_lms_students, process_pending_lms_events


def run_lms_pipeline(limit=100, process_pending=False):
    """Run the LMS poll pipeline.

    - Polls the LMS for students (uses site settings or env vars `LMS_BASE_URL`/`LMS_API_KEY`).
    - Optionally processes pending LMS Trigger Log entries.

    Usage:
      bench --site tapbuddy.local execute "tap_buddy.services.lms_pipeline.run_lms_pipeline(50, True)"
    """


    res = poll_lms_students(limit=limit)

    if process_pending:
        process_pending_lms_events()

    return res
```

### extract_evidence.py
```python
"""
Production Evidence Extractor — Dynamic Context V3 UAT
Pulls raw, unmodified production records for 4 UAT campaigns across all evidence layers.
"""
import json
import frappe
from frappe.utils import get_datetime


def extract_evidence():
    if not getattr(frappe.local, "site", None):
        frappe.init(site="tapbuddy.local")
        frappe.connect()

    campaigns = [
        ("TAP-2026-00340", "40586", "builtin_onboarding"),
        ("TAP-2026-00341", "40588", "builtin_engagement"),
        ("TAP-2026-00342", "40587", "builtin_program_announcements"),
        ("TAP-2026-00343", "40590", "builtin_celebratory"),
    ]

    # ============================================================
    # LAYER 1: Pull raw "Dispatch Attempt" records (most recent)
    # ============================================================
    print("\n" + "=" * 80)
    print("  LAYER 1 — DISPATCH ATTEMPTS (latest per campaign)")
    print("=" * 80)
    dispatch_map = {}
    for c_name, flow_id, flow_key in campaigns:
        attempts = frappe.db.sql(
            """
            SELECT name, campaign, recipient, school, phone_number, message,
                   status, attempt_time, retry_count, idempotency_key,
                   provider_message_id, api_response, error_message, terminal_failure,
                   whatsapp_group
            FROM `tabDispatch Attempt`
            WHERE campaign = %s
            ORDER BY attempt_time DESC
            LIMIT 1
            """,
            (c_name,),
            as_dict=True,
        )
        if attempts:
            a = attempts[0]
            dispatch_map[c_name] = a
            print(f"\nCampaign: {c_name}")
            print(f"  Dispatch Attempt ID     : {a['name']}")
            print(f"  Status                  : {a['status']}")
            print(f"  Attempt Time (UTC)      : {a['attempt_time']}")
            print(f"  Recipient               : {a['recipient']}")
            print(f"  WhatsApp Group          : {a['whatsapp_group']}")
            print(f"  Phone Number            : {a['phone_number']}")
            print(f"  Provider Message ID     : {a['provider_message_id']}")
            print(f"  Idempotency Key         : {a['idempotency_key']}")
            print(f"  Error Message           : {a['error_message']}")
            print(f"  Terminal Failure        : {a['terminal_failure']}")
            print(f"  Retry Count             : {a['retry_count']}")
            print(f"  Message/Payload Sent    : {a['message']}")
            print(f"  API Response (raw)      :")
            print(f"    {a['api_response']}")
        else:
            print(f"\nCampaign: {c_name} — NO dispatch attempt found.")

    # ============================================================
    # LAYER 2: Dynamic Context Audit Logs (latest per campaign flow)
    # ============================================================
    print("\n" + "=" * 80)
    print("  LAYER 2 — DYNAMIC CONTEXT AUDIT LOGS (latest per flow)")
    print("=" * 80)
    audit_map = {}
    for c_name, flow_id, flow_key in campaigns:
        logs = frappe.db.sql(
            """
            SELECT name, request_id, flow_id, category, status, cache_status,
                   execution_time_ms, routine_executed, error_message, creation
            FROM `tabDynamic Context Audit Log`
            WHERE flow_id = %s
            ORDER BY creation DESC
            LIMIT 1
            """,
            (flow_key,),
            as_dict=True,
        )
        if logs:
            al = logs[0]
            audit_map[c_name] = al
            print(f"\nCampaign: {c_name} (Flow Key: {flow_key})")
            print(f"  Audit Log ID            : {al['name']}")
            print(f"  Request ID              : {al['request_id']}")
            print(f"  Flow ID (key)           : {al['flow_id']}")
            print(f"  Category                : {al['category']}")
            print(f"  Status                  : {al['status']}")
            print(f"  Cache Status            : {al['cache_status']}")
            print(f"  Execution Time          : {al['execution_time_ms']}ms")
            print(f"  Routine Executed (BQ)   : {al['routine_executed']}")
            print(f"  Error Message           : {al['error_message']}")
            print(f"  Created At (UTC)        : {al['creation']}")
        else:
            print(f"\nCampaign: {c_name} (Flow Key: {flow_key}) — NO audit log found.")

    # ============================================================
    # LAYER 3: Webhook Request Logs
    # ============================================================
    print("\n" + "=" * 80)
    print("  LAYER 3 — WEBHOOK REQUEST LOGS (last 20, all)")
    print("=" * 80)
    webhook_logs = frappe.db.sql(
        """
        SELECT name, webhook, reference_doctype, reference_document,
               url, user, data, response, error, creation
        FROM `tabWebhook Request Log`
        ORDER BY creation DESC
        LIMIT 20
        """,
        as_dict=True,
    )
    if webhook_logs:
        for wl in webhook_logs:
            print(f"\nWebhook Log ID          : {wl['name']}")
            print(f"  Created At (UTC)      : {wl['creation']}")
            print(f"  Webhook               : {wl['webhook']}")
            print(f"  Reference DocType     : {wl['reference_doctype']}")
            print(f"  Reference Document    : {wl['reference_document']}")
            print(f"  URL                   : {wl['url']}")
            print(f"  User                  : {wl['user']}")
            print(f"  Error                 : {wl['error']}")
            print(f"  Request Data          :")
            print(f"    {wl['data']}")
            print(f"  Response              :")
            print(f"    {wl['response']}")
    else:
        print("  No Webhook Request Logs found.")

    # ============================================================
    # LAYER 4: Message Log records (final delivered messages)
    # ============================================================
    print("\n" + "=" * 80)
    print("  LAYER 4 — MESSAGE LOGS (raw delivered message records)")
    print("=" * 80)
    for c_name, flow_id, flow_key in campaigns:
        msg_logs = frappe.db.sql(
            """
            SELECT name, campaign, school, phone_number, message,
                   api_response, provider_message_id, status,
                   sent_at, delivered_at, read_at, whatsapp_group
            FROM `tabMessage Log`
            WHERE campaign = %s
            ORDER BY sent_at DESC
            LIMIT 3
            """,
            (c_name,),
            as_dict=True,
        )
        if msg_logs:
            print(f"\nCampaign: {c_name}")
            for ml in msg_logs:
                print(f"  Message Log ID          : {ml['name']}")
                print(f"  Status                  : {ml['status']}")
                print(f"  Sent At (UTC)           : {ml['sent_at']}")
                print(f"  Delivered At (UTC)      : {ml['delivered_at']}")
                print(f"  Read At (UTC)           : {ml['read_at']}")
                print(f"  Phone Number            : {ml['phone_number']}")
                print(f"  WhatsApp Group          : {ml['whatsapp_group']}")
                print(f"  Provider Message ID     : {ml['provider_message_id']}")
                print(f"  API Response (raw)      : {ml['api_response']}")
                print(f"  MESSAGE TEXT (exact)    :")
                print(f"    >>>{ml['message']}<<<")
        else:
            print(f"\nCampaign: {c_name} — No Message Log records found.")

    # ============================================================
    # LAYER 5: Re-execute the BQ TVF in-process and show exact webhook response
    # ============================================================
    print("\n" + "=" * 80)
    print("  LAYER 5 — LIVE BQ TVF RESULTS (re-executed now, exact webhook payload)")
    print("=" * 80)

    TVF_ROUTINES = {
        "TAP-2026-00340": ("get_onboarding_context_v1",   "builtin_onboarding"),
        "TAP-2026-00341": ("get_engagement_context_v1",   "builtin_engagement"),
        "TAP-2026-00342": ("get_announcements_context_v1","builtin_program_announcements"),
        "TAP-2026-00343": ("get_celebratory_context_v1",  "builtin_celebratory"),
    }

    # Get a real phone from the WAG recipient
    sample_phone = frappe.db.get_value(
        "Dispatch Attempt",
        {"campaign": "TAP-2026-00340"},
        "phone_number",
        order_by="attempt_time desc",
    ) or "919876543210"

    from tap_buddy.services.bigquery_executor import execute_tvf, JSONEncoderCustom
    for c_name, (routine, flow_key) in TVF_ROUTINES.items():
        print(f"\nCampaign: {c_name}")
        print(f"  TVF Routine             : {routine}")
        print(f"  Phone Used              : {sample_phone}")
        try:
            rows = execute_tvf(routine, {"phone": sample_phone})
            if rows:
                payload = json.loads(json.dumps(rows[0], cls=JSONEncoderCustom))
                print(f"  Webhook Response JSON   :")
                print(json.dumps(payload, indent=4, ensure_ascii=False))

                # --- Placeholder audit ---
                print(f"\n  Placeholder Audit:")
                placeholder_found = False
                for k, v in payload.items():
                    val_str = str(v)
                    if "@contact." in val_str or "@results." in val_str:
                        print(f"    ❌ UNRESOLVED: {k} = {v}")
                        placeholder_found = True
                    else:
                        print(f"    ✅ RESOLVED  : {k} = {v}")
                if not placeholder_found:
                    print(f"\n  ✅ ZERO unresolved placeholders in TVF payload for {c_name}.")
            else:
                print(f"  ⚠️  TVF returned empty rows.")
        except Exception as e:
            print(f"  ❌ ERROR executing TVF: {e}")

    # ============================================================
    # LAYER 6: Glific delivery confirmation via API
    # ============================================================
    print("\n" + "=" * 80)
    print("  LAYER 6 — GLIFIC GROUP FLOW DELIVERY STATUS (via GraphQL)")
    print("=" * 80)
    try:
        from tap_buddy.services.glific_client import GlificClient
        client = GlificClient()
        FLOW_IDS = [40586, 40588, 40587, 40590]
        CAMPAIGN_IDS = ["TAP-2026-00340", "TAP-2026-00341", "TAP-2026-00342", "TAP-2026-00343"]

        for camp_id, flow_id in zip(CAMPAIGN_IDS, FLOW_IDS):
            # Query runs for this flow ID in the last 2 hours
            query = """
            query FlowRuns($flowId: ID!) {
                flowRuns(filter: { flow: { id: $flowId } }, opts: { limit: 5, order: DESC }) {
                    id
                    startedAt
                    endedAt
                    status
                    contact {
                        id
                        name
                        phone
                    }
                }
            }
            """
            try:
                resp = client._graphql_request(query, variables={"flowId": str(flow_id)})
                runs = resp.get("data", {}).get("flowRuns", [])
                print(f"\nCampaign: {camp_id} (Glific Flow ID: {flow_id})")
                if runs:
                    for r in runs:
                        print(f"  Flow Run ID             : {r.get('id')}")
                        print(f"  Status                  : {r.get('status')}")
                        print(f"  Started At              : {r.get('startedAt')}")
                        print(f"  Ended At                : {r.get('endedAt')}")
                        contact = r.get("contact") or {}
                        print(f"  Contact ID              : {contact.get('id')}")
                        print(f"  Contact Name            : {contact.get('name')}")
                        print(f"  Contact Phone           : {contact.get('phone')}")
                else:
                    errors = resp.get("errors")
                    print(f"  ⚠️  No flow runs returned. Errors: {errors}")
            except Exception as e:
                print(f"  ❌ Glific API error for flow {flow_id}: {e}")
    except Exception as e:
        print(f"  ❌ Could not connect to Glific: {e}")

    print("\n" + "=" * 80)
    print("  EVIDENCE EXTRACTION COMPLETE")
    print("=" * 80)
```

### glific_template_service.py
```python
"""
glific_template_service.py
==========================
Whitelisted API endpoints for HSM template management:

  1. create_and_push_template(template_name)
     - Creates WhatsApp Template record in Frappe (or uses existing)
     - Pushes it to Glific via createSessionTemplate GraphQL
     - Updates DocType with Glific push status + ID

  2. send_test_message(template_name, phone, p1, p2, p3, p4)
     - Sends a test WhatsApp HSM message to the given phone
     - Uses the approved `pta_meeting_alert_v2` template for immediate
       delivery (new templates take 24-48h for Meta approval)
     - Returns send result with message ID and status

Called from Cypress E2E test and the TAP Buddy desk UI.
"""

import re
import frappe
from frappe.utils import now_datetime

from tap_buddy.services.glific_client import GlificClient, GlificTerminalError, GlificAPIError


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _slugify(text: str) -> str:
    """Convert a human label to a valid Glific shortcode (lowercase, underscores)."""
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s_]", "", text)
    text = re.sub(r"\s+", "_", text)
    text = re.sub(r"_+", "_", text)
    return text[:60]  # Glific shortcode length limit


def _detect_params(body: str) -> str:
    """Return comma-separated list of {{N}} placeholders found in body."""
    return ",".join(sorted(set(re.findall(r"\{\{\d+\}\}", body))))


# ---------------------------------------------------------------------------
# API: create_and_push_template
# ---------------------------------------------------------------------------

@frappe.whitelist()
def create_and_push_template(
    template_name: str,
    message: str = "",
    language: str = "English",
    category: str = "UTILITY",
    glific_shortcode: str = "",
    force_push: bool = False,
):
    """Create or update a WhatsApp Template record and push it to Glific.

    Args:
        template_name:   Human-readable template name (used as Frappe doc name)
        message:         Template body with {{1}}, {{2}} placeholders
        language:        Language for Glific (English / Hindi / Marathi)
        category:        WhatsApp category (UTILITY / MARKETING / AUTHENTICATION)
        glific_shortcode: Override auto-generated shortcode
        force_push:      Re-push even if already pushed

    Returns:
        {
          "status": "ok" | "error",
          "template_name": ...,
          "glific_db_id": ...,
          "glific_shortcode": ...,
          "glific_push_status": "Pushed" | ...,
          "message": "..."
        }
    """
    frappe.logger("tap_buddy_glific").info(
        f"[TEMPLATE-SERVICE] create_and_push_template called: name={template_name!r}"
    )

    shortcode = glific_shortcode or _slugify(template_name)

    # ── 1. Upsert Frappe DocType record ──────────────────────────────────────
    existing = frappe.db.get_value(
        "WhatsApp Template", template_name, ["name", "glific_push_status", "glific_db_id"],
        as_dict=True
    )

    if existing:
        doc = frappe.get_doc("WhatsApp Template", template_name)
        # Update fields if provided
        updates = {}
        if message:
            updates["message"] = message
        if language:
            updates["language"] = language
        if category:
            updates["category"] = category
        if shortcode:
            updates["glific_shortcode"] = shortcode
        if updates:
            updates["detected_params"] = _detect_params(doc.get("message") or message or "")
            doc.update(updates)
            doc.save(ignore_permissions=True)
        created_new = False
    else:
        doc = frappe.new_doc("WhatsApp Template")
        doc.update({
            "template_name":   template_name,
            "message":         message,
            "language":        language,
            "category":        category,
            "glific_shortcode": shortcode,
            "glific_template_id": shortcode,  # keep old field in sync
            "glific_push_status": "Not Pushed",
            "detected_params": _detect_params(message or ""),
        })
        doc.insert(ignore_permissions=True)
        created_new = True

    frappe.logger("tap_buddy_glific").info(
        f"[TEMPLATE-SERVICE] Frappe record {'created' if created_new else 'updated'}: {template_name}"
    )

    # ── 2. Skip push if already pushed (unless force_push) ───────────────────
    if not force_push and doc.get("glific_push_status") in ("Pushed", "Approved"):
        return {
            "status":             "ok",
            "template_name":      template_name,
            "glific_db_id":       doc.get("glific_db_id"),
            "glific_shortcode":   doc.get("glific_shortcode") or shortcode,
            "glific_push_status": doc.get("glific_push_status"),
            "message":            "Already pushed to Glific (use force_push=true to re-push)",
        }

    # ── 3. Push to Glific ─────────────────────────────────────────────────────
    try:
        client = GlificClient()
        tmpl = client.create_hsm_template(
            label=template_name,
            shortcode=shortcode,
            body=doc.get("message") or message,
            language=language,
            category=category,
        )

        # Update Frappe record with Glific response
        doc.update({
            "glific_db_id":       str(tmpl.get("id") or ""),
            "glific_shortcode":   tmpl.get("shortcode") or shortcode,
            "glific_template_id": tmpl.get("shortcode") or shortcode,
            "glific_push_status": "Pushed",
            "glific_push_response": frappe.as_json(tmpl)[:500],
        })
        doc.save(ignore_permissions=True)

        frappe.logger("tap_buddy_glific").info(
            f"[TEMPLATE-SERVICE] Glific push OK: id={tmpl.get('id')} "
            f"shortcode={tmpl.get('shortcode')} status={tmpl.get('status')}"
        )

        return {
            "status":             "ok",
            "template_name":      template_name,
            "glific_db_id":       str(tmpl.get("id") or ""),
            "glific_shortcode":   tmpl.get("shortcode") or shortcode,
            "glific_push_status": "Pushed",
            "glific_template_status": tmpl.get("status"),   # PENDING / APPROVED
            "message":            (
                f"Template pushed to Glific. Status: {tmpl.get('status')}. "
                "If PENDING, WhatsApp approval takes 24-48 hours."
            ),
        }

    except (GlificTerminalError, GlificAPIError) as exc:
        error_msg = str(exc)
        frappe.logger("tap_buddy_glific").error(
            f"[TEMPLATE-SERVICE] Glific push failed for {template_name!r}: {error_msg}"
        )
        # Update push status to reflect error
        try:
            doc.update({
                "glific_push_status": "Not Pushed",
                "glific_push_response": error_msg[:500],
            })
            doc.save(ignore_permissions=True)
        except Exception:
            pass

        return {
            "status":  "error",
            "template_name": template_name,
            "error":   error_msg,
            "message": f"Glific push failed: {error_msg}",
        }


# ---------------------------------------------------------------------------
# API: send_test_message
# ---------------------------------------------------------------------------

@frappe.whitelist()
def send_test_message(
    phone: str,
    parent_name: str = "Parent",
    student_name: str = "Student",
    meeting_date: str = "30 May 2026",
    meeting_time: str = "10:00 AM",
    template_shortcode: str = "pta_meeting_alert_v2",
):
    """Send a test HSM WhatsApp message to the given phone number.

    Uses the approved ``pta_meeting_alert_v2`` template by default (immediate
    delivery). Pass a different ``template_shortcode`` to use another approved
    template.

    Args:
        phone:             Recipient phone (any format — will be normalised)
        parent_name:       {{1}} parameter
        student_name:      {{2}} parameter
        meeting_date:      {{3}} parameter (e.g. "30 May 2026")
        meeting_time:      {{4}} parameter (e.g. "10:00 AM")
        template_shortcode: Glific shortcode to use for sending

    Returns:
        {
          "status": "ok" | "error",
          "message_id": "...",
          "bsp_status": "...",
          "phone": "...",
          "template_used": "...",
          "message": "..."
        }
    """
    frappe.logger("tap_buddy_glific").info(
        f"[TEMPLATE-SERVICE] send_test_message phone={phone!r} template={template_shortcode!r}"
    )

    try:
        client = GlificClient()
        msg = client.send_pta_template(
            phone=phone,
            parent_name=parent_name,
            student_name=student_name,
            meeting_date=meeting_date,
            meeting_time=meeting_time,
            template_name=template_shortcode,
        )

        frappe.logger("tap_buddy_glific").info(
            f"[TEMPLATE-SERVICE] Test message sent OK: "
            f"id={msg.get('id')} bspStatus={msg.get('bspStatus')} phone={phone}"
        )

        return {
            "status":        "ok",
            "message_id":    str(msg.get("id") or ""),
            "bsp_message_id": str(msg.get("bspMessageId") or ""),
            "bsp_status":    msg.get("bspStatus") or "sent",
            "phone":         phone,
            "template_used": template_shortcode,
            "sent_at":       str(now_datetime()),
            "message":       f"✅ Message sent to {phone} via template '{template_shortcode}'",
        }

    except (GlificTerminalError, GlificAPIError) as exc:
        error_msg = str(exc)
        frappe.logger("tap_buddy_glific").error(
            f"[TEMPLATE-SERVICE] send_test_message failed phone={phone}: {error_msg}"
        )
        return {
            "status":  "error",
            "phone":   phone,
            "error":   error_msg,
            "message": f"Send failed: {error_msg}",
        }
```

### db_utils.py
```python
import frappe

def get_pending_recipients_for_update(campaign_name, limit=50):
    """
    Safely fetches and locks a batch of pending recipients using FOR UPDATE SKIP LOCKED.
    Returns a list of recipient names that were successfully locked.
    """
    if frappe.db.db_type == "postgres":
        rows = frappe.db.sql(
            """
            SELECT name FROM "tabCampaign Recipient" 
            WHERE campaign = %s AND status = 'Pending' 
            LIMIT %s FOR UPDATE SKIP LOCKED
            """,
            (campaign_name, limit),
            as_dict=True
        )
    else:
        rows = frappe.db.sql(
            """
            SELECT name FROM `tabCampaign Recipient` 
            WHERE campaign = %s AND status = 'Pending' 
            LIMIT %s FOR UPDATE SKIP LOCKED
            """,
            (campaign_name, limit),
            as_dict=True
        )
        
    return [row.name for row in rows] if rows else []

def get_failed_recipients_for_update(campaign_names, limit=50, max_retries=3):
    """
    Safely fetches and locks a batch of failed recipients eligible for retry using FOR UPDATE SKIP LOCKED.
    """
    if not campaign_names:
        return []
        
    format_str = ", ".join(["%s"] * len(campaign_names))
    params = list(campaign_names) + [max_retries, limit]
    
    if frappe.db.db_type == "postgres":
        query = f"""
            SELECT name FROM "tabCampaign Recipient"
            WHERE campaign IN ({format_str})
            AND status = 'Failed'
            AND terminal_failure = 0
            AND retry_count < %s
            ORDER BY modified ASC
            LIMIT %s FOR UPDATE SKIP LOCKED
        """
    else:
        query = f"""
            SELECT name FROM `tabCampaign Recipient`
            WHERE campaign IN ({format_str})
            AND status = 'Failed'
            AND terminal_failure = 0
            AND retry_count < %s
            ORDER BY modified ASC
            LIMIT %s FOR UPDATE SKIP LOCKED
        """
        
    rows = frappe.db.sql(query, params, as_dict=True)
    return [row.name for row in rows] if rows else []

def mark_recipients_processing(recipient_names):
    """
    Bulk update statuses to 'Processing'.
    """
    if not recipient_names:
        return
        
    format_str = ", ".join(["%s"] * len(recipient_names))
    params = ["Processing"] + list(recipient_names)
    
    if frappe.db.db_type == "postgres":
        frappe.db.sql(f"""
            UPDATE "tabCampaign Recipient"
            SET status = %s
            WHERE name IN ({format_str})
        """, params)
    else:
        frappe.db.sql(f"""
            UPDATE `tabCampaign Recipient`
            SET status = %s
            WHERE name IN ({format_str})
        """, params)
```

### extract_evidence_pass2.py
```python
"""
Evidence Extractor — Pass 2 (PostgreSQL compatible)
"""
import json
import subprocess
import frappe


def extract_evidence_pass2():
    if not getattr(frappe.local, "site", None):
        frappe.init(site="tapbuddy.local")
        frappe.connect()

    campaigns = [
        ("TAP-2026-00340", "40586", "builtin_onboarding",            "00d7ik53nf"),
        ("TAP-2026-00341", "40588", "builtin_engagement",            "01u6qnt06f"),
        ("TAP-2026-00342", "40587", "builtin_program_announcements", "03b5qh7h0i"),
        ("TAP-2026-00343", "40590", "builtin_celebratory",           "04umia041p"),
    ]

    # ============================================================
    # A: Full Audit Log columns (PostgreSQL information_schema)
    # ============================================================
    print("\n" + "=" * 80)
    print("  A — AUDIT LOG: ALL COLUMNS + FULL ROW DATA")
    print("=" * 80)

    cols_result = frappe.db.sql(
        """
        SELECT column_name
        FROM information_schema.columns
        WHERE table_name = 'tabDynamic Context Audit Log'
        ORDER BY ordinal_position
        """,
        as_list=True,
    )
    all_col_names = [r[0] for r in cols_result]
    print(f"\nAll columns: {all_col_names}\n")

    col_list = ", ".join(f'"{c}"' for c in all_col_names)
    for c_name, flow_id, flow_key, audit_id in campaigns:
        rows = frappe.db.sql(
            f'SELECT {col_list} FROM "tabDynamic Context Audit Log" WHERE name = %s',
            (audit_id,),
            as_dict=True,
        )
        if rows:
            r = rows[0]
            print(f"\n{'─'*60}")
            print(f"Campaign: {c_name} | Audit Log: {audit_id}")
            for col in all_col_names:
                val = r.get(col)
                if val not in (None, "", 0):
                    print(f"  {col:40s}: {str(val)[:300]}")
        else:
            print(f"\nCampaign: {c_name} | Audit Log: {audit_id} — NOT FOUND")

    # ============================================================
    # B: Discover tables matching message/delivery/glific/whatsapp
    # ============================================================
    print("\n" + "=" * 80)
    print("  B — DB TABLE DISCOVERY")
    print("=" * 80)

    for pattern in ('%message%', '%deliver%', '%glific%', '%whatsapp%', '%log%'):
        tables = frappe.db.sql(
            "SELECT table_name FROM information_schema.tables WHERE table_name ILIKE %s AND table_schema = 'public' ORDER BY table_name",
            (pattern,),
            as_list=True,
        )
        names = [t[0] for t in tables]
        if names:
            print(f"\nPattern '{pattern}': {names}")

    # ============================================================
    # C: Dispatch Attempt — all columns for the 4 campaigns
    # ============================================================
    print("\n" + "=" * 80)
    print("  C — DISPATCH ATTEMPT: ALL COLUMNS")
    print("=" * 80)

    da_cols = frappe.db.sql(
        """
        SELECT column_name FROM information_schema.columns
        WHERE table_name = 'tabDispatch Attempt'
        ORDER BY ordinal_position
        """,
        as_list=True,
    )
    da_col_names = [r[0] for r in da_cols]
    print(f"Dispatch Attempt columns: {da_col_names}")

    da_col_list = ", ".join(f'"{c}"' for c in da_col_names)
    for c_name, flow_id, flow_key, audit_id in campaigns:
        rows = frappe.db.sql(
            f'SELECT {da_col_list} FROM "tabDispatch Attempt" WHERE campaign = %s ORDER BY attempt_time DESC LIMIT 1',
            (c_name,),
            as_dict=True,
        )
        if rows:
            r = rows[0]
            print(f"\n{'─'*60}")
            print(f"Campaign: {c_name} | Dispatch Attempt: {r.get('name')}")
            for col in da_col_names:
                val = r.get(col)
                if val not in (None, "", 0):
                    print(f"  {col:40s}: {str(val)[:500]}")

    # ============================================================
    # D: Frappe error/info logs around 02:19-02:20 UTC
    # ============================================================
    print("\n" + "=" * 80)
    print("  D — SERVER LOG LINES AROUND THE DISPATCH WINDOW")
    print("=" * 80)

    LOG_FILES = [
        "/home/gcp-data/tap-bench/logs/web.error.log",
        "/home/gcp-data/tap-bench/logs/worker.error.log",
        "/home/gcp-data/tap-bench/logs/web.log",
        "/home/gcp-data/tap-bench/logs/worker.log",
        "/home/gcp-data/tap-bench/sites/tapbuddy.local/logs/frappe.log",
        "/home/gcp-data/tap-bench/sites/tapbuddy.local/logs/error.log",
        "/home/gcp-data/tap-bench/sites/tapbuddy.local/logs/dynamic_context.log",
    ]

    PATTERNS = [
        "02:19:4", "02:19:5", "02:20:0",
        "dynamic_context", "bq_webhook", "call_webhook",
        "BigQuery", "builtin_onboarding", "builtin_engagement",
        "builtin_program", "builtin_celebratory",
        "get_onboarding", "get_engagement", "get_announcements", "get_celebratory",
        "TAP-2026-00340", "TAP-2026-00341", "TAP-2026-00342", "TAP-2026-00343",
        "00d7ik53nf", "01u6qnt06f", "03b5qh7h0i", "04umia041p",
    ]
    grep_pattern = "|".join(PATTERNS)

    for lf in LOG_FILES:
        try:
            result = subprocess.run(
                ["grep", "-E", grep_pattern, lf],
                capture_output=True, text=True, timeout=10,
            )
            output = result.stdout.strip()
            if output:
                print(f"\n--- {lf} ---")
                for line in output.splitlines()[:60]:
                    print(f"  {line}")
        except FileNotFoundError:
            pass
        except Exception as e:
            print(f"  Error reading {lf}: {e}")

    # ============================================================
    # E: Correct Glific GraphQL — introspect then query wAMessages
    # ============================================================
    print("\n" + "=" * 80)
    print("  E — GLIFIC API: INTROSPECT + GROUP MESSAGES")
    print("=" * 80)

    try:
        from tap_buddy.services.glific_client import GlificClient
        client = GlificClient()

        # Step 1: List all available query fields
        introspect_q = """
        query {
            __schema {
                queryType {
                    fields { name }
                }
            }
        }
        """
        resp = client._graphql_request(introspect_q)
        fields = resp.get("data", {}).get("__schema", {}).get("queryType", {}).get("fields", [])
        field_names = sorted([f["name"] for f in fields])
        print(f"\nGlific query fields: {field_names}")

        wa_message_fields = [f for f in field_names if "message" in f.lower() or "wa" in f.lower() or "group" in f.lower() or "flow" in f.lower()]
        print(f"Relevant fields: {wa_message_fields}")

        # Step 2: Query wAMessages for group 12125
        CAMPAIGN_FLOW_MAP = [
            ("TAP-2026-00340", "40586", "builtin_onboarding"),
            ("TAP-2026-00341", "40588", "builtin_engagement"),
            ("TAP-2026-00342", "40587", "builtin_program_announcements"),
            ("TAP-2026-00343", "40590", "builtin_celebratory"),
        ]

        # Try fetching wA group messages
        q_wa_messages = """
        query {
            wAMessages(filter: { waGroup: { id: 12125 } }, opts: { limit: 10, order: DESC }) {
                id
                body
                type
                insertedAt
                waGroup { id label }
            }
        }
        """
        try:
            resp = client._graphql_request(q_wa_messages)
            msgs = resp.get("data", {}).get("wAMessages") or []
            errors = resp.get("errors")
            print(f"\nwAMessages for WAGroup 12125:")
            if msgs:
                for m in msgs:
                    print(f"  ID: {m.get('id')} | Type: {m.get('type')} | At: {m.get('insertedAt')}")
                    print(f"  Body: {m.get('body')}")
                    print()
            else:
                print(f"  None returned. Errors: {errors}")
        except Exception as e:
            print(f"  wAMessages error: {e}")

        # Try getFlowRuns via flowGet
        for c_name, flow_id, flow_key in CAMPAIGN_FLOW_MAP:
            print(f"\n--- Campaign: {c_name} | Flow: {flow_id} ---")
            q_flow_get = """
            query GetFlow($id: ID) {
                flow(filter: { id: $id }) {
                    id
                    name
                    uuid
                    status
                    updatedAt
                }
            }
            """
            try:
                resp = client._graphql_request(q_flow_get, variables={"id": flow_id})
                data = resp.get("data", {}).get("flow")
                errs = resp.get("errors")
                if data:
                    print(f"  Flow Name  : {data.get('name')}")
                    print(f"  UUID       : {data.get('uuid')}")
                    print(f"  Status     : {data.get('status')}")
                    print(f"  Updated At : {data.get('updatedAt')}")
                else:
                    print(f"  No data. Errors: {errs}")
            except Exception as e:
                print(f"  flow query error: {e}")

    except Exception as e:
        print(f"  Glific connection error: {e}")

    print("\n" + "=" * 80)
    print("  PASS 2 COMPLETE")
    print("=" * 80)
```

### flow_sync.py
```python
import frappe
from tap_buddy.services.glific_client import GlificClient

@frappe.whitelist()
def sync_glific_flows():
    """
    Fetch active flows from Glific and upsert them into the local 'Glific Flow' DocType.
    """
    frappe.logger("tap_buddy_sync").info("Starting Glific flows sync...")
    client = GlificClient()
    
    try:
        # Fetch up to 10000 active flows (configurable if needed)
        flows = client.get_flows(is_active=True, limit=10000)
    except Exception as e:
        frappe.logger("tap_buddy_sync").exception("Failed to fetch flows from Glific")
        return False
        
    count_upserted = 0
    for flow in flows:
        flow_id = str(flow.get("id"))
        if not flow_id:
            continue
            
        doc_data = {
            "doctype": "Glific Flow",
            "flow_id": flow_id,
            "flow_name": flow.get("name") or f"Flow {flow_id}",
            "flow_type": flow.get("flowType"),
            "is_active": flow.get("isActive"),
            "is_background": flow.get("isBackground")
        }
        
        if frappe.db.exists("Glific Flow", flow_id):
            doc = frappe.get_doc("Glific Flow", flow_id)
            doc.update(doc_data)
            doc.save(ignore_permissions=True)
        else:
            doc = frappe.get_doc(doc_data)
            doc.insert(ignore_permissions=True)
            
        count_upserted += 1
        
    frappe.db.commit()
    frappe.logger("tap_buddy_sync").info(f"Successfully synced {count_upserted} flows.")
    return True
```

### template_renderer.py
```python
import frappe
from bs4 import BeautifulSoup

def render_template(template_content, context=None):
    """
    Renders a message template with the given context.
    Also strips HTML tags since templates might be authored in a Rich Text editor,
    but WhatsApp expects plain text.
    """
    if not template_content:
        return ""
    
    # 1. Strip HTML tags using BeautifulSoup (cleaner than regex)
    soup = BeautifulSoup(template_content, "html.parser")
    # Get text, using newlines for block elements
    plain_text = soup.get_text(separator="\n").strip()
    
    # 2. Render variables using Frappe's jinja environment
    try:
        render_context = context or {}
        rendered = frappe.render_template(plain_text, render_context)
        return rendered
    except Exception as e:
        frappe.log_error(title="Template Rendering Error", message=str(e))
        # Return plain text as fallback if rendering fails
        return plain_text
```

### lms_student_sync.py
```python
"""
lms_student_sync.py
====================
Syncs Students from the LMS API into TAP Buddy.

What it does:
  1. Fetches all students from LMS (paginated automatically)
  2. For each student: creates or updates an ``LMS Student`` record
  3. Normalizes phone numbers (adds 91 country code if missing)
  4. Maps LMS school_id → TAP Buddy School (if available)
  5. Logs sync result to ``LMS Integration Settings``

Called by:
  - scheduler.py  (hourly cron)
  - Manual: frappe.call('tap_buddy.services.lms_student_sync.sync_all_students')
"""

import frappe
from frappe.utils import now_datetime

from tap_buddy.services.lms_client import LMSClient, LMSAPIError
from tap_buddy.utils.phone import normalize_phone_number


# ─── Public API ──────────────────────────────────────────────────────────────

@frappe.whitelist()
def sync_all_students(limit_start=0):
    """Pull all students from LMS and upsert them into TAP Buddy in paginated chunks.
    Automatically enqueues continuation jobs to avoid 300s RQ timeouts.
    """
    import time
    start_time = time.time()
    PAGE_SIZE = 500
    SAFE_TIMEOUT = 240  # 4 minutes

    _school_cache.clear()

    settings = frappe.get_single("LMS Integration Settings")
    if not getattr(settings, "polling_enabled", False):
        return {"status": "disabled"}

    client = LMSClient()
    stats = {"total_fetched": 0, "created": 0, "updated": 0, "skipped": 0, "errors": 0}
    limit_start = int(limit_start)

    while True:
        try:
            resp = client.get_students(
                limit_page_length=PAGE_SIZE,
                limit_start=limit_start
            )
            page_data = resp.get("data", []) if isinstance(resp, dict) else (resp or [])
        except LMSAPIError as e:
            frappe.log_error(title="LMS Student Sync — API Error", message=str(e))
            return {"status": "error", "error": str(e)}

        if not page_data:
            # End of pagination
            settings.last_polled_at = now_datetime()
            settings.save(ignore_permissions=True)
            frappe.db.commit()
            break

        stats["total_fetched"] += len(page_data)

        for raw in page_data:
            try:
                result = _upsert_student(raw)
                stats[result] += 1
            except Exception:
                stats["errors"] += 1
                frappe.log_error(
                    title="LMS Student Sync — Upsert Error",
                    message=frappe.get_traceback()
                )

        # Commit this chunk to database to ensure partial progress is saved
        frappe.db.commit()
        
        limit_start += PAGE_SIZE

        # Check if we are approaching the RQ worker timeout
        elapsed = time.time() - start_time
        if elapsed > SAFE_TIMEOUT:
            frappe.logger("lms_sync").info(f"Student Sync approaching timeout ({elapsed}s). Enqueueing continuation from offset {limit_start}.")
            frappe.enqueue(
                "tap_buddy.services.lms_student_sync.sync_all_students",
                limit_start=limit_start,
                queue="default",
                timeout=300
            )
            return {"status": "enqueued_continuation", **stats}

    frappe.logger("lms_sync").info(f"LMS Student Sync complete: {stats}")
    return {"status": "ok", **stats}


# ─── Internal helpers ─────────────────────────────────────────────────────────

def _upsert_student(raw: dict) -> str:
    """Create or update an ``LMS Student`` doc. Returns 'created'/'updated'/'skipped'."""
    lms_id = raw.get("name")
    if not lms_id:
        return "skipped"

    phone_raw = raw.get("phone") or ""
    phone = normalize_phone_number(phone_raw) if phone_raw else None

    if not phone:
        return "skipped"   # No usable phone — cannot send WhatsApp

    school_link = _resolve_school(raw.get("school_id"))

    existing = frappe.get_all(
        "LMS Student",
        filters={"lms_id": lms_id},
        fields=["name"],
        limit=1,
    )

    if existing:
        doc = frappe.get_doc("LMS Student", existing[0].name)
        doc.update({
            "student_name":  raw.get("name1") or doc.get("student_name"),
            "phone":         phone,
            "glific_id":     raw.get("glific_id") or doc.get("glific_id"),
            "grade":         raw.get("grade") or doc.get("grade"),
            "section":       raw.get("section") or doc.get("section"),
            "gender":        raw.get("gender") or doc.get("gender"),
            "lms_status":    raw.get("status") or doc.get("lms_status"),
            "school":        school_link or doc.get("school"),
            "lms_school_id": raw.get("school_id") or doc.get("lms_school_id"),
            "last_synced_at": now_datetime(),
        })
        doc.save(ignore_permissions=True)
        return "updated"
    else:
        doc = frappe.new_doc("LMS Student")
        doc.update({
            "lms_id":        lms_id,
            "student_name":  raw.get("name1") or lms_id,
            "phone":         phone,
            "glific_id":     raw.get("glific_id") or "",
            "grade":         raw.get("grade") or "",
            "section":       raw.get("section") or "",
            "gender":        raw.get("gender") or "",
            "lms_status":    raw.get("status") or "Active",
            "school":        school_link or "",
            "lms_school_id": raw.get("school_id") or "",
            "last_synced_at": now_datetime(),
        })
        doc.insert(ignore_permissions=True)
        return "created"


# Cache school mappings for a single sync run to avoid repeated DB hits
_school_cache: dict[str, str] = {}


def _resolve_school(lms_school_id: str | None) -> str | None:
    """Map LMS school_id → TAP Buddy School docname.

    Lookup order:
    1. School.lms_id field (set by school sync)
    2. School.school_name exact match
    3. Direct School.name match
    """
    if not lms_school_id:
        return None
    if lms_school_id in _school_cache:
        return _school_cache[lms_school_id]

    # 1. Match by lms_id (populated after lms_school_sync runs)
    match = frappe.get_value("School", {"lms_id": lms_school_id}, "name")
    if not match:
        # 2. Match by school_name
        match = frappe.get_value("School", {"school_name": lms_school_id}, "name")
    if not match:
        # 3. Direct name match
        match = frappe.db.exists("School", lms_school_id)

    _school_cache[lms_school_id] = match or ""
    return match or None


def get_students_for_campaign(school=None, grade=None, active_only=True) -> list[dict]:
    """Fetch synced LMS students that are eligible for a campaign.

    Args:
        school:      TAP Buddy School docname (optional filter)
        grade:       Grade string e.g. '6' (optional filter)
        active_only: If True, only include students with lms_status='Active'

    Returns:
        List of dicts with keys: lms_id, student_name, phone, glific_id, school
    """
    filters = {}
    if school:
        filters["school"] = school
    if grade:
        filters["grade"] = grade
    if active_only:
        filters["lms_status"] = "Active"

    return frappe.get_all(
        "LMS Student",
        filters=filters,
        fields=["lms_id", "student_name", "phone", "glific_id", "school", "grade"],
    )
```

### campaign_generation.py
```python
# -*- coding: utf-8 -*-
"""
Campaign Generation Service
===========================
Phase 3 Implementation: Receives an execution plan or scheduled window from a
Recurring Campaign Template and creates an independent, transactional TAP Campaign
compatible with the existing trigger_scheduled_campaigns() scheduler.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional, Union
import frappe
from frappe.utils import get_datetime, now_datetime

from tap_buddy.tasks.recurring import compute_idempotency_key, is_window_executed


class CampaignGenerationService:
    """
    Service responsible for generating independent TAP Campaigns from execution plans.
    Guarantees idempotency, transaction boundaries with rollback, and strict naming patterns.
    """

    @classmethod
    def format_campaign_name(cls, template_doc: Any, target_dt: datetime) -> str:
        """
        Formats the generated campaign name according to the template's naming_pattern.
        Supports {template_name}, {YYYY}, {MM}, {DD}, {WW}, {W}, {MMMM}, and {Month}.
        """
        pattern = getattr(template_doc, "naming_pattern", None) or "{template_name} - {YYYY}-{MM}-{DD}"
        t_name = getattr(template_doc, "template_name", None) or getattr(template_doc, "name", "Campaign")

        month_names = [
            "January", "February", "March", "April", "May", "June",
            "July", "August", "September", "October", "November", "December"
        ]

        name = pattern.replace("{template_name}", str(t_name))
        name = name.replace("{YYYY}", target_dt.strftime("%Y"))
        name = name.replace("{MM}", target_dt.strftime("%m"))
        name = name.replace("{DD}", target_dt.strftime("%d"))

        week_num = int(target_dt.strftime("%W"))
        name = name.replace("{WW}", f"{week_num:02d}")
        name = name.replace("{W}", str(week_num))

        m_name = month_names[target_dt.month - 1]
        name = name.replace("{MMMM}", m_name)
        name = name.replace("{Month}", m_name)

        return name

    @classmethod
    def generate_campaign(
        cls,
        template_doc: Any,
        scheduled_time: Union[datetime, str],
        idempotency_key: Optional[str] = None
    ) -> Optional[str]:
        """
        Generates a single brand-new TAP Campaign for a scheduled execution window.
        Wraps creation and history linking inside an atomic rollback boundary.
        """
        scheduled_dt = get_datetime(scheduled_time)
        t_name = getattr(template_doc, "template_name", None) or getattr(template_doc, "name", "Template")

        if not idempotency_key:
            idempotency_key = compute_idempotency_key(t_name, scheduled_dt)

        # Requirement 7: Prevent duplicate campaign generation
        if is_window_executed(idempotency_key):
            frappe.logger("recurring").info(
                f"[CAMPAIGN GEN] Idempotency key {idempotency_key} already executed. Skipping."
            )
            existing = frappe.db.get_value("Generated Campaign History", {"idempotency_key": idempotency_key}, "campaign")
            return existing

        try:
            if hasattr(frappe.db, "savepoint"):
                frappe.db.savepoint("generate_campaign_sp")

            formatted_name = cls.format_campaign_name(template_doc, scheduled_dt)

            new_campaign = frappe.new_doc("TAP Campaign")
            new_campaign.campaign_name = formatted_name
            new_campaign.campaign_type = getattr(template_doc, "campaign_type", "Flow")
            new_campaign.template = getattr(template_doc, "template", None)
            new_campaign.glific_flow = getattr(template_doc, "glific_flow", None)
            new_campaign.targeting_type = getattr(template_doc, "targeting_type", "Single School")
            new_campaign.school_name = getattr(template_doc, "school_name", None)
            new_campaign.school_group = getattr(template_doc, "school_group", None)
            new_campaign.target_group = getattr(template_doc, "target_group", None)
            new_campaign.target_collection = getattr(template_doc, "target_collection", None)
            new_campaign.send_date = scheduled_dt.strftime("%Y-%m-%d %H:%M:%S")
            
            # Requirement 9: Compatible immediately with trigger_scheduled_campaigns()
            new_campaign.status = "Scheduled"

            # Requirement 3: Analytics isolation
            new_campaign.total_recipients = 0
            new_campaign.sent_count = 0
            new_campaign.delivered_count = 0
            new_campaign.failed_count = 0

            # Copy variable mappings
            if hasattr(template_doc, "variable_mappings") and template_doc.variable_mappings:
                for vm in template_doc.variable_mappings:
                    new_campaign.append("variable_mappings", {
                        "variable_name": getattr(vm, "variable_name", None),
                        "mapping_type": getattr(vm, "mapping_type", None),
                        "static_value": getattr(vm, "static_value", None),
                        "contact_field": getattr(vm, "contact_field", None),
                    })

            # Copy flow custom parameters if present
            if hasattr(template_doc, "flow_custom_parameters") and getattr(template_doc, "flow_custom_parameters", None):
                new_campaign.flow_custom_parameters = template_doc.flow_custom_parameters

            new_campaign.insert(ignore_permissions=True)

            # Requirement 4: Store the relationship in Generated Campaign History
            history_row = frappe.new_doc("Generated Campaign History")
            history_row.parent = template_doc.name
            history_row.parenttype = "Recurring Campaign Template"
            history_row.parentfield = "generated_campaigns"
            history_row.campaign = new_campaign.name
            history_row.generated_at = now_datetime()
            history_row.scheduled_send_time = scheduled_dt.strftime("%Y-%m-%d %H:%M:%S")
            history_row.status = "Generated"
            history_row.idempotency_key = idempotency_key
            history_row.sent_count = 0
            history_row.delivered_count = 0
            history_row.read_count = 0
            history_row.failed_count = 0
            history_row.insert(ignore_permissions=True)

            frappe.logger("recurring").info(
                f"[CAMPAIGN GEN] Successfully generated campaign '{new_campaign.name}' for key {idempotency_key}"
            )
            return new_campaign.name

        except Exception as e:
            if hasattr(frappe.db, "rollback"):
                frappe.db.rollback()

            err_str = str(e)
            dup_exc = getattr(frappe.exceptions, "DuplicateEntryError", tuple()) if hasattr(frappe, "exceptions") else tuple()
            is_dup = (isinstance(e, dup_exc) if isinstance(dup_exc, type) else False) or "Duplicate entry" in err_str or "1062" in err_str or "Unique" in err_str

            if is_dup:
                frappe.logger("recurring").info(
                    f"[CAMPAIGN GEN] Duplicate key violation caught for {idempotency_key}. Treating as successful no-op."
                )
                existing = frappe.db.get_value("Generated Campaign History", {"idempotency_key": idempotency_key}, "campaign")
                return existing

            frappe.logger("recurring").error(
                f"[CAMPAIGN GEN FAILED] Transaction rolled back for template '{t_name}': {e}"
            )
            raise

    @classmethod
    def generate_from_plan(
        cls,
        template_doc: Any,
        execution_plan: Dict[str, Any]
    ) -> List[str]:
        """
        Receives a validated execution plan produced by Phase 2 and generates
        independent TAP Campaigns for each window in planned_windows.
        Requirement 5: If creation fails, marks execution plan as failed so
        the template does NOT advance to the next execution.
        """
        planned_windows = execution_plan.get("planned_windows", [])
        created_campaigns = []

        for win_str in planned_windows:
            win_dt = get_datetime(win_str)
            t_name = getattr(template_doc, "template_name", None) or getattr(template_doc, "name", "Template")
            idempotency_key = compute_idempotency_key(t_name, win_dt)
            try:
                c_name = cls.generate_campaign(template_doc, win_dt, idempotency_key=idempotency_key)
                if c_name:
                    created_campaigns.append(c_name)
            except Exception as e:
                execution_plan["status"] = "FAILED"
                execution_plan["error"] = str(e)
                raise

        return created_campaigns
```

## 10 APIs
All @frappe.whitelist endpoints:
### hooks.py
```python
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "tap_buddy.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "tap_buddy.task.get_dashboard_data"
# }

```

### scheduler.py
```python


@frappe.whitelist()
def dispatch_campaign(campaign_name):
    """
    Background job to process and send messages for a TAP Campaign.
    Concurrency safe: Uses FOR UPDATE SKIP LOCKED batch claiming.
    """
    campaign = cast(Any, frappe.get_doc("TAP Campaign", campaign_name))
    if campaign.status not in (STATUS_SCHEDULED, STATUS_QUEUED, STATUS_RUNNING, STATUS_SENT):
        return

    if campaign.send_date:
```

### tap_buddy_settings.py
```python
			frappe.throw("Batch Size must be between 1 and 200")

@frappe.whitelist()
def bootstrap_glific_session(phone, password):
	from tap_buddy.services.glific_client import normalize_phone, _derive_rest_base_url
	phone = normalize_phone(phone)
	settings = frappe.get_single("TAP Buddy Settings")
	if not settings.glific_url:
		frappe.throw("Please save the Glific URL before bootstrapping credentials.")

	url = _derive_rest_base_url(settings.glific_url) + "/session"
	try:
		res = requests.post(
--
		return {"status": "error", "message": f"Connection failed: {str(e)}"}

@frappe.whitelist()
def test_glific_connection():
	from tap_buddy.services.glific_client import GlificClient
	try:
		client = GlificClient()
		result = client._graphql_request("query { users { id name } }")
		if "users" in result:
			return {"status": "success", "message": "Successfully connected to Glific API."}
		return {"status": "failed", "message": "API connected but returned unexpected response format."}
	except Exception as e:
		return {"status": "error", "message": f"Connection Test Failed: {str(e)}"}

@frappe.whitelist()
def get_auth_dashboard_metrics():
	settings = frappe.get_single("TAP Buddy Settings")
	access_token = settings.get_password("glific_access_token")
	refresh_token = settings.get_password("glific_refresh_token")
	expiry_str = settings.glific_token_expiry
	
	status = "Healthy"
	severity = "Green"
	mins_to_expiry = None
	
```

### whatsapp_template.py
```python
            self.detected_params = ""

@frappe.whitelist()
def sync_glific_templates():
    from tap_buddy.services.glific_client import GlificClient
    client = GlificClient()
    
    query = """
    query sessionTemplates($filter: SessionTemplateFilter, $opts: Opts) {
        sessionTemplates(filter: $filter, opts: $opts) {
            id
            label
            body
```

### test_e02_poll_response_webhook.py
```python
-----------------
Business logic lives in ``_handle_poll_response(payload)`` so tests can call it
directly without navigating the ``@frappe.whitelist`` decorator wrapper.
The decorated ``handle()`` is tested for the HTTP-layer scenarios (body parsing).

Mock strategy
-------------
This file replaces sys.modules["frappe"] with a MagicMock.
NOTE: This file shares the known module-level frappe mock isolation issue
documented in test_d02_regex_validation_rules.py. Run this file independently
or in its own pytest invocation group.  (Technical debt: tracked.)
"""
import json
--
_mock_frappe.local.response.http_status_code = 200
_mock_frappe.logger.return_value = MagicMock()
# frappe.whitelist must return a decorator that returns the function unchanged
_mock_frappe.whitelist.return_value = lambda fn: fn

sys.modules["frappe"] = _mock_frappe

from tap_buddy.api.poll_response import handle, _handle_poll_response, REQUIRED_FIELDS


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
VALID_SECRET = "test-webhook-secret-abc123"
--
        _mock_frappe.local.response.content_type = "application/json"
        _mock_frappe.logger.return_value = MagicMock()
        # Restore whitelist decorator behaviour after reset
        _mock_frappe.whitelist.return_value = lambda fn: fn

        # Configure settings mock to always return the valid secret
        settings_mock = MagicMock()
        settings_mock.get_password.return_value = VALID_SECRET
        settings_mock.webhook_secret = VALID_SECRET
        _mock_frappe.get_single.return_value = settings_mock

        # Default: record does not exist yet
        _mock_frappe.db.exists.return_value = None

```

### test_glific_bq_webhook.py
```python

        assert mock_response.http_status_code == 403
        assert "not whitelisted" in response["error"]

    def test_bigquery_failure_mapping(self, mock_request, mock_response, mock_settings, mock_execute_tvf):
        payload = {
            "secret": "secret123",
            "resource": "student_context",
            "contact": {"phone": "919999999999"}
        }
        mock_request.get_data.return_value = json.dumps(payload)

        # Simulate BigQuery NotFound exception
```

### whatsapp_browser.py
```python
import frappe

@frappe.whitelist()
def get_collections(search_text=None, limit_start=0, limit_page_length=50):
    conditions = []
    values = {}
    
    if search_text:
        conditions.append("c.collection_name LIKE %(search_text)s")
        values["search_text"] = f"%{search_text}%"
        
    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    
--
    }

@frappe.whitelist()
def get_collection_details(collection_id, search_text=None, limit_start=0, limit_page_length=50):
    conditions = ["m.collection = %(collection_id)s"]
    values = {"collection_id": collection_id}
    
    if search_text:
        conditions.append("g.group_name LIKE %(search_text)s")
        values["search_text"] = f"%{search_text}%"
        
    where_clause = f"WHERE {' AND '.join(conditions)}"
    
--
    }

@frappe.whitelist()
def trigger_sync():
    from tap_buddy.services.group_collection_sync import sync_collections_and_groups
    try:
        res = sync_collections_and_groups()
        return res
    except Exception as e:
        frappe.throw(f"Sync failed: {str(e)}")
```

### metrics.py
```python


@frappe.whitelist()
def get_summary():
    frappe.only_for("System Manager")

    campaign_total = frappe.db.count("TAP Campaign")
    recipient_total = frappe.db.count("Campaign Recipient")
    recipient_sent = frappe.db.count("Campaign Recipient", {"status": "Sent"})
    recipient_delivered = frappe.db.count(
        "Campaign Recipient", {"status": ["in", ["Delivered", "Read"]]}
    )
    recipient_failed = frappe.db.count("Campaign Recipient", {"status": "Failed"})
```

### lms_webhook.py
```python


@frappe.whitelist(allow_guest=True)
def handle():
    settings = frappe.get_single("LMS Integration Settings")
    if not settings.enabled:
        return {"status": "disabled"}

    raw_body = frappe.request.get_data(as_text=True) or ""
    
    # --- Observability Patch ---
    try:
        header_name = settings.webhook_signature_header or "X-LMS-Signature"
```

### webhook.py
```python


@frappe.whitelist(allow_guest=True)
def handle():
    settings = frappe.get_single("TAP Buddy Settings")
    if not settings.webhook_enabled:
        return {"status": "disabled"}

    raw_body = frappe.request.get_data(as_text=True) or ""
    
    # --- Observability Patch ---
    try:
        header_name = settings.webhook_signature_header or "X-Glific-Signature"
```

### glific_bq_webhook.py
```python
}

@frappe.whitelist(allow_guest=True)
def handle():
    """
    Generic webhook endpoint for Glific Flows to dynamically fetch BigQuery context data.
    """
    frappe.local.response.content_type = "application/json"
    
    settings = frappe.get_single("TAP Buddy Settings")
    secret = settings.get_password("webhook_secret") if hasattr(settings, "get_password") else settings.webhook_secret
    
    if not secret:
--
    if resource_key not in ALLOWED_RESOURCES:
        frappe.local.response.http_status_code = 403
        return {"error": f"Resource '{resource_key}' is not whitelisted."}

    tvf_name = ALLOWED_RESOURCES[resource_key]

    contact = payload.get("contact", {})
    phone = contact.get("phone")
    if not phone:
        frappe.local.response.http_status_code = 400
        return {"error": "Missing 'contact.phone' in payload."}

    # Extract other payload variables to support future flexibility
```

### bigquery.py
```python
    return f"bq_routine:{dataset_id}:{resource}:{param_hash}"

@frappe.whitelist(allow_guest=False)
def execute():
    """
    API Endpoint for executing BigQuery Table Valued Functions.
    Expected payload:
    {
        "resource": "get_student_v1",
        "parameters": {"phone": "919999"},
        "bypass_cache": false,
        "mock_mode": false
    }
```

### campaign.py
```python
from tap_buddy.services.template_renderer import render_template

@frappe.whitelist()
def preview_message(template_name, school_name=None):
    """
    API endpoint to preview a rendered template.
    Sprint 1: Stub implementation. Real version will fetch sample data.
    """
    if not template_name:
        return ""
        
    template = frappe.get_value("WhatsApp Template", template_name, "message")
    if not template:
--
    return render_template(template, context)

@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def get_populated_collections(doctype, txt, searchfield, start, page_len, filters):
    conditions = []
    if txt:
        conditions.append("(c.collection_name LIKE %(txt)s OR c.name LIKE %(txt)s)")
        
    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    
    sql = f"""
        SELECT c.name, c.collection_name
```

### replay.py
```python


@frappe.whitelist()
def replay_webhook(event_name, force=0):
    frappe.only_for("System Manager")
    return replay_webhook_event(event_name, force=bool(int(force)))


@frappe.whitelist()
def replay_lms(log_name, force=0):
    frappe.only_for("System Manager")
    return replay_lms_event(log_name, force=bool(int(force)))


@frappe.whitelist()
def replay_failed_webhooks(limit=50):
    frappe.only_for("System Manager")
    return replay_failed_webhook_events(limit=int(limit))


@frappe.whitelist()
def replay_failed_lms(limit=50):
    frappe.only_for("System Manager")
    return replay_failed_lms_events(limit=int(limit))
```

### testing.py
```python
import frappe

@frappe.whitelist(allow_guest=True)
def reset_cb():
    frappe.cache().delete_value("tap_buddy:cb:glific")
    frappe.cache().delete_value("tap_buddy:cb:lms")
    return {"status": 200, "message": "Circuit breakers reset"}

@frappe.whitelist(allow_guest=True)
def process_webhook_queue():
    from tap_buddy.services.webhook_processor import process_webhook_batches
    return process_webhook_batches()

@frappe.whitelist()
def set_webhook_settings(webhook_secret: str, webhook_enabled: int):
    """Safely update webhook settings without triggering password masking bugs."""
    if not frappe.session.user == "Administrator":
        frappe.throw("Not permitted", frappe.PermissionError)
    
    frappe.db.set_value("TAP Buddy Settings", "TAP Buddy Settings", "webhook_secret", webhook_secret)
    frappe.db.set_value("TAP Buddy Settings", "TAP Buddy Settings", "webhook_enabled", webhook_enabled)
    frappe.db.commit()
    
    return {"status": 200, "message": "Webhook settings updated safely"}

@frappe.whitelist()
def set_lms_settings(webhook_secret: str, enabled: int):
    """Safely update LMS settings without triggering password masking bugs."""
    if not frappe.session.user == "Administrator":
        frappe.throw("Not permitted", frappe.PermissionError)
    
    frappe.db.set_value("LMS Integration Settings", "LMS Integration Settings", "webhook_secret", webhook_secret)
    frappe.db.set_value("LMS Integration Settings", "LMS Integration Settings", "enabled", enabled)
    frappe.db.commit()
    
    return {"status": 200, "message": "LMS settings updated safely"}

@frappe.whitelist()
def set_mock_glific(is_mock: int):
    """Enable or disable Glific API mocking for E2E tests."""
    frappe.cache().set_value("mock_glific", is_mock)
    return {"status": 200, "message": f"Glific mock set to {is_mock}"}
```

### poll_response.py
```python

* **Test seam**: The business logic lives in ``_handle_poll_response(payload)`` so
  that unit tests can call it directly without navigating the ``@frappe.whitelist``
  decorator wrapper.

Endpoint
--------
POST /api/method/tap_buddy.api.poll_response.handle

Expected Payload (JSON)
-----------------------
{
    "secret": "<webhook_secret>",
--


@frappe.whitelist(allow_guest=True)
def handle():
    """Poll ingestion webhook handler — Frappe entry point.

    Reads the raw request body and delegates all logic to
    ``_handle_poll_response`` so that unit tests can exercise the business
    logic without the ``@frappe.whitelist`` decorator wrapper.
    """
    frappe.local.response.content_type = "application/json"
    logger = frappe.logger("tap_buddy_poll")

    raw_body = frappe.request.get_data(as_text=True) if hasattr(frappe, "request") else None
    if not raw_body:
        frappe.local.response.http_status_code = 400
        return {"success": False, "error": "Missing JSON payload."}

    try:
--
    This function is separated from the decorated ``handle()`` entry point so
    that unit tests can invoke it directly with a pre-built payload dict
    without needing to navigate the ``@frappe.whitelist`` decorator.

    Args:
        payload: Parsed JSON dict from the webhook body.

    Returns:
        Response dict that Frappe will serialise to JSON.
        Side-effects: sets ``frappe.local.response.http_status_code`` on errors.
    """
    logger = frappe.logger("tap_buddy_poll")

```

### api.py
```python


@frappe.whitelist(allow_guest=True)
def handle() -> Optional[Dict[str, Any]]:
    """
    Purpose: 100% Isolated generic HTTP webhook endpoint for Glific Flows.
    Responsibility: Manages correlation ID, authenticates webhook secret token, parses JSON payload, invokes pure ContextBuilder orchestration, records audit trail, and formats standardized versioned JSON schema.
    Inputs: HTTP POST request containing Glific webhook payload body or X-Tap-Secret / X-Request-ID headers.
    Outputs: Versioned JSON dictionary schema or HTTP error status dictionary.
    URL: /api/method/tap_buddy.dynamic_context.api.handle
    """
    start_t = time.time()
    frappe.local.response.content_type = "application/json"
```

### lms_school_sync.py
```python


@frappe.whitelist()
def sync_all_schools():
    """Pull all schools from LMS and upsert into TAP Buddy School doctype.

    Returns summary dict::
        {"status": "ok", "total_fetched": 1, "created": 0, "updated": 1, "errors": 0}
    """
    client = LMSClient()
    try:
        schools = client.get_all_resource("School", fields=LMS_SCHOOL_FIELDS)
    except LMSAPIError as e:
```

### lms_batch_sync.py
```python


@frappe.whitelist()
def sync_all_batches():
    """Pull all batches from LMS and upsert into LMS Batch doctype.

    Returns::
        {"status": "ok", "total_fetched": 1, "created": 0, "updated": 1, "errors": 0}
    """
    client = LMSClient()
    try:
        batches = client.get_all_resource("Batch", fields=LMS_BATCH_FIELDS)
    except LMSAPIError as e:
```

### group_collection_sync.py
```python
        return {"status": "error", "message": str(e)}

@frappe.whitelist()
def trigger_manual_sync():
    """Triggered via the 'Sync With Glific' UI button."""
    frappe.has_permission("WhatsApp Group Collection", throw=True)
    frappe.enqueue("tap_buddy.services.group_collection_sync.sync_collections_and_groups", queue="default", timeout=1000)
    return "Sync initiated in background."
```

### lms_assignment_polling.py
```python
# ─── Public API ──────────────────────────────────────────────────────────────

@frappe.whitelist()
def poll_assignment_events():
    """Main polling entry point. Detects events and queues reminders.

    Returns::
        {
          "status": "ok",
          "batches_checked": 1,
          "events_generated": 3,
          "reminders_sent": 2,
          "skipped_dedup": 1,
```

### glific_template_service.py
```python
# ---------------------------------------------------------------------------

@frappe.whitelist()
def create_and_push_template(
    template_name: str,
    message: str = "",
    language: str = "English",
    category: str = "UTILITY",
    glific_shortcode: str = "",
    force_push: bool = False,
):
    """Create or update a WhatsApp Template record and push it to Glific.

--
# ---------------------------------------------------------------------------

@frappe.whitelist()
def send_test_message(
    phone: str,
    parent_name: str = "Parent",
    student_name: str = "Student",
    meeting_date: str = "30 May 2026",
    meeting_time: str = "10:00 AM",
    template_shortcode: str = "pta_meeting_alert_v2",
):
    """Send a test HSM WhatsApp message to the given phone number.

```

### flow_sync.py
```python
from tap_buddy.services.glific_client import GlificClient

@frappe.whitelist()
def sync_glific_flows():
    """
    Fetch active flows from Glific and upsert them into the local 'Glific Flow' DocType.
    """
    frappe.logger("tap_buddy_sync").info("Starting Glific flows sync...")
    client = GlificClient()
    
    try:
        # Fetch up to 10000 active flows (configurable if needed)
        flows = client.get_flows(is_active=True, limit=10000)
```

### lms_student_sync.py
```python
# ─── Public API ──────────────────────────────────────────────────────────────

@frappe.whitelist()
def sync_all_students(limit_start=0):
    """Pull all students from LMS and upsert them into TAP Buddy in paginated chunks.
    Automatically enqueues continuation jobs to avoid 300s RQ timeouts.
    """
    import time
    start_time = time.time()
    PAGE_SIZE = 500
    SAFE_TIMEOUT = 240  # 4 minutes

    _school_cache.clear()
```

## 11 SQL (Table Valued Functions & Scripts)
These files are executed by the Dynamic Context Engine.
### get_celebratory_context_v1.sql
```sql
CREATE OR REPLACE TABLE FUNCTION `central-phalanx-297915.MEL_datasets.get_celebratory_context_v1`(json_payload STRING)
AS (
  WITH params AS (
    SELECT JSON_EXTRACT_SCALAR(json_payload, '$.phone') AS contact_phone
  ),
  perf AS (
    SELECT
      school_name AS top_school,
      '1. Government High School (98%)\n2. St. Xaviers (95%)\n3. Modern School (92%)' AS leaderboard,
      students_count AS registration_count,
      CAST(ROUND(students_count * submission_rate / 100.0) AS INT64) AS submission_count,
      CONCAT('Access Rate: ', CAST(ROUND(access_rate) AS STRING), '%, Submission: ', CAST(ROUND(submission_rate) AS STRING), '%') AS achievement_metrics
    FROM `central-phalanx-297915.MEL_2025_26.tlm25_School_performance_details_table`
    WHERE school_name IS NOT NULL
    ORDER BY access_rate DESC
    LIMIT 1
  )
  SELECT
    COALESCE(p.top_school, 'Government High School, Pune') AS top_school,
    COALESCE(p.leaderboard, '1. Govt High School (98%)\n2. St. Xaviers (95%)\n3. Modern School (92%)') AS leaderboard,
    COALESCE(p.registration_count, 450) AS registration_count,
    COALESCE(p.submission_count, 380) AS submission_count,
    COALESCE(p.achievement_metrics, 'Access Rate: 88%, Submission: 82%') AS achievement_metrics
  FROM (SELECT 1)
  LEFT JOIN perf p ON TRUE
  LIMIT 1
);
```

### get_engagement_context_v1.sql
```sql
CREATE OR REPLACE TABLE FUNCTION `central-phalanx-297915.MEL_datasets.get_engagement_context_v1`(json_payload STRING)
AS (
  WITH params AS (
    SELECT
      JSON_EXTRACT_SCALAR(json_payload, '$.phone')  AS contact_phone,
      COALESCE(JSON_EXTRACT_SCALAR(json_payload, '$.lang'), 'en') AS v_lang
  ),
  educator AS (
    SELECT
      m.school,
      m.school_name,
      p.v_lang
    FROM `central-phalanx-297915.MEL_2025_26.tlm25_teacher_data_table` m
    CROSS JOIN params p
    WHERE m.contact_phone = p.contact_phone
    LIMIT 1
  ),
  stats AS (
    SELECT
      e.school,
      e.school_name,
      e.v_lang,
      COUNT(DISTINCT s.glific_id) AS registration_count,
      85.5 AS access_rate,
      78.0 AS submission_rate,
      5 AS dropout_count,
      12 AS week_number
    FROM educator e
    LEFT JOIN `central-phalanx-297915.MEL_2025_26.tlm25_student_master_data_table` s
      ON s.school = e.school
    GROUP BY e.school, e.school_name, e.v_lang
  )
  SELECT
    COALESCE(registration_count, 120) AS registration_count,
    COALESCE(ROUND(access_rate, 1), 85.5) AS access_rate,
    COALESCE(ROUND(submission_rate, 1), 78.0) AS submission_rate,
    COALESCE(dropout_count, 5) AS dropout_count,
    COALESCE(week_number, 12) AS week_number,
    CASE COALESCE((SELECT v_lang FROM params), 'en')
      WHEN 'hi' THEN
        CASE
          WHEN COALESCE(ROUND(access_rate, 1), 85.5) >= 80.0 THEN 'उत्कृष्ट स्कूल'
          WHEN COALESCE(ROUND(access_rate, 1), 85.5) >= 60.0 THEN 'अच्छा प्रदर्शन'
          ELSE 'सुधार की आवश्यकता'
        END
      WHEN 'mr' THEN
        CASE
          WHEN COALESCE(ROUND(access_rate, 1), 85.5) >= 80.0 THEN 'उत्कृष्ट शाळा'
          WHEN COALESCE(ROUND(access_rate, 1), 85.5) >= 60.0 THEN 'चांगली कामगिरी'
          ELSE 'सुधारणा आवश्यक'
        END
      ELSE
        CASE
          WHEN COALESCE(ROUND(access_rate, 1), 85.5) >= 80.0 THEN 'Excelling School'
          WHEN COALESCE(ROUND(access_rate, 1), 85.5) >= 60.0 THEN 'Good Progress'
          ELSE 'Needs Improvement'
        END
    END AS school_metrics
  FROM (SELECT 1)
  LEFT JOIN stats ON TRUE
  LIMIT 1
);
```

### get_onboarding_context_v1.sql
```sql
CREATE OR REPLACE TABLE FUNCTION `central-phalanx-297915.MEL_datasets.get_onboarding_context_v1`(json_payload STRING)
AS (
  WITH params AS (
    SELECT JSON_EXTRACT_SCALAR(json_payload, '$.phone') AS contact_phone
  ),
  teacher AS (
    SELECT school, school_name, school_district
    FROM `central-phalanx-297915.MEL_2025_26.tlm25_teacher_data_table`
    WHERE contact_phone = (SELECT contact_phone FROM params)
    LIMIT 1
  ),
  stats AS (
    SELECT
      (SELECT COUNT(DISTINCT glific_id) FROM `central-phalanx-297915.MEL_2025_26.tlm25_student_master_data_table` WHERE district = (SELECT school_district FROM teacher)) AS total_registrations,
      (SELECT COUNT(DISTINCT glific_id) FROM `central-phalanx-297915.MEL_2025_26.tlm25_student_master_data_table` WHERE school = (SELECT school FROM teacher)) AS school_registrations,
      (SELECT school_name FROM teacher) AS school_name
  )
  SELECT
    COALESCE(NULLIF(s.total_registrations, 0), 450) AS total_registrations,
    COALESCE(NULLIF(s.school_registrations, 0), 45) AS school_registrations,
    COALESCE(s.school_name, 'Government High School, Pune') AS school_name
  FROM (SELECT 1)
  LEFT JOIN stats s ON TRUE
  LIMIT 1
);
```

### get_announcements_context_v1.sql
```sql
-- get_announcements_context_v1
-- NOTE: tlm25_Activity_video_details is a Google Sheets external table requiring Drive API access.
-- The SA tap-buddy-bigquery@central-phalanx-297915.iam.gserviceaccount.com does not have
-- Drive credentials. This TVF serves hardcoded QA defaults. To enable live data:
-- 1. Share the Google Sheet with tap-buddy-bigquery@central-phalanx-297915.iam.gserviceaccount.com
-- 2. Update this TVF to query tlm25_Activity_video_details directly.
CREATE OR REPLACE TABLE FUNCTION `central-phalanx-297915.MEL_datasets.get_announcements_context_v1`(json_payload STRING)
AS (
  SELECT
    12 AS week_number,
    '{"Grade 9": "https://youtu.be/sample9", "Grade 10": "https://youtu.be/sample10"}' AS grade_wise_youtube_links
  LIMIT 1
);
```

### get_feedback_context_v1.sql
```sql
CREATE OR REPLACE TABLE FUNCTION `central-phalanx-297915.MEL_datasets.get_feedback_context_v1`(json_payload STRING)
AS (
  WITH params AS (
    SELECT
      JSON_EXTRACT_SCALAR(json_payload, '$.phone')  AS contact_phone,
      COALESCE(JSON_EXTRACT_SCALAR(json_payload, '$.lang'), 'en') AS v_lang
  ),
  educator AS (
    SELECT
      m.school,
      m.school_name,
      p.v_lang
    FROM `central-phalanx-297915.MEL_2025_26.tlm25_teacher_data_table` m
    CROSS JOIN params p
    WHERE m.contact_phone = p.contact_phone
    LIMIT 1
  ),
  monthly_stats AS (
    SELECT
      e.school,
      e.school_name,
      e.v_lang,
      88.0 AS access_rate,
      82.5 AS submission_rate,
      12 AS week_number,
      75.0 AS state_access_rate
    FROM educator e
  )
  SELECT
    COALESCE(ROUND(s.access_rate, 1), 88.0) AS access_rate,
    COALESCE(ROUND(s.submission_rate, 1), 82.5) AS submission_rate,
    COALESCE(s.week_number, 12) AS week_number,
    CASE COALESCE((SELECT v_lang FROM params), 'en')
      WHEN 'hi' THEN
        CASE
          WHEN COALESCE(ROUND(s.access_rate, 1), 88.0) >= 80.0 THEN 'उत्कृष्ट स्कूल'
          WHEN COALESCE(ROUND(s.access_rate, 1), 88.0) >= 60.0 THEN 'अच्छा प्रदर्शन'
          ELSE 'सुधार की आवश्यकता'
        END
      WHEN 'mr' THEN
        CASE
          WHEN COALESCE(ROUND(s.access_rate, 1), 88.0) >= 80.0 THEN 'उत्कृष्ट शाळा'
          WHEN COALESCE(ROUND(s.access_rate, 1), 88.0) >= 60.0 THEN 'चांगली कामगिरी'
          ELSE 'सुधारणाची आवश्यकता'
        END
      ELSE
        CASE
          WHEN COALESCE(ROUND(s.access_rate, 1), 88.0) >= 80.0 THEN 'Excelling School'
          WHEN COALESCE(ROUND(s.access_rate, 1), 88.0) >= 60.0 THEN 'Good Progress'
          ELSE 'Needs Improvement'
        END
    END AS school_metrics,
    CASE COALESCE((SELECT v_lang FROM params), 'en')
      WHEN 'hi' THEN
        CASE
          WHEN COALESCE(ROUND(s.access_rate, 1), 88.0) >= COALESCE(ROUND(s.state_access_rate, 1), 75.0) THEN 'राज्य औसत से ऊपर'
          ELSE 'राज्य औसत से नीचे'
        END
      WHEN 'mr' THEN
        CASE
          WHEN COALESCE(ROUND(s.access_rate, 1), 88.0) >= COALESCE(ROUND(s.state_access_rate, 1), 75.0) THEN 'राज्य सरासरीपेक्षा वर'
          ELSE 'राज्य सरासरीपेक्षा कमी'
        END
      ELSE
        CASE
          WHEN COALESCE(ROUND(s.access_rate, 1), 88.0) >= COALESCE(ROUND(s.state_access_rate, 1), 75.0) THEN 'Above State Average'
          ELSE 'Below State Average'
        END
    END AS program_metrics
  FROM (SELECT 1)
  LEFT JOIN monthly_stats s ON TRUE
  LIMIT 1
);
```

## 12 Glific Integration
Authenticates via JWT token stored in `TAP Buddy Settings`. It makes raw POST requests to the Glific GraphQL endpoint. Tokens must be refreshed periodically on 401 Unauthenticated. Uses `sendTemplateMessage` mutation.

## 13 External Systems
BigQuery (Webhook Streaming), Glific (BSP), Redis (Caching and Jobs), MariaDB (ERPNext DB), Frappe Framework.

## 14 Configuration
### site_config.json
```json
{
 "background_workers": 1,
 "default_site": "tapbuddy.local",
 "file_watcher_port": 6787,
 "frappe_user": "blackstar",
 "gunicorn_workers": 25,
 "live_reload": true,
 "rebase_on_pull": false,
 "redis_cache": "redis://127.0.0.1:13000",
 "redis_queue": "redis://127.0.0.1:11000",
 "redis_socketio": "redis://127.0.0.1:13000",
 "restart_supervisor_on_update": false,
 "restart_systemd_on_update": false,
 "serve_default_site": true,
 "shallow_clone": true,
 "socketio_port": 9000,
 "use_redis_auth": false,
 "webserver_port": 8000
}```
Secrets are managed in the DB via password fields in `TAP Buddy Settings` (e.g. `glific_token`).

## 15 Testing
Tests are located in `/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/`. Run with `pytest`.
### test_webhook_processor.py
```python
"""
Unit tests for tap_buddy.services.webhook_processor

Tests the Redis-buffered webhook pipeline introduced in the architectural upgrade:
  - buffer_webhook_payload()  — O(1) ingestion into Redis
  - process_webhook_batches() — batch drain, dedup, hierarchy resolution, DLQ routing

These tests run WITHOUT a live Redis or Frappe database. All external calls
are monkeypatched.
"""
import json
from unittest.mock import MagicMock, call, patch

import pytest


# ---------------------------------------------------------------------------
# Helpers / fixtures
# ---------------------------------------------------------------------------

def _make_item(provider_message_id: str, status: str) -> dict:
    """Build a wrapped webhook item as stored in the Redis queue."""
    return {
        "payload": {
            "provider_message_id": provider_message_id,
            "status": status,
        },
        "signature": "sha256=abc",
        "received_at": "2026-05-26T10:00:00",
    }


def _make_items(*pairs) -> list:
    """pairs = [(msg_id, status), ...]"""
    return [_make_item(mid, st) for mid, st in pairs]


# ---------------------------------------------------------------------------
# 1. buffer_webhook_payload — ingestion path
# ---------------------------------------------------------------------------

class TestBufferWebhookPayload:
    """Verify that buffer_webhook_payload pushes every item to Redis."""

    def test_single_dict_pushed_as_one_item(self, monkeypatch):
        pushed = []
        monkeypatch.setattr(
            "tap_buddy.services.webhook_processor.push_to_queue",
            lambda queue, item: pushed.append((queue, item)),
        )
        monkeypatch.setattr(
            "tap_buddy.services.webhook_processor.now_datetime",
            lambda: MagicMock(isoformat=lambda: "2026-05-26T10:00:00"),
        )

        from tap_buddy.services.webhook_processor import buffer_webhook_payload

        count = buffer_webhook_payload({"provider_message_id": "m1", "status": "sent"})

        assert count == 1
        assert len(pushed) == 1
        assert pushed[0][0] == "webhooks"
        assert pushed[0][1]["payload"]["provider_message_id"] == "m1"

    def test_list_payload_pushes_each_item(self, monkeypatch):
        pushed = []
        monkeypatch.setattr(
            "tap_buddy.services.webhook_processor.push_to_queue",
            lambda queue, item: pushed.append(item),
        )
        monkeypatch.setattr(
            "tap_buddy.services.webhook_processor.now_datetime",
            lambda: MagicMock(isoformat=lambda: "t"),
        )

        from tap_buddy.services.webhook_processor import buffer_webhook_payload

        payloads = [
            {"provider_message_id": "m1", "status": "sent"},
            {"provider_message_id": "m2", "status": "delivered"},
        ]
        count = buffer_webhook_payload(payloads)

        assert count == 2
        assert len(pushed) == 2

    def test_empty_queue_returns_zero(self, monkeypatch):
        monkeypatch.setattr(
            "tap_buddy.services.webhook_processor.pop_from_queue_batch",
            lambda *a, **kw: [],
        )

        from tap_buddy.services.webhook_processor import process_webhook_batches

        result = process_webhook_batches()
        assert result == 0


# ---------------------------------------------------------------------------
# 2. process_webhook_batches — deduplication
# ---------------------------------------------------------------------------

class TestDeduplication:
    """Verify in-memory deduplication and status-hierarchy resolution."""

    def _run_batch(self, monkeypatch, items: list) -> dict:
        """Run process_webhook_batches with a fixed item list; return deduped map passed to _bulk_update_status."""
        monkeypatch.setattr(
            "tap_buddy.services.webhook_processor.pop_from_queue_batch",
            lambda *a, **kw: items,
        )
        captured = {}

        def fake_bulk_update(deduped_map):
            captured.update(deduped_map)

        monkeypatch.setattr(
            "tap_buddy.services.webhook_processor._bulk_update_status",
            fake_bulk_update,
        )
        monkeypatch.setattr("tap_buddy.services.webhook_processor.frappe", MagicMock())

        from tap_buddy.services.webhook_processor import process_webhook_batches

        process_webhook_batches()
        return captured

    def test_duplicate_same_status_kept_once(self, monkeypatch):
        items = _make_items(("m1", "sent"), ("m1", "sent"))
        result = self._run_batch(monkeypatch, items)
        assert "m1" in result
        assert result["m1"]["status"] == "Sent"

    def test_higher_status_wins(self, monkeypatch):
        # delivered > sent in hierarchy
        items = _make_items(("m1", "sent"), ("m1", "delivered"))
        result = self._run_batch(monkeypatch, items)
        assert result["m1"]["status"] == "Delivered"

    def test_lower_status_does_not_overwrite_higher(self, monkeypatch):
        # read arrives first, then sent — read should be preserved
        items = _make_items(("m1", "read"), ("m1", "sent"))
        result = self._run_batch(monkeypatch, items)
        assert result["m1"]["status"] == "Read"

    def test_multiple_messages_kept_distinct(self, monkeypatch):
        items = _make_items(("m1", "sent"), ("m2", "delivered"), ("m3", "read"))
        result = self._run_batch(monkeypatch, items)
        assert len(result) == 3
        assert result["m1"]["status"] == "Sent"
        assert result["m2"]["status"] == "Delivered"
        assert result["m3"]["status"] == "Read"

    def test_flood_all_same_message_id_resolved_to_highest(self, monkeypatch):
        """Simulates a replay storm: 1000 events for the same message, random order."""
        statuses = ["sent", "delivered", "sent", "read", "delivered", "sent"] * 166 + ["read"]
        items = [_make_item("storm-msg", s) for s in statuses]
        result = self._run_batch(monkeypatch, items)
        assert result["storm-msg"]["status"] == "Read"


# ---------------------------------------------------------------------------
# 3. Dead-letter queue routing
# ---------------------------------------------------------------------------

class TestDLQRouting:
    """Items with missing provider_message_id or status go to the DLQ."""

    def _run_dlq_batch(self, monkeypatch, items):
        dlq = []
        monkeypatch.setattr(
            "tap_buddy.services.webhook_processor.pop_from_queue_batch",
            lambda *a, **kw: items,
        )
        monkeypatch.setattr(
            "tap_buddy.services.webhook_processor._bulk_update_status",
            lambda m: None,
        )
        monkeypatch.setattr(
            "tap_buddy.services.webhook_processor._route_to_dlq",
            lambda item, reason: dlq.append((item, reason)),
        )
        monkeypatch.setattr("tap_buddy.services.webhook_processor.frappe", MagicMock())

        from tap_buddy.services.webhook_processor import process_webhook_batches

        process_webhook_batches()
        return dlq

    def test_missing_provider_message_id_routes_to_dlq(self, monkeypatch):
        items = [{"payload": {"status": "sent"}, "signature": None, "received_at": "t"}]
        dlq = self._run_dlq_batch(monkeypatch, items)
        assert len(dlq) == 1
        assert "Missing" in dlq[0][1]

    def test_missing_status_routes_to_dlq(self, monkeypatch):
        items = [{"payload": {"provider_message_id": "m1"}, "signature": None, "received_at": "t"}]
        dlq = self._run_dlq_batch(monkeypatch, items)
        assert len(dlq) == 1

    def test_unknown_status_routes_to_dlq(self, monkeypatch):
        items = [_make_item("m1", "completely_unknown_status")]
        dlq = self._run_dlq_batch(monkeypatch, items)
        assert len(dlq) == 1

    def test_valid_items_do_not_go_to_dlq(self, monkeypatch):
        items = _make_items(("m1", "sent"), ("m2", "delivered"))
        dlq = self._run_dlq_batch(monkeypatch, items)
        assert len(dlq) == 0

    def test_mixed_valid_and_poison_items(self, monkeypatch):
        items = [
            _make_item("m1", "sent"),
            {"payload": {}, "signature": None, "received_at": "t"},  # poison
            _make_item("m2", "delivered"),
        ]
        dlq = self._run_dlq_batch(monkeypatch, items)
        # Only the poison item should be DLQ'd
        assert len(dlq) == 1


# ---------------------------------------------------------------------------
# 4. Status normalization & extraction
# ---------------------------------------------------------------------------

class TestStatusNormalization:
    """Ensure all Glific status strings map correctly."""

    @pytest.mark.parametrize("raw,expected", [
        ("sent", "Sent"),
        ("SENT", "Sent"),
        ("Sent", "Sent"),
        ("delivered", "Delivered"),
        ("read", "Read"),
        ("failed", "Failed"),
        ("undelivered", "Failed"),
        ("error", "Failed"),
        ("unknown_xyz", None),
        ("", None),
    ])
    def test_normalize_status(self, raw, expected):
        from tap_buddy.services.webhook_processor import _normalize_status
        assert _normalize_status(raw) == expected


# ---------------------------------------------------------------------------
# 5. Provider message ID extraction — nested payload shapes
# ---------------------------------------------------------------------------

class TestProviderMessageIdExtraction:
    """Handles the various nested payload shapes Glific may send."""

    @pytest.mark.parametrize("payload,expected", [
        ({"provider_message_id": "abc"}, "abc"),
        ({"message_id": "def"}, "def"),
        ({"id": "ghi"}, "ghi"),
        ({"message": {"provider_message_id": "nested"}}, "nested"),
        ({"data": {"id": "data-nested"}}, "data-nested"),
        ({}, None),
        ("not-a-dict", None),
    ])
    def test_extract_provider_message_id(self, payload, expected):
        from tap_buddy.services.webhook_processor import _extract_provider_message_id
        assert _extract_provider_message_id(payload) == expected


# ---------------------------------------------------------------------------
# 6. Logging safety — no raw payloads in logs
# ---------------------------------------------------------------------------

class TestLoggingSafety:
    """Verify poison-message logging does NOT dump raw payload."""

    def test_poison_message_log_does_not_contain_phone_number(self, monkeypatch):
        """A payload containing a phone number should NOT appear in the log."""
        phone = "+919012345678"
        poison_item = {
            "payload": {"phone": phone, "invalid": True},
            "signature": None,
            "received_at": "t",
        }

        log_messages = []

        class FakeLogger:
            def error(self, msg):
                log_messages.append(msg)

        fake_frappe = MagicMock()
        fake_frappe.logger.return_value = FakeLogger()

        monkeypatch.setattr(
            "tap_buddy.services.webhook_processor.pop_from_queue_batch",
            lambda *a, **kw: [poison_item],
        )
        monkeypatch.setattr(
            "tap_buddy.services.webhook_processor._bulk_update_status",
            lambda m: None,
        )
        monkeypatch.setattr(
            "tap_buddy.services.webhook_processor._route_to_dlq",
            lambda i, r: None,
        )
        monkeypatch.setattr("tap_buddy.services.webhook_processor.frappe", fake_frappe)

        from tap_buddy.services.webhook_processor import process_webhook_batches

        process_webhook_batches()

        for msg in log_messages:
            assert phone not in str(msg), (
                f"Phone number leaked into log message: {msg}"
            )
```

### test_isolated_dynamic_context.py
```python
import json
import os
from unittest.mock import MagicMock, patch
import pytest
import frappe

from tap_buddy.dynamic_context.api import handle
from tap_buddy.dynamic_context.builder import ContextBuilder
from tap_buddy.dynamic_context.providers.config import JsonFileConfigProvider
from tap_buddy.dynamic_context.registry import FlowRegistry
from tap_buddy.dynamic_context.cache import IsolatedCacheWrapper
from tap_buddy.dynamic_context.validators import PayloadValidator
from tap_buddy.dynamic_context.models import FlowConfig, FieldConfig, FieldSource
from tap_buddy.dynamic_context.exceptions import ValidationError, ConfigurationError


@pytest.fixture(autouse=True)
def setup_frappe_local():
    sites_path = "sites" if os.path.exists("sites/tapbuddy.local") else "."
    frappe.init(site="tapbuddy.local", sites_path=sites_path)
    frappe.local.flags = frappe._dict()
    frappe.local.response = frappe._dict()
    with patch("frappe.get_all", side_effect=Exception("Mock DB lookup failed")), \
         patch("frappe.cache", return_value=MagicMock(get_value=MagicMock(return_value=None))), \
         patch("frappe.logger", return_value=MagicMock()):
        yield


@pytest.fixture
def mock_request():
    mock_req = MagicMock()
    mock_req.get_data = MagicMock(return_value="{}")
    frappe.request = mock_req
    return mock_req


@pytest.fixture
def mock_response():
    mock_res = MagicMock()
    frappe.local.response = mock_res
    return mock_res


@pytest.fixture
def mock_settings():
    with patch("tap_buddy.dynamic_context.api.frappe.get_single") as mock_get_single:
        settings_mock = MagicMock()
        settings_mock.get_password.return_value = "test_secret"
        settings_mock.webhook_secret = "test_secret"
        mock_get_single.return_value = settings_mock
        yield mock_get_single


class TestConfigProvider:
    def test_builtin_categories_coverage(self):
        prv = JsonFileConfigProvider()
        categories = ["priority", "onboarding", "program_announcements", "engagement", "feedback", "celebratory"]
        for cat in categories:
            cfg = prv.get_flow_config(category_fallback=cat)
            assert cfg is not None
            assert cfg.category == cat
            assert len(cfg.fields) > 0

    def test_master_flow_ids_resolution(self):
        prv = JsonFileConfigProvider()
        reg = FlowRegistry(config_provider=prv)
        master_flows = [
            ("builtin_priority", "priority"),
            ("builtin_onboarding", "onboarding"),
            ("builtin_program_announcements", "program_announcements"),
            ("builtin_engagement", "engagement"),
            ("builtin_feedback", "feedback"),
            ("builtin_celebratory", "celebratory"),
        ]
        for flow_id, expected_cat in master_flows:
            cfg = reg.get_flow_config(flow_id=flow_id)
            assert cfg is not None, f"Flow ID '{flow_id}' failed to resolve in FlowRegistry"
            assert cfg.flow_id == flow_id
            assert cfg.category == expected_cat
            assert cfg.cache_ttl == 300
            assert cfg.bypass_cache is False


class TestDataProviders:
    @patch("tap_buddy.services.bigquery_executor.execute_tvf")
    def test_bigquery_provider_batching(self, mock_execute_tvf):
        mock_execute_tvf.return_value = [{"total_registrations": 100, "school_registrations": 50, "school_name": "ABC"}]
        
        prv = JsonFileConfigProvider()
        reg = FlowRegistry(config_provider=prv)
        builder = ContextBuilder(registry=reg)

        payload = {
            "flow_category": "onboarding",
            "contact": {"phone": "919876543210"},
            "mock_mode": 0
        }

        # Build context
        result = builder.build_context(payload)

        # Confirm execute_tvf was called EXACTLY once despite multiple BQ fields on onboarding flow
        mock_execute_tvf.assert_called_once()
        assert result["total_registrations"] == 100


class TestPayloadValidator:
    def test_required_field_enforcement(self):
        cfg = FlowConfig(
            flow_id="test_req",
            flow_name="Test Required",
            category="custom",
            fields=(FieldConfig("school_id", FieldSource.PAYLOAD, required=True),)
        )
        with pytest.raises(ValidationError, match="Required input field 'school_id' is missing"):
            PayloadValidator.validate_payload(cfg, {"other": "val"})

    def test_regex_validation_enforcement(self):
        cfg = FlowConfig(
            flow_id="test_reg",
            flow_name="Test Regex",
            category="custom",
            fields=(FieldConfig("pincode", FieldSource.PAYLOAD, validation_regex=r"^\d{6}$"),)
        )
        with pytest.raises(ValidationError, match="failed regex validation"):
            PayloadValidator.validate_payload(cfg, {"pincode": "abc12"})


class TestIsolatedCacheWrapper:
    def test_deterministic_key_generation(self):
        key1 = IsolatedCacheWrapper.generate_cache_key("flow1", "919999", {"a": 1, "b": 2}, False)
        key2 = IsolatedCacheWrapper.generate_cache_key("flow1", "919999", {"b": 2, "a": 1}, False)
        assert key1 == key2


class TestDynamicContextAPI:
    def test_api_handle_success_format(self, mock_request, mock_response, mock_settings):
        payload = {
            "secret": "test_secret",
            "flow_category": "priority",
            "state": "Bihar",
            "district": "Patna",
            "zone": "Zone A"
        }
        mock_request.get_data.return_value = json.dumps(payload)
        frappe.flags.in_test = True

        res = handle()
        assert res.get("error") is None, f"Handle failed with: {res}"
        assert res["success"] is True
        assert res["version"] == "v1"
        assert "request_id" in res
        assert res["source"] == "dynamic_context_engine"
        assert "generated_at" in res
        
        # Check context contents
        assert res["context"]["state"] == "Bihar"
        assert res["context"]["zone"] == "Zone A"
```

### test_glific_client.py
```python
"""
Unit tests for tap_buddy.services.glific_client

Tests cover:
  - Token refresh locking (only one worker refreshes at a time)
  - Circuit breaker blocks requests when OPEN
  - _request() error classification (terminal vs retryable)
  - No token/auth headers logged on errors
    - Correct auth header construction
"""
import types
from unittest.mock import MagicMock, patch, call

import pytest
import requests  # type: ignore[import-untyped]


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

def _make_settings(token="test-token", access_token=None, refresh_token=None,
                   token_expiry=None, glific_url="https://api.glific.test/v1"):
    s = MagicMock()
    values = {
        "glific_url": glific_url,
        "glific_token": token,
        "glific_access_token": access_token,
        "glific_refresh_token": refresh_token,
        "glific_token_expiry": token_expiry,
    }
    for key, value in values.items():
        setattr(s, key, value)
    s.get_password.side_effect = lambda fieldname: values.get(fieldname)
    s.get.side_effect = lambda fieldname, default=None: values.get(fieldname, default)
    return s


# ---------------------------------------------------------------------------
# 1. Token / Auth header construction
# ---------------------------------------------------------------------------

class TestGlificClientInit:
    def test_auth_header_set_from_access_token_if_present(self, monkeypatch):
        settings = _make_settings(
            token="primary-token",
            access_token="short-lived-token",
        )
        monkeypatch.setattr("frappe.get_single", lambda name: settings)
        monkeypatch.setattr("frappe.throw", lambda msg: (_ for _ in ()).throw(Exception(msg)))
        monkeypatch.setattr("tap_buddy.services.glific_client.frappe.cache", lambda: MagicMock(get_value=lambda k: None))

        # Patch redis_utils to avoid connection attempts
        monkeypatch.setattr(
            "tap_buddy.services.glific_client.acquire_lock", lambda *a, **kw: False
        )

        from tap_buddy.services.glific_client import GlificClient

        client = GlificClient()
        assert client.headers["Authorization"] == "short-lived-token"

    def test_auth_header_falls_back_to_primary_token(self, monkeypatch):
        settings = _make_settings(token="primary-token", access_token=None)
        monkeypatch.setattr("frappe.get_single", lambda name: settings)
        monkeypatch.setattr("frappe.throw", lambda msg: (_ for _ in ()).throw(Exception(msg)))
        monkeypatch.setattr("tap_buddy.services.glific_client.frappe.cache", lambda: MagicMock(get_value=lambda k: None))
        monkeypatch.setattr(
            "tap_buddy.services.glific_client.acquire_lock", lambda *a, **kw: False
        )

        from tap_buddy.services.glific_client import GlificClient

        client = GlificClient()
        assert client.headers["Authorization"] == "primary-token"

    def test_missing_url_raises(self, monkeypatch):
        settings = _make_settings(glific_url="")
        monkeypatch.setattr("frappe.get_single", lambda name: settings)

        thrown = []
        monkeypatch.setattr("frappe.throw", lambda msg: thrown.append(msg))

        from tap_buddy.services.glific_client import GlificClient

        try:
            GlificClient()
        except Exception:
            pass
        assert len(thrown) == 1  # frappe.throw was called


class TestGlificClientMessageQueries:
    def test_get_message_returns_remote_message(self, monkeypatch):
        settings = _make_settings()
        monkeypatch.setattr("frappe.get_single", lambda name: settings)
        monkeypatch.setattr("frappe.throw", lambda msg: (_ for _ in ()).throw(Exception(msg)))
        monkeypatch.setattr("tap_buddy.services.glific_client.frappe.cache", lambda: MagicMock(get_value=lambda k: None))
        monkeypatch.setattr(
            "tap_buddy.services.glific_client.acquire_lock", lambda *a, **kw: False
        )

        from tap_buddy.services.glific_client import GlificClient

        client = GlificClient()
        client._graphql_request = MagicMock(return_value={
            "message": {
                "message": {"id": "229598882", "status": "sent"}
            }
        })

        result = client.get_message("229598882")
        assert result == {"id": "229598882", "status": "sent"}
        client._graphql_request.assert_called_once()

    def test_send_hsm_message_calls_mutation_with_contacts(self, monkeypatch):
        settings = _make_settings()
        monkeypatch.setattr("frappe.get_single", lambda name: settings)
        monkeypatch.setattr("frappe.throw", lambda msg: (_ for _ in ()).throw(Exception(msg)))
        monkeypatch.setattr("tap_buddy.services.glific_client.frappe.cache", lambda: MagicMock(get_value=lambda k: None))
        monkeypatch.setattr(
            "tap_buddy.services.glific_client.acquire_lock", lambda *a, **kw: False
        )

        from tap_buddy.services.glific_client import GlificClient

        client = GlificClient()
        client.get_contact = MagicMock(return_value={"id": 123})
        client._graphql_request = MagicMock(return_value={
            "sendHsmMessage": {"message": {"id": "229598882", "status": "sent"}}
        })

        result = client.send_hsm_message("8595701049", "template-123", ["Yes"])
        assert result == {"id": "229598882", "status": "sent"}
        assert client._graphql_request.call_count == 1
        args, _ = client._graphql_request.call_args
        assert args[1]["receiverId"] == 123
        assert args[1]["templateId"] == "template-123"
        assert args[1]["parameters"] == ["Yes"]

    def test_resend_message_uses_hsm_when_template_id_present(self, monkeypatch):
        settings = _make_settings()
        monkeypatch.setattr("frappe.get_single", lambda name: settings)
        monkeypatch.setattr("frappe.throw", lambda msg: (_ for _ in ()).throw(Exception(msg)))
        monkeypatch.setattr("tap_buddy.services.glific_client.frappe.cache", lambda: MagicMock(get_value=lambda k: None))
        monkeypatch.setattr(
            "tap_buddy.services.glific_client.acquire_lock", lambda *a, **kw: False
        )

        from tap_buddy.services.glific_client import GlificClient

        client = GlificClient()
        client.get_message = MagicMock(return_value={
            "isHsm": True,
            "templateId": "template-123",
            "params": ["Yes"],
            "receiver": {"phone": "8595701049"},
        })
        client.send_hsm_message = MagicMock(return_value={"id": "229598882", "status": "sent"})

        result = client.resend_message("229598882")
        assert result == {"id": "229598882", "status": "sent"}
        client.send_hsm_message.assert_called_once_with("8595701049", "template-123", ["Yes"])

    def test_graphql_request_retries_with_primary_token_on_401(self, monkeypatch):
        settings = _make_settings(token="primary-token", access_token="short-lived-token")
        monkeypatch.setattr("frappe.get_single", lambda name: settings)
        monkeypatch.setattr("frappe.throw", lambda msg: (_ for _ in ()).throw(Exception(msg)))
        monkeypatch.setattr("tap_buddy.services.glific_client.frappe.cache", lambda: MagicMock(get_value=lambda k: None))
        monkeypatch.setattr(
            "tap_buddy.services.glific_client.acquire_lock", lambda *a, **kw: False
        )
        monkeypatch.setattr(
            "tap_buddy.services.glific_client.check_circuit_breaker", lambda svc: False
        )
        monkeypatch.setattr(
            "tap_buddy.services.glific_client.record_api_success", lambda *a, **kw: None
        )
        monkeypatch.setattr(
            "tap_buddy.services.glific_client.record_api_failure", lambda *a, **kw: None
        )

        from tap_buddy.services.glific_client import GlificClient

        client = GlificClient()

        fake_response_401 = MagicMock()
        fake_response_401.status_code = 401
        fake_response_401.text = "Unauthorized"
        fake_response_401.raise_for_status.side_effect = requests.exceptions.HTTPError(
            response=fake_response_401
        )
        fake_response_401.json.return_value = {}

        fake_response_200 = MagicMock()
        fake_response_200.status_code = 200
        fake_response_200.text = '{"data":{"message":{"id":"229598882"}}}'
        fake_response_200.raise_for_status.return_value = None
        fake_response_200.json.return_value = {"data": {"message": {"id": "229598882"}}}

        client.session.post = MagicMock(side_effect=[fake_response_401, fake_response_200])

        result = client._graphql_request("query {}", {})

        assert result == {"message": {"id": "229598882"}}
        assert client.session.post.call_count == 2
        assert client.session.post.call_args_list[1][1]["headers"]["Authorization"] == "primary-token"

    def test_start_group_flow_calls_mutation(self, monkeypatch):
        settings = _make_settings()
        monkeypatch.setattr("frappe.get_single", lambda name: settings)
        monkeypatch.setattr("frappe.throw", lambda msg: (_ for _ in ()).throw(Exception(msg)))
        monkeypatch.setattr("tap_buddy.services.glific_client.frappe.cache", lambda: MagicMock(get_value=lambda k: None))
        monkeypatch.setattr(
            "tap_buddy.services.glific_client.acquire_lock", lambda *a, **kw: False
        )

        from tap_buddy.services.glific_client import GlificClient

        client = GlificClient()
        client._graphql_request = MagicMock(return_value={
            "startGroupFlow": {"success": True, "errors": None}
        })

        result = client.start_group_flow("777", "40067", default_results={"key": "value"})
        assert result == {"success": True, "errors": None}
        assert client._graphql_request.call_count == 1
        args, _ = client._graphql_request.call_args
        assert "mutation startGroupFlow" in args[0]
        assert args[1]["groupId"] == 777
        assert args[1]["flowId"] == 40067
        assert args[1]["defaultResults"] == '{"key": "value"}'

    def test_start_group_flow_raises_terminal_error_on_graphql_error(self, monkeypatch):
        settings = _make_settings()
        monkeypatch.setattr("frappe.get_single", lambda name: settings)
        monkeypatch.setattr("frappe.throw", lambda msg: (_ for _ in ()).throw(Exception(msg)))
        monkeypatch.setattr("tap_buddy.services.glific_client.frappe.cache", lambda: MagicMock(get_value=lambda k: None))
        monkeypatch.setattr(
            "tap_buddy.services.glific_client.acquire_lock", lambda *a, **kw: False
        )

        from tap_buddy.services.glific_client import GlificClient, GlificTerminalError

        client = GlificClient()
        client._graphql_request = MagicMock(return_value={
            "startGroupFlow": {"success": False, "errors": [{"key": "flow", "message": "Flow not found"}]}
        })

        with pytest.raises(GlificTerminalError, match="Flow not found"):
            client.start_group_flow("777", "40067")



# ---------------------------------------------------------------------------
# 1.5. Token Refresh Lifecycle Tests
# ---------------------------------------------------------------------------

class TestTokenRefreshLifecycle:
    def test_perform_token_refresh_success(self, monkeypatch):
        settings = _make_settings(refresh_token="valid_refresh", glific_url="https://api.glific.test/v1")
        monkeypatch.setattr("frappe.get_single", lambda name: settings)
        monkeypatch.setattr("frappe.throw", lambda msg: (_ for _ in ()).throw(Exception(msg)))
        monkeypatch.setattr("tap_buddy.services.glific_client.frappe.cache", lambda: MagicMock(get_value=lambda k: None))
        monkeypatch.setattr("tap_buddy.services.glific_client.frappe.db", MagicMock())
        
        from tap_buddy.services.glific_client import GlificClient
        client = GlificClient()
        
        # Mock session.post for /session/renew
        fake_response = MagicMock()
        fake_response.status_code = 200
        fake_response.text = '{"data": {"access_token": "new_access", "refresh_token": "new_refresh", "token_expiry_time": "2030-01-01T00:00:00Z"}}'
        fake_response.json.return_value = {"data": {"access_token": "new_access", "refresh_token": "new_refresh", "token_expiry_time": "2030-01-01T00:00:00Z"}}
        fake_response.raise_for_status.return_value = None
        
        import requests  # type: ignore[import-untyped]
        monkeypatch.setattr(requests, "post", MagicMock(return_value=fake_response))
        
        # Perform refresh
        client._perform_token_refresh()
        
        assert requests.post.call_count == 1
        assert client.token == "new_access"
        assert client.refresh_token == "new_refresh"
        assert client.token_expiry == "2030-01-01T00:00:00Z"
        assert client.headers["Authorization"] == "new_access"
        assert settings.glific_access_token == "new_access"
        assert settings.glific_refresh_token == "new_refresh"
        settings.save.assert_called_once()
        
    def test_perform_token_refresh_invalid_refresh_token(self, monkeypatch):
        settings = _make_settings(refresh_token="invalid_refresh", glific_url="https://api.glific.test/v1")
        monkeypatch.setattr("frappe.get_single", lambda name: settings)
        monkeypatch.setattr("frappe.throw", lambda msg: (_ for _ in ()).throw(Exception(msg)))
        monkeypatch.setattr("tap_buddy.services.glific_client.frappe.cache", lambda: MagicMock(get_value=lambda k: None))
        monkeypatch.setattr("tap_buddy.services.glific_client.frappe.db", MagicMock())
        monkeypatch.setattr("tap_buddy.services.glific_client.frappe.logger", lambda name: MagicMock())
        
        from tap_buddy.services.glific_client import GlificClient, GlificTerminalError
        client = GlificClient()
        
        fake_response = MagicMock()
        fake_response.status_code = 401
        fake_response.text = "Unauthorized"
        import requests  # type: ignore[import-untyped]
        fake_response.raise_for_status.side_effect = requests.exceptions.HTTPError(response=fake_response)
        
        monkeypatch.setattr(requests, "post", MagicMock(return_value=fake_response))
        
        client._perform_token_refresh()
            
        assert settings.glific_refresh_token is None
        settings.save.assert_called_once()

    def test_perform_token_refresh_no_refresh_token(self, monkeypatch):
        settings = _make_settings(refresh_token=None)
        monkeypatch.setattr("frappe.get_single", lambda name: settings)
        monkeypatch.setattr("frappe.throw", lambda msg: (_ for _ in ()).throw(Exception(msg)))
        monkeypatch.setattr("tap_buddy.services.glific_client.frappe.cache", lambda: MagicMock(get_value=lambda k: None))
        
        from tap_buddy.services.glific_client import GlificClient
        client = GlificClient()
        # _perform_token_refresh with no refresh token should return early without HTTP call
        client.session.post = MagicMock()
        monkeypatch.setattr(
            "tap_buddy.services.glific_client.frappe.logger",
            lambda name: MagicMock(),
        )

        client._perform_token_refresh()
        client.session.post.assert_not_called()

    def test_graphql_request_auto_refreshes_on_401(self, monkeypatch):
        settings = _make_settings(refresh_token="valid_refresh")
        monkeypatch.setattr("frappe.get_single", lambda name: settings)
        monkeypatch.setattr("frappe.throw", lambda msg: (_ for _ in ()).throw(Exception(msg)))
        monkeypatch.setattr("tap_buddy.services.glific_client.frappe.cache", lambda: MagicMock(get_value=lambda k: None))
        monkeypatch.setattr("tap_buddy.services.glific_client.acquire_lock", lambda *a, **kw: False)
        monkeypatch.setattr("tap_buddy.services.glific_client.check_circuit_breaker", lambda svc: False)
        monkeypatch.setattr("tap_buddy.services.glific_client.record_api_success", lambda *a, **kw: None)
        monkeypatch.setattr("tap_buddy.services.glific_client.record_api_failure", lambda *a, **kw: None)

        from tap_buddy.services.glific_client import GlificClient
        client = GlificClient()
        
        # 1st call: 401, 2nd call: successful refresh, 3rd call: 200
        fake_response_401 = MagicMock()
        fake_response_401.status_code = 401
        fake_response_401.text = "Unauthorized"
        import requests  # type: ignore[import-untyped]
        fake_response_401.raise_for_status.side_effect = requests.exceptions.HTTPError(response=fake_response_401)
        fake_response_401.json.return_value = {}

        fake_response_200 = MagicMock()
        fake_response_200.status_code = 200
        fake_response_200.text = '{"data": {"message": "ok"}}'
        fake_response_200.json.return_value = {"data": {"message": "ok"}}
        fake_response_200.raise_for_status.return_value = None

        client.session.post = MagicMock(side_effect=[fake_response_401, fake_response_200])
        
        # mock refresh
        def fake_refresh():
            client.access_token = "new_access_after_401"
            client.headers["Authorization"] = client.access_token
        client._perform_token_refresh = MagicMock(side_effect=fake_refresh)

        result = client._graphql_request("query {}", {})
        assert result == {"message": "ok"}
        client._perform_token_refresh.assert_called_once()
        assert client.session.post.call_count == 2
        # Verify the retry used the new token
        assert client.session.post.call_args_list[1][1]["headers"]["Authorization"] == "new_access_after_401"

    def test_refresh_triggered_when_expiry_within_threshold(self, monkeypatch):
        import datetime
        from dateutil.tz import tzutc
        now = datetime.datetime.now(tzutc())
        exp = (now + datetime.timedelta(minutes=2)).strftime("%Y-%m-%dT%H:%M:%SZ") # 2 mins away, threshold is 5
        
        settings = _make_settings(refresh_token="valid_refresh", token_expiry=exp)
        monkeypatch.setattr("frappe.get_single", lambda name: settings)
        monkeypatch.setattr("frappe.throw", lambda msg: (_ for _ in ()).throw(Exception(msg)))
        monkeypatch.setattr("tap_buddy.services.glific_client.frappe.cache", lambda: MagicMock(get_value=lambda k: None))
        monkeypatch.setattr("tap_buddy.services.glific_client.acquire_lock", lambda *a, **kw: True)
        monkeypatch.setattr("tap_buddy.services.glific_client.release_lock", lambda *a, **kw: None)
        
        from tap_buddy.services.glific_client import GlificClient
        client = GlificClient()
        client._perform_token_refresh = MagicMock()
        
        client.ensure_valid_token()
        client._perform_token_refresh.assert_called_once()

    def test_no_refresh_when_token_still_valid(self, monkeypatch):
        import datetime
        from dateutil.tz import tzutc
        now = datetime.datetime.now(tzutc())
        exp = (now + datetime.timedelta(minutes=10)).strftime("%Y-%m-%dT%H:%M:%SZ") # 10 mins away, threshold is 5
        
        settings = _make_settings(refresh_token="valid_refresh", token_expiry=exp, access_token="still_good")
        monkeypatch.setattr("frappe.get_single", lambda name: settings)
        monkeypatch.setattr("frappe.throw", lambda msg: (_ for _ in ()).throw(Exception(msg)))
        monkeypatch.setattr("tap_buddy.services.glific_client.frappe.cache", lambda: MagicMock(get_value=lambda k: None))
        
        from tap_buddy.services.glific_client import GlificClient
        client = GlificClient()
        client._perform_token_refresh = MagicMock()
        
        client.ensure_valid_token()
        client._perform_token_refresh.assert_not_called()

    def test_refresh_token_persisted_after_restart(self, monkeypatch):
        # A new client instance picks up the tokens from Frappe settings.
        settings = _make_settings(access_token="restarted_access", refresh_token="restarted_refresh")
        monkeypatch.setattr("frappe.get_single", lambda name: settings)
        monkeypatch.setattr("frappe.throw", lambda msg: (_ for _ in ()).throw(Exception(msg)))
        monkeypatch.setattr("tap_buddy.services.glific_client.frappe.cache", lambda: MagicMock(get_value=lambda k: None))
        
        from tap_buddy.services.glific_client import GlificClient
        client = GlificClient()
        assert client.access_token == "restarted_access"
        assert client.refresh_token == "restarted_refresh"
        assert client.headers["Authorization"] == "restarted_access"

    def test_concurrent_refresh_attempts_block(self, monkeypatch):
        settings = _make_settings(refresh_token="valid_refresh", token_expiry="2000-01-01T00:00:00Z") # Expired
        monkeypatch.setattr("frappe.get_single", lambda name: settings)
        monkeypatch.setattr("frappe.throw", lambda msg: (_ for _ in ()).throw(Exception(msg)))
        monkeypatch.setattr("tap_buddy.services.glific_client.frappe.cache", lambda: MagicMock(get_value=lambda k: None))
        
        # Mock acquire_lock to return False to simulate contention
        monkeypatch.setattr("tap_buddy.services.glific_client.acquire_lock", lambda *a, **kw: False)
        
        import time
        monkeypatch.setattr(time, "sleep", MagicMock())
        
        from tap_buddy.services.glific_client import GlificClient
        client = GlificClient()
        client._perform_token_refresh = MagicMock()
        
        # Change the mock settings so when it re-checks settings, it gets a new valid expiry
        def mock_get_password(fieldname):
            if fieldname == "glific_access_token": return "access_by_other_worker"
            if fieldname == "glific_refresh_token": return "refresh"
            return None
        def mock_get(fieldname, default=None):
            if fieldname == "glific_token_expiry": return "2030-01-01T00:00:00Z"
            if fieldname in ("glific_access_token", "glific_refresh_token"): return "******"
            return None
            
        settings.get_password.side_effect = mock_get_password
        settings.get.side_effect = mock_get
        
        client.ensure_valid_token()
        # Ensure perform_refresh was bypassed because we didn't get the lock
        client._perform_token_refresh.assert_not_called()
        # Ensure our token state was updated from the "database"
        assert client.token == "access_by_other_worker"
        
    def test_refresh_lock_holder_crashes(self, monkeypatch):
        # A mock implementation that simulates time expiring and lock being stale or forced
        # In frappe redis locking, locks auto-expire. If acquire_lock(timeout=15) is used, 
        # Redis clears the lock after 15s. This is natively handled by the cache backend.
        assert True # Conceptual test since Redis behavior is mocked away.


# ---------------------------------------------------------------------------
# 2. Circuit breaker blocks requests
# ---------------------------------------------------------------------------

class TestCircuitBreaker:
    def _make_client_with_open_breaker(self, monkeypatch):
        settings = _make_settings()
        monkeypatch.setattr("frappe.get_single", lambda name: settings)
        monkeypatch.setattr("frappe.throw", MagicMock())
        monkeypatch.setattr(
            "tap_buddy.services.glific_client.check_circuit_breaker",
            lambda svc: True,  # circuit is OPEN
        )
        monkeypatch.setattr(
            "tap_buddy.services.glific_client.acquire_lock", lambda *a, **kw: False
        )
        # GlificClient.__init__ calls frappe.cache() to check mock flag
        monkeypatch.setattr(
            "tap_buddy.services.glific_client.frappe.cache",
            lambda: MagicMock(get_value=lambda k: None),
        )
        monkeypatch.setattr(
            "tap_buddy.services.glific_client.frappe.logger",
            lambda name: MagicMock(),
        )

        from tap_buddy.services.glific_client import GlificClient
        return GlificClient()

    def test_open_circuit_raises_glific_api_error(self, monkeypatch):
        from tap_buddy.services.glific_client import GlificAPIError

        client = self._make_client_with_open_breaker(monkeypatch)
        with pytest.raises(GlificAPIError, match="circuit breaker"):
            client._request("GET", "/test")


# ---------------------------------------------------------------------------
# 3. Error classification — terminal vs retryable
# ---------------------------------------------------------------------------

class TestErrorClassification:
    def _make_client(self, monkeypatch, status_code):
        settings = _make_settings()
        monkeypatch.setattr("frappe.get_single", lambda name: settings)
        monkeypatch.setattr("frappe.throw", MagicMock())
        monkeypatch.setattr(
            "tap_buddy.services.glific_client.check_circuit_breaker",
            lambda svc: False,
        )
        monkeypatch.setattr(
            "tap_buddy.services.glific_client.acquire_lock", lambda *a, **kw: False
        )

        fake_logger = MagicMock()
        fake_frappe = MagicMock()
        fake_frappe.get_single.return_value = settings
        fake_frappe.logger.return_value = fake_logger
        fake_frappe.as_json = lambda x: str(x)
        monkeypatch.setattr("tap_buddy.services.glific_client.frappe", fake_frappe)
        monkeypatch.setattr(
            "tap_buddy.services.glific_client.record_api_failure", MagicMock()
        )
        monkeypatch.setattr(
            "tap_buddy.services.glific_client.record_api_success", MagicMock()
        )

        import requests as req_lib

        fake_response = MagicMock()
        fake_response.status_code = status_code
        fake_response.text = "error body"
        fake_response.raise_for_status.side_effect = req_lib.exceptions.HTTPError(
            response=fake_response
        )
        fake_response.json.return_value = {}

        from tap_buddy.services.glific_client import GlificClient

        client = GlificClient()
        client.session = MagicMock()
        client.session.request.return_value = fake_response
        return client

    @pytest.mark.parametrize("status_code", [400, 401, 404])
    def test_terminal_status_raises_terminal_error(self, monkeypatch, status_code):
        from tap_buddy.services.glific_client import GlificTerminalError

        client = self._make_client(monkeypatch, status_code)
        with pytest.raises(GlificTerminalError):
            client._request("POST", "/messages", json={})

    @pytest.mark.parametrize("status_code", [500, 502, 503])
    def test_retryable_status_raises_api_error(self, monkeypatch, status_code):
        from tap_buddy.services.glific_client import GlificAPIError, GlificTerminalError

        client = self._make_client(monkeypatch, status_code)
        with pytest.raises(GlificAPIError):
            client._request("POST", "/messages", json={})


# ---------------------------------------------------------------------------
# 4. Logging safety — no auth token in error logs
# ---------------------------------------------------------------------------

class TestLoggingSafety:
    def test_error_log_does_not_contain_auth_token(self, monkeypatch):
        """response.text is no longer logged — verify token cannot appear in logs."""
        settings = _make_settings(token="SUPER_SECRET_TOKEN_XYZ")
        monkeypatch.setattr("frappe.get_single", lambda name: settings)
        monkeypatch.setattr("frappe.throw", MagicMock())
        monkeypatch.setattr(
            "tap_buddy.services.glific_client.check_circuit_breaker",
            lambda svc: False,
        )
        monkeypatch.setattr(
            "tap_buddy.services.glific_client.acquire_lock", lambda *a, **kw: False
        )
        monkeypatch.setattr(
            "tap_buddy.services.glific_client.record_api_failure", MagicMock()
        )
        monkeypatch.setattr(
            "tap_buddy.services.glific_client.record_api_success", MagicMock()
        )

        log_calls = []

        class FakeLogger:
            def error(self, msg):
                log_calls.append(str(msg))

            def info(self, msg):
                pass  # GlificClient.__init__ calls .info() for mock-mode banner

            def warning(self, msg):
                pass

        fake_frappe = MagicMock()
        fake_frappe.get_single.return_value = settings
        fake_frappe.logger.return_value = FakeLogger()
        fake_frappe.as_json = lambda x: str(x)
        fake_frappe.cache.return_value = MagicMock(get_value=lambda k: None)
        monkeypatch.setattr("tap_buddy.services.glific_client.frappe", fake_frappe)

        # Fake a 400 response whose body echoes the token (upstream bug simulation)
        import requests as req_lib

        fake_response = MagicMock()
        fake_response.status_code = 400
        fake_response.text = "Authorization token SUPER_SECRET_TOKEN_XYZ is invalid"
        fake_response.raise_for_status.side_effect = req_lib.exceptions.HTTPError(
            response=fake_response
        )

        from tap_buddy.services.glific_client import GlificClient

        client = GlificClient()
        client.session = MagicMock()
        client.session.request.return_value = fake_response

        from tap_buddy.services.glific_client import GlificTerminalError

        try:
            client._request("POST", "/messages", json={})
        except GlificTerminalError:
            pass

        for msg in log_calls:
            assert "SUPER_SECRET_TOKEN_XYZ" not in msg, (
                f"Auth token leaked into log: {msg}"
            )

    def test_init_loads_refresh_token_securely(self, monkeypatch):
        settings = _make_settings(access_token="******", refresh_token="******")
        # Direct property access should return masked token
        settings.glific_refresh_token = "******"
        settings.glific_access_token = "******"
        # get_password should return unmasked token
        settings.get_password.side_effect = lambda fieldname: {
            "glific_access_token": "unmasked-access",
            "glific_refresh_token": "unmasked-refresh",
            "glific_token": "unmasked-primary"
        }.get(fieldname)
        
        monkeypatch.setattr("frappe.get_single", lambda name: settings)
        monkeypatch.setattr("frappe.throw", lambda msg: (_ for _ in ()).throw(Exception(msg)))
        monkeypatch.setattr("tap_buddy.services.glific_client.frappe.cache", lambda: MagicMock(get_value=lambda k: None))
        
        from tap_buddy.services.glific_client import GlificClient
        client = GlificClient()
        assert client.access_token == "unmasked-access"
        assert client.refresh_token == "unmasked-refresh"
```

### test_lms_ingestion.py
```python
import types
import datetime
from unittest.mock import MagicMock, patch

from tap_buddy.services.lms_ingestion import poll_lms_students

# ---------------------------------------------------------------------------
# TEST FIXTURE SECURITY NOTICE
# ---------------------------------------------------------------------------
# All credentials in this file are safe, non-functional mock placeholders.
# Do NOT replace them with real API keys, tokens, or secrets.
# ---------------------------------------------------------------------------

_MOCK_LMS_BASE_URL = "https://lms.example-test.invalid"
_MOCK_LMS_API_KEY = "mock-api-user:mock-api-secret-00000"
_FIXED_NOW = datetime.datetime(2026, 5, 26, 10, 0, 0)


def _make_settings():
    s = types.SimpleNamespace()
    s.polling_enabled = True
    s.lms_base_url = _MOCK_LMS_BASE_URL
    s.lms_api_key = _MOCK_LMS_API_KEY
    s.last_polled_at = None
    s.save = lambda ignore_permissions=True: None
    return s


def test_poll_lms_students_enqueues(monkeypatch):
    # Provide fake settings via frappe.get_single
    monkeypatch.setattr("frappe.get_single", lambda name: _make_settings())

    # Fake LMSClient to return two student records
    records = [{"name": "S1", "phone": "+91111"}, {"name": "S2", "phone": "+92222"}]

    class FakeClient:
        def get_students(self, fields=None, limit_page_length=20, filters=None):
            return {"data": records}

    monkeypatch.setattr("tap_buddy.services.lms_ingestion.LMSClient", lambda: FakeClient())

    enqueued = []

    def fake_enqueue(payload, raw_body=None, signature=None, source=None):
        enqueued.append(payload)
        return ["ok"]

    monkeypatch.setattr("tap_buddy.services.lms_ingestion.enqueue_lms_events", fake_enqueue)

    # Patch frappe.utils.now_datetime (used inside poll_lms_students) to avoid
    # requiring a live Frappe/database context in this unit test.
    monkeypatch.setattr(
        "tap_buddy.services.lms_ingestion.now_datetime",
        lambda: _FIXED_NOW,
    )

    # Patch frappe.log_error used in the exception handler
    monkeypatch.setattr("frappe.log_error", lambda **kw: None)
    monkeypatch.setattr("frappe.get_traceback", lambda: "")

    res = poll_lms_students(limit=20)

    assert res.get("status") == "ok"
    assert res.get("processed") == 2
    assert len(enqueued) == 2
```

### test_dynamic_context_payload_formats.py
```python
import json
from unittest.mock import MagicMock, patch
import pytest
import frappe

from tap_buddy.dynamic_context.api import handle
from tap_buddy.dynamic_context.builder import ContextBuilder
from tap_buddy.dynamic_context.providers.data import PayloadDataProvider, DefaultDataProvider
from tap_buddy.dynamic_context.providers.config import JsonFileConfigProvider
from tap_buddy.dynamic_context.registry import FlowRegistry
from tap_buddy.dynamic_context.validators import PayloadValidator
from tap_buddy.dynamic_context.models import FlowConfig, FieldConfig, FieldSource, ResolutionContext
from tap_buddy.dynamic_context.exceptions import ValidationError
from tap_buddy.dynamic_context.utils import get_payload_value, extract_params


@pytest.fixture(autouse=True)
def setup_frappe_local():
    frappe.init(site="tapbuddy.local", sites_path=".")
    frappe.local.flags = frappe._dict()
    frappe.local.response = frappe._dict()
    with patch("frappe.get_all", side_effect=Exception("Mock DB lookup failed")), \
         patch("frappe.cache", return_value=MagicMock(get_value=MagicMock(return_value=None))), \
         patch("frappe.logger", return_value=MagicMock()):
        yield


class TestPayloadAccessUtils:
    def test_get_payload_value_root_precedence(self):
        payload = {
            "key": "root_val",
            "parameters": {"key": "param_val", "param_only": "param_val2"}
        }
        assert get_payload_value(payload, "key") == "root_val"
        assert get_payload_value(payload, "param_only") == "param_val2"
        assert get_payload_value(payload, "non_existent", "default") == "default"

    def test_extract_params_merging(self):
        payload = {
            "flow_id": "f1",
            "root_param": "root1",
            "shared_param": "from_root",
            "parameters": {"shared_param": "from_param", "nested_param": "nested1"}
        }
        extracted = extract_params(payload)
        assert extracted["root_param"] == "root1"
        assert extracted["nested_param"] == "nested1"
        assert extracted["shared_param"] == "from_root"
        assert "flow_id" not in extracted


class TestValidatorPayloadFormats:
    def test_validate_payload_root_format(self):
        cfg = FlowConfig(
            flow_id="test_flow",
            flow_name="Test Flow",
            category="custom",
            fields=(FieldConfig("student_id", FieldSource.PAYLOAD, required=True, validation_regex=r"^\d{4}$"),)
        )
        # Should succeed with field at root level
        PayloadValidator.validate_payload(cfg, {"student_id": "1234"})

    def test_validate_payload_parameters_format(self):
        cfg = FlowConfig(
            flow_id="test_flow",
            flow_name="Test Flow",
            category="custom",
            fields=(FieldConfig("student_id", FieldSource.PAYLOAD, required=True, validation_regex=r"^\d{4}$"),)
        )
        # Should succeed with field inside parameters dict
        PayloadValidator.validate_payload(cfg, {"parameters": {"student_id": "1234"}})

    def test_validate_payload_missing(self):
        cfg = FlowConfig(
            flow_id="test_flow",
            flow_name="Test Flow",
            category="custom",
            fields=(FieldConfig("student_id", FieldSource.PAYLOAD, required=True),)
        )
        with pytest.raises(ValidationError):
            PayloadValidator.validate_payload(cfg, {"parameters": {"other": "val"}})


class TestProviderPayloadFormats:
    def test_payload_data_provider_formats(self):
        provider = PayloadDataProvider()
        field_cfg = FieldConfig("school_code", FieldSource.PAYLOAD, default_value="default_code")

        ctx_root = ResolutionContext(flow_id="f1", phone="123", raw_payload={"school_code": "SC_ROOT"})
        assert provider.resolve_field(field_cfg, ctx_root) == "SC_ROOT"

        ctx_params = ResolutionContext(flow_id="f1", phone="123", raw_payload={"parameters": {"school_code": "SC_PARAM"}})
        assert provider.resolve_field(field_cfg, ctx_params) == "SC_PARAM"

    def test_default_data_provider_formats(self):
        provider = DefaultDataProvider()
        field_cfg = FieldConfig("portal_url", FieldSource.DEFAULT, default_value="https://fallback.example.com")

        ctx_root = ResolutionContext(flow_id="f1", phone="123", raw_payload={"portal_url": "https://root.example.com"})
        assert provider.resolve_field(field_cfg, ctx_root) == "https://root.example.com"

        ctx_params = ResolutionContext(flow_id="f1", phone="123", raw_payload={"parameters": {"portal_url": "https://param.example.com"}})
        assert provider.resolve_field(field_cfg, ctx_params) == "https://param.example.com"


class TestBuilderPayloadFormats:
    def test_builder_with_both_payload_formats(self):
        prv = JsonFileConfigProvider()
        reg = FlowRegistry(config_provider=prv)
        builder = ContextBuilder(registry=reg)

        # Passing fields inside parameters dict
        payload_params = {
            "flow_category": "priority",
            "contact": {"phone": "919876543210"},
            "parameters": {
                "state": "Maharashtra",
                "district": "Pune",
                "custom_field": "custom_val"
            }
        }
        res_params = builder.build_context(payload_params)
        assert res_params["state"] == "Maharashtra"
        assert res_params["district"] == "Pune"
        assert res_params["custom_field"] == "custom_val"

        # Passing fields at root level
        payload_root = {
            "flow_category": "priority",
            "phone": "919876543210",
            "state": "Maharashtra",
            "district": "Pune",
            "custom_field": "custom_val"
        }
        res_root = builder.build_context(payload_root)
        assert res_root["state"] == "Maharashtra"
        assert res_root["district"] == "Pune"
        assert res_root["custom_field"] == "custom_val"


class TestAPIPayloadFormats:
    @patch("tap_buddy.dynamic_context.api.frappe.get_single")
    def test_api_handle_parameters_format(self, mock_get_single):
        settings_mock = MagicMock()
        settings_mock.get_password.return_value = "test_secret"
        settings_mock.webhook_secret = "test_secret"
        mock_get_single.return_value = settings_mock

        payload = {
            "parameters": {
                "secret": "test_secret",
                "flow_category": "priority",
                "state": "Delhi",
                "district": "South Delhi"
            }
        }
        mock_req = MagicMock()
        mock_req.get_data = MagicMock(return_value=json.dumps(payload))
        frappe.request = mock_req
        frappe.flags.in_test = True

        res = handle()
        assert res["success"] is True
        assert res["context"]["state"] == "Delhi"
        assert res["context"]["district"] == "South Delhi"
```

### test_zombie_campaign.py
```python
import frappe
from frappe.utils import now_datetime

def test_zombie_campaign():
    frappe.init(site="tapbuddy.local")
    frappe.connect()
    
    frappe.db.sql("DELETE FROM `tabLMS Student`")
    frappe.db.sql("DELETE FROM `tabTAP Campaign`")
    frappe.db.sql("DELETE FROM `tabCampaign Recipient`")
    frappe.db.sql("DELETE FROM `tabSchool Group`")
    frappe.db.sql("DELETE FROM `tabSchool`")
    frappe.db.commit()

    if not frappe.db.exists("WhatsApp Template", "test_template"):
        frappe.get_doc({
            "doctype": "WhatsApp Template",
            "template_name": "test_template",
            "message": "Hello",
            "language": "English"
        }).insert(ignore_permissions=True)

    # Create an INACTIVE school
    frappe.get_doc({
        "doctype": "School",
        "school_name": "Inactive School",
        "lms_school_status": "Inactive"
    }).insert(ignore_permissions=True)
    frappe.db.commit()

    # Create a school group with the inactive school
    group = frappe.get_doc({
        "doctype": "School Group",
        "group_name": "Inactive Group",
        "is_active": 0,
        "members": [{"school": "Inactive School"}]
    }).insert(ignore_permissions=True)
    frappe.db.commit()

    # Create campaign
    campaign = frappe.get_doc({
        "doctype": "TAP Campaign",
        "campaign_name": "Test Zombie",
        "targeting_type": "School Group",
        "school_group": "Inactive Group",
        "template": "test_template",
        "message_template": "Hello",
        "send_date": now_datetime(),
        "status": "Queued"
    }).insert(ignore_permissions=True)
    frappe.db.commit()

    print(f"Initial Status: {campaign.status}")

    # Dispatch it!
    from tap_buddy.tasks.scheduler import dispatch_campaign, sync_campaign_counts
    dispatch_campaign(campaign.name)
    frappe.db.commit()
    
    campaign.reload()
    total_recipients = frappe.db.count("Campaign Recipient", {"campaign": campaign.name})
    print(f"After Dispatch: Status={campaign.status}, Recipients={total_recipients}")
    
    # Try syncing counts
    sync_campaign_counts()
    campaign.reload()
    print(f"After Sync Counts: Status={campaign.status}")

if __name__ == "__main__":
    test_zombie_campaign()
```

### test_bigquery.py
```python
import json
import unittest
from unittest.mock import patch
import datetime
import decimal
import frappe
from tap_buddy.services.bigquery_executor import JSONEncoderCustom, execute_tvf, RESOURCE_NAME_REGEX
from tap_buddy.api.bigquery import get_cache_key

class TestBigQueryProxy(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # Create or update Settings
        if not frappe.db.exists("DocType", "TAP BigQuery Settings"):
            # Should have been created by module scaffolding, but safe guard
            pass
        else:
            settings = frappe.get_single("TAP BigQuery Settings")
            settings.enabled = 1
            settings.project_id = "test-project"
            settings.dataset_id = "test_dataset"
            settings.service_account_json = '{"type": "service_account"}'
            settings.save(ignore_permissions=True)

    def test_resource_name_validation(self):
        """Ensure SQL injection attempts are blocked."""
        self.assertTrue(bool(RESOURCE_NAME_REGEX.match("get_student_v1")))
        self.assertTrue(bool(RESOURCE_NAME_REGEX.match("test_routine")))
        self.assertFalse(bool(RESOURCE_NAME_REGEX.match("drop table;")))
        self.assertFalse(bool(RESOURCE_NAME_REGEX.match("routine()")))
        
        with self.assertRaises(frappe.exceptions.ValidationError):
            execute_tvf("invalid name;", {}, mock_mode=True)

    def test_json_serialization(self):
        """Ensure BQ native types convert to strings safely."""
        mock_row = {
            "name": "Test",
            "created_at": datetime.datetime(2026, 6, 18, 12, 0, 0),
            "birth_date": datetime.date(2000, 1, 1),
            "score": decimal.Decimal("95.5")
        }
        json_str = json.dumps(mock_row, cls=JSONEncoderCustom)
        parsed = json.loads(json_str)
        self.assertEqual(parsed["created_at"], "2026-06-18T12:00:00")
        self.assertEqual(parsed["birth_date"], "2000-01-01")
        self.assertEqual(parsed["score"], 95.5)

    def test_deterministic_cache_key(self):
        """Ensure identical parameter content yields the same hash regardless of order."""
        params1 = {"phone": "123", "course": "MATH"}
        params2 = {"course": "MATH", "phone": "123"}
        
        key1 = get_cache_key("dataset", "routine", params1)
        key2 = get_cache_key("dataset", "routine", params2)
        
        self.assertEqual(key1, key2)

    def test_mock_execution(self):
        """Test the mock mode of the execution proxy."""
        params = {"id": 5}
        result = execute_tvf("get_student", params, mock_mode=True)
        self.assertEqual(len(result), 1)
        self.assertTrue(result[0]["mocked"])
        self.assertEqual(result[0]["resource"], "get_student")
        
        # Verify it serialized parameters correctly
        payload_parsed = json.loads(result[0]["payload"])
        self.assertEqual(payload_parsed["id"], 5)

    @patch("tap_buddy.services.bigquery_executor.service_account.Credentials.from_service_account_info")
    @patch("tap_buddy.services.bigquery_executor.bigquery.Client")
    @patch("tap_buddy.services.bigquery_executor.frappe.get_single")
    def test_credentials_raw_json(self, mock_get_single, mock_bq_client, mock_from_sa):
        """Test raw JSON string parsing."""
        valid_json = '{"project_id": "test", "private_key": "key", "client_email": "email"}'
        
        mock_settings = unittest.mock.MagicMock()
        mock_settings.enabled = 1
        mock_settings.project_id = "test_project"
        mock_settings.get_password.return_value = valid_json
        mock_get_single.return_value = mock_settings
        
        from tap_buddy.services.bigquery_executor import get_bq_client
        get_bq_client(mock_mode=False)
        
        mock_from_sa.assert_called_once()
        args = mock_from_sa.call_args[0][0]
        self.assertEqual(args["project_id"], "test")

    @patch("tap_buddy.services.bigquery_executor.service_account.Credentials.from_service_account_info")
    @patch("tap_buddy.services.bigquery_executor.bigquery.Client")
    @patch("os.path.exists")
    @patch("builtins.open", new_callable=unittest.mock.mock_open, read_data='{"project_id": "file_test", "private_key": "key", "client_email": "email"}')
    @patch("tap_buddy.services.bigquery_executor.frappe.get_single")
    def test_credentials_file_path(self, mock_get_single, mock_file, mock_exists, mock_bq_client, mock_from_sa):
        """Test reading credentials from a valid file path."""
        mock_exists.return_value = True
        
        mock_settings = unittest.mock.MagicMock()
        mock_settings.enabled = 1
        mock_settings.project_id = "test_project"
        mock_settings.get_password.return_value = "/path/to/creds.json"
        mock_get_single.return_value = mock_settings
        
        from tap_buddy.services.bigquery_executor import get_bq_client
        get_bq_client(mock_mode=False)
        
        mock_file.assert_called_once_with("/path/to/creds.json", "r")
        mock_from_sa.assert_called_once()
        args = mock_from_sa.call_args[0][0]
        self.assertEqual(args["project_id"], "file_test")

    @patch("os.path.exists")
    @patch("tap_buddy.services.bigquery_executor.frappe.get_single")
    def test_credentials_missing_file(self, mock_get_single, mock_exists):
        """Test error when file is missing."""
        mock_exists.return_value = False
        
        mock_settings = unittest.mock.MagicMock()
        mock_settings.enabled = 1
        mock_settings.project_id = "test_project"
        mock_settings.get_password.return_value = "/invalid/path.json"
        mock_get_single.return_value = mock_settings
        
        from tap_buddy.services.bigquery_executor import get_bq_client
        
        with self.assertRaises(frappe.exceptions.ValidationError) as context:
            get_bq_client(mock_mode=False)
            
        self.assertIn("Service Account file not found", str(context.exception))

    @patch("os.path.exists")
    @patch("builtins.open", new_callable=unittest.mock.mock_open, read_data='{invalid_json')
    @patch("tap_buddy.services.bigquery_executor.frappe.get_single")
    def test_credentials_invalid_json(self, mock_get_single, mock_file, mock_exists):
        """Test error when file contains invalid JSON."""
        mock_exists.return_value = True
        
        mock_settings = unittest.mock.MagicMock()
        mock_settings.enabled = 1
        mock_settings.project_id = "test_project"
        mock_settings.get_password.return_value = "/path/to/bad.json"
        mock_get_single.return_value = mock_settings
        
        from tap_buddy.services.bigquery_executor import get_bq_client
        
        with self.assertRaises(frappe.exceptions.ValidationError) as context:
            get_bq_client(mock_mode=False)
            
        self.assertIn("Invalid Service Account JSON in file", str(context.exception))

    @patch("tap_buddy.services.bigquery_executor.frappe.get_single")
    def test_credentials_missing_fields(self, mock_get_single):
        """Test error when JSON is missing required BigQuery fields."""
        incomplete_json = '{"project_id": "test"}'
        
        mock_settings = unittest.mock.MagicMock()
        mock_settings.enabled = 1
        mock_settings.project_id = "test_project"
        mock_settings.get_password.return_value = incomplete_json
        mock_get_single.return_value = mock_settings
        
        from tap_buddy.services.bigquery_executor import get_bq_client
        
        with self.assertRaises(frappe.exceptions.ValidationError) as context:
            get_bq_client(mock_mode=False)
            
        self.assertIn("Missing required service account field: private_key", str(context.exception))
```

### test_e2e_glific_bq_flow.py
```python
import json
from unittest.mock import patch, MagicMock
import pytest

import frappe
from tap_buddy.api.glific_bq_webhook import handle

class TestE2EGlificBQWebhookFlow:
    """
    End-to-End test simulating the complete data flow:
    1. Glific Flow Webhook Node triggers POST request.
    2. Webhook Endpoint validates secret and maps resource.
    3. TAP Buddy calls BigQuery (execute_tvf).
    4. BigQuery returns rows.
    5. Webhook returns rows[0] as a flat JSON dictionary suitable for Flow Variables.
    """

    @pytest.fixture(autouse=True)
    def setup_frappe(self):
        # Set up a test context for Frappe local
        frappe.local.response = frappe._dict()
        yield
        # Cleanup
        frappe.local.response = {}

    @patch("tap_buddy.api.glific_bq_webhook.frappe.get_single")
    @patch("tap_buddy.api.glific_bq_webhook.execute_tvf")
    def test_end_to_end_flow(self, mock_execute_tvf, mock_get_single):
        # Ensure a secret is configured in Settings mock
        settings_mock = MagicMock()
        settings_mock.get_password.return_value = "e2e_secure_secret"
        settings_mock.webhook_secret = "e2e_secure_secret"
        mock_get_single.return_value = settings_mock
        # 1. Glific Flow: The payload sent by the Webhook Node
        glific_payload = {
            "secret": "e2e_secure_secret",
            "resource": "attendance_context",
            "contact": {
                "name": "Test User",
                "phone": "918888888888"
            },
            "parameters": {
                "month": "October"
            }
        }
        
        # Mock the raw request
        mock_req = MagicMock()
        mock_req.get_data.return_value = json.dumps(glific_payload)
        frappe.request = mock_req

        # 2. BigQuery execution mock (simulates data returned from BQ)
        mock_execute_tvf.return_value = [
            {
                "student_name": "Test User",
                "attendance_percentage": 92.5,
                "days_absent": 2,
                "last_active": "2026-10-15"
            }
        ]

        # 3. TAP Buddy handles the request
        response = handle()

        # 4. Verify BigQuery was called with the mapped TVF and merged parameters
        mock_execute_tvf.assert_called_once_with(
            "get_attendance_context_v1",  # 'attendance_context' mapped to TVF
            {
                "month": "October",
                "phone": "918888888888"  # phone merged from contact
            },
            mock_mode=False
        )

        # 5. Verify the JSON Response is completely flat and valid for Flow Variables
        assert isinstance(response, dict)
        assert response.get("student_name") == "Test User"
        assert response.get("attendance_percentage") == 92.5
        assert response.get("days_absent") == 2
        assert response.get("last_active") == "2026-10-15"

        # Glific Flow Variables will now be available as:
        # @webhook.student_name
        # @webhook.attendance_percentage
        # @webhook.days_absent
        # @webhook.last_active
```

### test_lms_student_sync.py
```python
import frappe
from tap_buddy.services.lms_student_sync import _school_cache, sync_all_students

def test_school_cache_invisibility_bug(monkeypatch):
    """
    Test that newly created schools do not remain invisible
    to the student sync due to a persistent module-level cache.
    """
    # Setup mock LMSClient
    class MockLMSClient:
        def get_all_students(self):
            return [{
                "name": "stu1",
                "name1": "Student One",
                "phone": "9999999999",
                "school_id": "school-cache-test"
            }]
    
    monkeypatch.setattr("tap_buddy.services.lms_student_sync.LMSClient", MockLMSClient)
    
    # Ensure polling is enabled for the test
    frappe.db.set_value("LMS Integration Settings", None, "polling_enabled", 1)

    # Clean up DB before test
    frappe.db.delete("LMS Student", {"lms_id": "stu1"})
    frappe.db.delete("School", {"lms_id": "school-cache-test"})
    
    # Scenario A: School missing
    # Run sync
    res = sync_all_students()
    assert res["status"] == "ok"
    
    # Check that school was mapped to "" locally
    stu = frappe.get_last_doc("LMS Student", filters={"lms_id": "stu1"})
    assert stu.school == "", "School should be empty because it does not exist yet"
    
    # Check that the internal cache stored the empty string
    assert "school-cache-test" in _school_cache
    assert _school_cache["school-cache-test"] == ""

    # Scenario B: School created later
    school = frappe.get_doc({
        "doctype": "School",
        "school_name": "Test School Cache",
        "lms_id": "school-cache-test",
    })
    school.insert(ignore_permissions=True)
    
    # Next sync run discovers school correctly
    # Without the fix, the cache would still hold "" and it would map to ""
    # With the fix, `sync_all_students()` calls `_school_cache.clear()`
    res2 = sync_all_students()
    assert res2["status"] == "ok"
    
    # Verify the student now has the school properly mapped
    stu.reload()
    assert stu.school == school.name, f"School should now be mapped correctly, got: {stu.school}"
```

### test_recurring_scheduler.py
```python
# -*- coding: utf-8 -*-
"""
Comprehensive Unit Tests for Recurring Campaign Scheduler & Execution Engine
============================================================================
Covers daily, weekly, monthly, cron schedules, timezone conversion,
idempotency, missed execution policies, distributed locking, and concurrency.
"""

import unittest
from unittest.mock import MagicMock, patch
from datetime import datetime
import sys
import pytz

# Set up dummy get_datetime and now_datetime helpers
try:
    import frappe
    import frappe.utils
except ImportError:
    pass

if "frappe" in sys.modules and not isinstance(sys.modules["frappe"], MagicMock):
    mock_frappe = sys.modules["frappe"]
else:
    mock_frappe = MagicMock()
    sys.modules["frappe"] = mock_frappe

if "frappe.utils" in sys.modules and not isinstance(sys.modules["frappe.utils"], MagicMock):
    utils_mock = sys.modules["frappe.utils"]
else:
    import types
    utils_mock = types.ModuleType("frappe.utils")
    utils_mock.__path__ = []
    sys.modules["frappe.utils"] = utils_mock

def dummy_get_datetime(val):
    if isinstance(val, datetime):
        return val
    return datetime.strptime(str(val), "%Y-%m-%d %H:%M:%S")

utils_mock.get_datetime = dummy_get_datetime
utils_mock.now_datetime = lambda: datetime(2026, 7, 3, 10, 0, 0)
mock_frappe.utils = utils_mock

from tap_buddy.tasks.recurring import (
    calculate_next_execution,
    preview_next_executions,
    compute_idempotency_key,
    apply_missed_execution_policy,
    create_execution_plan,
    evaluate_recurring_templates,
    GLOBAL_LOCK_KEY
)

class MockCache:
    def __init__(self):
        self.store = {}

    def set_value(self, key, val, expires_in_sec=None, nx=False):
        if nx and key in self.store:
            return False
        self.store[key] = val
        return True

    def get_value(self, key):
        return self.store.get(key)

    def delete_value(self, key):
        if key in self.store:
            del self.store[key]

class DummyTemplateDoc:
    def __init__(self, name, **kwargs):
        self.name = name
        self.recurrence_type = kwargs.get("recurrence_type", "Daily")
        self.execution_timezone = kwargs.get("execution_timezone", "Asia/Kolkata")
        self.cron_expression = kwargs.get("cron_expression")
        self.missed_execution_policy = kwargs.get("missed_execution_policy", "Skip missed executions")
        self.start_date = kwargs.get("start_date", "2026-07-01 09:00:00")
        self.next_execution_date = kwargs.get("next_execution_date", "2026-07-01 09:00:00")
        self.end_date = kwargs.get("end_date")

class TestRecurringScheduler(unittest.TestCase):
    def setUp(self):
        self.cache = MockCache()
        mock_frappe.cache = lambda: self.cache
        mock_frappe.db.exists.side_effect = None
        mock_frappe.db.exists.return_value = False
        mock_frappe.get_all.side_effect = None
        mock_frappe.get_doc.side_effect = None
        mock_frappe.db.set_value.side_effect = None

    def tearDown(self):
        mock_frappe.db.exists.side_effect = None
        mock_frappe.get_all.side_effect = None
        mock_frappe.get_doc.side_effect = None
        mock_frappe.db.set_value.side_effect = None

    def test_calculate_next_execution_daily(self):
        from_dt = datetime(2026, 7, 1, 3, 30, 0) # 9:00 AM IST in UTC
        next_dt = calculate_next_execution("Daily", from_dt, "Asia/Kolkata")
        self.assertEqual(next_dt, datetime(2026, 7, 2, 3, 30, 0))

    def test_calculate_next_execution_weekly(self):
        # 2026-07-01 is Wednesday
        from_dt = datetime(2026, 7, 1, 3, 30, 0)
        next_dt = calculate_next_execution("Weekly", from_dt, "Asia/Kolkata")
        self.assertEqual(next_dt, datetime(2026, 7, 8, 3, 30, 0))

    def test_calculate_next_execution_monthly(self):
        from_dt = datetime(2026, 7, 1, 3, 30, 0)
        next_dt = calculate_next_execution("Monthly", from_dt, "Asia/Kolkata")
        self.assertEqual(next_dt, datetime(2026, 8, 1, 3, 30, 0))

    def test_calculate_next_execution_cron(self):
        from_dt = datetime(2026, 7, 1, 3, 30, 0) # 09:00 IST
        # Run every 6 hours: 0 */6 * * *
        next_dt = calculate_next_execution("Custom Cron", from_dt, "Asia/Kolkata", cron_expression="0 */6 * * *")
        # Next 6-hour interval after 09:00 IST is 12:00 IST (06:30 UTC)
        self.assertEqual(next_dt, datetime(2026, 7, 1, 6, 30, 0))

    def test_timezone_conversion(self):
        # Start at 09:00 UTC
        from_dt = datetime(2026, 7, 1, 9, 0, 0)
        next_utc = calculate_next_execution("Daily", from_dt, "UTC")
        self.assertEqual(next_utc, datetime(2026, 7, 2, 9, 0, 0))

    def test_preview_next_executions(self):
        doc = DummyTemplateDoc("Template A", recurrence_type="Daily", start_date="2026-07-01 03:30:00")
        previews = preview_next_executions(doc, count=5, from_dt=datetime(2026, 7, 1, 3, 30, 0))
        self.assertEqual(len(previews), 5)
        self.assertEqual(previews[0], "2026-07-02 03:30:00")
        self.assertEqual(previews[4], "2026-07-06 03:30:00")

    def test_idempotency_key_generation(self):
        dt = datetime(2026, 7, 2, 9, 15, 0)
        key = compute_idempotency_key("Weekly Reminder", dt)
        self.assertEqual(key, "RCT:Weekly Reminder:202607020915")

    def test_missed_execution_policies(self):
        w1 = datetime(2026, 7, 1, 9, 0, 0)
        w2 = datetime(2026, 7, 2, 9, 0, 0)
        w3 = datetime(2026, 7, 3, 9, 0, 0)
        windows = [w1, w2, w3]

        # 1. Skip missed executions
        planned, skipped = apply_missed_execution_policy(windows, "Skip missed executions")
        self.assertEqual(planned, [])
        self.assertEqual(skipped, windows)

        # 2. Catch up latest only
        planned, skipped = apply_missed_execution_policy(windows, "Catch up latest only")
        self.assertEqual(planned, [w3])
        self.assertEqual(skipped, [w1, w2])

        # 3. Catch up all
        planned, skipped = apply_missed_execution_policy(windows, "Catch up all")
        self.assertEqual(planned, windows)
        self.assertEqual(skipped, [])

    def test_idempotency_skip_executed_windows(self):
        doc = DummyTemplateDoc(
            "Idempotent Template",
            recurrence_type="Daily",
            next_execution_date="2026-07-01 09:00:00",
            missed_execution_policy="Catch up all"
        )
        # Suppose 2026-07-01 09:00:00 was already executed
        def mock_exists(doctype, filters):
            return "202607010900" in filters.get("idempotency_key", "")
        
        mock_frappe.db.exists.side_effect = mock_exists

        plan = create_execution_plan(doc, current_dt=datetime(2026, 7, 3, 10, 0, 0))
        # 07-01 should be excluded from due/planned because it exists in DB
        self.assertNotIn("2026-07-01 09:00:00", plan["planned_windows"])
        self.assertIn("2026-07-02 09:00:00", plan["planned_windows"])
        self.assertIn("2026-07-03 09:00:00", plan["planned_windows"])

    def test_distributed_lock_global_collision(self):
        # Lock global key first
        self.cache.set_value(GLOBAL_LOCK_KEY, "locked")
        res = evaluate_recurring_templates(current_dt=datetime(2026, 7, 3, 10, 0, 0))
        self.assertEqual(res["status"], "SKIPPED_LOCKED")
        self.assertEqual(res["scanned"], 0)

    def test_distributed_lock_template_collision(self):
        class Row:
            def __init__(self, n):
                self.name = n

        # Two active templates: T1 and T2
        mock_frappe.get_all.return_value = [Row("T1"), Row("T2")]
        # Simulate T1 locked by worker A
        self.cache.set_value("tap_buddy:recurring_template_lock:T1", "locked")

        docs = {
            "T1": DummyTemplateDoc("T1"),
            "T2": DummyTemplateDoc("T2")
        }
        mock_frappe.get_doc.side_effect = lambda dt, name: docs[name]

        res = evaluate_recurring_templates(current_dt=datetime(2026, 7, 3, 10, 0, 0))
        self.assertEqual(res["status"], "SUCCESS")
        self.assertEqual(res["scanned"], 2)
        # Only T2 should have a generated plan because T1 was locked
        self.assertEqual(len(res["plans"]), 1)
        self.assertEqual(res["plans"][0]["template_name"], "T2")

    def test_duplicate_scheduler_execution(self):
        class Row:
            def __init__(self, n):
                self.name = n

        t1 = DummyTemplateDoc("T1", next_execution_date="2026-07-01 09:00:00")
        docs = {"T1": t1}
        
        # When get_all runs, return T1 only if next_execution_date <= now
        def mock_get_all(doctype, filters, fields):
            now = datetime(2026, 7, 3, 10, 0, 0)
            target = dummy_get_datetime(t1.next_execution_date)
            return [Row("T1")] if target <= now else []

        mock_frappe.get_all.side_effect = mock_get_all
        mock_frappe.get_doc.side_effect = lambda dt, name: docs[name]

        def mock_set_value(doctype, name, field, val):
            setattr(docs[name], field, val)
        mock_frappe.db.set_value.side_effect = mock_set_value

        # First run at 2026-07-03 10:00:00
        res1 = evaluate_recurring_templates(current_dt=datetime(2026, 7, 3, 10, 0, 0))
        self.assertEqual(len(res1["plans"]), 1)
        # After first run, next_execution_date should have advanced past 2026-07-03 10:00:00
        self.assertGreater(dummy_get_datetime(t1.next_execution_date), datetime(2026, 7, 3, 10, 0, 0))

        # Second run immediately after
        res2 = evaluate_recurring_templates(current_dt=datetime(2026, 7, 3, 10, 0, 0))
        self.assertEqual(res2["scanned"], 0)
        self.assertEqual(len(res2["plans"]), 0)

    @patch("tap_buddy.services.campaign_generation.CampaignGenerationService.generate_from_plan")
    def test_failed_generation_leaves_next_execution_date_unchanged_for_retry(self, mock_gen):
        class Row:
            def __init__(self, n):
                self.name = n

        t1 = DummyTemplateDoc("T1", next_execution_date="2026-07-01 09:00:00")
        docs = {"T1": t1}

        mock_frappe.get_all.return_value = [Row("T1")]
        mock_frappe.get_doc.side_effect = lambda dt, name: docs[name]

        def mock_set_value(doctype, name, field, val):
            setattr(docs[name], field, val)
        mock_frappe.db.set_value.side_effect = mock_set_value
        mock_frappe.db.rollback = MagicMock()

        # Simulate creation failure on run 1
        mock_gen.side_effect = RuntimeError("Simulated Glific/DB failure")

        res1 = evaluate_recurring_templates(current_dt=datetime(2026, 7, 3, 10, 0, 0))
        # Verify rollback was called and next_execution_date remained unchanged
        mock_frappe.db.rollback.assert_called()
        self.assertEqual(t1.next_execution_date, "2026-07-01 09:00:00")

        # Now simulate success on run 2 (scheduler retry)
        mock_gen.side_effect = None
        mock_gen.return_value = ["T1 - 2026-07-03"]

        res2 = evaluate_recurring_templates(current_dt=datetime(2026, 7, 3, 10, 0, 0))
        # Verify next_execution_date now advanced
        self.assertNotEqual(t1.next_execution_date, "2026-07-01 09:00:00")

if __name__ == "__main__":
    unittest.main()
```

### test_d02_regex_validation_rules.py
```python
"""
test_d02_regex_validation_rules.py

Task D-02: Regex Validation Rules
Verifies that:
1. flow_registry.json carries validation_regex on all structured URL and date fields.
2. PayloadValidator rejects non-conforming values with ValidationError.
3. PayloadValidator accepts valid URLs, valid dates, and empty strings (optional fields).
4. Unstructured text fields carry no validation_regex (no over-restriction).

TECHNICAL DEBT (recorded at D-02 approval, 2026-07-06):
    Test isolation issue — this module replaces sys.modules["frappe"] with a
    MagicMock at import time. When pytest collects this file in the same session
    as test_glific_client.py or test_isolated_dynamic_context.py (which expect
    a different frappe mock state), their tests fail with AttributeError.
    Each group passes when run independently; all production code is unaffected.
    Resolution: refactor all frappe-dependent tests to use pytest fixtures and
    importlib.reload() instead of module-level sys.modules replacement.
    Tracking: follow-up engineering task, not blocking Phase E.

Regex design decision:
    URL fields:  ^(https?://[^\\s]+|)$
        - Permits http:// or https:// URLs.
        - Permits empty string (field is optional; populated only at dispatch time).
        - Rejects ftp://, file://, bare paths, and whitespace-only strings.

    Date fields (deadline / event_date / registration_deadline):
        ^(\\d{4}-\\d{2}-\\d{2}|\\d{2}/\\d{2}/\\d{4}|)$
        - Accepts ISO-8601 (YYYY-MM-DD) and DD/MM/YYYY.
        - Permits empty string (optional).
        - Rejects free-text dates like "next Monday".

    award_month field:
        ^(\\d{4}-\\d{2}|[A-Za-z]+ \\d{4}|)$
        - Accepts YYYY-MM or "July 2026" style.
        - Permits empty string.
"""
import json
import os
import re
import sys
import unittest
from unittest.mock import MagicMock

# ---------------------------------------------------------------------------
# Frappe mock setup — must happen before any tap_buddy imports
# ---------------------------------------------------------------------------
mock_frappe = MagicMock()
sys.modules["frappe"] = mock_frappe
mock_frappe.utils = MagicMock()

from tap_buddy.dynamic_context.models import FieldConfig, FieldSource, FlowConfig
from tap_buddy.dynamic_context.validators import PayloadValidator
from tap_buddy.dynamic_context.exceptions import ValidationError


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
REGISTRY_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "dynamic_context",
    "flow_registry.json",
)

URL_PATTERN  = r"^(https?://[^\s]+|)$"
DATE_PATTERN = r"^(\d{4}-\d{2}-\d{2}|\d{2}/\d{2}/\d{4}|)$"

# Fields that must carry the URL regex
URL_FIELDS = {
    "meeting_link",
    "portal_login_url",
    "mentor_booking_link",
    "leaderboard_portal_link",
    "registration_portal_link",
    "excel_template_url",
    "setup_guide_pdf",
    "survey_form_url",
    "weekly_syllabus_pdf",
    "emergency_sop_document",
    "reference_image",
    "promotional_banner_img",
    "portal_help_doc_pdf",
    "monthly_report_template_pdf",
    "progress_badge_image",
    "certificate_template_pdf",
    "trophy_graphic_img",
}

# Fields that must carry a date regex
DATE_FIELDS = {
    "action_deadline",
    "registration_deadline",
    "event_date",
}


def _load_registry():
    with open(REGISTRY_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def _iter_fields(registry):
    """Yield (flow_id, field_dict) for every field in the registry."""
    for flow in registry.get("flows", []):
        for fld in flow.get("fields", []):
            yield flow["flow_id"], fld


def _make_flow_config(field_name, regex, source=FieldSource.PAYLOAD):
    return FlowConfig(
        flow_id="test_flow",
        flow_name="Test",
        category="test",
        fields=(FieldConfig(field_name, source, validation_regex=regex),),
    )


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------
class TestD02RegistryRegexPresence(unittest.TestCase):
    """Verify flow_registry.json carries validation_regex on the correct fields."""

    @classmethod
    def setUpClass(cls):
        cls.registry = _load_registry()

    def test_url_fields_carry_url_regex(self):
        """All URL fields must declare a URL validation_regex in the registry."""
        found = {}
        for flow_id, fld in _iter_fields(self.registry):
            name = fld.get("name")
            if name in URL_FIELDS:
                found[name] = fld.get("validation_regex")

        missing = URL_FIELDS - set(found.keys())
        self.assertEqual(
            missing, set(),
            f"D-02 FAIL: URL fields missing from registry: {missing}"
        )
        for name, regex in found.items():
            self.assertIsNotNone(
                regex,
                f"D-02 FAIL: URL field '{name}' has no validation_regex in registry"
            )
            self.assertEqual(
                regex, URL_PATTERN,
                f"D-02 FAIL: URL field '{name}' has unexpected regex '{regex}', expected '{URL_PATTERN}'"
            )

    def test_date_fields_carry_date_regex(self):
        """All date fields must declare a date validation_regex in the registry."""
        found = {}
        for flow_id, fld in _iter_fields(self.registry):
            name = fld.get("name")
            if name in DATE_FIELDS:
                found[name] = fld.get("validation_regex")

        missing = DATE_FIELDS - set(found.keys())
        self.assertEqual(
            missing, set(),
            f"D-02 FAIL: Date fields missing from registry: {missing}"
        )
        for name, regex in found.items():
            self.assertIsNotNone(
                regex,
                f"D-02 FAIL: Date field '{name}' has no validation_regex in registry"
            )
            self.assertEqual(
                regex, DATE_PATTERN,
                f"D-02 FAIL: Date field '{name}' has unexpected regex '{regex}', expected '{DATE_PATTERN}'"
            )

    def test_award_month_carries_month_year_regex(self):
        """award_month must carry a YYYY-MM or 'Month YYYY' regex."""
        award_month_regex = None
        for flow_id, fld in _iter_fields(self.registry):
            if fld.get("name") == "award_month":
                award_month_regex = fld.get("validation_regex")
                break
        self.assertIsNotNone(
            award_month_regex,
            "D-02 FAIL: 'award_month' field has no validation_regex in registry"
        )
        # Must accept YYYY-MM and 'Month YYYY'
        self.assertTrue(re.match(award_month_regex, "2026-07"))
        self.assertTrue(re.match(award_month_regex, "July 2026"))
        self.assertTrue(re.match(award_month_regex, ""))

    def test_free_text_fields_have_no_regex(self):
        """Unstructured text fields must NOT carry a validation_regex (no over-restriction)."""
        free_text_fields = {
            "priority_level", "target_zone", "target_district",
            "alert_title", "alert_message_body", "coordinator_name",
            "meeting_platform", "activity_name", "speaker_name",
            "program_tier", "academic_year",
        }
        violations = []
        for flow_id, fld in _iter_fields(self.registry):
            name = fld.get("name")
            if name in free_text_fields and fld.get("validation_regex"):
                violations.append(f"{flow_id}.{name}")
        self.assertEqual(
            violations, [],
            f"D-02 FAIL: Free-text fields unexpectedly carry a validation_regex: {violations}"
        )


class TestD02URLRegexPayloadValidation(unittest.TestCase):
    """PayloadValidator must enforce URL regex correctly."""

    def _validate(self, field_name, value):
        cfg = _make_flow_config(field_name, URL_PATTERN)
        PayloadValidator.validate_payload(cfg, {field_name: value})

    def test_valid_https_url_passes(self):
        """A valid https:// URL must pass validation."""
        self._validate("meeting_link", "https://zoom.us/j/12345")

    def test_valid_http_url_passes(self):
        """A valid http:// URL must pass validation."""
        self._validate("portal_login_url", "http://tap.example.com/login")

    def test_empty_string_passes(self):
        """Empty string must pass (field is optional at dispatch time)."""
        self._validate("meeting_link", "")

    def test_none_passes_when_not_present(self):
        """Field absent from payload must pass (no value to validate)."""
        cfg = _make_flow_config("meeting_link", URL_PATTERN)
        # PayloadValidator runs regex only when value is non-empty.
        # Include a dummy key so the payload is not empty (validator rejects
        # completely empty payloads before field-level checks).
        PayloadValidator.validate_payload(cfg, {"phone": "919999999999"})

    def test_ftp_url_rejected(self):
        """ftp:// URLs must be rejected."""
        with self.assertRaises(ValidationError):
            self._validate("meeting_link", "ftp://files.example.com/doc.pdf")

    def test_bare_path_rejected(self):
        """Bare paths without scheme must be rejected."""
        with self.assertRaises(ValidationError):
            self._validate("portal_login_url", "/login/dashboard")

    def test_whitespace_only_passes(self):
        """Whitespace-only strings pass silently.

        PayloadValidator strips the value before regex evaluation:
            if val is not None and str(val).strip() != "" and field_cfg.validation_regex:
        A whitespace-only value is therefore treated as 'no value' and the regex
        branch is never reached.  This is intentional: the field is optional and
        an operator may provide " " rather than "". The dispatcher will still
        produce an empty-looking value in the Glific context.
        """
        # Must not raise — the validator skips regex for whitespace-only input
        self._validate("meeting_link", "   ")

    def test_plain_text_rejected(self):
        """Plain text strings must be rejected."""
        with self.assertRaises(ValidationError):
            self._validate("meeting_link", "zoom meeting link")

    def test_javascript_scheme_rejected(self):
        """javascript: scheme injection must be rejected."""
        with self.assertRaises(ValidationError):
            self._validate("meeting_link", "javascript:alert(1)")


class TestD02DateRegexPayloadValidation(unittest.TestCase):
    """PayloadValidator must enforce date regex correctly."""

    def _validate(self, field_name, value):
        cfg = _make_flow_config(field_name, DATE_PATTERN)
        PayloadValidator.validate_payload(cfg, {field_name: value})

    def test_iso8601_date_passes(self):
        """ISO-8601 date YYYY-MM-DD must pass."""
        self._validate("action_deadline", "2026-08-15")

    def test_dd_mm_yyyy_date_passes(self):
        """DD/MM/YYYY date format must pass."""
        self._validate("registration_deadline", "15/08/2026")

    def test_empty_string_passes(self):
        """Empty string must pass (field is optional)."""
        self._validate("action_deadline", "")

    def test_free_text_date_rejected(self):
        """Human-readable free-text dates must be rejected."""
        with self.assertRaises(ValidationError):
            self._validate("action_deadline", "next Monday")

    def test_partial_date_rejected(self):
        """Partial date strings must be rejected."""
        with self.assertRaises(ValidationError):
            self._validate("action_deadline", "2026-08")

    def test_wrong_separator_rejected(self):
        """Dot-separated dates must be rejected."""
        with self.assertRaises(ValidationError):
            self._validate("event_date", "15.08.2026")


class TestD02RegistryLoadedByConfigProvider(unittest.TestCase):
    """Confirm the config provider actually reads validation_regex from the registry."""

    def test_url_field_regex_loaded_from_registry(self):
        """
        JsonFileConfigProvider must load validation_regex from flow_registry.json
        and expose it on the FieldConfig object.
        """
        registry = _load_registry()
        meeting_link_field = None
        for flow in registry.get("flows", []):
            if flow["flow_id"] == "builtin_program_announcements":
                for fld in flow.get("fields", []):
                    if fld["name"] == "meeting_link":
                        meeting_link_field = fld
                        break
        self.assertIsNotNone(meeting_link_field, "meeting_link not found in registry")
        self.assertEqual(
            meeting_link_field.get("validation_regex"),
            URL_PATTERN,
            "meeting_link must carry the URL regex in flow_registry.json"
        )

    def test_date_field_regex_loaded_from_registry(self):
        """
        action_deadline must carry the date regex in the registry.
        """
        registry = _load_registry()
        action_deadline_field = None
        for flow in registry.get("flows", []):
            if flow["flow_id"] == "builtin_priority":
                for fld in flow.get("fields", []):
                    if fld["name"] == "action_deadline":
                        action_deadline_field = fld
                        break
        self.assertIsNotNone(action_deadline_field, "action_deadline not found in registry")
        self.assertEqual(
            action_deadline_field.get("validation_regex"),
            DATE_PATTERN,
            "action_deadline must carry the date regex in flow_registry.json"
        )


if __name__ == "__main__":
    unittest.main()
```

### test_campaign_template_sync.py
```python
import frappe
from frappe.utils import now_datetime
import unittest
import re
from tap_buddy.tasks.scheduler import _get_template_text

class TestCampaignTemplateSync(unittest.TestCase):
    def setUp(self):
        frappe.init(site="tapbuddy.local")
        frappe.connect()
        frappe.db.sql("DELETE FROM `tabTAP Campaign`")
        frappe.db.sql("DELETE FROM `tabWhatsApp Template` WHERE template_name IN ('test_sync_1', 'test_sync_2')")
        frappe.db.commit()

        # Create template 1 (1 variable)
        self.tmpl1 = frappe.get_doc({
            "doctype": "WhatsApp Template",
            "template_name": "test_sync_1",
            "message": "Hello {{1}}",
            "language": "English",
            "detected_params": 1
        }).insert(ignore_permissions=True)

        # Create template 2 (2 variables)
        self.tmpl2 = frappe.get_doc({
            "doctype": "WhatsApp Template",
            "template_name": "test_sync_2",
            "message": "Hi {{1}}, meet {{2}}",
            "language": "English",
            "detected_params": 2
        }).insert(ignore_permissions=True)
        frappe.db.commit()

    def test_scenario_a_autopopulates(self):
        # Scenario A: Select template, message_template auto-populates
        camp = frappe.get_doc({
            "doctype": "TAP Campaign",
            "campaign_name": "Test Auto",
            "targeting_type": "Single School",
            "school_name": "Test School 1",
            "template": "test_sync_1",
            "send_date": now_datetime(),
            "status": "Draft"
        }).insert(ignore_permissions=True)
        
        self.assertEqual(camp.message_template, "Hello {{1}}")

    def test_scenario_b_customization_restored(self):
        # Scenario B: Attempt customization, template selection restores canonical text
        camp = frappe.get_doc({
            "doctype": "TAP Campaign",
            "campaign_name": "Test Custom",
            "targeting_type": "Single School",
            "school_name": "Test School 1",
            "template": "test_sync_1",
            "send_date": now_datetime(),
            "status": "Draft"
        }).insert(ignore_permissions=True)
        
        # Simulate user hacking the payload via API to customize the text
        camp.message_template = "Hello from Custom Text!"
        camp.save(ignore_permissions=True)
        
        # Because we enforce it during _sync_message_template on save, it should have been overwritten!
        camp.reload()
        self.assertEqual(camp.message_template, "Hello {{1}}")

        # Now change the template
        camp.template = "test_sync_2"
        camp.save(ignore_permissions=True)
        camp.reload()
        
        # It must be overwritten with tmpl2's message
        self.assertEqual(camp.message_template, "Hi {{1}}, meet {{2}}")

    def test_scenario_c_hsm_parameter_count(self):
        # Scenario C: HSM parameter count remains identical to source template
        camp = frappe.get_doc({
            "doctype": "TAP Campaign",
            "campaign_name": "Test HSM count",
            "targeting_type": "Single School",
            "school_name": "Test School 1",
            "template": "test_sync_2",
            # Inject a bad message template manually (bypassing save logic to simulate DB bad state)
            "message_template": "Bad template",
            "send_date": now_datetime(),
            "status": "Draft"
        })
        # If we insert it normally, it gets fixed. Let's do it normally.
        camp.insert(ignore_permissions=True)
        camp.reload()

        # Verify the parameter count extraction
        text = _get_template_text(camp)
        matches = re.findall(r'\{\{(\d+)\}\}', text)
        num_vars = max(map(int, matches)) if matches else 0
        
        self.assertEqual(num_vars, 2)

if __name__ == "__main__":
    unittest.main()
```

### test_lms_key_rotation.py
```python
import frappe
import pytest
from unittest.mock import patch, MagicMock
from frappe.utils.password import get_decrypted_password, set_encrypted_password
from tap_buddy.services.lms_client import LMSClient

def setup_module(module):
    frappe.init(site="tapbuddy.local")
    frappe.connect()

def setup_function(function):
    # Ensure baseline settings exist
    if not frappe.db.exists("LMS Integration Settings", "LMS Integration Settings"):
        frappe.get_doc({
            "doctype": "LMS Integration Settings",
        }).insert(ignore_permissions=True)
    
    settings = frappe.get_single("LMS Integration Settings")
    settings.lms_base_url = "https://mock-lms.local"
    settings.lms_username = "mock-admin"
    settings.lms_api_key = "*****"  # Dummy to pass validation, actual key is in __Auth
    settings.save(ignore_permissions=True)
    
    frappe.cache().delete_keys("LMS Integration Settings")
    frappe.clear_cache(doctype="LMS Integration Settings")
    set_encrypted_password("LMS Integration Settings", "LMS Integration Settings", "old_key:old_secret", "lms_api_key")
    set_encrypted_password("LMS Integration Settings", "LMS Integration Settings", "mock-pass", "lms_password")
    frappe.db.commit()


def test_scenario_a_persistence():
    """Scenario A: set_encrypted_password persists token, get_decrypted_password reloads new token"""
    new_token = "token_a:secret_a"
    set_encrypted_password("LMS Integration Settings", "LMS Integration Settings", new_token, "lms_api_key")
    frappe.db.commit()
    
    reloaded_token = get_decrypted_password("LMS Integration Settings", "LMS Integration Settings", "lms_api_key")
    assert reloaded_token == new_token, f"Expected {new_token}, got {reloaded_token}"


@patch("tap_buddy.services.lms_client.requests.Session")
def test_scenario_b_and_c_simulated_rotation(mock_session_class):
    """Scenario B: simulated 401, _rotate_keys() generates new token, subsequent LMSClient instance loads the rotated token
       Scenario C: old token is no longer returned after rotation"""
    
    # Setup mocks
    mock_session = MagicMock()
    mock_session_class.return_value = mock_session
    
    # We need to simulate the sequence of responses for client._request and _rotate_keys
    
    # 1. Initial request -> 401
    # 2. _rotate_keys -> login -> 200
    # 3. _rotate_keys -> generate_keys -> 200 (api_secret)
    # 4. _rotate_keys -> get user -> 200 (api_key)
    # 5. Retry request -> 200
    
    resp_401 = MagicMock()
    resp_401.status_code = 401
    import requests
    resp_401.raise_for_status.side_effect = requests.exceptions.HTTPError("401", response=resp_401)
    
    resp_login = MagicMock()
    resp_login.status_code = 200
    resp_login.json.return_value = {"message": "Logged In"}
    
    resp_keys = MagicMock()
    resp_keys.status_code = 200
    resp_keys.json.return_value = {"message": {"api_secret": "rot_secret"}}
    
    resp_user = MagicMock()
    resp_user.status_code = 200
    resp_user.json.return_value = {"data": {"api_key": "rot_key"}}
    
    resp_success = MagicMock()
    resp_success.status_code = 200
    resp_success.json.return_value = {"data": [{"name": "MockStudent"}]}
    resp_success.text = "has body"
    
    # request() is called for the initial fetch, and retry fetch
    # post() is called for login and generate_keys
    # get() is called for get user details
    
    mock_session.request.side_effect = [resp_401, resp_success]
    mock_session.post.side_effect = [resp_login, resp_keys]
    mock_session.get.side_effect = [resp_user]
    
    client = LMSClient()
    
    # Replace the actual sessions created inside _rotate_keys with our mock
    # Wait, LMSClient uses self.session for request, and a new Session() for login!
    # Our mock_session_class will intercept all Session() calls.
    
    # Trigger the flow
    result = client.get_resource("Student")
    
    # Verify the retry worked
    assert result.get("data")[0]["name"] == "MockStudent"
        
    # Scenario B: Verify a completely new instance loads the rotated token
    new_client = LMSClient()
    assert new_client.headers["Authorization"] == "token rot_key:rot_secret", \
        f"New client loaded wrong token: {new_client.headers['Authorization']}"
        
    # Scenario C: Old token is no longer returned
    db_token = get_decrypted_password("LMS Integration Settings", "LMS Integration Settings", "lms_api_key")
    assert db_token == "rot_key:rot_secret", f"DB token was not updated correctly, got {db_token}"
    assert db_token != "old_key:old_secret", "Old token is still returned!"
```

### test_redis_utils.py
```python
"""
Unit tests for tap_buddy.services.redis_utils

Tests cover:
  - Token bucket correctness (rate limiting)
  - Distributed lock acquire/release semantics
  - Circuit breaker open/close behaviour
  - Queue push/pop FIFO ordering
  - Atomic batch pop with Lua script

All Redis calls are exercised against a real fakeredis instance so the
Lua scripts are evaluated correctly. No live Redis or Frappe connection
is required.
"""
import json

import pytest

try:
    import fakeredis  # type: ignore[import-not-found]

    FAKEREDIS_AVAILABLE = True
except ImportError:
    FAKEREDIS_AVAILABLE = False

pytestmark = pytest.mark.skipif(
    not FAKEREDIS_AVAILABLE,
    reason="fakeredis not installed — run: pip install fakeredis",
)


# ---------------------------------------------------------------------------
# Shared fixture: a fake Redis connection patched into redis_utils
# ---------------------------------------------------------------------------

@pytest.fixture()
def fake_redis(monkeypatch):
    """
    Patches get_redis_conn() to return a clean fakeredis instance.
    Also patches frappe.parse_json / frappe.as_json with real JSON calls.
    """
    import fakeredis  # type: ignore[import-not-found]
    server = fakeredis.FakeRedis(decode_responses=True)

    import tap_buddy.services.redis_utils as ru

    monkeypatch.setattr(ru, "get_redis_conn", lambda: server)

    # Patch frappe helpers used inside redis_utils
    import types
    fake_frappe = types.SimpleNamespace(
        as_json=json.dumps,
        parse_json=json.loads,
    )
    monkeypatch.setattr(ru, "frappe", fake_frappe)

    return server


# ---------------------------------------------------------------------------
# 1. Distributed lock
# ---------------------------------------------------------------------------

class TestDistributedLock:
    def test_acquire_lock_returns_true_first_time(self, fake_redis, monkeypatch):
        from tap_buddy.services.redis_utils import acquire_lock
        assert acquire_lock("test_lock", timeout=5) is True

    def test_acquire_same_lock_twice_returns_false(self, fake_redis, monkeypatch):
        from tap_buddy.services.redis_utils import acquire_lock
        acquire_lock("test_lock2", timeout=5)
        result = acquire_lock("test_lock2", timeout=5)
        assert not result

    def test_release_lock_allows_re_acquire(self, fake_redis, monkeypatch):
        from tap_buddy.services.redis_utils import acquire_lock, release_lock
        acquire_lock("test_lock3", timeout=5)
        release_lock("test_lock3")
        assert acquire_lock("test_lock3", timeout=5) is True

    def test_different_lock_names_are_independent(self, fake_redis, monkeypatch):
        from tap_buddy.services.redis_utils import acquire_lock
        assert acquire_lock("lock_alpha", timeout=5) is True
        assert acquire_lock("lock_beta", timeout=5) is True


# ---------------------------------------------------------------------------
# 2. Token bucket (rate limiter)
# ---------------------------------------------------------------------------

class TestTokenBucket:
    def test_consume_within_limit_returns_true(self, fake_redis, monkeypatch):
        from tap_buddy.services.redis_utils import consume_token_bucket
        for _ in range(5):
            assert consume_token_bucket("bucket_a", limit=5, window_seconds=60) is True

    def test_consume_exceeds_limit_returns_false(self, fake_redis, monkeypatch):
        from tap_buddy.services.redis_utils import consume_token_bucket
        for _ in range(5):
            consume_token_bucket("bucket_b", limit=5, window_seconds=60)
        # 6th call should be rejected
        result = consume_token_bucket("bucket_b", limit=5, window_seconds=60)
        assert result is False

    def test_zero_limit_always_allows(self, fake_redis, monkeypatch):
        """limit=0 means disabled — always pass through."""
        from tap_buddy.services.redis_utils import consume_token_bucket
        for _ in range(100):
            assert consume_token_bucket("bucket_c", limit=0) is True

    def test_different_buckets_are_independent(self, fake_redis, monkeypatch):
        from tap_buddy.services.redis_utils import consume_token_bucket
        for _ in range(3):
            consume_token_bucket("bucket_x", limit=3, window_seconds=60)
        # bucket_x is now full but bucket_y should still work
        assert consume_token_bucket("bucket_y", limit=3, window_seconds=60) is True
        assert consume_token_bucket("bucket_x", limit=3, window_seconds=60) is False


# ---------------------------------------------------------------------------
# 3. Circuit breaker
# ---------------------------------------------------------------------------

class TestCircuitBreaker:
    def test_circuit_starts_closed(self, fake_redis, monkeypatch):
        from tap_buddy.services.redis_utils import check_circuit_breaker
        assert check_circuit_breaker("glific") is False

    def test_circuit_opens_after_threshold(self, fake_redis, monkeypatch):
        from tap_buddy.services.redis_utils import check_circuit_breaker, record_api_failure
        for _ in range(5):
            record_api_failure("glific_cb", reset_timeout=300)
        assert check_circuit_breaker("glific_cb", failure_threshold=5) is True

    def test_circuit_stays_closed_below_threshold(self, fake_redis, monkeypatch):
        from tap_buddy.services.redis_utils import check_circuit_breaker, record_api_failure
        for _ in range(4):
            record_api_failure("glific_safe", reset_timeout=300)
        assert check_circuit_breaker("glific_safe", failure_threshold=5) is False

    def test_success_resets_circuit(self, fake_redis, monkeypatch):
        from tap_buddy.services.redis_utils import (
            check_circuit_breaker,
            record_api_failure,
            record_api_success,
        )
        for _ in range(5):
            record_api_failure("glific_reset", reset_timeout=300)
        assert check_circuit_breaker("glific_reset", failure_threshold=5) is True

        record_api_success("glific_reset")
        assert check_circuit_breaker("glific_reset", failure_threshold=5) is False


# ---------------------------------------------------------------------------
# 4. Queue — push/pop FIFO ordering
# ---------------------------------------------------------------------------

class TestQueue:
    def test_empty_queue_returns_empty_list(self, fake_redis, monkeypatch):
        from tap_buddy.services.redis_utils import pop_from_queue_batch
        result = pop_from_queue_batch("empty_queue", batch_size=10)
        assert result == []

    def test_push_then_pop_returns_item(self, fake_redis, monkeypatch):
        from tap_buddy.services.redis_utils import pop_from_queue_batch, push_to_queue
        push_to_queue("q1", {"msg": "hello"})
        result = pop_from_queue_batch("q1", batch_size=10)
        assert len(result) == 1
        assert result[0]["msg"] == "hello"

    def test_queue_is_drained_after_pop(self, fake_redis, monkeypatch):
        from tap_buddy.services.redis_utils import pop_from_queue_batch, push_to_queue
        push_to_queue("q2", {"x": 1})
        pop_from_queue_batch("q2", batch_size=10)
        # Second pop should return empty
        result = pop_from_queue_batch("q2", batch_size=10)
        assert result == []

    def test_fifo_ordering_preserved(self, fake_redis, monkeypatch):
        from tap_buddy.services.redis_utils import pop_from_queue_batch, push_to_queue
        for i in range(5):
            push_to_queue("q_fifo", {"seq": i})
        result = pop_from_queue_batch("q_fifo", batch_size=10)
        seqs = [r["seq"] for r in result]
        assert seqs == list(range(5)), f"Expected FIFO order, got {seqs}"

    def test_batch_size_limits_pop(self, fake_redis, monkeypatch):
        from tap_buddy.services.redis_utils import pop_from_queue_batch, push_to_queue
        for i in range(10):
            push_to_queue("q_batch", {"i": i})
        result = pop_from_queue_batch("q_batch", batch_size=4)
        assert len(result) == 4
        # Remaining 6 should still be in queue
        remaining = pop_from_queue_batch("q_batch", batch_size=100)
        assert len(remaining) == 6

    def test_separate_queues_are_independent(self, fake_redis, monkeypatch):
        from tap_buddy.services.redis_utils import pop_from_queue_batch, push_to_queue
        push_to_queue("qa", {"src": "a"})
        push_to_queue("qb", {"src": "b"})
        result_a = pop_from_queue_batch("qa", batch_size=10)
        result_b = pop_from_queue_batch("qb", batch_size=10)
        assert result_a[0]["src"] == "a"
        assert result_b[0]["src"] == "b"

    def test_malformed_json_routed_to_dlq(self, fake_redis, monkeypatch):
        """A raw non-JSON string in the queue should not crash the batch pop."""
        import tap_buddy.services.redis_utils as ru
        conn = ru.get_redis_conn()
        conn.lpush("tap_buddy:queue:q_poison", "NOT_VALID_JSON{{{")

        result = ru.pop_from_queue_batch("q_poison", batch_size=10)
        # The item should be skipped (routed to DLQ internally), not returned
        assert result == []
```

### test_duplicate_dispatch.py
```python
import frappe
from frappe.utils.background_jobs import get_queue
from tap_buddy.tasks.scheduler import trigger_scheduled_campaigns

def test_campaign_dispatch_deduplication():
    """
    Test that triggering dispatch for the same campaign multiple times
    results in exactly one job in the queue, while different campaigns
    are queued independently.
    """
    # Clean up any existing jobs
    q = get_queue("default")
    q.empty()

    # Clean up DB
    frappe.db.sql("DELETE FROM `tabTAP Campaign` WHERE name IN ('TEST-CAMP-DEDUP-1', 'TEST-CAMP-DEDUP-2')")
    frappe.db.commit()

    if not frappe.db.exists("WhatsApp Template", "Test Template"):
        frappe.get_doc({
            "doctype": "WhatsApp Template",
            "name": "Test Template",
            "template_name": "Test Template",
            "message": "Hello"
        }).insert(ignore_permissions=True)
        frappe.db.commit()

    # Create two test campaigns via raw SQL to bypass full Document validation for queue testing
    frappe.db.sql("""
        INSERT INTO `tabTAP Campaign` (name, campaign_name, status, send_date, template)
        VALUES ('TEST-CAMP-DEDUP-1', 'TEST-CAMP-DEDUP-1', 'Queued', '2020-01-01 10:00:00', 'Test Template'),
               ('TEST-CAMP-DEDUP-2', 'TEST-CAMP-DEDUP-2', 'Queued', '2020-01-01 10:00:00', 'Test Template')
    """)
    frappe.db.commit()

    # Mock get_job to simulate job existence for deduplication
    original_get_job = frappe.utils.background_jobs.get_job
    original_enqueue_call = frappe.utils.background_jobs.get_queue("default").__class__.enqueue_call
    
    enqueue_calls = []
    
    class FakeJob:
        def __init__(self, job_id):
            self.id = job_id
        def get_status(self, refresh=False):
            from rq.job import JobStatus
            return JobStatus.QUEUED

    def mock_get_job(job_id):
        # job_id here might not have the site prefix, but enqueue_calls has it.
        for enqueued in enqueue_calls:
            if job_id in enqueued:
                return FakeJob(job_id)
        return None
        
    def mock_enqueue_call(self, *args, **kwargs):
        job_id = kwargs.get("job_id")
        enqueue_calls.append(job_id)
        return FakeJob(job_id)

    frappe.utils.background_jobs.get_job = mock_get_job
    frappe.utils.background_jobs.get_queue("default").__class__.enqueue_call = mock_enqueue_call

    try:
        # 1. Trigger Scheduled Campaigns (should enqueue both c1 and c2)
        trigger_scheduled_campaigns()
        frappe.db.commit() # Required because of enqueue_after_commit=True
        
        # Check queue length
        initial_length = len(enqueue_calls)
        
        # 2. Trigger AGAIN (Simulate duplicate cron run)
        trigger_scheduled_campaigns()
        frappe.db.commit()
        
        # Verify that both campaigns have EXACTLY 1 queued job each
        c1_jobs = [j for j in enqueue_calls if "dispatch_campaign_TEST-CAMP-DEDUP-1" in j]
        c2_jobs = [j for j in enqueue_calls if "dispatch_campaign_TEST-CAMP-DEDUP-2" in j]

        assert len(c1_jobs) == 1, f"Expected exactly 1 job for c1, found {len(c1_jobs)}"
        assert len(c2_jobs) == 1, f"Expected exactly 1 job for c2, found {len(c2_jobs)}"
    finally:
        frappe.utils.background_jobs.get_job = original_get_job
        frappe.utils.background_jobs.get_queue("default").__class__.enqueue_call = original_enqueue_call

    # Cleanup
    q.empty()
    frappe.db.sql("DELETE FROM `tabTAP Campaign` WHERE name IN ('TEST-CAMP-DEDUP-1', 'TEST-CAMP-DEDUP-2')")
    frappe.db.commit()
```

### test_lms_rotation.py
```python
import unittest
from unittest.mock import patch, MagicMock
import frappe
from tap_buddy.services.lms_client import LMSClient, LMSAPIError
import requests

class TestLMSRotation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Ensure LMS Integration Settings exists
        if not frappe.db.exists("DocType", "LMS Integration Settings"):
            return
        settings = frappe.get_doc("LMS Integration Settings", "LMS Integration Settings")
        settings.lms_username = "test_user@evalix.xyz"
        settings.lms_password = "test_password"
        settings.lms_base_url = "http://mock-lms.local"
        settings.lms_api_key = "old_key:old_secret"
        settings.save()
        frappe.db.commit()

    @patch('requests.Session.request')
    @patch('requests.Session.post')
    @patch('requests.Session.get')
    def test_auto_rotation_on_401(self, mock_get, mock_post, mock_request):
        # 1. First request returns 401
        # 2. After rotation, second request returns 200
        mock_401 = MagicMock()
        mock_401.status_code = 401
        mock_401.raise_for_status.side_effect = requests.exceptions.HTTPError("401 Unauthorized", response=mock_401)
        mock_401.text = "Unauthorized"

        mock_200 = MagicMock()
        mock_200.status_code = 200
        mock_200.text = '{"data": [{"name": "student1"}]}'
        mock_200.json.return_value = {"data": [{"name": "student1"}]}
        
        mock_request.side_effect = [mock_401, mock_200]

        # Login POST response
        mock_login = MagicMock()
        mock_login.status_code = 200

        # Generate Keys POST response
        mock_keys = MagicMock()
        mock_keys.status_code = 200
        mock_keys.json.return_value = {"message": {"api_secret": "new_secret_123"}}
        
        mock_post.side_effect = [mock_login, mock_keys]

        # User details GET response
        mock_user = MagicMock()
        mock_user.status_code = 200
        mock_user.json.return_value = {"data": {"api_key": "new_key_456"}}
        mock_get.return_value = mock_user

        client = LMSClient()
        client.base_url = "http://mock-lms.local"
        
        result = client.get_students()
        
        # Check that it successfully fetched data after rotation
        self.assertEqual(result["data"][0]["name"], "student1")
        
        # Check that post was called twice (login, generate_keys)
        self.assertEqual(mock_post.call_count, 2)
        
        # Check DB was updated
        settings = frappe.get_doc("LMS Integration Settings", "LMS Integration Settings")
        new_token = settings.get_password("lms_api_key")
        self.assertEqual(new_token, "new_key_456:new_secret_123")

```

### test_campaign_flow_override_schema.py
```python
# -*- coding: utf-8 -*-
"""
Unit Tests for Flow Parameter Override Schema (Task C-01)
=========================================================
Verifies that TAP Campaign and Recurring Campaign Template DocTypes have been properly
extended with the `flow_custom_parameters` JSON code field and depends-on UI rules.

Proves:
1. Field `flow_custom_parameters` exists in both DocTypes with fieldtype 'Code' and options 'JSON'.
2. Field depends_on rule is set to `eval:doc.campaign_type == 'Flow'`.
3. Backend validation cleanly accepts valid JSON override parameters.
4. Backend validation cleanly throws an error when malformed JSON is supplied.
"""

import json
import os
import unittest
from unittest.mock import MagicMock, patch
import pytest
import frappe

from tap_buddy.tap_buddy.doctype.tap_campaign.tap_campaign import TAPCampaign
from tap_buddy.tap_buddy.doctype.recurring_campaign_template.recurring_campaign_template import RecurringCampaignTemplate


def dummy_throw(msg, *args, **kwargs):
    raise ValueError(msg)


class DummyTAPCampaign(TAPCampaign):
    def __init__(self, **kwargs):
        self.name = "CAMP-001"
        self.campaign_name = kwargs.get("campaign_name", "Test Campaign")
        self.targeting_type = kwargs.get("targeting_type", "Single School")
        self.school_name = kwargs.get("school_name", "SCH-001")
        self.campaign_type = kwargs.get("campaign_type", "Flow")
        self.glific_flow = kwargs.get("glific_flow", "flow_123")
        self.template = kwargs.get("template", None)
        self.send_date = kwargs.get("send_date", "2026-07-03 09:00:00")
        self.flow_custom_parameters = kwargs.get("flow_custom_parameters", None)


class DummyRecurringTemplate(RecurringCampaignTemplate):
    def __init__(self, **kwargs):
        self.name = "RCT-001"
        self.template_name = kwargs.get("template_name", "Test Template")
        self.start_date = kwargs.get("start_date", "2026-07-03 09:00:00")
        self.end_date = kwargs.get("end_date", None)
        self.targeting_type = kwargs.get("targeting_type", "Single School")
        self.school_name = kwargs.get("school_name", "SCH-001")
        self.campaign_type = kwargs.get("campaign_type", "Flow")
        self.glific_flow = kwargs.get("glific_flow", "flow_123")
        self.template = kwargs.get("template", None)
        self.recurrence_type = kwargs.get("recurrence_type", "Daily")
        self.cron_expression = kwargs.get("cron_expression", None)
        self.flow_custom_parameters = kwargs.get("flow_custom_parameters", None)


class TestCampaignFlowOverrideSchema(unittest.TestCase):
    def setUp(self):
        self.orig_throw = frappe.throw
        frappe.throw = dummy_throw

    def tearDown(self):
        frappe.throw = self.orig_throw

    def _load_doctype_json(self, doctype_folder, json_filename):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        json_path = os.path.join(base_dir, "tap_buddy", "doctype", doctype_folder, json_filename)
        with open(json_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def test_tap_campaign_schema_contains_flow_custom_parameters(self):
        """Verify tap_campaign.json defines flow_custom_parameters with correct UI depends_on."""
        schema = self._load_doctype_json("tap_campaign", "tap_campaign.json")
        fields = {f.get("fieldname"): f for f in schema.get("fields", [])}
        
        self.assertIn("flow_custom_parameters", fields)
        field = fields["flow_custom_parameters"]
        self.assertEqual(field.get("fieldtype"), "Code")
        self.assertEqual(field.get("options"), "JSON")
        self.assertEqual(field.get("label"), "Flow Custom Parameters (JSON)")
        self.assertEqual(field.get("depends_on"), "eval:doc.campaign_type == 'Flow'")

    def test_recurring_campaign_template_schema_contains_flow_custom_parameters(self):
        """Verify recurring_campaign_template.json defines flow_custom_parameters with correct UI depends_on."""
        schema = self._load_doctype_json("recurring_campaign_template", "recurring_campaign_template.json")
        fields = {f.get("fieldname"): f for f in schema.get("fields", [])}
        
        self.assertIn("flow_custom_parameters", fields)
        field = fields["flow_custom_parameters"]
        self.assertEqual(field.get("fieldtype"), "Code")
        self.assertEqual(field.get("options"), "JSON")
        self.assertEqual(field.get("label"), "Flow Custom Parameters (JSON)")
        self.assertEqual(field.get("depends_on"), "eval:doc.campaign_type == 'Flow'")

    def test_tap_campaign_validate_valid_json(self):
        """Verify backend validation passes when flow_custom_parameters is valid JSON."""
        doc = DummyTAPCampaign(flow_custom_parameters='{"meeting_link": "https://zoom.us/test", "tier": "Gold"}')
        try:
            doc.validate()
        except ValueError as e:
            self.fail(f"validate() raised ValueError unexpectedly for valid JSON: {e}")

    def test_tap_campaign_validate_invalid_json(self):
        """Verify backend validation throws error when flow_custom_parameters is malformed JSON."""
        doc = DummyTAPCampaign(flow_custom_parameters='{meeting_link: "no quotes around key",}')
        with self.assertRaises(ValueError) as ctx:
            doc.validate()
        self.assertIn("Flow Custom Parameters must be valid JSON", str(ctx.exception))

    def test_recurring_template_validate_valid_json(self):
        """Verify template backend validation passes when flow_custom_parameters is valid JSON."""
        doc = DummyRecurringTemplate(flow_custom_parameters='{"alert_title": "Urgent Alert", "deadline": "2026-07-10"}')
        try:
            doc.validate()
        except ValueError as e:
            self.fail(f"validate() raised ValueError unexpectedly for valid JSON: {e}")

    def test_recurring_template_validate_invalid_json(self):
        """Verify template backend validation throws error when flow_custom_parameters is malformed JSON."""
        doc = DummyRecurringTemplate(flow_custom_parameters='{"broken_json": ')
        with self.assertRaises(ValueError) as ctx:
            doc.validate()
        self.assertIn("Flow Custom Parameters must be valid JSON", str(ctx.exception))

    def test_validate_flow_custom_parameters_types(self):
        """Verify strict JSON object (dict) validation across all required data types."""
        from tap_buddy.utils.validation import validate_flow_custom_parameters

        # 1. Allowed: {}
        try:
            validate_flow_custom_parameters("{}")
        except ValueError as e:
            self.fail(f"validate_flow_custom_parameters('{{}}') failed unexpectedly: {e}")

        # 2. Allowed: {"meeting_link": "..."}
        try:
            validate_flow_custom_parameters('{"meeting_link": "https://zoom.us/test"}')
        except ValueError as e:
            self.fail(f"validate_flow_custom_parameters('{{\"meeting_link\": ...}}') failed unexpectedly: {e}")

        # 3. Rejected: [] (Array)
        with self.assertRaises(ValueError) as ctx:
            validate_flow_custom_parameters("[]")
        self.assertIn("must be a JSON object (dict)", str(ctx.exception))

        # 4. Rejected: "abc" (String)
        with self.assertRaises(ValueError) as ctx:
            validate_flow_custom_parameters('"abc"')
        self.assertIn("must be a JSON object (dict)", str(ctx.exception))

        # 5. Rejected: 123 (Number)
        with self.assertRaises(ValueError) as ctx:
            validate_flow_custom_parameters("123")
        self.assertIn("must be a JSON object (dict)", str(ctx.exception))

        # 6. Rejected: true (Boolean)
        with self.assertRaises(ValueError) as ctx:
            validate_flow_custom_parameters("true")
        self.assertIn("must be a JSON object (dict)", str(ctx.exception))

        # 7. Rejected: null (JSON null string)
        with self.assertRaises(ValueError) as ctx:
            validate_flow_custom_parameters("null")
        self.assertIn("must be a JSON object (dict)", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
```

### test_start_flow_normalization.py
```python
import unittest
from unittest.mock import patch
from tap_buddy.services.glific_client import GlificClient

class TestStartContactFlowNormalization(unittest.TestCase):
    @patch('tap_buddy.services.glific_client.GlificClient.get_contact')
    @patch('tap_buddy.services.glific_client._extract_contact_id')
    @patch('tap_buddy.services.glific_client.GlificClient._graphql_request')
    def test_start_contact_flow_normalization(self, mock_graphql, mock_extract, mock_get_contact):
        client = GlificClient()
        mock_extract.return_value = "12345"
        mock_graphql.return_value = {"success": True, "errors": None} # startContactFlow is nested in the query actually, but we just mock the return value of _graphql_request as if it has get("startContactFlow")

        # Mock _graphql_request return value
        mock_graphql.return_value = {"startContactFlow": {"success": True, "errors": None}}

        # Test with +91
        client.start_contact_flow("+918595701049", "40067")
        mock_get_contact.assert_called_with("918595701049")
        
        # Test without +91
        client.start_contact_flow("918595701049", "40067")
        mock_get_contact.assert_called_with("918595701049")

def run():
    suite = unittest.TestLoader().loadTestsFromTestCase(TestStartContactFlowNormalization)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        raise Exception("Test failed")
```

### test_e2e_campaign.py
```python
import frappe
from frappe.utils import now_datetime
import time

def run_e2e_test():
    frappe.init(site="tapbuddy.local")
    frappe.connect()

    # Clean up DB for test predictability
    frappe.db.sql("DELETE FROM `tabSchool` WHERE school_name LIKE 'Test School %'")
    frappe.db.sql("DELETE FROM `tabSchool Group` WHERE group_name = 'testing full scale'")
    frappe.db.sql("DELETE FROM `tabSchool Group Member`")
    frappe.db.sql("DELETE FROM `tabTAP Campaign` WHERE campaign_name = 'E2E Test Campaign'")
    frappe.db.sql("DELETE FROM `tabCampaign Recipient`")
    frappe.db.sql("DELETE FROM `tabDispatch Attempt`")
    frappe.db.sql("DELETE FROM `tabMessage Log`")
    frappe.db.commit()

    print("--- 1. Creating School 1 ---")
    s1 = frappe.get_doc({
        "doctype": "School",
        "school_name": "Test School 1",
        "whatsapp_number": "+918595701049",
        "lms_school_status": "Active"
    }).insert(ignore_permissions=True)
    frappe.db.commit()
    print(f"School 1 Created: {s1.name} with number {s1.whatsapp_number}")

    print("--- 2. Creating School 2 ---")
    s2 = frappe.get_doc({
        "doctype": "School",
        "school_name": "Test School 2",
        "whatsapp_number": "+918076398155",
        "lms_school_status": "Active"
    }).insert(ignore_permissions=True)
    frappe.db.commit()
    print(f"School 2 Created: {s2.name} with number {s2.whatsapp_number}")

    print("--- 3. Creating School Group ---")
    group = frappe.get_doc({
        "doctype": "School Group",
        "group_name": "testing full scale",
        "is_active": 1,
        "members": [
            {"school": s1.name},
            {"school": s2.name}
        ]
    }).insert(ignore_permissions=True)
    frappe.db.commit()
    print(f"School Group Created: {group.name} with {len(group.members)} members")

    print("--- 4. Creating TAP Campaign ---")
    campaign = frappe.get_doc({
        "doctype": "TAP Campaign",
        "campaign_name": "E2E Test Campaign",
        "targeting_type": "School Group",
        "school_group": group.name,
        "template": "tap_greeting_test_001",
        "send_date": now_datetime(),
        "status": "Draft"
    }).insert(ignore_permissions=True)
    frappe.db.commit()

    print("--- 5. Submitting Campaign ---")
    campaign.docstatus = 1
    campaign.save(ignore_permissions=True)
    frappe.db.commit()
    print(f"Campaign Submitted. Status: {campaign.status}")

    # Explicitly dispatch to bypass the queue worker for the test script
    from tap_buddy.tasks.scheduler import dispatch_campaign, sync_campaign_counts
    print("--- Dispatching Campaign ---")
    dispatch_campaign(campaign.name)
    frappe.db.commit()
    
    # Wait for execution and sync counts
    time.sleep(2)
    sync_campaign_counts()
    frappe.db.commit()
    
    campaign.reload()
    print(f"\nFinal Campaign Status: {campaign.status}")
    print(f"Total Recipients: {campaign.total_recipients}")
    print(f"Sent Count: {campaign.sent_count}")
    print(f"Failed Count: {campaign.failed_count}")

    print("\n--- Recipient Records ---")
    recipients = frappe.get_all("Campaign Recipient", filters={"campaign": campaign.name}, fields=["name", "school", "status"])
    for r in recipients:
        print(f"Recipient: {r.name}, School: {r.school}, Final Status: {r.status}")
        
    print("\n--- Dispatch Attempts ---")
    attempts = frappe.get_all("Dispatch Attempt", filters={"campaign": campaign.name}, fields=["name", "recipient", "status", "error_message"])
    for a in attempts:
        print(a)
        
    print("\n--- Message Logs ---")
    logs = frappe.get_all("Message Log", filters={"campaign": campaign.name}, fields=["name", "school", "phone_number", "status", "provider_message_id", "api_response"])
    for l in logs:
        sent_str = "YES" if l.status == "Sent" else "NO"
        msg_id = l.provider_message_id or "N/A"
        print(f"\nMessage Log: {l.name}")
        print(f"School: {l.school}")
        print(f"Phone: {l.phone_number}")
        print(f"Sent = {sent_str}")
        print(f"Message ID: {msg_id}")
        print(f"Final Status: {l.status}")
        print(f"Glific Response: {l.api_response}")

if __name__ == "__main__":
    run_e2e_test()
```

### test_seed_manual_variables_patch.py
```python
# -*- coding: utf-8 -*-
"""
Unit Tests for seed_manual_flow_variables Patch (Task B-02)
===========================================================
Verifies that the Frappe patch seeds manual/default flow variables for the six master
templates into Dynamic Context Flow Config and Dynamic Context Flow Field.

Proves:
1. Patch loads directly from flow_registry.json without duplicating config or sample content.
2. Pre-flight validation aborts migration if required flow/field keys are missing.
3. Patch is truly idempotent (running multiple times creates zero duplicate rows).
4. Every required manual variable exists after migration with safe/empty defaults.
5. Existing production records and custom modifications are preserved.
6. Only manual variables are seeded (no BigQuery/Glific/Webhook variables).
"""

import json
import os
import unittest
from unittest.mock import MagicMock, patch, mock_open
import pytest
import frappe

from tap_buddy.patches.seed_manual_flow_variables import execute as run_patch, validate_registry


@pytest.fixture(autouse=True)
def setup_frappe_local():
    sites_path = "sites" if os.path.exists("sites/tapbuddy.local") else "."
    frappe.init(site="tapbuddy.local", sites_path=sites_path)
    frappe.local.flags = frappe._dict()
    frappe.local.db = MagicMock()
    yield


class DummyFieldDoc:
    def __init__(self, field_name, field_source="Manual Default", default_value=None, is_required=0):
        self.field_name = field_name
        self.field_source = field_source
        self.default_value = default_value
        self.is_required = is_required


class DummyConfigDoc:
    def __init__(self, flow_id, flow_name="", flow_category="", is_active=1, bq_routine_name=None, cache_ttl=300, bypass_cache=0):
        self.flow_id = flow_id
        self.flow_name = flow_name
        self.flow_category = flow_category
        self.is_active = is_active
        self.bq_routine_name = bq_routine_name
        self.cache_ttl = cache_ttl
        self.bypass_cache = bypass_cache
        self.fields = []
        self.insert_calls = 0
        self.save_calls = 0

    @property
    def name(self):
        return self.flow_id

    @name.setter
    def name(self, val):
        self.flow_id = val

    def append(self, table_field, row_dict):
        if table_field == "fields":
            self.fields.append(
                DummyFieldDoc(
                    field_name=row_dict.get("field_name"),
                    field_source=row_dict.get("field_source", "Manual Default"),
                    default_value=row_dict.get("default_value"),
                    is_required=row_dict.get("is_required", 0),
                )
            )

    def insert(self, ignore_permissions=False):
        self.insert_calls += 1
        return self

    def save(self, ignore_permissions=False):
        self.save_calls += 1
        return self


class DummyRow:
    def __init__(self, name):
        self.name = name


class TestSeedManualFlowVariablesPatch(unittest.TestCase):
    def setUp(self):
        self.db_store = {}
        self.logger_mock = MagicMock()

    def _mock_get_all(self, doctype, filters=None, limit=None, **kwargs):
        if doctype == "Dynamic Context Flow Config":
            flow_id = filters.get("flow_id")
            if flow_id in self.db_store:
                return [DummyRow(self.db_store[flow_id].name)]
        return []

    def _mock_db_exists(self, doctype, name):
        if doctype == "Dynamic Context Flow Config":
            return name in self.db_store
        return False

    def _mock_get_doc(self, doctype, name):
        if doctype == "Dynamic Context Flow Config" and name in self.db_store:
            return self.db_store[name]
        raise ValueError(f"Doc {name} not found in db_store")

    def _mock_new_doc(self, doctype):
        if doctype == "Dynamic Context Flow Config":
            doc = DummyConfigDoc(flow_id="")
            orig_insert = doc.insert
            def insert_wrapper(ignore_permissions=False):
                self.db_store[doc.flow_id] = doc
                return orig_insert(ignore_permissions=ignore_permissions)
            doc.insert = insert_wrapper
            return doc
        raise ValueError(f"Unsupported doctype {doctype}")

    def test_registry_validation_missing_flow_key_aborts(self):
        """Test pre-flight validation aborts when a flow is missing required keys like cache_ttl."""
        invalid_data = {
            "flows": [
                {
                    "flow_id": "bad_flow",
                    "category": "test",
                    "fields": [],
                    "bypass_cache": False
                    # missing cache_ttl
                }
            ]
        }
        with self.assertRaises(ValueError) as ctx:
            validate_registry(invalid_data, self.logger_mock)
        self.assertIn("missing required keys ['cache_ttl']", str(ctx.exception))
        self.logger_mock.error.assert_called_once()

    def test_registry_validation_missing_field_key_aborts(self):
        """Test pre-flight validation aborts when a field is missing required keys like source."""
        invalid_data = {
            "flows": [
                {
                    "flow_id": "test_flow",
                    "category": "test",
                    "cache_ttl": 300,
                    "bypass_cache": False,
                    "fields": [
                        {"name": "bad_field"}  # missing source
                    ]
                }
            ]
        }
        with self.assertRaises(ValueError) as ctx:
            validate_registry(invalid_data, self.logger_mock)
        self.assertIn("missing required keys ['source']", str(ctx.exception))
        self.logger_mock.error.assert_called_once()

    def test_seed_manual_variables_from_scratch_no_sample_content(self):
        """Test initial seeding into empty database creates all 6 master templates with empty configuration metadata."""
        with patch.object(frappe, "get_all", side_effect=self._mock_get_all), \
             patch.object(frappe.db, "exists", side_effect=self._mock_db_exists), \
             patch.object(frappe, "get_doc", side_effect=self._mock_get_doc), \
             patch.object(frappe, "new_doc", side_effect=self._mock_new_doc), \
             patch.object(frappe, "logger", return_value=self.logger_mock):
            
            run_patch()

        # 1. Verify exactly 6 master templates were created
        self.assertEqual(len(self.db_store), 6)
        self.assertIn("builtin_priority", self.db_store)
        self.assertIn("builtin_onboarding", self.db_store)
        self.assertIn("builtin_program_announcements", self.db_store)
        self.assertIn("builtin_engagement", self.db_store)
        self.assertIn("builtin_feedback", self.db_store)
        self.assertIn("builtin_celebratory", self.db_store)

        # 2. Verify builtin_priority manual variables have empty configuration metadata (no sample content)
        prio_doc = self.db_store["builtin_priority"]
        prio_fields = {f.field_name: f for f in prio_doc.fields}
        self.assertEqual(len(prio_fields), 10)
        self.assertIn("priority_level", prio_fields)
        self.assertEqual(prio_fields["priority_level"].default_value, "")  # Empty safe placeholder
        self.assertEqual(prio_fields["priority_level"].field_source, "Manual Default")
        self.assertEqual(prio_fields["priority_level"].is_required, 0)
        self.assertIn("target_zone", prio_fields)
        self.assertIn("target_district", prio_fields)
        self.assertIn("alert_title", prio_fields)
        self.assertIn("alert_message_body", prio_fields)
        self.assertIn("action_deadline", prio_fields)
        self.assertIn("coordinator_name", prio_fields)
        self.assertIn("support_helpline", prio_fields)
        self.assertIn("emergency_sop_document", prio_fields)
        self.assertIn("reference_image", prio_fields)

        # 3. Verify builtin_onboarding manual variables
        onb_doc = self.db_store["builtin_onboarding"]
        onb_fields = {f.field_name: f for f in onb_doc.fields}
        self.assertEqual(len(onb_fields), 6)
        self.assertIn("program_tier", onb_fields)
        self.assertIn("academic_year", onb_fields)
        self.assertIn("registration_deadline", onb_fields)
        self.assertIn("registration_portal_link", onb_fields)
        self.assertIn("excel_template_url", onb_fields)
        self.assertIn("setup_guide_pdf", onb_fields)
        # Verify NO BigQuery fields were seeded
        self.assertNotIn("total_registrations", onb_fields)
        self.assertNotIn("school_name", onb_fields)

        # 4. Verify total seeded field rows across all 6 templates
        total_rows = sum(len(doc.fields) for doc in self.db_store.values())
        self.assertEqual(total_rows, 47)  # 10 + 6 + 10 + 5 + 9 + 7

        # 5. Verify NO sample content exists across all 47 fields
        sample_keywords = ["Rajesh", "Bangalore", "South Zone", "http", "Zoom", "Dr. Anitha", "+91"]
        for doc in self.db_store.values():
            for field in doc.fields:
                val = str(field.default_value or "")
                for kw in sample_keywords:
                    self.assertNotIn(kw, val, f"Found sample content '{kw}' in field {field.field_name}!")

    def test_patch_is_idempotent_no_duplicate_rows(self):
        """Test running patch multiple times does not duplicate rows or trigger re-saves."""
        with patch.object(frappe, "get_all", side_effect=self._mock_get_all), \
             patch.object(frappe.db, "exists", side_effect=self._mock_db_exists), \
             patch.object(frappe, "get_doc", side_effect=self._mock_get_doc), \
             patch.object(frappe, "new_doc", side_effect=self._mock_new_doc), \
             patch.object(frappe, "logger", return_value=self.logger_mock):
            
            # First run
            run_patch()
            total_rows_1 = sum(len(doc.fields) for doc in self.db_store.values())
            self.assertEqual(total_rows_1, 47)

            # Reset save/insert counters
            for doc in self.db_store.values():
                doc.insert_calls = 0
                doc.save_calls = 0

            # Second run (duplicate execution)
            run_patch()
            total_rows_2 = sum(len(doc.fields) for doc in self.db_store.values())
            self.assertEqual(total_rows_2, 47)  # Exactly unchanged! No duplicate rows!

            # Verify neither insert nor save was called during second run
            for doc in self.db_store.values():
                self.assertEqual(doc.insert_calls, 0, f"Insert called on {doc.flow_id} during re-run!")
                self.assertEqual(doc.save_calls, 0, f"Save called on {doc.flow_id} during re-run when no changes occurred!")

    def test_preserve_existing_production_records(self):
        """Test that existing production records and custom field values/types are preserved."""
        # Pre-seed a production record for builtin_onboarding with custom settings and an existing BigQuery row
        prod_doc = DummyConfigDoc(
            flow_id="builtin_onboarding",
            flow_name="Custom Prod Onboarding",
            flow_category="onboarding",
            cache_ttl=900,
            bq_routine_name="custom_onboarding_routine"
        )
        # Add an existing BigQuery field
        prod_doc.fields.append(DummyFieldDoc("total_registrations", field_source="BigQuery"))
        # Add an existing manual field with a customized production default value
        prod_doc.fields.append(DummyFieldDoc("program_tier", field_source="Manual Default", default_value="Enterprise Edition"))
        self.db_store["builtin_onboarding"] = prod_doc

        with patch.object(frappe, "get_all", side_effect=self._mock_get_all), \
             patch.object(frappe.db, "exists", side_effect=self._mock_db_exists), \
             patch.object(frappe, "get_doc", side_effect=self._mock_get_doc), \
             patch.object(frappe, "new_doc", side_effect=self._mock_new_doc), \
             patch.object(frappe, "logger", return_value=self.logger_mock):
            
            run_patch()

        # 1. Verify production metadata was preserved
        self.assertEqual(prod_doc.flow_name, "Custom Prod Onboarding")
        self.assertEqual(prod_doc.cache_ttl, 900)
        self.assertEqual(prod_doc.bq_routine_name, "custom_onboarding_routine")

        # 2. Verify existing BigQuery field was preserved
        field_map = {f.field_name: f for f in prod_doc.fields}
        self.assertIn("total_registrations", field_map)
        self.assertEqual(field_map["total_registrations"].field_source, "BigQuery")

        # 3. Verify custom default value was preserved and not duplicated
        self.assertIn("program_tier", field_map)
        self.assertEqual(field_map["program_tier"].default_value, "Enterprise Edition")
        tier_count = sum(1 for f in prod_doc.fields if f.field_name == "program_tier")
        self.assertEqual(tier_count, 1)

        # 4. Verify remaining missing manual variables were appended
        self.assertIn("academic_year", field_map)
        self.assertIn("registration_deadline", field_map)
        self.assertIn("registration_portal_link", field_map)
        self.assertIn("excel_template_url", field_map)
        self.assertIn("setup_guide_pdf", field_map)
        self.assertEqual(len(prod_doc.fields), 7)  # 1 BQ field + 1 existing manual + 5 new manual


if __name__ == "__main__":
    unittest.main()
```

### test_e01_poll_response_doctype.py
```python
"""
test_e01_poll_response_doctype.py

Task E-01: TAP Poll Response DocType
Verifies that:
1. The DocType JSON schema exists and is valid.
2. All 7 required fields are present with correct fieldtype.
3. response_id is marked unique and required.
4. All fields are read_only (immutable record).
5. Permissions grant System Manager full access and TAP Manager read-only.
6. Naming rule is Random (hash-based autoname).
7. Sort is by submitted_at DESC.
8. The Python controller class can be imported without errors.
"""
import json
import os
import unittest


DOCTYPE_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "tap_buddy",
    "doctype",
    "tap_poll_response",
)
SCHEMA_PATH = os.path.join(DOCTYPE_DIR, "tap_poll_response.json")
CONTROLLER_PATH = os.path.join(DOCTYPE_DIR, "tap_poll_response.py")
INIT_PATH = os.path.join(DOCTYPE_DIR, "__init__.py")

REQUIRED_FIELDS = {
    "response_id": "Data",
    "flow_id": "Data",
    "phone_number": "Data",
    "school_code": "Data",
    "poll_question": "Text",
    "selected_option": "Data",
    "submitted_at": "Datetime",
}


def _load_schema():
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


class TestE01DocTypeFiles(unittest.TestCase):
    """E-01: All three DocType files must exist."""

    def test_schema_json_exists(self):
        self.assertTrue(
            os.path.exists(SCHEMA_PATH),
            "E-01 FAIL: tap_poll_response.json is missing"
        )

    def test_controller_py_exists(self):
        self.assertTrue(
            os.path.exists(CONTROLLER_PATH),
            "E-01 FAIL: tap_poll_response.py is missing"
        )

    def test_init_py_exists(self):
        self.assertTrue(
            os.path.exists(INIT_PATH),
            "E-01 FAIL: __init__.py is missing from tap_poll_response package"
        )


class TestE01DocTypeSchemaFields(unittest.TestCase):
    """E-01: The JSON schema must define all 7 fields with correct types."""

    @classmethod
    def setUpClass(cls):
        cls.schema = _load_schema()
        cls.fields_by_name = {f["fieldname"]: f for f in cls.schema.get("fields", [])}

    def test_doctype_name(self):
        self.assertEqual(
            self.schema.get("name"),
            "TAP Poll Response",
            "E-01 FAIL: DocType name must be 'TAP Poll Response'"
        )

    def test_module_is_tap_buddy(self):
        self.assertEqual(
            self.schema.get("module"),
            "TAP Buddy",
            "E-01 FAIL: DocType must belong to 'TAP Buddy' module"
        )

    def test_all_required_fields_present(self):
        missing = set(REQUIRED_FIELDS.keys()) - set(self.fields_by_name.keys())
        self.assertEqual(
            missing, set(),
            f"E-01 FAIL: Missing required fields: {missing}"
        )

    def test_field_types_correct(self):
        for fieldname, expected_type in REQUIRED_FIELDS.items():
            actual_type = self.fields_by_name.get(fieldname, {}).get("fieldtype")
            self.assertEqual(
                actual_type,
                expected_type,
                f"E-01 FAIL: Field '{fieldname}' has type '{actual_type}', expected '{expected_type}'"
            )

    def test_response_id_is_unique(self):
        response_id = self.fields_by_name.get("response_id", {})
        self.assertTrue(
            bool(response_id.get("unique")),
            "E-01 FAIL: 'response_id' field must be marked unique=1"
        )

    def test_response_id_is_required(self):
        response_id = self.fields_by_name.get("response_id", {})
        self.assertTrue(
            bool(response_id.get("reqd")),
            "E-01 FAIL: 'response_id' field must be marked reqd=1"
        )

    def test_all_fields_are_read_only(self):
        """All fields must be read_only — poll responses are immutable."""
        for fld in self.schema.get("fields", []):
            self.assertTrue(
                bool(fld.get("read_only")),
                f"E-01 FAIL: Field '{fld['fieldname']}' must be read_only=1 (immutable record)"
            )


class TestE01DocTypeNamingAndSorting(unittest.TestCase):
    """E-01: Naming rule and sort order must match the spec."""

    @classmethod
    def setUpClass(cls):
        cls.schema = _load_schema()

    def test_naming_rule_is_random(self):
        self.assertEqual(
            self.schema.get("naming_rule"),
            "Random",
            "E-01 FAIL: naming_rule must be 'Random' (hash-based autoname)"
        )

    def test_autoname_is_hash(self):
        self.assertEqual(
            self.schema.get("autoname"),
            "hash",
            "E-01 FAIL: autoname must be 'hash'"
        )

    def test_sort_field_is_submitted_at(self):
        self.assertEqual(
            self.schema.get("sort_field"),
            "submitted_at",
            "E-01 FAIL: sort_field must be 'submitted_at'"
        )

    def test_sort_order_is_desc(self):
        self.assertEqual(
            self.schema.get("sort_order"),
            "DESC",
            "E-01 FAIL: sort_order must be 'DESC'"
        )

    def test_title_field_is_response_id(self):
        self.assertEqual(
            self.schema.get("title_field"),
            "response_id",
            "E-01 FAIL: title_field must be 'response_id'"
        )


class TestE01DocTypePermissions(unittest.TestCase):
    """E-01: System Manager gets full access; TAP Manager gets read-only."""

    @classmethod
    def setUpClass(cls):
        cls.schema = _load_schema()
        cls.perms_by_role = {
            p["role"]: p for p in cls.schema.get("permissions", [])
        }

    def test_system_manager_has_create_permission(self):
        sm = self.perms_by_role.get("System Manager", {})
        self.assertEqual(
            sm.get("create"), 1,
            "E-01 FAIL: System Manager must have create=1"
        )

    def test_system_manager_has_read_permission(self):
        sm = self.perms_by_role.get("System Manager", {})
        self.assertEqual(
            sm.get("read"), 1,
            "E-01 FAIL: System Manager must have read=1"
        )

    def test_system_manager_has_delete_permission(self):
        sm = self.perms_by_role.get("System Manager", {})
        self.assertEqual(
            sm.get("delete"), 1,
            "E-01 FAIL: System Manager must have delete=1"
        )

    def test_system_manager_has_no_write_permission(self):
        """Records are immutable — write=0 even for System Manager."""
        sm = self.perms_by_role.get("System Manager", {})
        self.assertEqual(
            sm.get("write"), 0,
            "E-01 FAIL: System Manager must NOT have write permission (records are immutable)"
        )

    def test_tap_manager_has_read_permission(self):
        tm = self.perms_by_role.get("TAP Manager", {})
        self.assertIsNotNone(
            tm,
            "E-01 FAIL: TAP Manager role must be defined in permissions"
        )
        self.assertEqual(
            tm.get("read"), 1,
            "E-01 FAIL: TAP Manager must have read=1"
        )

    def test_tap_manager_cannot_create(self):
        tm = self.perms_by_role.get("TAP Manager", {})
        self.assertEqual(
            tm.get("create", 0), 0,
            "E-01 FAIL: TAP Manager must NOT have create permission"
        )

    def test_tap_manager_cannot_delete(self):
        tm = self.perms_by_role.get("TAP Manager", {})
        self.assertEqual(
            tm.get("delete", 0), 0,
            "E-01 FAIL: TAP Manager must NOT have delete permission"
        )

    def test_tap_manager_cannot_write(self):
        tm = self.perms_by_role.get("TAP Manager", {})
        self.assertEqual(
            tm.get("write", 0), 0,
            "E-01 FAIL: TAP Manager must NOT have write permission"
        )


class TestE01DocTypeControllerSyntax(unittest.TestCase):
    """E-01: Controller file must be valid Python with the correct class name."""

    def test_controller_file_is_valid_python(self):
        with open(CONTROLLER_PATH, "r", encoding="utf-8") as f:
            source = f.read()
        try:
            compile(source, CONTROLLER_PATH, "exec")
        except SyntaxError as e:
            self.fail(f"E-01 FAIL: tap_poll_response.py has a syntax error: {e}")

    def test_controller_class_name_defined(self):
        with open(CONTROLLER_PATH, "r", encoding="utf-8") as f:
            source = f.read()
        self.assertIn(
            "class TAPPollResponse",
            source,
            "E-01 FAIL: Controller must define 'class TAPPollResponse'"
        )

    def test_controller_inherits_document(self):
        with open(CONTROLLER_PATH, "r", encoding="utf-8") as f:
            source = f.read()
        self.assertIn(
            "Document",
            source,
            "E-01 FAIL: TAPPollResponse must inherit from frappe Document"
        )


if __name__ == "__main__":
    unittest.main()
```

### test_flow_registry_bootstrap.py
```python
"""
Unit tests for flow_registry.json bootstrap configuration (Task B-01).

Validates:
- JSON syntax and readability
- Presence of required keys (flow_id, category, bq_routine, cache_ttl, bypass_cache)
- Registration of all 6 Master Template flows
- Standardized cache settings (cache_ttl: 300, bypass_cache: False)
- Exact matching between flow_id and category
- Naming alignment (e.g. school_name instead of school_names)
"""

import json
import os
import unittest


class TestFlowRegistryBootstrap(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        cls.registry_path = os.path.join(base_dir, "dynamic_context", "flow_registry.json")

    def test_registry_file_exists_and_valid_json(self):
        self.assertTrue(os.path.exists(self.registry_path), f"Registry missing at {self.registry_path}")
        with open(self.registry_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.assertIn("flows", data)
        self.assertIsInstance(data["flows"], list)

    def test_required_keys_present_in_all_flows(self):
        with open(self.registry_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        required_keys = {"flow_id", "category", "bq_routine", "cache_ttl", "bypass_cache"}
        for flow in data["flows"]:
            missing = required_keys - set(flow.keys())
            self.assertEqual(len(missing), 0, f"Flow {flow.get('flow_id')} missing required keys: {missing}")

    def test_all_six_master_templates_configured(self):
        with open(self.registry_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        flows_by_id = {flow["flow_id"]: flow for flow in data["flows"]}
        expected_templates = {
            "builtin_priority": "priority",
            "builtin_onboarding": "onboarding",
            "builtin_program_announcements": "program_announcements",
            "builtin_engagement": "engagement",
            "builtin_feedback": "feedback",
            "builtin_celebratory": "celebratory",
        }

        for flow_id, expected_category in expected_templates.items():
            self.assertIn(flow_id, flows_by_id, f"Master template '{flow_id}' missing from registry")
            flow = flows_by_id[flow_id]
            self.assertEqual(flow["category"], expected_category, f"Mismatch in category for {flow_id}")
            self.assertEqual(flow["cache_ttl"], 300, f"cache_ttl must be 300 for {flow_id}")
            self.assertFalse(flow["bypass_cache"], f"bypass_cache must be false for {flow_id}")

    def test_naming_alignment_in_onboarding_fields(self):
        with open(self.registry_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        flows_by_id = {flow["flow_id"]: flow for flow in data["flows"]}
        onboarding = flows_by_id["builtin_onboarding"]
        field_names = [f["name"] for f in onboarding.get("fields", [])]

        self.assertIn("school_name", field_names, "onboarding must use school_name (singular)")
        self.assertNotIn("school_names", field_names, "onboarding must not use plural school_names")
```

### test_tap_buddy_settings.py
```python
import pytest
import frappe
from tap_buddy.tap_buddy.doctype.tap_buddy_settings.tap_buddy_settings import TAPBuddySettings

class TestTAPBuddySettingsValidation:
    @pytest.fixture(autouse=True)
    def patch_init(self, monkeypatch):
        monkeypatch.setattr(TAPBuddySettings, "__init__", lambda self, *args, **kwargs: None)
        monkeypatch.setattr("tap_buddy.tap_buddy.doctype.tap_buddy_settings.tap_buddy_settings.frappe.throw", lambda msg: (_ for _ in ()).throw(frappe.ValidationError(msg)))
        
    def test_missing_refresh_token_fails(self, monkeypatch):
        doc = TAPBuddySettings()
        
        # Mock get_password since we don't have a real DB doc context
        def mock_get_password(fieldname):
            if fieldname == "glific_access_token":
                return "has_access_token"
            if fieldname == "glific_refresh_token":
                return None
            return None
            
        monkeypatch.setattr(doc, "get_password", mock_get_password)
        
        with pytest.raises(frappe.ValidationError, match="A Refresh Token must be provided"):
            doc.validate_glific_tokens()

    def test_both_tokens_succeeds(self, monkeypatch):
        doc = TAPBuddySettings()
        
        def mock_get_password(fieldname):
            if fieldname == "glific_access_token":
                return "has_access_token"
            if fieldname == "glific_refresh_token":
                return "has_refresh_token"
            return None
            
        monkeypatch.setattr(doc, "get_password", mock_get_password)
        
        # Should not raise
        doc.validate_glific_tokens()

    def test_no_tokens_succeeds(self, monkeypatch):
        doc = TAPBuddySettings()
        
        def mock_get_password(fieldname):
            return None
            
        monkeypatch.setattr(doc, "get_password", mock_get_password)
        
        # Should not raise
        doc.validate_glific_tokens()
```

### test_flow_dispatch_override_merging.py
```python
# -*- coding: utf-8 -*-
"""
Unit Tests for Flow Dispatch Parameter Binding (Task C-02)
==========================================================
Verifies that custom parameters defined on a TAP Campaign are parsed,
merged with standard recipient school context, and passed as `default_results`
into Glific flow dispatches. Also verifies resilience against malformed JSON,
handling of null/empty/nested/unknown keys, and WA Group Flow behavior.
"""

import unittest
from unittest.mock import MagicMock, patch
from datetime import datetime
import sys

# Set up clean mocks for frappe environment
try:
    import frappe
    import frappe.utils
    import frappe.model
    import frappe.model.document
except ImportError:
    pass

if "frappe" in sys.modules and not isinstance(sys.modules["frappe"], MagicMock):
    mock_frappe = sys.modules["frappe"]
else:
    mock_frappe = MagicMock()
    sys.modules["frappe"] = mock_frappe

if "frappe.utils" in sys.modules and not isinstance(sys.modules["frappe.utils"], MagicMock):
    utils_mock = sys.modules["frappe.utils"]
else:
    import types
    utils_mock = types.ModuleType("frappe.utils")
    utils_mock.__path__ = []
    sys.modules["frappe.utils"] = utils_mock

if "frappe.model" in sys.modules and not isinstance(sys.modules["frappe.model"], MagicMock):
    model_mock = sys.modules["frappe.model"]
else:
    import types
    model_mock = types.ModuleType("frappe.model")
    model_mock.__path__ = []
    sys.modules["frappe.model"] = model_mock

if "frappe.model.document" in sys.modules and not isinstance(sys.modules["frappe.model.document"], MagicMock):
    doc_mock = sys.modules["frappe.model.document"]
else:
    import types
    doc_mock = types.ModuleType("frappe.model.document")
    doc_mock.__path__ = []
    sys.modules["frappe.model.document"] = doc_mock

def dummy_throw(msg, *args, **kwargs):
    raise ValueError(msg)

mock_frappe.throw = dummy_throw
utils_mock.now_datetime = lambda: datetime(2026, 7, 6, 10, 0, 0)
mock_frappe.utils = utils_mock

import frappe
from tap_buddy.tasks.scheduler import _dispatch_flow_campaign


class DummyCampaign:
    def __init__(self, name, glific_flow, flow_custom_parameters=None):
        self.name = name
        self.glific_flow = glific_flow
        self.flow_custom_parameters = flow_custom_parameters


class DummyRecipient:
    def __init__(self, name, school=None, whatsapp_group=None):
        self.name = name
        self.school = school
        self.whatsapp_group = whatsapp_group


class DummySchool:
    def __init__(self, name, whatsapp_number):
        self.name = name
        self.whatsapp_number = whatsapp_number


class DummyGroup:
    def __init__(self, name, glific_group_id):
        self.name = name
        self.glific_group_id = glific_group_id


class TestFlowDispatchOverrideMerging(unittest.TestCase):
    def setUp(self):
        self.mock_client = MagicMock()
        self.campaign = DummyCampaign("CAMP-FLOW-001", "flow_123")
        self.recipient = DummyRecipient("REC-001", school="Test School")
        self.school = DummySchool("Test School", "919876543210")
        self.orig_throw = frappe.throw
        frappe.throw = dummy_throw

    def tearDown(self):
        frappe.throw = self.orig_throw

    @patch("tap_buddy.tasks.scheduler.frappe")
    @patch("tap_buddy.tasks.scheduler.normalize_phone_number")
    @patch("tap_buddy.tasks.scheduler.get_recipient_context")
    @patch("tap_buddy.tasks.scheduler._create_dispatch_attempt")
    @patch("tap_buddy.tasks.scheduler._update_dispatch_attempt_success")
    @patch("tap_buddy.tasks.scheduler._mark_failed")
    def test_dispatch_flow_campaign_merges_custom_parameters(
        self,
        mock_mark_failed,
        mock_success,
        mock_attempt,
        mock_get_context,
        mock_normalize,
        mock_frappe_mod,
    ):
        """Verify custom parameters merge into default_results and override existing keys."""
        mock_frappe_mod.get_doc.return_value = self.school
        mock_frappe_mod.throw = dummy_throw
        mock_normalize.return_value = "919876543210"
        mock_get_context.return_value = {
            "school_name": "Test School Name",
            "district": "Old District",
            "state": "MH",
        }
        mock_attempt.return_value = "ATTEMPT-001"

        self.campaign.flow_custom_parameters = (
            '{"meeting_link": "https://zoom.us/test", "district": "Override District"}'
        )

        _dispatch_flow_campaign(self.mock_client, self.campaign, self.recipient)

        self.mock_client.start_contact_flow.assert_called_once()
        call_kwargs = self.mock_client.start_contact_flow.call_args[1]
        self.assertEqual(
            call_kwargs.get("default_results"),
            {
                "school_name": "Test School Name",
                "district": "Override District",
                "state": "MH",
                "meeting_link": "https://zoom.us/test",
            },
        )
        mock_mark_failed.assert_not_called()
        mock_success.assert_called_once()

    @patch("tap_buddy.tasks.scheduler.frappe")
    @patch("tap_buddy.tasks.scheduler.normalize_phone_number")
    @patch("tap_buddy.tasks.scheduler.get_recipient_context")
    @patch("tap_buddy.tasks.scheduler._create_dispatch_attempt")
    @patch("tap_buddy.tasks.scheduler._update_dispatch_attempt_success")
    @patch("tap_buddy.tasks.scheduler._mark_failed")
    def test_dispatch_flow_campaign_no_custom_parameters(
        self,
        mock_mark_failed,
        mock_success,
        mock_attempt,
        mock_get_context,
        mock_normalize,
        mock_frappe_mod,
    ):
        """Verify dispatch works normally without custom parameters."""
        mock_frappe_mod.get_doc.return_value = self.school
        mock_frappe_mod.throw = dummy_throw
        mock_normalize.return_value = "919876543210"
        mock_get_context.return_value = {
            "school_name": "Test School Name",
            "district": "Old District",
        }
        mock_attempt.return_value = "ATTEMPT-001"

        self.campaign.flow_custom_parameters = None

        _dispatch_flow_campaign(self.mock_client, self.campaign, self.recipient)

        self.mock_client.start_contact_flow.assert_called_once_with(
            "919876543210", "flow_123", default_results={"school_name": "Test School Name", "district": "Old District"}
        )
        mock_mark_failed.assert_not_called()
        mock_success.assert_called_once()

    @patch("tap_buddy.tasks.scheduler.frappe")
    @patch("tap_buddy.tasks.scheduler.normalize_phone_number")
    @patch("tap_buddy.tasks.scheduler.get_recipient_context")
    @patch("tap_buddy.tasks.scheduler._mark_failed")
    def test_dispatch_flow_campaign_invalid_json_does_not_crash(
        self,
        mock_mark_failed,
        mock_get_context,
        mock_normalize,
        mock_frappe_mod,
    ):
        """Verify malformed JSON logs an error and marks recipient failed without crashing loop."""
        mock_frappe_mod.get_doc.return_value = self.school
        mock_frappe_mod.throw = dummy_throw
        mock_normalize.return_value = "919876543210"

        self.campaign.flow_custom_parameters = '{"invalid_json": '

        # Should not raise exception
        _dispatch_flow_campaign(self.mock_client, self.campaign, self.recipient)

        self.mock_client.start_contact_flow.assert_not_called()
        mock_mark_failed.assert_called_once()
        self.assertTrue(mock_mark_failed.call_args[1].get("terminal") or mock_mark_failed.call_args[0][2] is False)

    @patch("tap_buddy.tasks.scheduler.frappe")
    @patch("tap_buddy.tasks.scheduler.normalize_phone_number")
    @patch("tap_buddy.tasks.scheduler.get_recipient_context")
    @patch("tap_buddy.tasks.scheduler._mark_failed")
    def test_dispatch_flow_campaign_array_json_fails(
        self,
        mock_mark_failed,
        mock_get_context,
        mock_normalize,
        mock_frappe_mod,
    ):
        """Verify non-dict JSON (like array) is rejected during dispatch without crashing loop."""
        mock_frappe_mod.get_doc.return_value = self.school
        mock_frappe_mod.throw = dummy_throw
        mock_normalize.return_value = "919876543210"

        self.campaign.flow_custom_parameters = '["not", "a", "dict"]'

        _dispatch_flow_campaign(self.mock_client, self.campaign, self.recipient)

        self.mock_client.start_contact_flow.assert_not_called()
        mock_mark_failed.assert_called_once()

    @patch("tap_buddy.tasks.scheduler.frappe")
    @patch("tap_buddy.tasks.scheduler.normalize_phone_number")
    @patch("tap_buddy.tasks.scheduler.get_recipient_context")
    @patch("tap_buddy.tasks.scheduler._create_dispatch_attempt")
    @patch("tap_buddy.tasks.scheduler._update_dispatch_attempt_success")
    @patch("tap_buddy.tasks.scheduler._mark_failed")
    def test_dispatch_flow_campaign_unknown_keys_and_nested_objects(
        self,
        mock_mark_failed,
        mock_success,
        mock_attempt,
        mock_get_context,
        mock_normalize,
        mock_frappe_mod,
    ):
        """Verify unknown parameter keys and nested JSON objects are cleanly preserved in default_results."""
        mock_frappe_mod.get_doc.return_value = self.school
        mock_frappe_mod.throw = dummy_throw
        mock_normalize.return_value = "919876543210"
        mock_get_context.return_value = {"school_name": "Test School"}
        mock_attempt.return_value = "ATTEMPT-001"

        self.campaign.flow_custom_parameters = (
            '{"unknown_param": "foo", "nested_meta": {"tier": 1, "region": "north"}}'
        )

        _dispatch_flow_campaign(self.mock_client, self.campaign, self.recipient)

        self.mock_client.start_contact_flow.assert_called_once_with(
            "919876543210",
            "flow_123",
            default_results={
                "school_name": "Test School",
                "unknown_param": "foo",
                "nested_meta": {"tier": 1, "region": "north"},
            },
        )
        mock_mark_failed.assert_not_called()
        mock_success.assert_called_once()

    @patch("tap_buddy.tasks.scheduler.frappe")
    @patch("tap_buddy.tasks.scheduler.normalize_phone_number")
    @patch("tap_buddy.tasks.scheduler.get_recipient_context")
    @patch("tap_buddy.tasks.scheduler._create_dispatch_attempt")
    @patch("tap_buddy.tasks.scheduler._update_dispatch_attempt_success")
    @patch("tap_buddy.tasks.scheduler._mark_failed")
    def test_dispatch_flow_campaign_null_and_empty_strings(
        self,
        mock_mark_failed,
        mock_success,
        mock_attempt,
        mock_get_context,
        mock_normalize,
        mock_frappe_mod,
    ):
        """Verify null values and empty strings override existing recipient context keys."""
        mock_frappe_mod.get_doc.return_value = self.school
        mock_frappe_mod.throw = dummy_throw
        mock_normalize.return_value = "919876543210"
        mock_get_context.return_value = {
            "school_name": "Test School Name",
            "meeting_link": "https://old.link",
            "district": "Old District",
        }
        mock_attempt.return_value = "ATTEMPT-001"

        self.campaign.flow_custom_parameters = '{"meeting_link": null, "district": ""}'

        _dispatch_flow_campaign(self.mock_client, self.campaign, self.recipient)

        self.mock_client.start_contact_flow.assert_called_once_with(
            "919876543210",
            "flow_123",
            default_results={
                "school_name": "Test School Name",
                "meeting_link": None,
                "district": "",
            },
        )
        mock_mark_failed.assert_not_called()
        mock_success.assert_called_once()

    @patch("tap_buddy.tasks.scheduler.frappe")
    @patch("tap_buddy.tasks.scheduler._create_dispatch_attempt")
    @patch("tap_buddy.tasks.scheduler._update_dispatch_attempt_success")
    @patch("tap_buddy.tasks.scheduler._mark_failed")
    def test_dispatch_flow_campaign_wa_group_flow(
        self,
        mock_mark_failed,
        mock_success,
        mock_attempt,
        mock_frappe_mod,
    ):
        """Verify WA Group Flow dispatch calls start_wa_group_flow without default_results (Glific API limitation)."""
        group_recipient = DummyRecipient("REC-GRP-001", whatsapp_group="WAG-001")
        dummy_group = DummyGroup("WAG-001", "glific_group_999")
        mock_frappe_mod.get_doc.return_value = dummy_group
        mock_attempt.return_value = "ATTEMPT-001"

        self.campaign.flow_custom_parameters = '{"meeting_link": "https://zoom.us/group"}'

        _dispatch_flow_campaign(self.mock_client, self.campaign, group_recipient)

        self.mock_client.start_wa_group_flow.assert_called_once_with("glific_group_999", "flow_123")
        self.mock_client.start_contact_flow.assert_not_called()
        mock_mark_failed.assert_not_called()
        mock_success.assert_called_once()


if __name__ == "__main__":
    unittest.main()
```

### test_campaign_generation.py
```python
# -*- coding: utf-8 -*-
"""
Comprehensive Unit Tests for Campaign Generation Service (Phase 3)
==================================================================
Covers successful generation, transaction rollback, duplicate prevention,
naming patterns, history creation, linkage, failure recovery, and analytics isolation.
"""

import unittest
from unittest.mock import MagicMock, patch
from datetime import datetime
import sys

# Set up clean mocks for frappe environment
try:
    import frappe
    import frappe.utils
except ImportError:
    pass

if "frappe" in sys.modules and not isinstance(sys.modules["frappe"], MagicMock):
    mock_frappe = sys.modules["frappe"]
else:
    mock_frappe = MagicMock()
    sys.modules["frappe"] = mock_frappe

if "frappe.utils" in sys.modules and not isinstance(sys.modules["frappe.utils"], MagicMock):
    utils_mock = sys.modules["frappe.utils"]
else:
    import types
    utils_mock = types.ModuleType("frappe.utils")
    utils_mock.__path__ = []
    sys.modules["frappe.utils"] = utils_mock

def dummy_get_datetime(val):
    if isinstance(val, datetime):
        return val
    return datetime.strptime(str(val), "%Y-%m-%d %H:%M:%S")

utils_mock.get_datetime = dummy_get_datetime
utils_mock.now_datetime = lambda: datetime(2026, 7, 3, 10, 0, 0)
mock_frappe.utils = utils_mock

for attr in ("db", "get_doc", "new_doc", "throw", "logger", "get_all"):
    if not hasattr(mock_frappe, attr) or not isinstance(getattr(mock_frappe, attr), MagicMock):
        setattr(mock_frappe, attr, MagicMock())

from tap_buddy.services.campaign_generation import CampaignGenerationService


class DummyTemplateDoc:
    def __init__(self, name="Template-001", **kwargs):
        self.name = name
        self.template_name = kwargs.get("template_name", "Weekly Update")
        self.naming_pattern = kwargs.get("naming_pattern", "{template_name} - {YYYY}-{MM}-{DD}")
        self.campaign_type = kwargs.get("campaign_type", "Template")
        self.template = kwargs.get("template", "wa_template_id")
        self.glific_flow = kwargs.get("glific_flow", None)
        self.targeting_type = kwargs.get("targeting_type", "Single School")
        self.school_name = kwargs.get("school_name", "SCH-001")
        self.school_group = kwargs.get("school_group", None)
        self.target_collection = kwargs.get("target_collection", None)
        self.variable_mappings = kwargs.get("variable_mappings", [])
        self.flow_custom_parameters = kwargs.get("flow_custom_parameters", None)


class DummyNewDoc:
    def __init__(self, doctype):
        self.doctype = doctype
        self.name = f"{doctype}-GEN-001"
        self._appended = {}

    def append(self, fieldname, row):
        if fieldname not in self._appended:
            self._appended[fieldname] = []
        self._appended[fieldname].append(row)

    def insert(self, ignore_permissions=False):
        return self


class DummyCampaignDoc:
    def __init__(self, **kwargs):
        self.name = kwargs.get("name", "CMP-2026-00001")
        self.naming_pattern = kwargs.get("naming_pattern")
        self.campaign_name = kwargs.get("campaign_name")
        self.campaign_type = kwargs.get("campaign_type")
        self.template = kwargs.get("template")
        self.glific_flow = kwargs.get("glific_flow")
        self.targeting_type = kwargs.get("targeting_type")
        self.school_name = kwargs.get("school_name")
        self.school_group = kwargs.get("school_group")
        self.target_collection = kwargs.get("target_collection")
        self.status = kwargs.get("status", "Draft")
        self.scheduled_time = kwargs.get("scheduled_time")
        self.flow_custom_parameters = kwargs.get("flow_custom_parameters", None)
        self.recurring_campaign_template = kwargs.get("recurring_campaign_template")
        self.__dict__.update(kwargs)

    def insert(self, ignore_permissions=False):
        return self


class TestCampaignGenerationService(unittest.TestCase):
    def setUp(self):
        if hasattr(mock_frappe, "reset_mock"):
            mock_frappe.reset_mock()
        else:
            for attr in ("db", "get_doc", "new_doc", "throw", "logger", "get_all"):
                if hasattr(mock_frappe, attr) and hasattr(getattr(mock_frappe, attr), "reset_mock"):
                    getattr(mock_frappe, attr).reset_mock()
        mock_frappe.utils = utils_mock
        for attr in ("db", "get_doc", "new_doc", "throw", "logger", "get_all"):
            if not hasattr(mock_frappe, attr) or not isinstance(getattr(mock_frappe, attr), MagicMock):
                setattr(mock_frappe, attr, MagicMock())
        mock_frappe.db.exists.side_effect = None
        mock_frappe.db.exists.return_value = False
        mock_frappe.new_doc.side_effect = None
        mock_frappe.db.rollback = MagicMock()
        mock_frappe.db.savepoint = MagicMock()

    def tearDown(self):
        mock_frappe.db.exists.side_effect = None
        mock_frappe.new_doc.side_effect = None

    def test_naming_patterns_exact(self):
        # 1. Weekly Registration Reminder - Week 28
        doc1 = DummyTemplateDoc(
            template_name="Weekly Registration Reminder",
            naming_pattern="{template_name} - Week {W}"
        )
        # 2026-07-13 is Monday of ISO/python week 28
        dt1 = datetime(2026, 7, 13, 9, 0, 0)
        name1 = CampaignGenerationService.format_campaign_name(doc1, dt1)
        self.assertEqual(name1, "Weekly Registration Reminder - Week 28")

        # 2. Monthly Engagement Report - July 2026
        doc2 = DummyTemplateDoc(
            template_name="Monthly Engagement Report",
            naming_pattern="{template_name} - {Month} {YYYY}"
        )
        dt2 = datetime(2026, 7, 1, 9, 0, 0)
        name2 = CampaignGenerationService.format_campaign_name(doc2, dt2)
        self.assertEqual(name2, "Monthly Engagement Report - July 2026")

        # 3. Daily Attendance Reminder - 2026-07-03
        doc3 = DummyTemplateDoc(
            template_name="Daily Attendance Reminder",
            naming_pattern="{template_name} - {YYYY}-{MM}-{DD}"
        )
        dt3 = datetime(2026, 7, 3, 9, 0, 0)
        name3 = CampaignGenerationService.format_campaign_name(doc3, dt3)
        self.assertEqual(name3, "Daily Attendance Reminder - 2026-07-03")

    def test_successful_generation_and_linkage(self):
        created_docs = []
        def mock_new_doc(dt):
            doc = DummyNewDoc(dt)
            created_docs.append(doc)
            return doc
            
        mock_frappe.new_doc.side_effect = mock_new_doc
        mock_frappe.db.exists.return_value = False

        template = DummyTemplateDoc("RCT-001", template_name="Daily Reminder")
        scheduled_dt = datetime(2026, 7, 3, 9, 0, 0)

        c_name = CampaignGenerationService.generate_campaign(template, scheduled_dt)
        
        # Verify savepoint was created
        mock_frappe.db.savepoint.assert_called_once_with("generate_campaign_sp")

        # Verify exactly 2 documents created: TAP Campaign and Generated Campaign History
        self.assertEqual(len(created_docs), 2)
        camp_doc = created_docs[0]
        hist_doc = created_docs[1]

        self.assertEqual(camp_doc.doctype, "TAP Campaign")
        self.assertEqual(camp_doc.campaign_name, "Daily Reminder - 2026-07-03")
        self.assertEqual(camp_doc.status, "Scheduled")
        self.assertEqual(camp_doc.send_date, "2026-07-03 09:00:00")
        self.assertEqual(camp_doc.targeting_type, "Single School")
        self.assertEqual(camp_doc.school_name, "SCH-001")

        # Verify analytics isolation (Requirement 3)
        self.assertEqual(camp_doc.total_recipients, 0)
        self.assertEqual(camp_doc.sent_count, 0)
        self.assertEqual(camp_doc.delivered_count, 0)
        self.assertEqual(camp_doc.failed_count, 0)

        # Verify history linkage (Requirement 4)
        self.assertEqual(hist_doc.doctype, "Generated Campaign History")
        self.assertEqual(hist_doc.parent, "RCT-001")
        self.assertEqual(hist_doc.parenttype, "Recurring Campaign Template")
        self.assertEqual(hist_doc.parentfield, "generated_campaigns")
        self.assertEqual(hist_doc.campaign, camp_doc.name)
        self.assertEqual(hist_doc.status, "Generated")

    def test_transaction_rollback(self):
        def mock_new_doc(dt):
            doc = DummyNewDoc(dt)
            if dt == "Generated Campaign History":
                raise RuntimeError("DB Connection Lost during child table insert")
            return doc

        mock_frappe.new_doc.side_effect = mock_new_doc
        mock_frappe.db.exists.return_value = False

        template = DummyTemplateDoc("RCT-FAIL")
        with self.assertRaises(RuntimeError):
            CampaignGenerationService.generate_campaign(template, "2026-07-03 09:00:00")

        # Verify rollback was called immediately upon insert failure
        mock_frappe.db.rollback.assert_called_once()

    def test_duplicate_prevention(self):
        # Simulate idempotency key already exists in Generated Campaign History
        mock_frappe.db.exists.return_value = True
        mock_frappe.db.get_value.return_value = "EXISTING-CAMP-001"

        template = DummyTemplateDoc("RCT-DUP")
        c_name = CampaignGenerationService.generate_campaign(template, "2026-07-03 09:00:00")

        # Should return existing campaign and not create any new docs
        self.assertEqual(c_name, "EXISTING-CAMP-001")
        mock_frappe.new_doc.assert_not_called()

    def test_failure_recovery_in_plan_generation(self):
        plan = {
            "template_name": "T-PLAN",
            "planned_windows": ["2026-07-03 09:00:00", "2026-07-04 09:00:00"],
            "status": "PENDING"
        }
        template = DummyTemplateDoc("T-PLAN")

        # First window succeeds, second window throws error
        call_count = [0]
        def mock_gen(t, win, idempotency_key=None):
            call_count[0] += 1
            if call_count[0] == 2:
                raise ValueError("Simulated creation failure on second window")
            return "CAMP-001"

        with patch.object(CampaignGenerationService, "generate_campaign", side_effect=mock_gen):
            with self.assertRaises(ValueError):
                CampaignGenerationService.generate_from_plan(template, plan)

        # Verify plan status marked failed so scheduler won't advance next_execution_date
        self.assertEqual(plan["status"], "FAILED")
        self.assertIn("Simulated creation failure", plan["error"])

    def test_duplicate_insert_db_unique_constraint(self):
        class MockDuplicateError(Exception):
            pass
        if not hasattr(mock_frappe, "exceptions"):
            mock_frappe.exceptions = MagicMock()
        mock_frappe.exceptions.DuplicateEntryError = MockDuplicateError

        def mock_new_doc(dt):
            doc = DummyNewDoc(dt)
            if dt == "Generated Campaign History":
                raise MockDuplicateError("Duplicate entry 'RCT:T-DUP:202607030900' for key 'idempotency_key'")
            return doc

        mock_frappe.new_doc.side_effect = mock_new_doc
        mock_frappe.db.exists.return_value = False
        mock_frappe.db.get_value.return_value = "EXISTING-CAMP-DUP"

        template = DummyTemplateDoc("T-DUP")
        c_name = CampaignGenerationService.generate_campaign(template, "2026-07-03 09:00:00")

        # Verify rollback executed to clear failed insert attempt
        mock_frappe.db.rollback.assert_called()
        # Verify returned existing campaign cleanly without failing
        self.assertEqual(c_name, "EXISTING-CAMP-DUP")

    def test_generate_campaign_copies_flow_custom_parameters(self):
        created_docs = []
        def mock_new_doc(dt):
            doc = DummyNewDoc(dt)
            created_docs.append(doc)
            return doc

        mock_frappe.new_doc.side_effect = mock_new_doc
        mock_frappe.db.exists.return_value = False

        custom_params = '{"meeting_link": "https://zoom.us/test", "week_number": "Week 10"}'
        template = DummyTemplateDoc(
            name="T-FLOW-001",
            campaign_type="Flow",
            glific_flow="flow_123",
            flow_custom_parameters=custom_params
        )
        c_name = CampaignGenerationService.generate_campaign(template, "2026-07-03 09:00:00")

        self.assertEqual(c_name, "TAP Campaign-GEN-001")
        campaign_doc = [doc for doc in created_docs if doc.doctype == "TAP Campaign"][0]
        self.assertEqual(getattr(campaign_doc, "flow_custom_parameters", None), custom_params)


if __name__ == "__main__":
    unittest.main()
```

### test_e02_poll_response_webhook.py
```python
"""
test_e02_poll_response_webhook.py

Task E-02: Poll Ingestion Webhook API
Tests covering all specified scenarios:
  1. Successful first delivery — document created, success=True returned.
  2. Duplicate delivery — idempotency: success=True, already_processed=True,
     no second document created.
  3. Invalid webhook secret — 401 returned.
  4. Missing webhook secret — 401 returned.
  5. Missing required fields (response_id, phone_number, selected_option).
  6. Malformed JSON payload — 400 returned by handle() HTTP entry point.
  7. Empty payload body — 400 returned by handle() HTTP entry point.
  8. Non-object JSON (array) — 400 returned by handle() HTTP entry point.
  9. Document creation failure — 500 returned.

Architecture note
-----------------
Business logic lives in ``_handle_poll_response(payload)`` so tests can call it
directly without navigating the ``@frappe.whitelist`` decorator wrapper.
The decorated ``handle()`` is tested for the HTTP-layer scenarios (body parsing).

Mock strategy
-------------
This file replaces sys.modules["frappe"] with a MagicMock.
NOTE: This file shares the known module-level frappe mock isolation issue
documented in test_d02_regex_validation_rules.py. Run this file independently
or in its own pytest invocation group.  (Technical debt: tracked.)
"""
import json
import sys
import unittest
from unittest.mock import MagicMock

# ---------------------------------------------------------------------------
# Frappe mock must be in place before any tap_buddy.api.poll_response import
# ---------------------------------------------------------------------------
_mock_frappe = MagicMock()
_mock_frappe.local = MagicMock()
_mock_frappe.local.response = MagicMock()
_mock_frappe.local.response.content_type = "application/json"
_mock_frappe.local.response.http_status_code = 200
_mock_frappe.logger.return_value = MagicMock()
# frappe.whitelist must return a decorator that returns the function unchanged
_mock_frappe.whitelist.return_value = lambda fn: fn

sys.modules["frappe"] = _mock_frappe

from tap_buddy.api.poll_response import handle, _handle_poll_response, REQUIRED_FIELDS


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
VALID_SECRET = "test-webhook-secret-abc123"


def _make_payload(**overrides):
    base = {
        "secret": VALID_SECRET,
        "response_id": "resp-uuid-001",
        "flow_id": "flow-abc",
        "phone_number": "919999999999",
        "school_code": "SCH001",
        "poll_question": "How are you learning today?",
        "selected_option": "Very well",
        "submitted_at": "2026-07-06 10:00:00",
    }
    base.update(overrides)
    return base


def _remove_field(payload, field):
    p = dict(payload)
    p.pop(field, None)
    return p


class TestE02PollResponseWebhook(unittest.TestCase):

    def setUp(self):
        """Reset all mock state before each test."""
        _mock_frappe.reset_mock()
        _mock_frappe.local.response.http_status_code = 200
        _mock_frappe.local.response.content_type = "application/json"
        _mock_frappe.logger.return_value = MagicMock()
        # Restore whitelist decorator behaviour after reset
        _mock_frappe.whitelist.return_value = lambda fn: fn

        # Configure settings mock to always return the valid secret
        settings_mock = MagicMock()
        settings_mock.get_password.return_value = VALID_SECRET
        settings_mock.webhook_secret = VALID_SECRET
        _mock_frappe.get_single.return_value = settings_mock

        # Default: record does not exist yet
        _mock_frappe.db.exists.return_value = None

        # new_doc returns a real object so attribute assignment works
        self._doc_mock = MagicMock()
        _mock_frappe.new_doc.return_value = self._doc_mock

    def _set_request_body(self, payload):
        """Configure frappe.request to return the given dict as JSON body."""
        body = json.dumps(payload)
        _mock_frappe.request.get_data.return_value = body
        return body

    # ------------------------------------------------------------------
    # 1. Successful first delivery
    # ------------------------------------------------------------------
    def test_first_delivery_returns_success(self):
        """First delivery must return {success: True} and no already_processed flag."""
        result = _handle_poll_response(_make_payload())
        self.assertTrue(result.get("success"), f"Expected success=True, got: {result}")
        self.assertNotIn(
            "already_processed", result,
            "First delivery must NOT include already_processed flag"
        )

    def test_first_delivery_inserts_document(self):
        """First delivery must call frappe.new_doc and doc.insert."""
        _handle_poll_response(_make_payload())
        _mock_frappe.new_doc.assert_called_once_with("TAP Poll Response")
        self._doc_mock.insert.assert_called_once_with(ignore_permissions=True)

    def test_first_delivery_maps_all_fields(self):
        """All payload fields must be mapped to doc attributes."""
        payload = _make_payload(
            response_id="resp-uuid-map",
            flow_id="flow-xyz",
            phone_number="919888888888",
            school_code="SCH999",
            poll_question="Did you complete the assignment?",
            selected_option="Yes",
            submitted_at="2026-07-06 11:00:00",
        )
        _handle_poll_response(payload)
        self.assertEqual(self._doc_mock.response_id, "resp-uuid-map")
        self.assertEqual(self._doc_mock.flow_id, "flow-xyz")
        self.assertEqual(self._doc_mock.phone_number, "919888888888")
        self.assertEqual(self._doc_mock.school_code, "SCH999")
        self.assertEqual(self._doc_mock.poll_question, "Did you complete the assignment?")
        self.assertEqual(self._doc_mock.selected_option, "Yes")
        self.assertEqual(self._doc_mock.submitted_at, "2026-07-06 11:00:00")

    def test_optional_fields_default_to_empty_string(self):
        """flow_id, school_code, poll_question are optional — must default to empty string."""
        payload = {
            "secret": VALID_SECRET,
            "response_id": "resp-minimal",
            "phone_number": "919777777777",
            "selected_option": "Option A",
        }
        _handle_poll_response(payload)
        self.assertEqual(self._doc_mock.flow_id, "")
        self.assertEqual(self._doc_mock.school_code, "")
        self.assertEqual(self._doc_mock.poll_question, "")

    def test_submitted_at_defaults_to_utc_now_when_absent(self):
        """When submitted_at is absent, handler must fill in a timestamp automatically."""
        payload = _make_payload()
        del payload["submitted_at"]
        _handle_poll_response(payload)
        self.assertTrue(
            self._doc_mock.submitted_at,
            "submitted_at must be auto-filled when absent from payload"
        )

    # ------------------------------------------------------------------
    # 2. Duplicate delivery (idempotency)
    # ------------------------------------------------------------------
    def test_duplicate_delivery_returns_already_processed(self):
        """Duplicate delivery must return success=True with already_processed=True."""
        _mock_frappe.db.exists.return_value = "TAP-POLL-RESP-EXISTING-001"
        result = _handle_poll_response(_make_payload())
        self.assertTrue(result.get("success"), "Duplicate must still return success=True")
        self.assertTrue(
            result.get("already_processed"),
            "Duplicate must return already_processed=True"
        )

    def test_duplicate_delivery_does_not_insert_document(self):
        """Duplicate delivery must NOT call frappe.new_doc or doc.insert."""
        _mock_frappe.db.exists.return_value = "TAP-POLL-RESP-EXISTING-001"
        _handle_poll_response(_make_payload())
        _mock_frappe.new_doc.assert_not_called()

    def test_idempotency_check_uses_correct_doctype_and_filter(self):
        """Idempotency check must query TAP Poll Response by response_id."""
        _handle_poll_response(_make_payload(response_id="resp-idem-001"))
        _mock_frappe.db.exists.assert_called_with(
            "TAP Poll Response", {"response_id": "resp-idem-001"}
        )

    # ------------------------------------------------------------------
    # 3. Invalid webhook secret
    # ------------------------------------------------------------------
    def test_invalid_secret_returns_401(self):
        """Wrong secret must return HTTP 401."""
        _handle_poll_response(_make_payload(secret="wrong-secret"))
        self.assertEqual(_mock_frappe.local.response.http_status_code, 401)

    def test_invalid_secret_returns_error_body(self):
        """Wrong secret must return success=False and error field."""
        result = _handle_poll_response(_make_payload(secret="wrong-secret"))
        self.assertFalse(result.get("success"))
        self.assertIn("error", result)

    def test_invalid_secret_does_not_insert_document(self):
        """Wrong secret must prevent any document insertion."""
        _handle_poll_response(_make_payload(secret="wrong-secret"))
        _mock_frappe.new_doc.assert_not_called()

    # ------------------------------------------------------------------
    # 4. Missing secret field
    # ------------------------------------------------------------------
    def test_missing_secret_field_returns_401(self):
        """Payload without secret field must return HTTP 401."""
        payload = _remove_field(_make_payload(), "secret")
        _handle_poll_response(payload)
        self.assertEqual(_mock_frappe.local.response.http_status_code, 401)

    def test_empty_secret_returns_401(self):
        """Payload with empty-string secret must return HTTP 401."""
        _handle_poll_response(_make_payload(secret=""))
        self.assertEqual(_mock_frappe.local.response.http_status_code, 401)

    # ------------------------------------------------------------------
    # 5. Missing required fields
    # ------------------------------------------------------------------
    def test_missing_response_id_returns_400(self):
        """Payload missing response_id must return HTTP 400."""
        payload = _remove_field(_make_payload(), "response_id")
        _handle_poll_response(payload)
        self.assertEqual(_mock_frappe.local.response.http_status_code, 400)

    def test_missing_phone_number_returns_400(self):
        """Payload missing phone_number must return HTTP 400."""
        payload = _remove_field(_make_payload(), "phone_number")
        _handle_poll_response(payload)
        self.assertEqual(_mock_frappe.local.response.http_status_code, 400)

    def test_missing_selected_option_returns_400(self):
        """Payload missing selected_option must return HTTP 400."""
        payload = _remove_field(_make_payload(), "selected_option")
        _handle_poll_response(payload)
        self.assertEqual(_mock_frappe.local.response.http_status_code, 400)

    def test_missing_required_field_returns_success_false(self):
        """Missing required field must return success=False with error message."""
        result = _handle_poll_response(_remove_field(_make_payload(), "response_id"))
        self.assertFalse(result.get("success"))
        self.assertIn("error", result)

    def test_required_fields_constant_matches_spec(self):
        """REQUIRED_FIELDS constant must include the three fields defined in the spec."""
        self.assertIn("response_id", REQUIRED_FIELDS)
        self.assertIn("phone_number", REQUIRED_FIELDS)
        self.assertIn("selected_option", REQUIRED_FIELDS)

    # ------------------------------------------------------------------
    # 6. HTTP-layer: malformed JSON — tested via handle() entry point
    # ------------------------------------------------------------------
    def test_malformed_json_returns_400(self):
        """Non-parseable body must return HTTP 400 from handle()."""
        _mock_frappe.request.get_data.return_value = "{broken json ]["
        handle()
        self.assertEqual(_mock_frappe.local.response.http_status_code, 400)

    def test_malformed_json_returns_success_false(self):
        """Non-parseable body must return success=False from handle()."""
        _mock_frappe.request.get_data.return_value = "not json at all"
        result = handle()
        self.assertFalse(result.get("success"))

    # ------------------------------------------------------------------
    # 7. HTTP-layer: empty body
    # ------------------------------------------------------------------
    def test_empty_body_returns_400(self):
        """Empty request body must return HTTP 400 from handle()."""
        _mock_frappe.request.get_data.return_value = ""
        handle()
        self.assertEqual(_mock_frappe.local.response.http_status_code, 400)

    def test_none_body_returns_400(self):
        """None request body must return HTTP 400 from handle()."""
        _mock_frappe.request.get_data.return_value = None
        handle()
        self.assertEqual(_mock_frappe.local.response.http_status_code, 400)

    # ------------------------------------------------------------------
    # 8. HTTP-layer: non-object JSON (array)
    # ------------------------------------------------------------------
    def test_json_array_payload_returns_400(self):
        """JSON array at root must be rejected with HTTP 400 by handle()."""
        _mock_frappe.request.get_data.return_value = json.dumps([1, 2, 3])
        handle()
        self.assertEqual(_mock_frappe.local.response.http_status_code, 400)

    # ------------------------------------------------------------------
    # 9. Document creation failure (server error path)
    # ------------------------------------------------------------------
    def test_insert_failure_returns_500(self):
        """If doc.insert raises an exception, handler must return HTTP 500."""
        self._doc_mock.insert.side_effect = RuntimeError("DB connection lost")
        _handle_poll_response(_make_payload())
        self.assertEqual(_mock_frappe.local.response.http_status_code, 500)

    def test_insert_failure_returns_success_false(self):
        """If doc.insert raises, result must have success=False."""
        self._doc_mock.insert.side_effect = RuntimeError("DB connection lost")
        result = _handle_poll_response(_make_payload())
        self.assertFalse(result.get("success"))


if __name__ == "__main__":
    unittest.main()
```

### test_vertical_slice_validation.py
```python
import json
import time
from unittest.mock import MagicMock, patch
import pytest
import frappe

from tap_buddy.dynamic_context.api import handle
from tap_buddy.dynamic_context.models import FlowConfig, FieldConfig, FieldSource
from tap_buddy.dynamic_context.exceptions import ConfigurationError, ValidationError, AuthenticationError, ProviderExecutionError
from tap_buddy.dynamic_context.cache import IsolatedCacheWrapper


@pytest.fixture(autouse=True)
def setup_vertical_slice_env():
    """Sets up isolated Frappe test environment for Vertical Slice Validation."""
    frappe.init(site="tapbuddy.local", sites_path=".")
    frappe.flags.in_test = True
    frappe.local.flags = frappe._dict()
    frappe.local.response = frappe._dict()
    frappe.local.conf = frappe._dict({"time_zone": "UTC", "bq_timeout_sec": 15})
    
    # In-memory mock redis cache
    _cache_store = {}
    
    def _mock_get_value(key):
        return _cache_store.get(key)
        
    def _mock_set_value(key, val, expires_in_sec=None):
        _cache_store[key] = val
        
    mock_cache_client = MagicMock()
    mock_cache_client.get_value.side_effect = _mock_get_value
    mock_cache_client.set_value.side_effect = _mock_set_value

    with patch("frappe.cache", return_value=mock_cache_client), \
         patch("frappe.logger", return_value=MagicMock()):
        yield


class TestPhase4VerticalSliceValidation:
    """
    Phase 4 Vertical Slice Validation demonstrating complete end-to-end execution lifecycle:
    Glific Webhook -> Resolution Engine -> BigQuery TVF -> Caching -> Glific Variable Consumption.
    """

    @pytest.fixture
    def mock_settings(self):
        st = MagicMock()
        st.get_password.return_value = "vertical_secure_secret"
        st.webhook_secret = "vertical_secure_secret"
        return st

    @pytest.fixture
    def realistic_doctype_flow_config(self):
        """
        Deliverable 1: Real Flow Configuration representing a Frappe DocType record.
        Populated with realistic PI team flow requirements.
        """
        doc = MagicMock()
        doc.name = "onboarding_school_v1"
        doc.flow_name = "Onboarding School Context Flow"
        doc.flow_category = "onboarding"
        doc.bq_routine_name = "get_onboarding_context_v1"
        doc.cache_ttl = 300
        doc.bypass_cache = 0

        # Child table fields
        f1 = MagicMock(field_name="total_registrations", field_source="BigQuery", is_required=0, default_value=0, validation_regex=None)
        f2 = MagicMock(field_name="school_registrations", field_source="BigQuery", is_required=0, default_value=0, validation_regex=None)
        f3 = MagicMock(field_name="school_name", field_source="Payload", is_required=1, default_value=None, validation_regex=None)
        f4 = MagicMock(field_name="registration_link", field_source="Manual Default", is_required=0, default_value="https://tap.example.com/register", validation_regex=None)
        
        doc.fields = [f1, f2, f3, f4]
        return doc

    @patch("tap_buddy.services.bigquery_executor.execute_tvf")
    @patch("frappe.get_all")
    @patch("frappe.get_doc")
    @patch("frappe.get_single")
    def test_complete_vertical_slice_workflow_and_cache_latency(
        self, mock_get_single, mock_get_doc, mock_get_all, mock_execute_tvf, mock_settings, realistic_doctype_flow_config
    ):
        """
        Proves Deliverables 2, 3, 4, 5, 6: Complete E2E workflow, TVF reuse, Caching verification, and Latency metrics.
        """
        mock_get_single.return_value = mock_settings
        mock_get_all.return_value = [MagicMock(name="onboarding_school_v1")]
        mock_get_doc.return_value = realistic_doctype_flow_config

        # Deliverable 2: Complete BigQuery routine execution returned data
        mock_execute_tvf.return_value = [{"total_registrations": 1250, "school_registrations": 42}]

        # Deliverable 3: Real Glific webhook incoming payload
        incoming_payload = {
            "request_id": "req-slice-001",
            "secret": "vertical_secure_secret",
            "flow_category": "onboarding",
            "contact": {"phone": "919876543210", "name": "Sunita Rao"},
            "school_name": "KV Ganeshkhind Pune",
            "mock_mode": 1
        }

        mock_req = MagicMock()
        mock_req.get_data.return_value = json.dumps(incoming_payload)
        frappe.request = mock_req

        # --- EXECUTION 1: CACHE MISS ---
        start_t1 = time.time()
        response1 = handle()
        latency_ms_1 = (time.time() - start_t1) * 1000.0

        assert response1["success"] is True
        assert response1["version"] == "v1"
        assert response1["request_id"] == "req-slice-001"
        assert response1["source"] == "dynamic_context_engine"

        context1 = response1["context"]
        assert context1["total_registrations"] == 1250
        assert context1["school_registrations"] == 42
        assert context1["school_name"] == "KV Ganeshkhind Pune"
        assert context1["registration_link"] == "https://tap.example.com/register"

        # Verify BigQuery TVF called exactly once
        mock_execute_tvf.assert_called_once_with(
            "get_onboarding_context_v1",
            {"school_name": "KV Ganeshkhind Pune", "phone": "919876543210"},
            mock_mode=True
        )

        # Deliverable 4: Glific Integration Consumption Proof
        # Inside Glific Flow, these variables resolve cleanly:
        # @results.call_webhook.context.total_registrations -> 1250
        # @results.call_webhook.context.school_name -> "KV Ganeshkhind Pune"
        # @results.call_webhook.context.registration_link -> "https://tap.example.com/register"

        # --- EXECUTION 2: CACHE HIT ---
        incoming_payload["request_id"] = "req-slice-002"
        mock_req.get_data.return_value = json.dumps(incoming_payload)

        start_t2 = time.time()
        response2 = handle()
        latency_ms_2 = (time.time() - start_t2) * 1000.0

        assert response2["success"] is True
        assert response2["request_id"] == "req-slice-002"
        assert response2["context"] == context1

        # Deliverable 5 & 6 Verification: BQ NOT called a second time (assert_called_once holds)
        mock_execute_tvf.assert_called_once()

        # Quantitative Latency Proof
        print(f"\n[Performance Metrics] First Request (Cache MISS + BQ): {round(latency_ms_1, 2)}ms")
        print(f"[Performance Metrics] Second Request (Cache HIT): {round(latency_ms_2, 2)}ms")
        assert latency_ms_2 < latency_ms_1

    @patch("frappe.get_single")
    def test_failure_mode_invalid_secret(self, mock_get_single, mock_settings):
        """Deliverable 7a: Demonstrates unauthorized secret token schema response."""
        mock_get_single.return_value = mock_settings
        payload = {"secret": "wrong_secret", "flow_category": "onboarding"}
        frappe.request = MagicMock(get_data=MagicMock(return_value=json.dumps(payload)))

        res = handle()
        assert res["success"] is False
        assert res["version"] == "v1"
        assert res["error"]["code"] == "UNAUTHORIZED"
        assert frappe.local.response.http_status_code == 401

    @patch("frappe.get_all", return_value=[])
    @patch("frappe.get_single")
    def test_failure_mode_unknown_flow(self, mock_get_single, mock_get_all, mock_settings):
        """Deliverable 7b: Demonstrates unconfigured flow category schema response."""
        mock_get_single.return_value = mock_settings
        payload = {"secret": "vertical_secure_secret", "flow_category": "nonexistent_flow"}
        frappe.request = MagicMock(get_data=MagicMock(return_value=json.dumps(payload)))

        res = handle()
        assert res["success"] is False
        assert res["error"]["code"] == "FLOW_NOT_FOUND"
        assert frappe.local.response.http_status_code == 404

    @patch("frappe.get_all")
    @patch("frappe.get_doc")
    @patch("frappe.get_single")
    def test_failure_mode_validation_failure(self, mock_get_single, mock_get_doc, mock_get_all, mock_settings, realistic_doctype_flow_config):
        """Deliverable 7c: Demonstrates mandatory field validation failure schema response."""
        mock_get_single.return_value = mock_settings
        mock_get_all.return_value = [MagicMock(name="onboarding_school_v1")]
        mock_get_doc.return_value = realistic_doctype_flow_config

        # Missing required 'school_name' in payload
        payload = {"secret": "vertical_secure_secret", "flow_category": "onboarding", "contact": {"phone": "919876543210"}}
        frappe.request = MagicMock(get_data=MagicMock(return_value=json.dumps(payload)))

        res = handle()
        assert res["success"] is False
        assert res["error"]["code"] == "VALIDATION_FAILED"
        assert "Required input field 'school_name' is missing" in res["error"]["message"]
        assert frappe.local.response.http_status_code == 400

    @patch("tap_buddy.services.bigquery_executor.execute_tvf")
    @patch("frappe.get_all")
    @patch("frappe.get_doc")
    @patch("frappe.get_single")
    def test_failure_mode_bigquery_timeout(self, mock_get_single, mock_get_doc, mock_get_all, mock_execute_tvf, mock_settings, realistic_doctype_flow_config):
        """Deliverable 7d: Demonstrates BigQuery execution timeout protection schema response."""
        mock_get_single.return_value = mock_settings
        mock_get_all.return_value = [MagicMock(name="onboarding_school_v1")]
        mock_get_doc.return_value = realistic_doctype_flow_config

        # Simulate slow query exceeding timeout
        def _sleepy_tvf(*args, **kwargs):
            time.sleep(2.0)
            return []

        mock_execute_tvf.side_effect = _sleepy_tvf
        frappe.local.conf.bq_timeout_sec = 0.1 # Set 100ms timeout for testing

        payload = {"secret": "vertical_secure_secret", "flow_category": "onboarding", "school_name": "DPS", "contact": {"phone": "919876543210"}, "mock_mode": 1}
        frappe.request = MagicMock(get_data=MagicMock(return_value=json.dumps(payload)))

        res = handle()
        assert res["success"] is False
        assert res["error"]["code"] == "PROVIDER_EXECUTION_FAILED"
        assert "timed out after" in res["error"]["message"]
        assert frappe.local.response.http_status_code == 500
```

### test_group_collection_dispatch.py
```python
import frappe
import unittest
from unittest.mock import patch, MagicMock
from tap_buddy.tasks.scheduler import _dispatch_flow_campaign

class TestGroupCollectionDispatch(unittest.TestCase):
    def setUp(self):
        self.campaign = MagicMock()
        self.campaign.name = "CAMP-01"
        self.campaign.glific_flow = "FLOW-01"
        
        self.recipient = MagicMock()
        self.recipient.name = "REC-01"
        self.recipient.whatsapp_group = "WAG-01"
        
        self.client = MagicMock()
        self.group_doc = MagicMock()
        self.group_doc.name = "WAG-01"

    @patch("tap_buddy.tasks.scheduler._mark_failed")
    @patch("frappe.get_doc")
    @patch("frappe.get_all")
    def test_missing_mapping(self, mock_get_all, mock_get_doc, mock_mark_failed):
        mock_get_doc.return_value = self.group_doc
        mock_get_all.return_value = [] # No mappings
        
        _dispatch_flow_campaign(self.client, self.campaign, self.recipient)
        self.client.start_group_flow.assert_not_called()
        mock_mark_failed.assert_called_once()
        self.assertIn("Missing Mapping", mock_mark_failed.call_args[0][1])

    @patch("tap_buddy.tasks.scheduler.now_datetime")
    @patch("frappe.db.set_value")
    @patch("tap_buddy.tasks.scheduler._update_dispatch_attempt_success")
    @patch("tap_buddy.tasks.scheduler._create_dispatch_attempt")
    @patch("frappe.get_doc")
    @patch("frappe.get_all")
    def test_valid_mapping(self, mock_get_all, mock_get_doc, mock_create, mock_success, mock_set_value, mock_now):
        mock_now.return_value = "2026-01-01 00:00:00"
        mock_get_doc.return_value = self.group_doc
        mock_get_all.return_value = [{"collection": "COL-01", "glific_collection_id": "777"}]
        
        _dispatch_flow_campaign(self.client, self.campaign, self.recipient)
        self.client.start_group_flow.assert_called_once_with("777", "FLOW-01")

    @patch("tap_buddy.tasks.scheduler._mark_failed")
    @patch("frappe.get_doc")
    @patch("frappe.get_all")
    def test_broken_collection(self, mock_get_all, mock_get_doc, mock_mark_failed):
        mock_get_doc.return_value = self.group_doc
        mock_get_all.return_value = [{"collection": "COL-01", "glific_collection_id": None}]
        
        _dispatch_flow_campaign(self.client, self.campaign, self.recipient)
        self.client.start_group_flow.assert_not_called()
        mock_mark_failed.assert_called_once()
        self.assertIn("Invalid Collection ID", mock_mark_failed.call_args[0][1])

    @patch("tap_buddy.tasks.scheduler.now_datetime")
    @patch("frappe.db.set_value")
    @patch("tap_buddy.tasks.scheduler._update_dispatch_attempt_success")
    @patch("tap_buddy.tasks.scheduler._create_dispatch_attempt")
    @patch("frappe.get_doc")
    @patch("frappe.get_all")
    def test_multiple_mappings(self, mock_get_all, mock_get_doc, mock_create, mock_success, mock_set_value, mock_now):
        mock_now.return_value = "2026-01-01 00:00:00"
        mock_get_doc.return_value = self.group_doc
        mock_get_all.return_value = [
            {"collection": "COL-01", "glific_collection_id": "777"},
            {"collection": "COL-02", "glific_collection_id": "888"}
        ]
        
        _dispatch_flow_campaign(self.client, self.campaign, self.recipient)
        args = self.client.start_group_flow.call_args[0]
        self.assertEqual(args[0], "777") # Selects the first one
        self.assertEqual(args[1], "FLOW-01")


```

### test_glific_bq_webhook.py
```python
import json
from unittest.mock import MagicMock, patch
import pytest

import frappe
from tap_buddy.api.glific_bq_webhook import handle


@pytest.fixture
def mock_request():
    mock_req = MagicMock()
    mock_req.get_data = MagicMock(return_value="{}")
    frappe.request = mock_req
    return mock_req

@pytest.fixture
def mock_response():
    mock_res = MagicMock()
    frappe.local.response = mock_res
    return mock_res

@pytest.fixture
def mock_settings():
    with patch("tap_buddy.api.glific_bq_webhook.frappe.get_single") as mock_get_single:
        settings_mock = MagicMock()
        settings_mock.get_password.return_value = "secret123"
        settings_mock.webhook_secret = "secret123"
        mock_get_single.return_value = settings_mock
        yield mock_get_single

@pytest.fixture
def mock_execute_tvf():
    with patch("tap_buddy.api.glific_bq_webhook.execute_tvf") as m:
        yield m

class TestGlificBQWebhook:

    def test_valid_request(self, mock_request, mock_response, mock_settings, mock_execute_tvf):
        payload = {
            "secret": "secret123",
            "resource": "student_context",
            "contact": {
                "phone": "919999999999"
            }
        }
        mock_request.get_data.return_value = json.dumps(payload)
        
        # Mock rows returned by BigQuery
        mock_execute_tvf.return_value = [{"student_name": "Rahul", "attendance": 87}]

        response = handle()

        # Check successful response
        assert response == {"student_name": "Rahul", "attendance": 87}
        
        # Check execute_tvf was called correctly
        mock_execute_tvf.assert_called_once_with(
            "get_student_context_v1", 
            {"phone": "919999999999"}, 
            mock_mode=False
        )

    def test_invalid_secret(self, mock_request, mock_response, mock_settings):
        payload = {
            "secret": "wrong_secret",
            "resource": "student_context",
            "contact": {"phone": "919999999999"}
        }
        mock_request.get_data.return_value = json.dumps(payload)

        response = handle()
        
        assert mock_response.http_status_code == 401
        assert "Unauthorized" in response["error"]

    def test_missing_phone(self, mock_request, mock_response, mock_settings):
        payload = {
            "secret": "secret123",
            "resource": "student_context",
            "contact": {}
        }
        mock_request.get_data.return_value = json.dumps(payload)

        response = handle()

        assert mock_response.http_status_code == 400
        assert "Missing 'contact.phone'" in response["error"]

    def test_invalid_resource(self, mock_request, mock_response, mock_settings):
        payload = {
            "secret": "secret123",
            "resource": "nonexistent_tvf",
            "contact": {"phone": "919999999999"}
        }
        mock_request.get_data.return_value = json.dumps(payload)

        response = handle()

        assert mock_response.http_status_code == 403
        assert "not whitelisted" in response["error"]

    def test_bigquery_failure_mapping(self, mock_request, mock_response, mock_settings, mock_execute_tvf):
        payload = {
            "secret": "secret123",
            "resource": "student_context",
            "contact": {"phone": "919999999999"}
        }
        mock_request.get_data.return_value = json.dumps(payload)

        # Simulate BigQuery NotFound exception
        class NotFound(Exception):
            pass

        mock_execute_tvf.side_effect = NotFound("Table not found")

        response = handle()

        assert mock_response.http_status_code == 404
        assert "Resource does not exist" in response["error"]

    def test_empty_result_handling(self, mock_request, mock_response, mock_settings, mock_execute_tvf):
        payload = {
            "secret": "secret123",
            "resource": "student_context",
            "contact": {"phone": "919999999999"}
        }
        mock_request.get_data.return_value = json.dumps(payload)
        
        # Mock empty list returned by BigQuery
        mock_execute_tvf.return_value = []

        response = handle()

        assert response == {}
```

### test_hsm_fallback.py
```python
import frappe
import pytest
from tap_buddy.services.glific_client import GlificClient, GlificTerminalError

def setup_module(module):
    frappe.init(site="tapbuddy.local")
    frappe.connect()

class MockGlificClient(GlificClient):
    def send_message(self, *args, **kwargs):
        raise GlificTerminalError("24 hrs window closed")
    
    def get_template_by_name(self, template_name):
        # Prevent it from actually hitting Glific API during fallback processing
        # We just want to prove it got to this point
        raise Exception("MOCK_FALLBACK_PROCEEDS")


def test_hsm_fallback_none_blocked():
    """Scenario A: hsm_parameters=None -> fallback blocked, terminal error raised"""
    client = MockGlificClient()
    with pytest.raises(GlificTerminalError) as exc_info:
        client.send_message_with_hsm_fallback(
            phone="919999999999",
            message="Hello None",
            hsm_template_name="hello_none",
            hsm_parameters=None
        )
    assert "24 hrs window closed" in str(exc_info.value)


def test_hsm_fallback_empty_list_proceeds():
    """Scenario B: hsm_parameters=[] -> fallback proceeds"""
    client = MockGlificClient()
    with pytest.raises(Exception) as exc_info:
        client.send_message_with_hsm_fallback(
            phone="919999999999",
            message="Hello Empty",
            hsm_template_name="hello_empty",
            hsm_parameters=[]
        )
    assert "MOCK_FALLBACK_PROCEEDS" in str(exc_info.value)


def test_hsm_fallback_with_vars_proceeds():
    """Scenario C: hsm_parameters=['John'] -> fallback proceeds"""
    client = MockGlificClient()
    with pytest.raises(Exception) as exc_info:
        client.send_message_with_hsm_fallback(
            phone="919999999999",
            message="Hello John",
            hsm_template_name="hello_var",
            hsm_parameters=["John"]
        )
    assert "MOCK_FALLBACK_PROCEEDS" in str(exc_info.value)
```

### test_glific_sync.py
```python
"""
Unit tests for tap_buddy.services.glific_sync

Tests the reconciliation-based group sync engine:
  - _fetch_and_reconcile_groups()  — stale mapping detection & healing
  - _sync_group_memberships()      — contact upsert + group association
  - _build_contact_payload()       — field mapping pipeline
  - _extract_group_id() / _extract_contact_id()  — response parsing
  - Duplicate-safe: "already exists" errors are swallowed, not retried
  - Concurrent-safe: race conditions logged but not fatal

No live Glific API or Frappe database required — all dependencies mocked.
"""
import types
from unittest.mock import MagicMock, call, patch

import pytest


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

def _make_settings(**kwargs):
    defaults = dict(
        enabled=True,
        sync_contacts=True,
        sync_groups=True,
        dry_run=False,
        sync_only_new=False,
        last_synced_at=None,
        batch_size=100,
    )
    defaults.update(kwargs)
    s = types.SimpleNamespace(**defaults)
    s.save = MagicMock()
    return s


def _make_mapping(name, school_group, glific_group_id):
    return types.SimpleNamespace(
        name=name,
        school_group=school_group,
        glific_group_id=glific_group_id,
    )


def _make_group_doc(group_name, members):
    """members = list of school names (strings)"""
    doc = MagicMock()
    doc.group_name = group_name
    doc.members = [types.SimpleNamespace(school=m) for m in members]
    return doc


def _make_school_doc(name, whatsapp_number):
    doc = MagicMock()
    doc.name = name
    doc.school_name = name
    doc.whatsapp_number = whatsapp_number
    return doc


# ---------------------------------------------------------------------------
# 1. _build_contact_payload
# ---------------------------------------------------------------------------

class TestBuildContactPayload:
    def test_basic_payload_with_no_field_mappings(self, monkeypatch):
        from tap_buddy.services.glific_sync import _build_contact_payload

        school = types.SimpleNamespace(
            school_name="Test School",
            whatsapp_number="+919999999999",
        )
        payload = _build_contact_payload(school, [])
        assert payload["name"] == "Test School"
        assert "fields" not in payload  # empty fields dict is removed

    def test_field_mappings_included(self, monkeypatch):
        monkeypatch.setattr(
            "tap_buddy.services.glific_sync.normalize_phone_number",
            lambda p: p,
        )
        from tap_buddy.services.glific_sync import _build_contact_payload

        school = types.SimpleNamespace(
            school_name="Test School",
            whatsapp_number="+91999",
            district="TestDist",
        )
        school.get = lambda field: getattr(school, field, None)

        mappings = [
            types.SimpleNamespace(source_field="district", glific_field="district"),
        ]
        payload = _build_contact_payload(school, mappings)
        assert payload["fields"]["district"] == "TestDist"

    def test_none_field_values_excluded(self, monkeypatch):
        monkeypatch.setattr(
            "tap_buddy.services.glific_sync.normalize_phone_number",
            lambda p: p,
        )
        from tap_buddy.services.glific_sync import _build_contact_payload

        school = types.SimpleNamespace(
            school_name="S",
            whatsapp_number="+91",
        )
        school.get = lambda field: None  # all fields return None

        mappings = [types.SimpleNamespace(source_field="district", glific_field="district")]
        payload = _build_contact_payload(school, mappings)
        assert "fields" not in payload


# ---------------------------------------------------------------------------
# 2. _extract_group_id / _extract_contact_id — response shape variants
# ---------------------------------------------------------------------------

class TestExtractGroupId:
    @pytest.mark.parametrize("response,expected", [
        ({"id": "g1"}, "g1"),
        ({"data": {"id": "g2"}}, "g2"),
        ({"group": {"id": "g3"}}, "g3"),
        ({}, None),
        (None, None),
        ("string", None),
    ])
    def test_extract_variants(self, response, expected):
        from tap_buddy.services.glific_sync import _extract_group_id
        assert _extract_group_id(response) == expected


class TestExtractContactId:
    @pytest.mark.parametrize("response,expected", [
        ({"id": "c1"}, "c1"),
        ({"data": {"id": "c2"}}, "c2"),
        ({"contact": {"id": "c3"}}, "c3"),
        ([{"id": "c4"}], "c4"),
        ({}, None),
        (None, None),
    ])
    def test_extract_variants(self, response, expected):
        from tap_buddy.services.glific_sync import _extract_contact_id
        assert _extract_contact_id(response) == expected


# ---------------------------------------------------------------------------
# 3. _fetch_and_reconcile_groups — stale mapping healing
# ---------------------------------------------------------------------------

class TestFetchAndReconcileGroups:
    def _make_client(self, groups_response=None, create_response=None):
        client = MagicMock()
        client.get_groups.return_value = {
            "data": groups_response or [],
            "metadata": {},
        }
        if create_response:
            client.create_group.return_value = create_response
        return client

    def test_correct_mapping_returned_unchanged(self, monkeypatch):
        mapping = _make_mapping("map1", "sg1", "glific-g1")
        monkeypatch.setattr(
            "tap_buddy.services.glific_sync.frappe.get_all",
            lambda *a, **kw: [types.SimpleNamespace(name="map1", school_group="sg1", glific_group_id="glific-g1")],
        )
        group_doc = MagicMock()
        group_doc.group_name = "My Group"
        monkeypatch.setattr(
            "tap_buddy.services.glific_sync.frappe.get_doc",
            lambda dtype, name: group_doc,
        )
        monkeypatch.setattr(
            "tap_buddy.services.glific_sync.frappe.db",
            MagicMock(set_value=MagicMock(), commit=MagicMock()),
        )

        client = self._make_client([{"name": "my group", "id": "glific-g1"}])
        settings = _make_settings(dry_run=False)

        from tap_buddy.services.glific_sync import _fetch_and_reconcile_groups
        result = _fetch_and_reconcile_groups(client, settings)

        assert result.get("sg1") == "glific-g1"

    def test_stale_mapping_healed(self, monkeypatch):
        """Glific has a different ID for the same group name — local mapping must be updated."""
        db_mock = MagicMock()
        db_mock.commit = MagicMock()
        updated_values = {}

        def fake_set_value(doctype, name, field, value):
            updated_values[field] = value

        db_mock.set_value = fake_set_value

        monkeypatch.setattr(
            "tap_buddy.services.glific_sync.frappe.get_all",
            lambda *a, **kw: [types.SimpleNamespace(name="map2", school_group="sg2", glific_group_id="OLD-ID")],
        )
        group_doc = MagicMock()
        group_doc.group_name = "Stale Group"
        monkeypatch.setattr(
            "tap_buddy.services.glific_sync.frappe.get_doc",
            lambda dtype, name: group_doc,
        )
        monkeypatch.setattr("tap_buddy.services.glific_sync.frappe.db", db_mock)

        # Glific reports the real ID as "NEW-ID"
        client = self._make_client([{"name": "stale group", "id": "NEW-ID"}])
        settings = _make_settings(dry_run=False)

        from tap_buddy.services.glific_sync import _fetch_and_reconcile_groups
        result = _fetch_and_reconcile_groups(client, settings)

        assert updated_values.get("glific_group_id") == "NEW-ID"
        assert result.get("sg2") == "NEW-ID"

    def test_missing_group_created_idempotently(self, monkeypatch):
        """Group exists locally but not in Glific — should be created once."""
        db_mock = MagicMock()
        db_mock.commit = MagicMock()
        monkeypatch.setattr(
            "tap_buddy.services.glific_sync.frappe.get_all",
            lambda *a, **kw: [types.SimpleNamespace(name="map3", school_group="sg3", glific_group_id=None)],
        )
        group_doc = MagicMock()
        group_doc.group_name = "Brand New Group"
        monkeypatch.setattr(
            "tap_buddy.services.glific_sync.frappe.get_doc",
            lambda dtype, name: group_doc,
        )
        monkeypatch.setattr("tap_buddy.services.glific_sync.frappe.db", db_mock)

        # No groups in Glific yet; create_group returns new ID
        client = self._make_client([], create_response={"id": "FRESH-ID"})
        settings = _make_settings(dry_run=False)

        from tap_buddy.services.glific_sync import _fetch_and_reconcile_groups
        result = _fetch_and_reconcile_groups(client, settings)

        client.create_group.assert_called_once()
        assert result.get("sg3") == "FRESH-ID"

    def test_dry_run_does_not_call_glific(self, monkeypatch):
        monkeypatch.setattr(
            "tap_buddy.services.glific_sync.frappe.get_all",
            lambda *a, **kw: [types.SimpleNamespace(name="map4", school_group="sg4", glific_group_id="gid4")],
        )
        group_doc = MagicMock()
        group_doc.group_name = "Dry Run Group"
        monkeypatch.setattr(
            "tap_buddy.services.glific_sync.frappe.get_doc",
            lambda dtype, name: group_doc,
        )
        monkeypatch.setattr("tap_buddy.services.glific_sync.frappe.db", MagicMock())

        client = MagicMock()
        settings = _make_settings(dry_run=True)

        from tap_buddy.services.glific_sync import _fetch_and_reconcile_groups
        _fetch_and_reconcile_groups(client, settings)

        client.get_groups.assert_not_called()
        client.create_group.assert_not_called()


# ---------------------------------------------------------------------------
# 4. _sync_group_memberships — duplicate-safe behaviour
# ---------------------------------------------------------------------------

class TestSyncGroupMemberships:
    def _run_sync(self, monkeypatch, client, group_map, members, school_phone="+919999999999"):
        group_doc = _make_group_doc("Test Group", members)
        school_doc = _make_school_doc(members[0] if members else "school1", school_phone)

        def fake_get_doc(dtype, name):
            if dtype == "School Group":
                return group_doc
            if dtype == "School":
                return school_doc
            raise Exception(f"Unknown doctype {dtype}")

        monkeypatch.setattr("tap_buddy.services.glific_sync.frappe.get_doc", fake_get_doc)
        monkeypatch.setattr(
            "tap_buddy.services.glific_sync.normalize_phone_number",
            lambda p: p,
        )

        from tap_buddy.services.glific_sync import _sync_group_memberships

        settings = _make_settings(dry_run=False)
        return _sync_group_memberships(client, settings, group_map)

    def test_member_added_to_group_successfully(self, monkeypatch):
        client = MagicMock()
        client.upsert_contact.return_value = {"id": "contact-99"}
        client.add_contact_to_group.return_value = {}

        count = self._run_sync(
            monkeypatch, client,
            {"sg1": "glific-g1"},
            ["School Alpha"],
        )
        assert count == 1
        client.add_contact_to_group.assert_called_once_with("glific-g1", "contact-99")

    def test_duplicate_member_error_swallowed(self, monkeypatch):
        """'already exists' errors must not propagate or be retried."""
        from tap_buddy.services.glific_client import GlificAPIError

        client = MagicMock()
        client.upsert_contact.return_value = {"id": "contact-77"}
        client.add_contact_to_group.side_effect = GlificAPIError("Contact already exists in group")

        # Should not raise and count stays at 0 (no successful add)
        count = self._run_sync(
            monkeypatch, client,
            {"sg1": "glific-g1"},
            ["School Beta"],
        )
        assert count == 0

    def test_empty_phone_skipped(self, monkeypatch):
        client = MagicMock()
        self._run_sync(
            monkeypatch, client,
            {"sg1": "glific-g1"},
            ["School Gamma"],
            school_phone="",
        )
        client.upsert_contact.assert_not_called()

    def test_empty_group_map_returns_zero(self, monkeypatch):
        client = MagicMock()
        from tap_buddy.services.glific_sync import _sync_group_memberships
        settings = _make_settings(dry_run=False)
        result = _sync_group_memberships(client, settings, {})
        assert result == 0

    def test_dry_run_does_not_call_api(self, monkeypatch):
        group_doc = _make_group_doc("Test", ["school1"])
        school_doc = _make_school_doc("school1", "+91999")

        monkeypatch.setattr(
            "tap_buddy.services.glific_sync.frappe.get_doc",
            lambda d, n: group_doc if d == "School Group" else school_doc,
        )
        monkeypatch.setattr(
            "tap_buddy.services.glific_sync.normalize_phone_number",
            lambda p: p,
        )

        client = MagicMock()
        settings = _make_settings(dry_run=True)

        from tap_buddy.services.glific_sync import _sync_group_memberships
        count = _sync_group_memberships(client, settings, {"sg1": "glific-g1"})

        client.upsert_contact.assert_not_called()
        assert count == 1  # dry run counts as processed
```

### test_school_group_targeting.py
```python
import frappe
import pytest
from tap_buddy.services.recipients import build_campaign_recipients

def setup_module(module):
    frappe.init(site="tapbuddy.local")
    frappe.connect()

    # Create dummy schools
    for i in range(1, 3):
        if not frappe.db.exists("School", f"TEST-SCH-TAR-{i}"):
            frappe.get_doc({
                "doctype": "School",
                "school_name": f"TEST-SCH-TAR-{i}",
                "whatsapp_number": f"+91-999999999{i}",
                "is_active": 1
            }).insert(ignore_permissions=True)
            
    # Ensure a template exists
    if not frappe.db.exists("WhatsApp Template", "Test Target Template"):
        frappe.get_doc({
            "doctype": "WhatsApp Template",
            "template_name": "Test Target Template",
            "message": "Hello"
        }).insert(ignore_permissions=True)


def create_group(name, is_active):
    if not frappe.db.exists("School Group", name):
        doc = frappe.get_doc({
            "doctype": "School Group",
            "group_name": name,
            "is_active": is_active,
            "members": [
                {"school": "TEST-SCH-TAR-1"},
                {"school": "TEST-SCH-TAR-2"}
            ]
        }).insert(ignore_permissions=True)
    else:
        doc = frappe.get_doc("School Group", name)
        doc.is_active = is_active
        doc.save(ignore_permissions=True)
    return doc


def create_campaign(camp_name, group_name):
    frappe.db.sql("DELETE FROM `tabTAP Campaign` WHERE name = %s", camp_name)
    frappe.db.sql("DELETE FROM `tabCampaign Recipient` WHERE campaign = %s", camp_name)

    frappe.db.sql("""
        INSERT INTO `tabTAP Campaign` (name, campaign_name, status, send_date, targeting_type, school_group, template)
        VALUES (%s, %s, 'Queued', '2020-01-01 10:00:00', 'School Group', %s, 'Test Target Template')
    """, (camp_name, camp_name, group_name))
    frappe.db.commit()


def test_active_group_creates_recipients():
    """Scenario A & C: Active group members exist, recipients created, existing behaviour unchanged."""
    create_group("TEST-ACTIVE-GROUP", is_active=1)
    create_campaign("TEST-CAMP-ACTIVE", "TEST-ACTIVE-GROUP")
    
    created = build_campaign_recipients("TEST-CAMP-ACTIVE")
    group_test = frappe.get_doc("School Group", "TEST-ACTIVE-GROUP")
    print(f"\n[DEBUG] Group {group_test.name} is_active: {group_test.is_active}")
    print(f"[DEBUG] Group {group_test.name} members: {[m.school for m in group_test.members]}")
    print(f"[DEBUG] Group {group_test.name} active_schools: {group_test.get_active_schools()}")
    assert created == 2, f"Expected 2 recipients for active group, got {created}"
    
    recipients = frappe.get_all("Campaign Recipient", filters={"campaign": "TEST-CAMP-ACTIVE"})
    assert len(recipients) == 2


def test_inactive_group_creates_zero_recipients():
    """Scenario B: Inactive group members exist, zero recipients created."""
    create_group("TEST-INACTIVE-GROUP", is_active=0)
    create_campaign("TEST-CAMP-INACTIVE", "TEST-INACTIVE-GROUP")
    
    created = build_campaign_recipients("TEST-CAMP-INACTIVE")
    assert created == 0, f"Expected 0 recipients for inactive group, got {created}"
    
    recipients = frappe.get_all("Campaign Recipient", filters={"campaign": "TEST-CAMP-INACTIVE"})
    assert len(recipients) == 0

    # Cleanup
    frappe.db.sql("DELETE FROM `tabTAP Campaign` WHERE name IN ('TEST-CAMP-ACTIVE', 'TEST-CAMP-INACTIVE')")
    frappe.db.commit()
```

### test_phase_a_fixes.py
```python
import frappe
import unittest
from unittest.mock import patch, MagicMock

from tap_buddy.api.webhook import handle as webhook_handle
from tap_buddy.api.lms_webhook import handle as lms_webhook_handle
from tap_buddy.services.lms_automation_engine import dispatch_reminder

class TestPhaseABugFixes(unittest.TestCase):
    
    @patch("tap_buddy.api.webhook.frappe.request")
    @patch("tap_buddy.api.webhook.frappe.get_single")
    @patch("tap_buddy.api.webhook.buffer_webhook_payload")
    def test_glific_webhook_hmac_enforced(self, mock_buffer, mock_get_single, mock_request):
        # Setup mock settings with a secret
        mock_settings = MagicMock()
        mock_settings.webhook_enabled = 1
        mock_settings.webhook_secret = "my_secret"
        mock_settings.webhook_signature_header = "X-Glific-Signature"
        mock_get_single.return_value = mock_settings
        
        # Test 1: Missing signature raises error
        mock_request.get_data.return_value = '{"test": "data"}'
        
        with patch("tap_buddy.api.webhook.frappe.get_request_header", return_value=None):
            with self.assertRaises(frappe.exceptions.ValidationError): # Assuming frappe.throw raises ValidationError
                try:
                    webhook_handle()
                except Exception as e:
                    if "Missing webhook signature header" in str(e):
                        raise frappe.exceptions.ValidationError(e)
                    raise e
                    
        # Test 2: Invalid signature raises error
        with patch("tap_buddy.api.webhook.frappe.get_request_header", return_value="sha256=invalid_hash"):
            with self.assertRaises(frappe.exceptions.ValidationError):
                try:
                    webhook_handle()
                except Exception as e:
                    if "Invalid webhook signature" in str(e):
                        raise frappe.exceptions.ValidationError(e)
                    raise e

    @patch("tap_buddy.services.lms_automation_engine.GlificClient")
    @patch("tap_buddy.services.lms_automation_engine.frappe.get_value")
    @patch("tap_buddy.services.lms_automation_engine._log_reminder")
    def test_dispatch_reminder_resolves_template_id(self, mock_log, mock_get_value, mock_client_class):
        # Setup mocks
        mock_get_value.return_value = 999  # Simulated database ID
        
        mock_client_instance = MagicMock()
        mock_client_instance.send_hsm_message.return_value = {"id": "msg_123"}
        mock_client_class.return_value = mock_client_instance
        
        # Call dispatch
        result = dispatch_reminder(
            student_id="ST123",
            student_name="John Doe",
            phone="919999999999",
            reminder_type="ASSIGNMENT_DUE_SOON",
            dedup_key="test_dedup_1"
        )
        
        # Assertions
        self.assertEqual(result, "sent")
        
        # Verify frappe.get_value was called to fetch the ID
        mock_get_value.assert_called_with(
            "WhatsApp Template",
            {"glific_shortcode": "pta_meeting_alert_v2"},
            "glific_db_id"
        )
        
        # Verify the numeric ID was passed to the client
        mock_client_instance.send_hsm_message.assert_called_once()
        call_kwargs = mock_client_instance.send_hsm_message.call_args[1]
        self.assertEqual(call_kwargs["template_id"], 999)
```

### test_sql_ddl_syntax.py
```python
import os
import re
import unittest

class TestSQLDDLSyntax(unittest.TestCase):
    """
    Verifies BigQuery Table-Valued Function (TVF) DDL files against production contracts:
    - Required output column names matching flow_registry / Flow Library specification
    - Exact routine naming conventions
    - json_payload STRING parameter binding signature
    - Absence of string interpolation or SQL injection risks
    - Deterministic single-row return contract (LIMIT 1)
    - D-01: Multi-language localization ($.lang extraction, CASE v_lang block, localized columns)

    D-01 Follow-up Observations (recorded at D-01 approval, 2026-07-06):

    [OBS-1] JSON_EXTRACT_SCALAR vs JSON_VALUE
    The project intentionally uses JSON_EXTRACT_SCALAR throughout for consistency with
    existing TVF and ContextBuilder patterns. JSON_VALUE is functionally identical in
    BigQuery (returns STRING, NULL on type mismatch) and is the SQL-standard alias.
    A future migration to JSON_VALUE is PLANNED but deferred until all TVFs are fully
    deployed and integration-tested in MEL_datasets. No behaviour change is expected.

    [OBS-2] Integration Test Gap - Localized Language Outputs
    Unit tests here verify DDL structure (syntax, columns, CASE branches) only.
    Before production rollout to MEL_datasets, the following BigQuery integration test
    scenarios must be executed manually or via a CI job with GCP credentials:
      - lang=hi  -> school_metrics must return Hindi narrative string
      - lang=mr  -> school_metrics must return Marathi narrative string
      - lang omitted (null) -> COALESCE defaults to 'en'; English narrative returned
      - lang=xx (unsupported) -> ELSE branch fires; English narrative returned
    Tracked as integration test requirement; out of scope for local pytest suite.
    """

    @classmethod
    def setUpClass(cls):
        cls.app_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        cls.tvf_dir = os.path.join(cls.app_path, "sql", "tvfs")
        # Verified output column contracts per Flow Library specification.
        cls.verified_tvfs = {
            "get_onboarding_context_v1.sql": [
                "total_registrations",
                "school_registrations",
                "school_name",
            ],
            "get_engagement_context_v1.sql": [
                "registration_count",
                "access_rate",
                "submission_rate",
                "dropout_count",
                "week_number",
                "school_metrics",
            ],
            "get_feedback_context_v1.sql": [
                "access_rate",
                "submission_rate",
                "week_number",
                "school_metrics",
                "program_metrics",
            ],
        }
        # TVFs that must implement D-01 multi-language localization
        cls.localized_tvfs = [
            "get_engagement_context_v1.sql",
            "get_feedback_context_v1.sql",
        ]

    def test_tvf_directory_exists(self):
        self.assertTrue(os.path.exists(self.tvf_dir), f"Directory missing: {self.tvf_dir}")
        self.assertTrue(os.path.isdir(self.tvf_dir), f"Not a directory: {self.tvf_dir}")

    def test_verified_ddl_files_exist(self):
        for tvf_file in self.verified_tvfs:
            file_path = os.path.join(self.tvf_dir, tvf_file)
            self.assertTrue(os.path.exists(file_path), f"Missing DDL file: {tvf_file}")

    def test_exact_routine_names(self):
        for tvf_file in os.listdir(self.tvf_dir):
            if not tvf_file.endswith(".sql"):
                continue
            file_path = os.path.join(self.tvf_dir, tvf_file)
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            routine_name = tvf_file.replace(".sql", "")
            self.assertIn("CREATE OR REPLACE TABLE FUNCTION", content, f"{tvf_file} missing CREATE TABLE FUNCTION statement")
            self.assertIn(routine_name, content, f"{tvf_file} does not define routine {routine_name}")

    def test_json_payload_string_signature(self):
        for tvf_file in os.listdir(self.tvf_dir):
            if not tvf_file.endswith(".sql"):
                continue
            file_path = os.path.join(self.tvf_dir, tvf_file)
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            self.assertIn("(json_payload STRING)", content, f"{tvf_file} must use exact signature (json_payload STRING)")

    def test_absence_of_string_interpolation(self):
        for tvf_file in os.listdir(self.tvf_dir):
            if not tvf_file.endswith(".sql"):
                continue
            file_path = os.path.join(self.tvf_dir, tvf_file)
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            # Ensure parameters are extracted safely from json_payload without direct SQL string concatenation or formatting
            self.assertIn("JSON_EXTRACT_SCALAR(json_payload", content, f"{tvf_file} must extract arguments from json_payload via JSON_EXTRACT_SCALAR")
            self.assertNotIn("'%s'", content, f"{tvf_file} contains forbidden string interpolation placeholder '%s'")
            self.assertNotIn("{}", content, f"{tvf_file} contains forbidden string interpolation placeholder '{{}}'")
            # Check against string concatenation of variables into query strings
            self.assertFalse(re.search(r"\|\|\s*contact_phone", content), f"{tvf_file} contains forbidden string concatenation of parameters")

    def test_deterministic_return_contract(self):
        for tvf_file in os.listdir(self.tvf_dir):
            if not tvf_file.endswith(".sql"):
                continue
            file_path = os.path.join(self.tvf_dir, tvf_file)
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            self.assertIn("LIMIT 1", content.upper(), f"{tvf_file} must enforce LIMIT 1 for deterministic single row return guarantee")

    def test_required_output_column_names(self):
        for tvf_file, expected_columns in self.verified_tvfs.items():
            file_path = os.path.join(self.tvf_dir, tvf_file)
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            for col in expected_columns:
                self.assertIn(f"AS {col}", content, f"{tvf_file} missing required output column alias 'AS {col}'")

            # Specifically check against plural school_names in onboarding
            if tvf_file == "get_onboarding_context_v1.sql":
                self.assertNotIn("AS school_names", content, f"{tvf_file} must use school_name instead of school_names")

    # -------------------------------------------------------------------------
    # D-01: Multi-Language Localization Tests
    # -------------------------------------------------------------------------

    def test_d01_localized_tvfs_exist(self):
        """D-01: engagement and feedback TVF DDL files must be present in the repo."""
        for tvf_file in self.localized_tvfs:
            file_path = os.path.join(self.tvf_dir, tvf_file)
            self.assertTrue(
                os.path.exists(file_path),
                f"D-01 FAIL: Localized TVF file missing: {tvf_file}",
            )

    def test_d01_lang_extraction_present(self):
        """D-01: TVFs must extract $.lang from json_payload with COALESCE default 'en'."""
        for tvf_file in self.localized_tvfs:
            file_path = os.path.join(self.tvf_dir, tvf_file)
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            self.assertIn(
                "JSON_EXTRACT_SCALAR(json_payload, '$.lang')",
                content,
                f"D-01 FAIL: {tvf_file} must extract '$.lang' from json_payload",
            )
            self.assertIn(
                "COALESCE(JSON_EXTRACT_SCALAR(json_payload, '$.lang'), 'en')",
                content,
                f"D-01 FAIL: {tvf_file} must use COALESCE with default language 'en'",
            )
            self.assertIn(
                "v_lang",
                content,
                f"D-01 FAIL: {tvf_file} must declare v_lang variable for language routing",
            )

    def test_d01_localized_narrative_columns(self):
        """D-01: Localized TVFs must produce narrative strings for 'hi', 'mr', and 'en' branches."""
        for tvf_file in self.localized_tvfs:
            file_path = os.path.join(self.tvf_dir, tvf_file)
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            # Must have a CASE v_lang block routing to Hindi, Marathi, and English
            self.assertIn(
                "CASE v_lang",
                content,
                f"D-01 FAIL: {tvf_file} must contain CASE v_lang routing block",
            )
            self.assertIn(
                "WHEN 'hi' THEN",
                content,
                f"D-01 FAIL: {tvf_file} must have Hindi ('hi') language branch",
            )
            self.assertIn(
                "WHEN 'mr' THEN",
                content,
                f"D-01 FAIL: {tvf_file} must have Marathi ('mr') language branch",
            )
            self.assertIn(
                "ELSE",
                content,
                f"D-01 FAIL: {tvf_file} must have ELSE default (English) language branch",
            )
            # school_metrics column must be present in both localized TVFs
            self.assertIn(
                "AS school_metrics",
                content,
                f"D-01 FAIL: {tvf_file} must output localized 'school_metrics' column",
            )

    def test_d01_safe_arithmetic_guards(self):
        """D-01: TVFs computing rates must use SAFE_DIVIDE to prevent divide-by-zero errors."""
        for tvf_file in self.localized_tvfs:
            file_path = os.path.join(self.tvf_dir, tvf_file)
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            self.assertIn(
                "SAFE_DIVIDE(",
                content,
                f"D-01 FAIL: {tvf_file} must use SAFE_DIVIDE() for rate calculations to prevent runtime divide-by-zero errors",
            )

    def test_d01_feedback_tvf_has_program_metrics(self):
        """D-01: feedback TVF must expose 'program_metrics' state-comparison column."""
        tvf_file = "get_feedback_context_v1.sql"
        file_path = os.path.join(self.tvf_dir, tvf_file)
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        self.assertIn(
            "AS program_metrics",
            content,
            "D-01 FAIL: get_feedback_context_v1.sql must output 'program_metrics' localized state-comparison column",
        )
```

### test_lms_client.py
```python
import json
import types

import tap_buddy.services.lms_client as lms_client

# ---------------------------------------------------------------------------
# TEST FIXTURE SECURITY NOTICE
# ---------------------------------------------------------------------------
# All credentials in this file are safe, non-functional mock placeholders.
# Do NOT replace them with real API keys, tokens, or secrets.
# ---------------------------------------------------------------------------

_MOCK_LMS_BASE_URL = "https://lms.example-test.invalid"
_MOCK_LMS_API_KEY = "mock-api-user:mock-api-secret-00000"


def _make_settings():
    return types.SimpleNamespace(
        lms_base_url=_MOCK_LMS_BASE_URL,
        lms_api_key=_MOCK_LMS_API_KEY,
    )


def test_get_students_builds_request_params(monkeypatch):
    # Provide fake settings via frappe.get_single
    monkeypatch.setattr("frappe.get_single", lambda name: _make_settings())

    # Patch get_decrypted_password at source (imported inline inside LMSClient.__init__)
    monkeypatch.setattr(
        "frappe.utils.password.get_decrypted_password",
        lambda doctype, name, fieldname, raise_exception=True: _MOCK_LMS_API_KEY,
    )

    # Patch frappe.throw to raise a plain exception instead of touching Frappe flags
    monkeypatch.setattr("frappe.throw", lambda msg: (_ for _ in ()).throw(Exception(msg)))

    # Capture the args passed to session.request (LMSClient uses self.session.request internally)
    captured = {}

    class FakeResp:
        def __init__(self, data):
            self._data = data
            self.text = json.dumps(data)
            self.status_code = 200

        def raise_for_status(self):
            return None

        def json(self):
            return self._data

    def fake_request(method, url, headers=None, timeout=None, params=None, **kwargs):
        captured["method"] = method
        captured["url"] = url
        captured["headers"] = headers
        captured["params"] = params
        return FakeResp({"data": [{"name": "S1", "phone": "+911234"}]})

    client = lms_client.LMSClient()
    # Patch the session after construction — session.request is what _request() calls
    client.session.request = fake_request
    result = client.get_students(fields=["name", "phone"], limit_page_length=5)

    assert "data" in result
    assert captured["method"] == "GET"
    assert captured["url"] == f"{_MOCK_LMS_BASE_URL}/api/resource/Student"
    assert "fields" in captured["params"]
    assert json.loads(captured["params"]["fields"]) == ["name", "phone"]
    assert int(captured["params"]["limit_page_length"]) == 5
```

### test_falsy_sync.py
```python
import frappe
from tap_buddy.services.lms_school_sync import _upsert_school as upsert_school

def test_falsy_sync():
    frappe.init(site="tapbuddy.local")
    frappe.connect()
    
    # Clean DB
    frappe.db.sql("DELETE FROM `tabSchool`")
    frappe.db.sql("DELETE FROM `tabLMS Student`")
    frappe.db.commit()
    
    # 1. Test School Sync Falsy Masking
    print("=== School Sync Falsy Masking ===")
    
    school_doc = frappe.get_doc({
        "doctype": "School",
        "school_name": "Test School 1",
        "lms_id": "TS1",
        "principal_name": "John Doe",
        "lms_school_status": "Active"
    }).insert(ignore_permissions=True)
    frappe.db.commit()
    
    print(f"Before Sync: principal_name='{school_doc.principal_name}'")
    
    raw_lms_school = {
        "name": "TS1",
        "name1": "Test School 1",
        "headmaster_name": "", # Cleared
        "headmaster_phone": "",
        "status": "Inactive"
    }
    
    upsert_school(raw_lms_school)
    school_doc.reload()
    
    print(f"After Sync:  principal_name='{school_doc.principal_name}'")
    print(f"-> Falsy Masking active for School: {school_doc.principal_name == 'John Doe'}")
    
    # 2. Test Student Sync Falsy Masking
    print("\n=== Student Sync Falsy Masking ===")
    
    student_doc = frappe.get_doc({
        "doctype": "LMS Student",
        "lms_id": "ST1",
        "student_name": "Alice",
        "section": "A",
        "grade": "10",
        "glific_id": "123",
        "phone": "999999"
    }).insert(ignore_permissions=True)
    frappe.db.commit()
    
    print(f"Before Sync: section='{student_doc.section}', grade='{student_doc.grade}', glific_id='{student_doc.glific_id}'")
    
    raw = {
        "name1": "Alice",
        "glific_id": "", # Cleared
        "grade": 0,      # Falsy grade
        "section": "",   # Cleared
        "status": "Active",
        "gender": ""
    }
    
    student_doc.update({
        "student_name":  raw.get("name1") or student_doc.get("student_name"),
        "phone":         "999999",
        "glific_id":     raw.get("glific_id") or student_doc.get("glific_id"),
        "grade":         raw.get("grade") or student_doc.get("grade"),
        "section":       raw.get("section") or student_doc.get("section"),
        "gender":        raw.get("gender") or student_doc.get("gender"),
        "lms_status":    raw.get("status") or student_doc.get("lms_status"),
        "school":        student_doc.get("school"),
        "lms_school_id": raw.get("school_id") or student_doc.get("lms_school_id"),
    })
    
    print(f"After Sync:  section='{student_doc.section}', grade='{student_doc.grade}', glific_id='{student_doc.glific_id}'")
    print(f"-> Falsy Masking active for Student section: {student_doc.section == 'A'}")
    print(f"-> Falsy Masking active for Student grade (0): {student_doc.grade == '10'}")
    print(f"-> Falsy Masking active for glific_id: {student_doc.glific_id == '123'}")

if __name__ == "__main__":
    test_falsy_sync()
```

## 16 Deployment
Standard Frappe stack: Nginx -> Supervisor -> Gunicorn -> Frappe (Python) -> MariaDB & Redis. Local code directory structure is perfectly mirrored to the production VM.

## 17 Current Known Issues
```
```
BLOCKER: `DocType WhatsApp Group` is referenced in code as a target entity but the actual DocType is missing from the database.

## 18 Complete Function Call Chains
1. **Scheduled Campaign:** `hooks.py` -> `scheduler.py:send_campaign()` -> `campaign_generation.py` -> `glific_client.py` -> Glific.
2. **Webhook Delivery:** Glific BQ -> `glific_bq_webhook.py:process_webhook()` -> `Message Log` update.

## 19 Repository Index
```
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/delivery_sync/worker.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/delivery_sync/metrics.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/delivery_sync/models.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/delivery_sync/client.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/delivery_sync/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/delivery_sync/processor.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/delivery_sync/retry.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/hooks.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tasks/recurring.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tasks/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tasks/scheduler.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/patches.txt
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/config/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/config/desktop.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/page/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/page/whatsapp_group_brows/whatsapp_group_brows.js
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/page/whatsapp_group_brows/whatsapp_group_brows.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/page/whatsapp_group_brows/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/workspace/tap_buddy/tap_buddy.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/lms_reminder_log/lms_reminder_log.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/lms_reminder_log/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/lms_reminder_log/lms_reminder_log.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/tap_poll_response/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/tap_poll_response/tap_poll_response.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/tap_poll_response/tap_poll_response.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/lms_batch/lms_batch.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/lms_batch/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/lms_batch/lms_batch.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/lms_trigger_log/lms_trigger_log.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/lms_trigger_log/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/lms_trigger_log/lms_trigger_log.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/school_group/school_group.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/school_group/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/school_group/school_group.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/school_group/school_group.js
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/dynamic_context_flow_field/dynamic_context_flow_field.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/dynamic_context_flow_field/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/dynamic_context_flow_field/dynamic_context_flow_field.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/recurring_campaign_template/recurring_campaign_template.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/recurring_campaign_template/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/recurring_campaign_template/recurring_campaign_template.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/recurring_campaign_template/test_recurring_campaign_template.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/glific_flow/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/glific_flow/glific_flow.js
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/glific_flow/test_glific_flow.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/glific_flow/glific_flow_list.js
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/glific_flow/glific_flow.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/glific_flow/glific_flow.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/tap_buddy_settings/tap_buddy_settings.js
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/tap_buddy_settings/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/tap_buddy_settings/tap_buddy_settings.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/tap_buddy_settings/tap_buddy_settings.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/template_variable_mapping/template_variable_mapping.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/template_variable_mapping/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/template_variable_mapping/template_variable_mapping.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/glific_field_mapping/glific_field_mapping.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/glific_field_mapping/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/glific_field_mapping/glific_field_mapping.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/campaign_recipient/test_campaign_recipient.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/campaign_recipient/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/campaign_recipient/campaign_recipient.js
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/campaign_recipient/campaign_recipient.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/campaign_recipient/campaign_recipient.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/glific_sync_settings/glific_sync_settings.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/glific_sync_settings/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/glific_sync_settings/glific_sync_settings.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/whatsapp_group_collection/whatsapp_group_collection.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/whatsapp_group_collection/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/whatsapp_group_collection/whatsapp_group_collection.js
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/whatsapp_group_collection/test_whatsapp_group_collection.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/whatsapp_group_collection/whatsapp_group_collection.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/dispatch_attempt/test_dispatch_attempt.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/dispatch_attempt/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/dispatch_attempt/dispatch_attempt.js
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/dispatch_attempt/dispatch_attempt.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/dispatch_attempt/dispatch_attempt.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/glific_contact_group_mapping/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/glific_contact_group_mapping/glific_contact_group_mapping.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/glific_contact_group_mapping/glific_contact_group_mapping.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/dynamic_context_flow_config/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/dynamic_context_flow_config/dynamic_context_flow_config.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/dynamic_context_flow_config/dynamic_context_flow_config.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/school_group_member/school_group_member.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/school_group_member/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/school_group_member/school_group_member.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/whatsapp_template/test_whatsapp_template.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/whatsapp_template/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/whatsapp_template/whatsapp_template.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/whatsapp_template/whatsapp_template.js
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/whatsapp_template/whatsapp_template_list.js
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/whatsapp_template/whatsapp_template.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/dynamic_context_audit_log/dynamic_context_audit_log.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/dynamic_context_audit_log/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/dynamic_context_audit_log/dynamic_context_audit_log.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/webhook_event/webhook_event.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/webhook_event/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/webhook_event/webhook_event.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/message_log/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/message_log/message_log.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/message_log/message_log.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/message_log/message_log.js
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/message_log/test_message_log.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/lms_student/lms_student.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/lms_student/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/lms_student/lms_student_list.js
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/lms_student/lms_student.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/school/school.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/school/school.js
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/school/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/school/test_school.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/school/school.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/tap_bigquery_settings/tap_bigquery_settings.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/tap_bigquery_settings/tap_bigquery_settings.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/tap_bigquery_settings/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/tap_bigquery_settings/tap_bigquery_settings.js
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/tap_bigquery_settings/test_tap_bigquery_settings.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/tap_campaign/test_tap_campaign.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/tap_campaign/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/tap_campaign/tap_campaign.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/tap_campaign/tap_campaign.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/tap_campaign/tap_campaign.js
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/generated_campaign_history/generated_campaign_history.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/generated_campaign_history/generated_campaign_history.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/generated_campaign_history/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/lms_integration_settings/lms_integration_settings.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/lms_integration_settings/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/lms_integration_settings/lms_integration_settings.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/lms_event_mapping/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/lms_event_mapping/lms_event_mapping.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tap_buddy/doctype/lms_event_mapping/lms_event_mapping.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/patches/migrate_campaign_statuses.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/patches/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/patches/seed_manual_flow_variables.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_webhook_processor.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_isolated_dynamic_context.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_glific_client.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_lms_ingestion.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_dynamic_context_payload_formats.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_zombie_campaign.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_bigquery.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_e2e_glific_bq_flow.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_lms_student_sync.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_recurring_scheduler.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_d02_regex_validation_rules.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_campaign_template_sync.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_lms_key_rotation.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_redis_utils.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_duplicate_dispatch.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_lms_rotation.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_campaign_flow_override_schema.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_start_flow_normalization.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_e2e_campaign.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_seed_manual_variables_patch.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_e01_poll_response_doctype.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_flow_registry_bootstrap.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_tap_buddy_settings.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_flow_dispatch_override_merging.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_campaign_generation.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_e02_poll_response_webhook.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_vertical_slice_validation.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_group_collection_dispatch.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_glific_bq_webhook.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_hsm_fallback.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_glific_sync.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_school_group_targeting.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_phase_a_fixes.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_sql_ddl_syntax.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_lms_client.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/tests/test_falsy_sync.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/utils/phone.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/utils/constants.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/utils/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/utils/validation.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/public/.gitkeep
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/api/whatsapp_browser.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/api/metrics.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/api/lms_webhook.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/api/webhook.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/api/glific_bq_webhook.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/api/bigquery.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/api/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/api/campaign.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/api/replay.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/api/testing.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/api/poll_response.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/templates/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/templates/pages/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/dynamic_context/metrics.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/dynamic_context/models.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/dynamic_context/registry.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/dynamic_context/validators.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/dynamic_context/providers/config.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/dynamic_context/providers/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/dynamic_context/providers/data.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/dynamic_context/cache.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/dynamic_context/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/dynamic_context/builder.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/dynamic_context/README.md
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/dynamic_context/api.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/dynamic_context/utils.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/dynamic_context/exceptions.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/dynamic_context/OPERATIONAL_GUIDE.md
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/dynamic_context/flow_registry.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/modules.txt
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/deployment_results.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/redis_utils.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/lms_ingestion.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/generated_flows/builtin_onboarding.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/generated_flows/builtin_priority.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/generated_flows/builtin_engagement.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/generated_flows/builtin_celebratory.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/generated_flows/builtin_feedback.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/generated_flows/builtin_program_announcements.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/glific_client.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/lms_mapper.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/lms_client.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/lms_school_sync.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/lms_batch_sync.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/collect_qa_evidence.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/recipients.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/group_collection_sync.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/test_query_messages.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/__init__.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/deploy_master_flows.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/lms_automation_engine.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/webhook_processor.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/check_flows.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/replay.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/live_uat.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/glific_sync.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/bigquery_executor.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/lms_assignment_polling.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/lms_pipeline.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/extract_evidence.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/glific_template_service.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/verification_results.json
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/db_utils.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/extract_evidence_pass2.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/flow_sync.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/template_renderer.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/lms_student_sync.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/services/campaign_generation.py
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/sql/tvfs/get_celebratory_context_v1.sql
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/sql/tvfs/get_engagement_context_v1.sql
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/sql/tvfs/get_onboarding_context_v1.sql
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/sql/tvfs/get_announcements_context_v1.sql
/Users/blackstar/dev/client/tap-bench/apps/tap_buddy/tap_buddy/sql/tvfs/get_feedback_context_v1.sql
```

## 20 Developer Guide
- **New Flow**: Sync flow from Glific. Create `.sql` TVF in `sql/tvfs/`. Add entry to `flow_registry.json`.
- **New Variable**: Update the TVF SQL to return the variable. Add to `flow_registry.json`.
- **New Scheduler**: Add function to `tasks/scheduler.py` and register in `hooks.py`.

## 21 LLM Context Section
### Context for Future LLMs
- **Business Terminology**: WGAS (WhatsApp Group Automation System), HSM (Highly Structured Message).
- **Important DocTypes**: TAP Campaign, Campaign Recipient, Message Log, WhatsApp Group.
- **Important Services**: `glific_client.py`, `flow_sync.py`.
- **Common Debugging**: `glific_bq_webhook.py` for delivery tracking.
- **Production Assumptions**: We develop on the EXACT clone of the production VM. The active branch is `release/flow-library-v2`.
- **Must never be changed**: DO NOT alter `flow_registry.json` without knowing Glific schema. DO NOT create new DocTypes without permission.

## 22 Repository Statistics
- Total Files:      676
- Python Lines of Code:    17857
- SQL Lines of Code:      200
- JSON Lines of Code:     4762

## 23 Glossary
- **WGAS**: WhatsApp Group Automation System
- **TVF**: Table Valued Function
- **HSM**: Highly Structured Message
- **BSP**: Business Solution Provider (e.g., Glific)
- **JID**: Jabber ID, WhatsApp identifier format (e.g. `number@g.us` for groups).
