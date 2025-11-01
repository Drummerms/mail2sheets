"""
Module to read emails from macOS Mail app SQLite database.
"""
import sqlite3
import os
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime, timedelta


class MailReader:
    """Reads emails from macOS Mail app database."""
    
    def __init__(self, db_path: Optional[str] = None):
        """
        Initialize the MailReader.
        
        Args:
            db_path: Path to the Envelope Index database. If None, attempts to find it automatically.
        """
        self.db_path = db_path or self._find_mail_database()
        if not self.db_path or not os.path.exists(self.db_path):
            raise FileNotFoundError(
                f"Mail database not found at {self.db_path}. "
                "Please specify the correct path to 'Envelope Index' file."
            )
    
    def _find_mail_database(self) -> Optional[str]:
        """
        Attempt to automatically find the Mail database.
        
        Returns:
            Path to the database or None if not found.
        """
        home = Path.home()
        mail_dir = home / "Library" / "Mail"
        
        if not mail_dir.exists():
            return None
        
        # Look for V* directories (V10, V9, etc.)
        for version_dir in sorted(mail_dir.glob("V*"), reverse=True):
            db_path = version_dir / "MailData" / "Envelope Index"
            if db_path.exists():
                return str(db_path)
        
        return None
    
    def get_accounts(self) -> List[Dict[str, str]]:
        """
        Get list of email accounts configured in Mail app.
        
        Returns:
            List of dictionaries containing account information.
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        try:
            # Query to get unique sender addresses (accounts)
            query = """
                SELECT DISTINCT sender as email
                FROM messages
                WHERE sender IS NOT NULL AND sender != ''
                ORDER BY sender
            """
            cursor.execute(query)
            accounts = [{"email": row["email"]} for row in cursor.fetchall()]
            return accounts
        except sqlite3.Error as e:
            print(f"Database error: {e}")
            return []
        finally:
            conn.close()
    
    def get_emails(
        self, 
        account_email: Optional[str] = None,
        limit: Optional[int] = None,
        received_after: Optional[datetime] = None
    ) -> List[Dict[str, any]]:
        """
        Retrieve emails from the database.
        
        Args:
            account_email: Filter by specific account email address.
            limit: Maximum number of emails to retrieve.
            received_after: Only retrieve emails received after this datetime.
        
        Returns:
            List of email dictionaries with keys: subject, sender, recipients, date, snippet.
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        try:
            # Build query with optional filters
            query = """
                SELECT 
                    subject,
                    sender,
                    date_received,
                    date_sent,
                    ROWID as message_id
                FROM messages
                WHERE 1=1
            """
            params = []
            
            if account_email:
                query += " AND sender LIKE ?"
                params.append(f"%{account_email}%")
            
            if received_after:
                # macOS Mail stores dates as seconds since 2001-01-01
                timestamp = int((received_after - datetime(2001, 1, 1)).total_seconds())
                query += " AND date_received > ?"
                params.append(timestamp)
            
            query += " ORDER BY date_received DESC"
            
            if limit:
                query += f" LIMIT {limit}"
            
            cursor.execute(query, params)
            
            emails = []
            for row in cursor.fetchall():
                # Convert macOS timestamp to datetime
                if row["date_received"]:
                    date_received = datetime(2001, 1, 1) + \
                                  timedelta(seconds=row["date_received"])
                else:
                    date_received = None
                
                # Get recipients for this message
                recipients = self._get_recipients(conn, row["message_id"])
                
                emails.append({
                    "subject": row["subject"] or "(No Subject)",
                    "sender": row["sender"] or "",
                    "recipients": recipients,
                    "date": date_received.isoformat() if date_received else "",
                    "message_id": row["message_id"]
                })
            
            return emails
            
        except sqlite3.Error as e:
            print(f"Database error: {e}")
            return []
        finally:
            conn.close()
    
    def _get_recipients(self, conn: sqlite3.Connection, message_id: int) -> str:
        """
        Get recipients for a specific message.
        
        Args:
            conn: Database connection.
            message_id: Message ROWID.
        
        Returns:
            Comma-separated string of recipient addresses.
        """
        cursor = conn.cursor()
        try:
            query = """
                SELECT address
                FROM addresses
                WHERE ROWID IN (
                    SELECT address FROM recipients WHERE message = ?
                )
            """
            cursor.execute(query, (message_id,))
            recipients = [row[0] for row in cursor.fetchall() if row[0]]
            return ", ".join(recipients)
        except sqlite3.Error:
            return ""
    
    def search_outlook_emails(
        self,
        outlook_domain: str = "outlook.com",
        limit: Optional[int] = None
    ) -> List[Dict[str, any]]:
        """
        Search for emails from Outlook accounts.
        
        Args:
            outlook_domain: Domain to filter (default: outlook.com).
            limit: Maximum number of emails to retrieve.
        
        Returns:
            List of email dictionaries.
        """
        return self.get_emails(account_email=outlook_domain, limit=limit)
