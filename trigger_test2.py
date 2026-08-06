import frappe

def create_and_submit():
    # Attempt to fetch or create the target group if it doesn't exist
    if not frappe.db.exists("WhatsApp Group", "12125"):
        frappe.get_doc({
            "doctype": "WhatsApp Group",
            "group_name": "Test Group 12125",
            "glific_group_id": "12125"
        }).insert(ignore_permissions=True)
    
    # Create the campaign
    campaign = frappe.new_doc("TAP Campaign")
    campaign.campaign_name = "Test_Awareness_Group_12125_Run2"
    campaign.campaign_type = "Flow"
    campaign.glific_flow = "40764" # Found earlier
    campaign.targeting_type = "WhatsApp Group"
    campaign.target_group = "12125"
    campaign.send_date = frappe.utils.today()
    campaign.flow_custom_parameters = '{"pi_name": "Test PI", "pi_phone": "9999999999", "video_link": "https://youtu.be/test", "teacher_playbook_link": "https://example.com/playbook"}'
    
    try:
        campaign.insert()
        campaign.submit()
        print(f"Successfully submitted TAP Campaign: {campaign.name}")
    except Exception as e:
        print(f"Error submitting campaign: {e}")

