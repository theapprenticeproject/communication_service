import pandas as pd
tracker_path = 'TAP_PI_Teacher_WA_Message_Tracker.xlsx'
df = pd.read_excel(tracker_path, sheet_name='1. Onboarding Sequence')
print(df.to_csv(index=False))
