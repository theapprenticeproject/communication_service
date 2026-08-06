import frappe

def create_and_submit():
    group_name = frappe.db.get_value("WhatsApp Group", {"glific_group_id": "12125"}, "name")
    if not group_name:
        print("Group not found!")
        return
        
    campaign = frappe.new_doc("TAP Campaign")
    campaign.campaign_name = "Test_Awareness_Group_12125_Run4"
    campaign.campaign_type = "Flow"
    campaign.glific_flow = "40764"
    campaign.targeting_type = "WhatsApp Group"
    campaign.target_group = group_name
    campaign.send_date = frappe.utils.today()
    campaign.flow_custom_parameters = '{"pi_name": "Test PI", "pi_phone": "9999999999", "video_link": "https://youtu.be/test", "teacher_playbook_link": "https://example.com/playbook"}'
    
    try:
        campaign.insert(ignore_permissions=True)
        campaign.submit()
        print(f"Successfully submitted TAP Campaign: {campaign.name}")
    except Exception as e:
        print(f"Error submitting campaign: {e}")

