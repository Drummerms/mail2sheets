#!/usr/bin/env python3
"""
mail2sheets - Main application to sync Outlook emails from macOS Mail app to Google Sheets.
"""
import os
import sys
from datetime import datetime
from typing import Optional
from dotenv import load_dotenv

from mail_reader import MailReader
from sheets_writer import SheetsWriter


def display_banner():
    """Display application banner."""
    print("=" * 60)
    print("  mail2sheets - Outlook Mail to Google Sheets Sync")
    print("=" * 60)
    print()


def select_account(mail_reader: MailReader) -> Optional[str]:
    """
    Allow user to select an email account.
    
    Args:
        mail_reader: MailReader instance.
    
    Returns:
        Selected email address or None for all accounts.
    """
    print("Fetching available email accounts...")
    accounts = mail_reader.get_accounts()
    
    if not accounts:
        print("⚠️  No email accounts found in Mail database")
        return None
    
    # Filter for Outlook accounts
    outlook_accounts = [
        acc for acc in accounts 
        if any(domain in acc["email"].lower() 
               for domain in ["outlook.com", "hotmail.com", "live.com", "office365.com"])
    ]
    
    if not outlook_accounts:
        print("⚠️  No Outlook accounts found. Showing all accounts...")
        outlook_accounts = accounts
    
    print("\nAvailable Outlook accounts:")
    print("-" * 60)
    for idx, account in enumerate(outlook_accounts, 1):
        print(f"{idx}. {account['email']}")
    print(f"{len(outlook_accounts) + 1}. All accounts")
    print("-" * 60)
    
    while True:
        try:
            choice = input(f"\nSelect account (1-{len(outlook_accounts) + 1}): ").strip()
            choice_num = int(choice)
            
            if 1 <= choice_num <= len(outlook_accounts):
                selected = outlook_accounts[choice_num - 1]["email"]
                print(f"✅ Selected: {selected}")
                return selected
            elif choice_num == len(outlook_accounts) + 1:
                print("✅ Selected: All accounts")
                return None
            else:
                print(f"❌ Please enter a number between 1 and {len(outlook_accounts) + 1}")
        except ValueError:
            print("❌ Please enter a valid number")
        except KeyboardInterrupt:
            print("\n\nOperation cancelled by user")
            sys.exit(0)


def get_sync_options():
    """
    Get sync options from user.
    
    Returns:
        Dictionary with sync options.
    """
    print("\nSync Options:")
    print("-" * 60)
    
    # Ask for limit
    while True:
        limit_input = input("Number of emails to sync (press Enter for all): ").strip()
        if not limit_input:
            limit = None
            break
        try:
            limit = int(limit_input)
            if limit > 0:
                break
            print("❌ Please enter a positive number")
        except ValueError:
            print("❌ Please enter a valid number")
    
    # Ask for append or replace
    while True:
        append_input = input("Append to existing data? (y/n, default: y): ").strip().lower()
        if not append_input or append_input == 'y':
            append = True
            break
        elif append_input == 'n':
            append = False
            break
        else:
            print("❌ Please enter 'y' or 'n'")
    
    return {
        "limit": limit,
        "append": append
    }


def main():
    """Main application entry point."""
    display_banner()
    
    # Load environment variables
    load_dotenv()
    
    # Get configuration
    mail_db_path = os.getenv("MAIL_DB_PATH")
    credentials_file = os.getenv("GOOGLE_SHEETS_CREDENTIALS_FILE", "credentials.json")
    spreadsheet_id = os.getenv("SPREADSHEET_ID")
    
    # Validate configuration
    if not spreadsheet_id:
        print("❌ Error: SPREADSHEET_ID not set in .env file")
        print("Please copy .env.example to .env and configure it")
        sys.exit(1)
    
    if not os.path.exists(credentials_file):
        print(f"❌ Error: Google credentials file not found: {credentials_file}")
        print("\nTo set up Google Sheets API:")
        print("1. Go to https://console.cloud.google.com/")
        print("2. Create a new project or select existing one")
        print("3. Enable Google Sheets API")
        print("4. Create a Service Account and download credentials JSON")
        print("5. Save the file as 'credentials.json' in this directory")
        print("6. Share your Google Sheet with the service account email")
        sys.exit(1)
    
    try:
        # Initialize Mail reader
        print("Initializing Mail database reader...")
        mail_reader = MailReader(mail_db_path)
        print(f"✅ Connected to Mail database: {mail_reader.db_path}")
        
        # Select account
        selected_account = select_account(mail_reader)
        
        # Get sync options
        options = get_sync_options()
        
        # Fetch emails
        print(f"\nFetching emails...")
        if selected_account:
            emails = mail_reader.get_emails(
                account_email=selected_account,
                limit=options["limit"]
            )
        else:
            emails = mail_reader.search_outlook_emails(limit=options["limit"])
        
        if not emails:
            print("⚠️  No emails found matching the criteria")
            sys.exit(0)
        
        print(f"✅ Found {len(emails)} emails")
        
        # Initialize Sheets writer
        print("\nConnecting to Google Sheets...")
        sheets_writer = SheetsWriter(credentials_file, spreadsheet_id)
        
        # Filter out duplicates if appending
        if options["append"]:
            print("Checking for duplicate emails...")
            existing_ids = sheets_writer.get_existing_message_ids()
            original_count = len(emails)
            emails = [e for e in emails if str(e["message_id"]) not in existing_ids]
            duplicates = original_count - len(emails)
            if duplicates > 0:
                print(f"⚠️  Skipping {duplicates} duplicate emails")
        
        if not emails:
            print("⚠️  No new emails to sync")
            sys.exit(0)
        
        # Write to Google Sheets
        print(f"\nWriting {len(emails)} emails to Google Sheets...")
        count = sheets_writer.write_emails(emails, append=options["append"])
        
        print("\n" + "=" * 60)
        print(f"✅ Sync completed successfully!")
        print(f"   Total emails synced: {count}")
        print("=" * 60)
        
    except FileNotFoundError as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
