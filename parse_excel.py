import pandas as pd
import json

tracker_path = 'TAP_PI_Teacher_WA_Message_Tracker.xlsx'
translations_path = 'WA Group Messages (Translations).xlsx'

print("--- Tracker Sheets ---")
tracker = pd.ExcelFile(tracker_path)
for sheet in tracker.sheet_names:
    print(f"\n--- Sheet: {sheet} ---")
    df = pd.read_excel(tracker_path, sheet_name=sheet)
    print(df.head(20).to_string())

print("\n--- Translations Sheets ---")
trans = pd.ExcelFile(translations_path)
for sheet in trans.sheet_names:
    print(f"\n--- Sheet: {sheet} ---")
    df = pd.read_excel(translations_path, sheet_name=sheet)
    print(df.head(20).to_string())

