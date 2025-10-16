"""
Gmail Email Fetcher - Main Entry Point
Simplified main module that uses the gmail package
"""

import sys
from pathlib import Path
from typing import List, Dict, Optional

import yaml
from dotenv import load_dotenv

from gmail import GmailAuthenticator, GmailFetcher

# Load environment variables
load_dotenv()

# Load config
CONFIG_PATH = Path(__file__).parent.parent / "config" / "config.yaml"
with open(CONFIG_PATH, 'r') as f:
    CONFIG = yaml.safe_load(f)


class EmailFetcherApp:
    """Main application for fetching emails"""
    
    def __init__(self):
        """Initialize the application"""
        self.config_dir = Path(__file__).parent.parent / "config"
        self.credentials_path = self.config_dir / "credentials.json"
        self.token_path = self.config_dir / "token.pickle"
        
        # Initialize authenticator
        self.authenticator = GmailAuthenticator(
            credentials_path=self.credentials_path,
            token_path=self.token_path,
            scopes=CONFIG['gmail']['scopes']
        )
        
        self.fetcher: Optional[GmailFetcher] = None
    
    def authenticate(self, use_manual: bool = False) -> bool:
        """
        Authenticate with Gmail
        
        Args:
            use_manual: Use manual authentication mode
            
        Returns:
            True if successful
        """
        if not self.authenticator.authenticate(use_manual):
            return False
        
        # Get Gmail service
        service = self.authenticator.get_service()
        if not service:
            return False
        
        # Initialize fetcher
        self.fetcher = GmailFetcher(service, CONFIG)
        return True
    
    def fetch_emails(
        self,
        max_emails: int = None,
        labels: List[str] = None,
        query: str = None,
        save_raw: bool = True
    ) -> List[Dict]:
        """
        Fetch emails
        
        Args:
            max_emails: Maximum number of emails
            labels: Label filters
            query: Search query
            save_raw: Save raw data
            
        Returns:
            List of emails
        """
        if not self.fetcher:
            raise Exception("Not authenticated. Call authenticate() first.")
        
        return self.fetcher.fetch_emails(
            max_emails=max_emails,
            labels=labels,
            query=query,
            save_raw=save_raw
        )


def main():
    """Test the email fetcher"""
    print("=" * 60)
    print("Gmail Email Fetcher Test")
    print("=" * 60)
    
    # Check for manual flag
    use_manual = '--manual' in sys.argv or '-m' in sys.argv
    
    if use_manual:
        print("📋 Using manual authentication mode\n")
    
    # Initialize app
    app = EmailFetcherApp()
    
    # Authenticate
    if not app.authenticate(use_manual=use_manual):
        print("\n❌ Authentication failed")
        print("\n💡 Tip: Try running with manual mode:")
        print("   python src/email_fetcher.py --manual")
        return
    
    # Fetch a few emails for testing
    print("\n📧 Fetching 5 recent emails for testing...")
    emails = app.fetch_emails(max_emails=5)
    
    # Display sample
    if emails:
        print("\n" + "=" * 60)
        print("Sample Email:")
        print("=" * 60)
        sample = emails[0]
        print(f"From: {sample['from']}")
        print(f"Subject: {sample['subject']}")
        print(f"Date: {sample['date']}")
        print(f"Labels: {', '.join(sample['labels'])}")
        print(f"Body preview: {sample['body'][:200]}...")
        print("=" * 60)
        print(f"\n✅ Success! Fetched {len(emails)} emails")
        print(f"💾 Raw data saved to: data/raw_emails/")
    else:
        print("\n⚠️  No emails fetched")


if __name__ == "__main__":
    main()
