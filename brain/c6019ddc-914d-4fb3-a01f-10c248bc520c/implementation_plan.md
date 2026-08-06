# Glific Token Refresh Implementation Plan

## Background Findings
Per the instructions, I have investigated the existing repository for any current Glific Token Refresh functionality.

**Findings:**
1. **Existing Logic**: `services/glific_client.py` already contains methods `ensure_valid_token()`, `should_refresh_token()`, and `_perform_token_refresh()`. 
2. **Existing Locking**: `ensure_valid_token()` already correctly uses `acquire_lock("glific_token_refresh")` from `redis_utils.py` to prevent concurrent refreshes across multiple workers.
3. **Existing Logging**: `_perform_token_refresh()` already logs to `Glific Auth Log`.
4. **Existing Retry Logic**: Both `_graphql_request()` and `_request()` in `glific_client.py` contain duplicated boilerplate code for catching HTTP 401 errors and triggering a retry.
5. **Missing Scheduler**: There is currently **no** proactive scheduled job in `tasks/scheduler.py` or `hooks.py` that checks the token expiry and refreshes it before it expires.

## Proposed Changes

### 1. Refactor `glific_client.py` (Centralized Auth Layer)
Currently, `_graphql_request` and `_request` duplicate the 401 retry logic. I will create a single, centralized private method `_execute_request(method, url, **kwargs)` that handles:
- Checking `ensure_valid_token()` before execution.
- Executing the request.
- Catching 401 Unauthorized errors.
- Triggering a refresh (`_perform_token_refresh()`) if a 401 is encountered.
- Retrying exactly ONE time.
- Raising the error if the retry fails.

This ensures all API calls go through a single, DRY authentication barrier.

### 2. Implement Scheduler Safety in `tasks/scheduler.py`
I will add a new function:
```python
def check_and_refresh_glific_token():
    """
    Scheduled job to proactively check if the Glific token is nearing expiry.
    If it is, the client will automatically refresh it using the Redis lock.
    """
    try:
        from tap_buddy.services.glific_client import GlificClient
        client = GlificClient()
        # The constructor initializes tokens, ensure_valid_token() will trigger refresh if needed
        client.ensure_valid_token()
    except Exception as e:
        frappe.log_error(title="Glific Proactive Refresh Failed", message=frappe.get_traceback())
```

### 3. Register Scheduler in `hooks.py`
I will add `tap_buddy.tasks.scheduler.check_and_refresh_glific_token` to the `*/5 * * * *` (every 5 minutes) cron block in `hooks.py`. This guarantees the token is refreshed well before a campaign dispatch attempts to use an expired token.

## User Review Required
Does this refactoring approach and scheduled task frequency (every 5 minutes) align with your expectations?
