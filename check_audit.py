import frappe
def run():
    logs = frappe.get_all('Dynamic Context Audit Log', fields=['name', 'creation', 'flow_id', 'status', 'error_message'], order_by='creation desc', limit=5)
    for log in logs:
        print(log)
