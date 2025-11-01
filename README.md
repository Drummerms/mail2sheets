# mail2sheets

A Python application that extracts emails from the macOS Mail app database and syncs them to Google Sheets. Specifically designed to work with Outlook accounts configured in the Mail app.

## Features

- ✅ Reads emails directly from macOS Mail app SQLite database
- ✅ Filters emails by Outlook account
- ✅ Interactive account selection
- ✅ Syncs email metadata to Google Sheets (date, subject, sender, recipients)
- ✅ Duplicate detection to avoid re-syncing emails
- ✅ Append or replace mode for Google Sheets
- ✅ Configurable email limit

## Prerequisites

- **macOS** with Mail app configured
- **Python 3.7+**
- **Outlook account** configured in Mail app
- **Google Cloud Project** with Sheets API enabled
- **Google Service Account** credentials

## Installation

### 1. Clone or Download

```bash
cd /path/to/project
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

Or install individually:

```bash
pip install gspread google-auth google-auth-oauthlib google-auth-httplib2 python-dotenv
```

### 3. Set Up Google Sheets API

#### Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the **Google Sheets API**:
   - Navigate to "APIs & Services" > "Library"
   - Search for "Google Sheets API"
   - Click "Enable"

#### Create Service Account

1. Go to "APIs & Services" > "Credentials"
2. Click "Create Credentials" > "Service Account"
3. Fill in the service account details and click "Create"
4. Skip optional steps and click "Done"
5. Click on the created service account
6. Go to "Keys" tab
7. Click "Add Key" > "Create new key"
8. Choose "JSON" format
9. Download the JSON file and save it as `credentials.json` in the project directory

#### Share Google Sheet

1. Create a new Google Sheet or use an existing one
2. Copy the **Spreadsheet ID** from the URL:
   ```
   https://docs.google.com/spreadsheets/d/SPREADSHEET_ID/edit
   ```
3. Share the spreadsheet with the service account email (found in `credentials.json` as `client_email`)
4. Give the service account "Editor" permissions

### 4. Configure Environment

Copy the example environment file:

```bash
cp .env.example .env
```

Edit `.env` and configure:

```env
# Google Sheets Configuration
GOOGLE_SHEETS_CREDENTIALS_FILE=credentials.json
SPREADSHEET_ID=your_spreadsheet_id_here

# Mail Database Configuration (optional - auto-detected if not set)
MAIL_DB_PATH=

# Optional: Pre-filter by specific Outlook account
OUTLOOK_ACCOUNT_EMAIL=
```

## Usage

### Run the Application

```bash
python main.py
```

### Interactive Workflow

1. **Account Selection**: Choose which Outlook account to sync (or all accounts)
2. **Sync Options**: 
   - Specify number of emails to sync (or press Enter for all)
   - Choose to append or replace existing data
3. **Sync**: The app will fetch emails and write them to Google Sheets

### Example Session

```
============================================================
  Outlook Mail to Google Sheets Sync
============================================================

Initializing Mail database reader...
✅ Connected to Mail database: /Users/you/Library/Mail/V10/MailData/Envelope Index
Fetching available email accounts...

Available Outlook accounts:
------------------------------------------------------------
1. user@outlook.com
2. another@hotmail.com
3. All accounts
------------------------------------------------------------

Select account (1-3): 1
✅ Selected: user@outlook.com

Sync Options:
------------------------------------------------------------
Number of emails to sync (press Enter for all): 50
Append to existing data? (y/n, default: y): y

Fetching emails...
✅ Found 50 emails

Connecting to Google Sheets...
✅ Successfully authenticated with Google Sheets
Checking for duplicate emails...
⚠️  Skipping 5 duplicate emails

Writing 45 emails to Google Sheets...
✅ Successfully wrote 45 emails to Google Sheets

============================================================
✅ Sync completed successfully!
   Total emails synced: 45
============================================================
```

## Google Sheets Output

The application creates/updates a worksheet named "Emails" with the following columns:

| Date | Subject | Sender | Recipients | Message ID |
|------|---------|--------|------------|------------|
| 2024-10-31T10:30:00 | Meeting Reminder | user@outlook.com | team@company.com | 12345 |

## Troubleshooting

### Mail Database Not Found

If the app cannot find the Mail database automatically:

1. Locate your Mail database:
   ```bash
   ls ~/Library/Mail/V*/MailData/Envelope\ Index
   ```
2. Set the path in `.env`:
   ```env
   MAIL_DB_PATH=~/Library/Mail/V10/MailData/Envelope Index
   ```

### Permission Denied

The Mail database requires read permissions. If you encounter permission errors:

1. Grant Full Disk Access to Terminal:
   - System Preferences > Security & Privacy > Privacy > Full Disk Access
   - Add Terminal or your IDE

### No Emails Found

- Ensure your Outlook account is properly configured in Mail app
- Check that emails have been downloaded (not just headers)
- Try syncing Mail app first before running the script

### Google Sheets Authentication Failed

- Verify `credentials.json` is in the project directory
- Ensure the service account email has access to the spreadsheet
- Check that Google Sheets API is enabled in your Google Cloud project

## File Structure

```
.
├── main.py                 # Main application entry point
├── mail_reader.py          # Mail database reader module
├── sheets_writer.py        # Google Sheets writer module
├── config.py               # Configuration utilities
├── requirements.txt        # Python dependencies
├── .env.example           # Example environment configuration
├── .env                   # Your environment configuration (not in git)
├── credentials.json       # Google service account credentials (not in git)
└── README.md              # This file
```

## Security Notes

- ⚠️ Never commit `credentials.json` or `.env` to version control
- ⚠️ Keep your service account credentials secure
- ⚠️ The Mail database contains sensitive information - handle with care
- ⚠️ Only share Google Sheets with trusted service accounts

## Limitations

- **macOS only**: Requires macOS Mail app database
- **Read-only**: Does not modify or delete emails from Mail app
- **Metadata only**: Syncs email headers, not full content or attachments
- **Local database**: Requires emails to be downloaded in Mail app

## Advanced Usage

### Programmatic Usage

You can import and use the modules in your own scripts:

```python
from mail_reader import MailReader
from sheets_writer import SheetsWriter

# Read emails
reader = MailReader()
emails = reader.get_emails(account_email="user@outlook.com", limit=100)

# Write to sheets
writer = SheetsWriter("credentials.json", "your_spreadsheet_id")
writer.write_emails(emails)
```

### Filtering by Date

Modify `main.py` to add date filtering:

```python
from datetime import datetime, timedelta

# Get emails from last 7 days
week_ago = datetime.now() - timedelta(days=7)
emails = mail_reader.get_emails(
    account_email=selected_account,
    received_after=week_ago
)
```

## License

This project is provided as-is for personal use.

## Contributing

Feel free to submit issues or pull requests for improvements.

## Support

For issues or questions:
1. Check the Troubleshooting section
2. Review Google Sheets API documentation
3. Verify Mail app database permissions
