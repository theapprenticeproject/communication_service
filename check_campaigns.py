import frappe
def run():
    campaigns = frappe.get_all('TAP Campaign', fields=['name', 'glific_flow', 'status', 'creation', 'modified'], order_by='modified desc', limit=5)
    for c in campaigns:
        print(c)
