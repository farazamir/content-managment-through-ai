import gspread
from google.oauth2.service_account import Credentials
import os

class QueueManager:
    def __init__(self):
        self.creds_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        self.sheet_url = os.getenv("GOOGLE_SHEET_URL")
        
        self.client = None
        self.sheet = None
        
        if self.creds_path and self.sheet_url:
            try:
                scopes = [
                    'https://www.googleapis.com/auth/spreadsheets',
                    'https://www.googleapis.com/auth/drive'
                ]
                credentials = Credentials.from_service_account_file(self.creds_path, scopes=scopes)
                self.client = gspread.authorize(credentials)
                self.sheet = self.client.open_by_url(self.sheet_url).sheet1
            except Exception as e:
                print(f"Error initializing Google Sheets: {e}")

    def append_post(self, scheduled_date, platform, topic, content, image_path, status="Draft"):
        """
        Appends a new post draft to the Google Sheet.
        Columns: Date | Platform | Topic | Content | Image Path | Status
        """
        if not self.sheet:
            print("Google Sheet not configured. Skipping append.")
            return False
            
        try:
            self.sheet.append_row([
                scheduled_date,
                platform,
                topic,
                content,
                image_path,
                status
            ])
            return True
        except Exception as e:
            print(f"Error appending to sheet: {e}")
            return False
            
    def get_scheduled_posts(self, target_date=None, target_status="Approved"):
        """
        Retrieves posts matching a specific date and status.
        """
        if not self.sheet:
            return []
            
        try:
            records = self.sheet.get_all_records()
            results = []
            for i, row in enumerate(records):
                row_index = i + 2 # Header is row 1, 0-indexed enumerate
                
                # Check conditions
                date_match = True
                if target_date and row.get("Date") != target_date:
                    date_match = False
                    
                status_match = True
                if target_status and row.get("Status", "").lower() != target_status.lower():
                    status_match = False
                    
                if date_match and status_match:
                    results.append({
                        "row_index": row_index,
                        "date": row.get("Date"),
                        "platform": row.get("Platform"),
                        "topic": row.get("Topic"),
                        "content": row.get("Content"),
                        "image_path": row.get("Image Path"),
                        "status": row.get("Status")
                    })
            return results
        except Exception as e:
            print(f"Error getting records: {e}")
            return []
            
    def update_status(self, row_index, new_status):
        """
        Updates the status column (column F / 6) for a specific row.
        """
        if not self.sheet:
            return False
        try:
            self.sheet.update_cell(row_index, 6, new_status)
            return True
        except Exception as e:
            print(f"Error updating status: {e}")
            return False
