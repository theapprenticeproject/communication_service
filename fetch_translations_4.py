import openpyxl

wb = openpyxl.load_workbook("WA Group Messages (Translations).xlsx")
sheet = wb.active

for row in sheet.iter_rows(values_only=True):
    if row[0] and "Reminder — please share this with your class today" in str(row[0]):
        print(f"English Teacher: {row[0]}")
        print(f"Hindi Teacher: {row[1]}")
    if row[0] and "Hello Class this is a *reminder* to complete your *registration*" in str(row[0]):
        print(f"English Student: {row[0]}")
        print(f"Hindi Student: {row[1]}")
