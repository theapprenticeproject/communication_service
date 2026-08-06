import json
with open('/Users/blackstar/.gemini/antigravity-ide/brain/c6019ddc-914d-4fb3-a01f-10c248bc520c/scratch/glific_flows_data.json') as f:
    data = json.load(f)
    for flow_id, raw_flow in data.items():
        try:
            flow_data = json.loads(raw_flow)
            for flow in flow_data.get('flows', []):
                print(f"{flow_id} - {flow.get('name')}")
        except Exception as e:
            print(f"Error {flow_id}: {e}")
