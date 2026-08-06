import openpyxl

wb = openpyxl.load_workbook("WA Group Messages (Translations).xlsx")
sheet = wb.active

for row in sheet.iter_rows(values_only=True):
    if row[0] and "registration update" in str(row[0]):
        print(f"English: {row[0]}")
        print(f"Hindi: {row[1]}")
