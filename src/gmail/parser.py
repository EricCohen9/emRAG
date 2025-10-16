"""
Email Parser Module
Parses raw Gmail API responses into structured format
"""

import base64
from typing import Dict, Optional


class EmailParser:
    """Parse Gmail API message objects"""
    
    @staticmethod
    def parse_message(message: Dict) -> Dict:
        """
        Parse Gmail message into structured format
        
        Args:
            message: Raw Gmail API message object
            
        Returns:
            Parsed message dictionary
        """
        headers = message['payload'].get('headers', [])
        
        # Extract important headers
        subject = EmailParser._get_header(headers, 'subject')
        from_email = EmailParser._get_header(headers, 'from')
        to_email = EmailParser._get_header(headers, 'to')
        date = EmailParser._get_header(headers, 'date')
        
        # Extract body
        body = EmailParser._extract_body(message['payload'])
        
        # Get labels
        labels = message.get('labelIds', [])
        
        # Get thread ID
        thread_id = message.get('threadId', '')
        
        return {
            'id': message['id'],
            'thread_id': thread_id,
            'subject': subject,
            'from': from_email,
            'to': to_email,
            'date': date,
            'labels': labels,
            'body': body,
            'snippet': message.get('snippet', ''),
            'internal_date': message.get('internalDate', ''),
        }
    
    @staticmethod
    def _get_header(headers: list, name: str) -> str:
        """Extract header value by name"""
        return next(
            (h['value'] for h in headers if h['name'].lower() == name.lower()), 
            ''
        )
    
    @staticmethod
    def _extract_body(payload: Dict) -> str:
        """
        Extract email body from message payload
        
        Args:
            payload: Message payload from Gmail API
            
        Returns:
            Email body text
        """
        body = ""
        
        # Check if there's a direct body
        if 'body' in payload and 'data' in payload['body']:
            return EmailParser._decode_body(payload['body']['data'])
        
        # Check for parts (multipart emails)
        if 'parts' in payload:
            body = EmailParser._extract_from_parts(payload['parts'])
        
        return body
    
    @staticmethod
    def _extract_from_parts(parts: list) -> str:
        """Extract body from email parts"""
        body = ""
        
        for part in parts:
            mime_type = part.get('mimeType', '')
            
            # Prefer plain text, but accept HTML
            if mime_type == 'text/plain':
                if 'data' in part['body']:
                    body = EmailParser._decode_body(part['body']['data'])
                    break
            elif mime_type == 'text/html' and not body:
                if 'data' in part['body']:
                    body = EmailParser._decode_body(part['body']['data'])
            
            # Recursively check nested parts
            elif 'parts' in part:
                nested_body = EmailParser._extract_from_parts(part['parts'])
                if nested_body:
                    body = nested_body
        
        return body
    
    @staticmethod
    def _decode_body(data: str) -> str:
        """Decode base64 encoded body"""
        try:
            return base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')
        except Exception:
            return ""
