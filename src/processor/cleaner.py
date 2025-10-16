"""
Email Cleaner Module
Cleans email content by removing HTML, signatures, quoted text, etc.
"""

import re
from typing import Dict, Optional
from bs4 import BeautifulSoup
import html2text


class EmailCleaner:
    """Clean email content for processing"""
    
    def __init__(self, config: Dict = None):
        """
        Initialize email cleaner
        
        Args:
            config: Configuration dictionary with cleaning options
        """
        self.config = config or {}
        
        # HTML to text converter
        self.html_converter = html2text.HTML2Text()
        self.html_converter.ignore_links = False
        self.html_converter.ignore_images = True
        self.html_converter.body_width = 0  # No wrapping
        
        # Signature patterns (common email signatures)
        self.signature_patterns = [
            r'\n--\s*\n',  # Standard signature delimiter
            r'\nSent from my iPhone',
            r'\nSent from my Android',
            r'\nGet Outlook for \w+',
            r'\nSent from Mail for Windows',
            r'\n_{3,}',  # Underscores
            r'\nBest regards,?\n',
            r'\nBest,?\n',
            r'\nThanks,?\n',
            r'\nRegards,?\n',
            r'\nSincerely,?\n',
        ]
        
        # Quote patterns (email replies/forwards)
        self.quote_patterns = [
            r'\n>+.*',  # Lines starting with >
            r'\nOn .* wrote:.*',  # "On [date] [person] wrote:"
            r'\nFrom:.*\nSent:.*\nTo:.*',  # Forward headers
            r'\n_{5,}\n.*From:.*',  # Outlook-style forwards
        ]
    
    def clean(
        self, 
        email_body: str, 
        remove_signatures: bool = True,
        remove_quotes: bool = True,
        convert_html: bool = True
    ) -> str:
        """
        Clean email body
        
        Args:
            email_body: Raw email body text
            remove_signatures: Remove email signatures
            remove_quotes: Remove quoted/replied text
            convert_html: Convert HTML to plain text
            
        Returns:
            Cleaned email text
        """
        if not email_body:
            return ""
        
        text = email_body
        
        # Convert HTML to text if needed
        if convert_html and self._is_html(text):
            text = self._html_to_text(text)
        
        # Remove quotes (do this before signatures)
        if remove_quotes:
            text = self._remove_quotes(text)
        
        # Remove signatures
        if remove_signatures:
            text = self._remove_signatures(text)
        
        # Clean up whitespace
        text = self._clean_whitespace(text)
        
        return text.strip()
    
    def _is_html(self, text: str) -> bool:
        """Check if text contains HTML"""
        # Simple heuristic: check for common HTML tags
        html_indicators = ['<html', '<body', '<div', '<p>', '<br', '<span']
        text_lower = text.lower()
        return any(indicator in text_lower for indicator in html_indicators)
    
    def _html_to_text(self, html: str) -> str:
        """
        Convert HTML to clean plain text
        
        Args:
            html: HTML string
            
        Returns:
            Plain text
        """
        try:
            # Use html2text for better conversion
            text = self.html_converter.handle(html)
            
            # Fallback to BeautifulSoup if html2text fails
            if not text or len(text) < 10:
                soup = BeautifulSoup(html, 'lxml')
                text = soup.get_text(separator='\n')
            
            return text
        except Exception:
            # Last resort: use BeautifulSoup
            try:
                soup = BeautifulSoup(html, 'lxml')
                return soup.get_text(separator='\n')
            except Exception:
                return html
    
    def _remove_signatures(self, text: str) -> str:
        """
        Remove email signatures
        
        Args:
            text: Email text
            
        Returns:
            Text without signatures
        """
        for pattern in self.signature_patterns:
            # Find the first occurrence and truncate
            match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
            if match:
                text = text[:match.start()]
                break  # Stop at first signature marker
        
        return text
    
    def _remove_quotes(self, text: str) -> str:
        """
        Remove quoted/replied text
        
        Args:
            text: Email text
            
        Returns:
            Text without quotes
        """
        # Remove lines starting with >
        lines = text.split('\n')
        cleaned_lines = []
        in_quote_block = False
        
        for line in lines:
            # Check if line is a quote
            if line.strip().startswith('>'):
                in_quote_block = True
                continue
            
            # Check for quote headers
            is_quote_header = False
            for pattern in self.quote_patterns:
                if re.match(pattern, '\n' + line, re.IGNORECASE):
                    is_quote_header = True
                    in_quote_block = True
                    break
            
            if is_quote_header:
                continue
            
            # If we hit a non-quote line, stop quote block
            if in_quote_block and line.strip():
                # Only reset if line has content
                in_quote_block = False
            
            if not in_quote_block:
                cleaned_lines.append(line)
        
        return '\n'.join(cleaned_lines)
    
    def _clean_whitespace(self, text: str) -> str:
        """
        Clean up excessive whitespace
        
        Args:
            text: Text to clean
            
        Returns:
            Text with normalized whitespace
        """
        # Replace multiple spaces with single space
        text = re.sub(r' +', ' ', text)
        
        # Replace multiple newlines with max 2
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        # Remove trailing whitespace from lines
        lines = [line.rstrip() for line in text.split('\n')]
        text = '\n'.join(lines)
        
        return text
    
    def clean_email_dict(self, email: Dict) -> Dict:
        """
        Clean an email dictionary (from Gmail fetcher)
        
        Args:
            email: Email dictionary with 'body' field
            
        Returns:
            Email dictionary with cleaned body
        """
        cleaned_email = email.copy()
        
        if 'body' in cleaned_email:
            cleaned_email['body_clean'] = self.clean(
                cleaned_email['body'],
                remove_signatures=self.config.get('remove_signatures', True),
                remove_quotes=self.config.get('remove_quoted_text', True)
            )
        
        return cleaned_email
