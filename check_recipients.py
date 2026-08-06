import frappe
def run():
    recipients = frappe.get_all('Campaign Recipient', filters={'campaign': 'TAP-2026-00348-2'}, fields=['name', 'status', 'failure_reason'])
    for r in recipients:
        print(r)
