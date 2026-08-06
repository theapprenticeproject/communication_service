import pandas as pd
tracker_path = 'WA Group Messages (Translations).xlsx'
df = pd.read_excel(tracker_path, sheet_name=None)
for k, v in df.items():
    print(f"--- {k} ---")
    print(v.head(5).to_csv(index=False))
