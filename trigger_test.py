import frappe

def create_and_submit():
    # Attempt to fetch or create
    campaign = frappe.new_doc("TAP Campaign")
    campaign.campaign_name = "Test_Awareness_Group_12125_Run1"
    campaign.campaign_type = "Flow"
    campaign.glific_flow = "PRD_Awareness_Flow"
    campaign.targeting_type = "School Group"
    campaign.school_group = "12125"
    campaign.send_date = frappe.utils.today()
    campaign.flow_custom_parameters = '{"pi_name": "Test PI", "pi_phone": "9999999999", "video_link": "https://youtu.be/test", "teacher_playbook_link": "https://example.com/playbook"}'
    
    try:
        campaign.insert()
        campaign.submit()
        print(f"Successfully submitted TAP Campaign: {campaign.name}")
    except Exception as e:
        print(f"Error submitting campaign: {e}")

