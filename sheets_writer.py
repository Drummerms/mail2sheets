"""
Module to write email data to Google Sheets.
"""
import gspread
from google.oauth2.service_account import Credentials
from typing import List, Dict, Optional


class SheetsWriter:
    """Writes email data to Google Sheets."""
    
    SCOPES = [
        'https://www.googleapis.com/auth/spreadsheets',
        'https://www.googleapis.com/auth/drive'
    ]
    
    def __init__(self, credentials_file: str, spreadsheet_id: str):
        """
        Initialize the SheetsWriter.
        
        Args:
            credentials_file: Path to Google service account credentials JSON file.
            spreadsheet_id: ID of the Google Spreadsheet to write to.
        """
        self.credentials_file = credentials_file
        self.spreadsheet_id = spreadsheet_id
        self.client = None
        self.spreadsheet = None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Google Sheets API using service account."""
        try:
            creds = Credentials.from_service_account_file(
                self.credentials_file,
                scopes=self.SCOPES
            )
            self.client = gspread.authorize(creds)
            self.spreadsheet = self.client.open_by_key(self.spreadsheet_id)
            print(f"✅ Successfully authenticated with Google Sheets")
        except Exception as e:
            raise Exception(f"Failed to authenticate with Google Sheets: {e}")
    
    def get_or_create_worksheet(self, worksheet_name: str = "Emails") -> gspread.Worksheet:
        """
        Get existing worksheet or create a new one.
        
        Args:
            worksheet_name: Name of the worksheet.
        
        Returns:
            Worksheet object.
        """
        try:
            worksheet = self.spreadsheet.worksheet(worksheet_name)
            print(f"Using existing worksheet: {worksheet_name}")
        except gspread.WorksheetNotFound:
            worksheet = self.spreadsheet.add_worksheet(
                title=worksheet_name,
                rows=1000,
                cols=10
            )
            print(f"Created new worksheet: {worksheet_name}")
            # Add headers
            headers = ["Date", "Subject", "Sender", "Recipients", "Message ID"]
            worksheet.append_row(headers)
        
        return worksheet
    
    def write_emails(
        self,
        emails: List[Dict[str, any]],
        worksheet_name: str = "Emails",
        append: bool = True
    ) -> int:
        """
        Write emails to Google Sheets.
        
        Args:
            emails: List of email dictionaries.
            worksheet_name: Name of the worksheet to write to.
            append: If True, append to existing data. If False, clear and write.
        
        Returns:
            Number of emails written.
        """
        if not emails:
            print("No emails to write")
            return 0
        
        worksheet = self.get_or_create_worksheet(worksheet_name)
        
        # Prepare rows
        rows = []
        for email in emails:
            row = [
                email.get("date", ""),
                email.get("subject", ""),
                email.get("sender", ""),
                email.get("recipients", ""),
                str(email.get("message_id", ""))
            ]
            rows.append(row)
        
        try:
            if not append:
                # Clear existing data (except headers)
                worksheet.clear()
                headers = ["Date", "Subject", "Sender", "Recipients", "Message ID"]
                worksheet.append_row(headers)
            
            # Check if worksheet has headers
            existing_values = worksheet.get_all_values()
            if not existing_values or len(existing_values) == 0:
                headers = ["Date", "Subject", "Sender", "Recipients", "Message ID"]
                worksheet.append_row(headers)
            
            # Append all rows at once for better performance
            worksheet.append_rows(rows)
            print(f"✅ Successfully wrote {len(rows)} emails to Google Sheets")
            return len(rows)
            
        except Exception as e:
            print(f"❌ Error writing to Google Sheets: {e}")
            return 0
    
    def clear_worksheet(self, worksheet_name: str = "Emails"):
        """
        Clear all data from a worksheet.
        
        Args:
            worksheet_name: Name of the worksheet to clear.
        """
        try:
            worksheet = self.spreadsheet.worksheet(worksheet_name)
            worksheet.clear()
            # Re-add headers
            headers = ["Date", "Subject", "Sender", "Recipients", "Message ID"]
            worksheet.append_row(headers)
            print(f"✅ Cleared worksheet: {worksheet_name}")
        except gspread.WorksheetNotFound:
            print(f"⚠️  Worksheet '{worksheet_name}' not found")
        except Exception as e:
            print(f"❌ Error clearing worksheet: {e}")
    
    def get_existing_message_ids(self, worksheet_name: str = "Emails") -> set:
        """
        Get set of message IDs already in the spreadsheet to avoid duplicates.
        
        Args:
            worksheet_name: Name of the worksheet.
        
        Returns:
            Set of message IDs.
        """
        try:
            worksheet = self.spreadsheet.worksheet(worksheet_name)
            # Get all values from the Message ID column (column 5)
            values = worksheet.col_values(5)
            # Skip header and convert to set
            return set(values[1:]) if len(values) > 1 else set()
        except gspread.WorksheetNotFound:
            return set()
        except Exception as e:
            print(f"⚠️  Error getting existing message IDs: {e}")
            return set()
