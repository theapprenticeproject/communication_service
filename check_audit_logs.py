import frappe
frappe.init(site="tapbuddy.local")
frappe.connect()
logs = frappe.get_list("Dynamic Context Audit Log", fields=["name", "creation", "status", "error_message"], order_by="creation desc", limit=5)
for log in logs:
    print(f"{log.name}: {log.creation} - {log.status} - {log.error_message}")
