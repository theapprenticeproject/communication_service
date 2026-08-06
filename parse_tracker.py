import pandas as pd
import json

tracker_path = 'TAP_PI_Teacher_WA_Message_Tracker.xlsx'
df = pd.read_excel(tracker_path, sheet_name=None)
for sheet_name, sheet_df in df.items():
    print(f"\n--- Sheet: {sheet_name} ---")
    print(sheet_df.columns.tolist())
    # print rows that contain 'PRD_Welcome_Flow'
    mask = sheet_df.apply(lambda row: row.astype(str).str.contains('PRD_Welcome_Flow', case=False, na=False).any(), axis=1)
    if mask.any():
        print(sheet_df[mask].to_dict(orient='records'))

