import os
import openpyxl

def main():
    tracker_path = '/Users/blackstar/dev/client/tap-bench/TAP_PI_Teacher_WA_Message_Tracker.xlsx'
    translations_path = '/Users/blackstar/dev/client/tap-bench/WA Group Messages (Translations).xlsx'

    print("=== TAP_PI_Teacher_WA_Message_Tracker.xlsx ===")
    wb = openpyxl.load_workbook(tracker_path, data_only=True)
    ws = wb.active
    
    headers = [cell.value for cell in ws[1]]
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        values = [cell.value for cell in row]
        row_dict = dict(zip(headers, values))
        if row_dict.get('Flow Name') == 'PRD_Welcome_Flow':
            print("Flow Name:", row_dict.get('Flow Name'))
            print("Message 1:", repr(row_dict.get('Message 1')))
            print("Message 2:", repr(row_dict.get('Message 2')))
            print("Variables:", row_dict.get('Variables Used'))
            print("Media Link:", row_dict.get('Media / Resource Link'))

    print("\n=== WA Group Messages (Translations).xlsx ===")
    wb2 = openpyxl.load_workbook(translations_path, data_only=True)
    ws2 = wb2.active
    
    headers2 = [cell.value for cell in ws2[1]]
    for row in ws2.iter_rows(min_row=2, max_row=ws2.max_row):
        values = [cell.value for cell in row]
        row_dict = dict(zip(headers2, values))
        if row_dict.get('Flow Name') == 'PRD_Welcome_Flow':
            print("Flow Name:", row_dict.get('Flow Name'))
            print("Hindi Message 1:", repr(row_dict.get('Message 1 (Hindi)')))
            print("Hindi Message 2:", repr(row_dict.get('Message 2 (Hindi)')))
            
if __name__ == "__main__":
    main()
