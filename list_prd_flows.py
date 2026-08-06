import json

with open('/Users/blackstar/.gemini/antigravity-ide/brain/c6019ddc-914d-4fb3-a01f-10c248bc520c/scratch/glific_flows_data.json') as f:
    data = json.load(f)
    for flow_id, raw_flow in data.items():
        try:
            flow_data = json.loads(raw_flow)
            flow_name = flow_data.get('name') or flow_data.get('flow', {}).get('name')
            # Let's search inside nodes too, sometimes name is at root
            if 'name' in flow_data:
                print(f"{flow_id} - {flow_data['name']}")
        except Exception as e:
            pass
