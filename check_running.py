import frappe

def run():
    doc = frappe.get_doc('TAP Campaign', 'TAP-2026-00348')
    print('Campaign Status:', doc.status)
    print('Campaign Error:', doc.get('failure_reason', 'No error field?'))
    
    recipients = frappe.get_all('Campaign Recipient', filters={'campaign': 'TAP-2026-00348'}, fields=['name', 'status', 'failure_reason'])
    print(f'Found {len(recipients)} recipients')
    for r in recipients:
        print(r)
        
    errors = frappe.get_all('Error Log', filters={'creation': ['>', '2026-07-13 03:50:00']}, fields=['name', 'method', 'error'])
    for e in errors:
        print(f"Error {e.name}: {e.method} -> {e.error[:200]}")
