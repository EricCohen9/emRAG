"""
Metadata Extractor Module
Extracts and enriches metadata from emails
"""

import re
from typing import Dict, List, Optional
from datetime import datetime
from email.utils import parsedate_to_datetime


class MetadataExtractor:
    """Extract and enrich email metadata"""
    
    def __init__(self):
        """Initialize metadata extractor"""
        pass
    
    def extract_all(self, email: Dict) -> Dict:
        """
        Extract all metadata from an email
        
        Args:
            email: Email dictionary
            
        Returns:
            Dictionary with extracted metadata
        """
        metadata = {
            'email_id': email.get('id', ''),
            'thread_id': email.get('thread_id', ''),
            'subject': email.get('subject', ''),
            'labels': email.get('labels', []),
        }
        
        # Extract sender info
        metadata.update(self.extract_sender_info(email.get('from', '')))
        
        # Extract recipient info
        metadata.update(self.extract_recipient_info(email.get('to', '')))
        
        # Extract date info
        metadata.update(self.extract_date_info(email.get('date', '')))
        
        # Extract content stats
        body = email.get('body_clean', email.get('body', ''))
        metadata.update(self.extract_content_stats(body))
        
        # Extract label categories
        metadata.update(self.extract_label_info(email.get('labels', [])))
        
        return metadata
    
    def extract_sender_info(self, from_field: str) -> Dict:
        """
        Extract sender information
        
        Args:
            from_field: Email 'from' field
            
        Returns:
            Dictionary with sender info
        """
        if not from_field:
            return {'sender_name': '', 'sender_email': ''}
        
        # Parse "Name <email@example.com>" format
        match = re.match(r'(.+?)\s*<(.+?)>', from_field)
        if match:
            name = match.group(1).strip().strip('"')
            email = match.group(2).strip()
        else:
            name = ''
            email = from_field.strip()
        
        # Extract domain
        domain = email.split('@')[-1] if '@' in email else ''
        
        return {
            'sender_name': name,
            'sender_email': email,
            'sender_domain': domain,
        }
    
    def extract_recipient_info(self, to_field: str) -> Dict:
        """
        Extract recipient information
        
        Args:
            to_field: Email 'to' field
            
        Returns:
            Dictionary with recipient info
        """
        if not to_field:
            return {'recipient_email': '', 'recipient_count': 0}
        
        # Split multiple recipients
        recipients = re.split(r'[,;]', to_field)
        emails = []
        
        for recipient in recipients:
            recipient = recipient.strip()
            # Extract email from "Name <email>" format
            match = re.search(r'<(.+?)>', recipient)
            if match:
                emails.append(match.group(1).strip())
            elif '@' in recipient:
                emails.append(recipient)
        
        return {
            'recipient_email': emails[0] if emails else '',
            'recipient_count': len(emails),
            'all_recipients': emails,
        }
    
    def extract_date_info(self, date_field: str) -> Dict:
        """
        Extract and parse date information
        
        Args:
            date_field: Email date field
            
        Returns:
            Dictionary with date info
        """
        if not date_field:
            return {
                'date_parsed': None,
                'year': None,
                'month': None,
                'day': None,
                'weekday': None,
                'hour': None,
            }
        
        try:
            # Parse email date format
            dt = parsedate_to_datetime(date_field)
            
            return {
                'date_parsed': dt.isoformat(),
                'year': dt.year,
                'month': dt.month,
                'day': dt.day,
                'weekday': dt.strftime('%A'),
                'hour': dt.hour,
                'timestamp': int(dt.timestamp()),
            }
        except Exception:
            return {
                'date_parsed': None,
                'date_raw': date_field,
                'year': None,
                'month': None,
                'day': None,
                'weekday': None,
                'hour': None,
            }
    
    def extract_content_stats(self, body: str) -> Dict:
        """
        Extract statistics about email content
        
        Args:
            body: Email body text
            
        Returns:
            Dictionary with content statistics
        """
        if not body:
            return {
                'char_count': 0,
                'word_count': 0,
                'line_count': 0,
                'has_urls': False,
                'url_count': 0,
            }
        
        # Count characters, words, lines
        char_count = len(body)
        word_count = len(body.split())
        line_count = len(body.split('\n'))
        
        # Find URLs
        url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
        urls = re.findall(url_pattern, body)
        
        return {
            'char_count': char_count,
            'word_count': word_count,
            'line_count': line_count,
            'has_urls': len(urls) > 0,
            'url_count': len(urls),
            'urls': urls[:5],  # First 5 URLs
        }
    
    def extract_label_info(self, labels: List[str]) -> Dict:
        """
        Extract information from Gmail labels
        
        Args:
            labels: List of Gmail labels
            
        Returns:
            Dictionary with label information
        """
        if not labels:
            return {
                'is_inbox': False,
                'is_sent': False,
                'is_important': False,
                'is_unread': False,
                'is_starred': False,
                'category': 'unknown',
            }
        
        return {
            'is_inbox': 'INBOX' in labels,
            'is_sent': 'SENT' in labels,
            'is_important': 'IMPORTANT' in labels,
            'is_unread': 'UNREAD' in labels,
            'is_starred': 'STARRED' in labels,
            'is_draft': 'DRAFT' in labels,
            'category': self._get_category(labels),
            'label_count': len(labels),
        }
    
    def _get_category(self, labels: List[str]) -> str:
        """
        Determine email category from labels
        
        Args:
            labels: List of labels
            
        Returns:
            Category string
        """
        categories = {
            'CATEGORY_PERSONAL': 'personal',
            'CATEGORY_SOCIAL': 'social',
            'CATEGORY_PROMOTIONS': 'promotions',
            'CATEGORY_UPDATES': 'updates',
            'CATEGORY_FORUMS': 'forums',
        }
        
        for label, category in categories.items():
            if label in labels:
                return category
        
        if 'SENT' in labels:
            return 'sent'
        if 'INBOX' in labels:
            return 'inbox'
        
        return 'unknown'
