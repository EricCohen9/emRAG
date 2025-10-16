"""
Gmail OAuth2 Authentication Module
Handles authentication and credential management
"""

import pickle
from pathlib import Path
from typing import Optional

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


class GmailAuthenticator:
    """Handle Gmail OAuth2 authentication"""
    
    def __init__(
        self, 
        credentials_path: Path,
        token_path: Path,
        scopes: list[str]
    ):
        """
        Initialize authenticator
        
        Args:
            credentials_path: Path to OAuth credentials.json
            token_path: Path to save/load token.pickle
            scopes: List of Gmail API scopes
        """
        self.credentials_path = credentials_path
        self.token_path = token_path
        self.scopes = scopes
        self.creds: Optional[Credentials] = None
    
    def authenticate(self, use_manual: bool = False) -> bool:
        """
        Authenticate with Gmail API
        
        Args:
            use_manual: Use manual code entry instead of local server
            
        Returns:
            True if authentication successful, False otherwise
        """
        # Load existing credentials if available
        if self._load_saved_credentials():
            print("✅ Using saved credentials")
            return True
        
        # Refresh expired credentials
        if self.creds and self.creds.expired and self.creds.refresh_token:
            return self._refresh_credentials()
        
        # New authentication required
        return self._new_authentication(use_manual)
    
    def _load_saved_credentials(self) -> bool:
        """Load credentials from token file"""
        if not self.token_path.exists():
            return False
        
        try:
            with open(self.token_path, 'rb') as token:
                self.creds = pickle.load(token)
            return self.creds and self.creds.valid
        except Exception as e:
            print(f"⚠️  Could not load saved credentials: {e}")
            return False
    
    def _refresh_credentials(self) -> bool:
        """Refresh expired credentials"""
        try:
            print("🔄 Refreshing expired credentials...")
            self.creds.refresh(Request())
            self._save_credentials()
            print("✅ Credentials refreshed")
            return True
        except Exception as e:
            print(f"❌ Failed to refresh credentials: {e}")
            return False
    
    def _new_authentication(self, use_manual: bool) -> bool:
        """Perform new OAuth authentication"""
        if not self.credentials_path.exists():
            self._print_setup_instructions()
            return False
        
        print("🔐 Starting OAuth2 authentication flow...")
        
        try:
            flow = InstalledAppFlow.from_client_secrets_file(
                str(self.credentials_path), 
                self.scopes
            )
            
            if use_manual:
                self.creds = self._manual_auth(flow)
            else:
                self.creds = self._browser_auth(flow)
            
            if self.creds:
                self._save_credentials()
                print("✅ Authentication successful! Credentials saved.")
                return True
            
            return False
            
        except KeyboardInterrupt:
            print("\n\n❌ Authentication cancelled by user")
            return False
        except Exception as e:
            print(f"❌ Authentication failed: {e}")
            return False
    
    def _browser_auth(self, flow: InstalledAppFlow) -> Optional[Credentials]:
        """Authenticate using local browser"""
        try:
            print("Your browser will open for authentication.")
            print("\n⏳ Waiting for authorization...")
            print("Complete the authorization in your browser.")
            print("If nothing happens, press Ctrl+C and run with --manual flag\n")
            
            creds = flow.run_local_server(
                port=0,
                success_message='✅ Authentication successful! You can close this window.',
                open_browser=True,
                authorization_prompt_message=""
            )
            return creds
            
        except Exception as e:
            print(f"\n⚠️  Browser method failed: {str(e)[:100]}")
            print("\n🔄 Switching to manual code entry method...")
            return self._manual_auth(flow)
    
    def _manual_auth(self, flow: InstalledAppFlow) -> Optional[Credentials]:
        """Authenticate using manual code entry"""
        try:
            print("\n📋 Manual authentication mode")
            print("=" * 60)
            
            auth_url, _ = flow.authorization_url(prompt='consent')
            print(f"\n🔗 Please visit this URL to authorize:\n\n{auth_url}\n")
            print("After authorizing, you'll be redirected to a URL.")
            print("Copy the ENTIRE URL from your browser's address bar and paste it here.\n")
            
            code = input("Enter the full redirect URL: ").strip()
            flow.fetch_token(code=code)
            return flow.credentials
            
        except Exception as e:
            print(f"❌ Manual authentication failed: {e}")
            return None
    
    def _save_credentials(self):
        """Save credentials to token file"""
        try:
            with open(self.token_path, 'wb') as token:
                pickle.dump(self.creds, token)
        except Exception as e:
            print(f"⚠️  Could not save credentials: {e}")
            print("You'll need to authenticate again next time.")
    
    def _print_setup_instructions(self):
        """Print setup instructions for missing credentials"""
        print(f"❌ Credentials file not found at: {self.credentials_path}")
        print("\n📋 To get credentials:")
        print("1. Go to https://console.cloud.google.com/")
        print("2. Create/select a project")
        print("3. Enable Gmail API")
        print("4. Create OAuth 2.0 credentials (Desktop app)")
        print("5. Download and save as config/credentials.json")
    
    def get_service(self):
        """
        Build and return Gmail API service
        
        Returns:
            Gmail API service object or None
        """
        if not self.creds:
            print("❌ Not authenticated. Call authenticate() first.")
            return None
        
        try:
            return build('gmail', 'v1', credentials=self.creds)
        except Exception as e:
            print(f"❌ Failed to build Gmail service: {e}")
            return None
