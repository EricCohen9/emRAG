"""
Gmail Fetcher Module
Fetches emails from Gmail API
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from googleapiclient.errors import HttpError
from tqdm import tqdm

from .parser import EmailParser


class GmailFetcher:
    """Fetch emails from Gmail using authenticated service"""
    
    def __init__(self, service, config: Dict):
        """
        Initialize fetcher
        
        Args:
            service: Authenticated Gmail API service
            config: Configuration dictionary
        """
        self.service = service
        self.config = config
        self.parser = EmailParser()
    
    def get_message_ids(
        self, 
        max_results: int = None,
        labels: List[str] = None,
        query: str = None
    ) -> List[str]:
        """
        Get list of message IDs from Gmail
        
        Args:
            max_results: Maximum number of messages to fetch
            labels: List of labels to filter (e.g., ['INBOX', 'SENT'])
            query: Gmail search query (e.g., 'is:unread')
            
        Returns:
            List of message IDs
        """
        max_results = max_results or self.config['gmail']['max_results']
        labels = labels or self.config['gmail']['labels']
        
        message_ids = []
        
        try:
            # Build query parameters
            params = {
                'userId': 'me',
                'maxResults': min(500, max_results),  # API limit is 500
            }
            
            if labels:
                params['labelIds'] = labels
            if query:
                params['q'] = query
            
            print(f"🔍 Fetching message IDs (max: {max_results})...")
            
            # Paginate through results
            while True:
                results = self.service.users().messages().list(**params).execute()
                messages = results.get('messages', [])
                
                for msg in messages:
                    message_ids.append(msg['id'])
                    if len(message_ids) >= max_results:
                        break
                
                # Check if we should continue pagination
                if len(message_ids) >= max_results:
                    break
                
                # Get next page token
                page_token = results.get('nextPageToken')
                if not page_token:
                    break
                
                params['pageToken'] = page_token
            
            print(f"✅ Found {len(message_ids)} messages")
            return message_ids[:max_results]
        
        except HttpError as error:
            print(f"❌ An error occurred: {error}")
            return []
    
    def get_message_details(self, message_id: str) -> Optional[Dict]:
        """
        Get full details of a specific message
        
        Args:
            message_id: Gmail message ID
            
        Returns:
            Dictionary with message details or None if error
        """
        try:
            message = self.service.users().messages().get(
                userId='me', 
                id=message_id,
                format='full'
            ).execute()
            
            return self.parser.parse_message(message)
        
        except HttpError as error:
            print(f"❌ Error fetching message {message_id}: {error}")
            return None
    
    def fetch_emails(
        self,
        max_emails: int = None,
        labels: List[str] = None,
        query: str = None,
        save_raw: bool = True,
        output_dir: Path = None
    ) -> List[Dict]:
        """
        Fetch multiple emails from Gmail
        
        Args:
            max_emails: Maximum number of emails to fetch
            labels: List of labels to filter
            query: Gmail search query
            save_raw: Whether to save raw email data to disk
            output_dir: Directory to save raw emails
            
        Returns:
            List of parsed email dictionaries
        """
        # Get message IDs
        message_ids = self.get_message_ids(max_emails, labels, query)
        
        if not message_ids:
            print("⚠️  No messages found")
            return []
        
        # Fetch full message details
        print(f"📥 Fetching {len(message_ids)} emails...")
        emails = []
        
        for msg_id in tqdm(message_ids, desc="Downloading emails"):
            email_data = self.get_message_details(msg_id)
            if email_data:
                emails.append(email_data)
        
        print(f"✅ Successfully fetched {len(emails)} emails")
        
        # Save raw data if requested
        if save_raw and emails:
            self._save_raw_emails(emails, output_dir)
        
        return emails
    
    def _save_raw_emails(self, emails: List[Dict], output_dir: Path = None):
        """
        Save raw email data to disk
        
        Args:
            emails: List of email dictionaries
            output_dir: Directory to save to (default: data/raw_emails)
        """
        if output_dir is None:
            output_dir = Path(__file__).parent.parent.parent / "data" / "raw_emails"
        
        output_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = output_dir / f"emails_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(emails, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Saved raw emails to: {filename}")
