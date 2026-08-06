import pandas as pd

tracker_path = 'TAP_PI_Teacher_WA_Message_Tracker.xlsx'
trans_path = 'WA Group Messages (Translations).xlsx'

tracker_df = pd.read_excel(tracker_path, sheet_name='1. Onboarding Sequence')
tracker_df = tracker_df.fillna('')
row1_tracker = None

for i, row in tracker_df.iterrows():
    if row.iloc[0] == 1:
        row1_tracker = row
        break

print(f"Asset URL: {row1_tracker.iloc[9]}")
