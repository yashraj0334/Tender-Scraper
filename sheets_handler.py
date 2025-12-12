import gspread

class GoogleSheetManager:
    def __init__(self, credentials_file, sheet_name):
        try:
            self.gc = gspread.service_account(filename=credentials_file)
            # Opens the sheet by its filename
            self.sh = self.gc.open(sheet_name)
            self.worksheet = self.sh.sheet1
        except Exception as e:
            print(f"Error connecting to Google Sheets: {e}")
            raise

    def append_data(self, data_list):
        if not data_list:
            return
        try:
            self.worksheet.append_rows(data_list)
        except Exception as e:
            print(f"Error writing to sheet: {e}")
            raise