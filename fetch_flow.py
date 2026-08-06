import json

with open('/Users/blackstar/.gemini/antigravity-ide/brain/c6019ddc-914d-4fb3-a01f-10c248bc520c/scratch/glific_flows_data.json', 'r') as f:
    data = json.load(f)
    print(data.get('40773', 'Flow 40773 not found'))
