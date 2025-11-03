import streamlit as st
import json
import os
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
import config

def get_oauth_flow():
    """Initialize OAuth flow with Google using JSON config"""
    try:
        # First try to load from JSON file directly
        if os.path.exists('client_secret.json'):
            with open('client_secret.json', 'r') as f:
                client_config = json.load(f)
            
            flow = Flow.from_client_config(
                client_config,
                scopes=[
                    "https://www.googleapis.com/auth/documents.readonly",
                    "https://www.googleapis.com/auth/drive.metadata.readonly"
                ],
                redirect_uri=config.GOOGLE_REDIRECT_URI
            )
            return flow
        
        # Fall back to manual config
        if not config.GOOGLE_CLIENT_ID or not config.GOOGLE_CLIENT_SECRET:
            st.error("Google OAuth credentials not found. Please check your client_secret.json or .env file.")
            return None
            
        flow = Flow.from_client_config(
            {
                "web": {
                    "client_id": config.GOOGLE_CLIENT_ID,
                    "client_secret": config.GOOGLE_CLIENT_SECRET,
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                    "redirect_uris": [config.GOOGLE_REDIRECT_URI]
                }
            },
            scopes=[
                "https://www.googleapis.com/auth/documents.readonly",
                "https://www.googleapis.com/auth/drive.metadata.readonly"
            ],
            redirect_uri=config.GOOGLE_REDIRECT_URI
        )
        return flow
        
    except Exception as e:
        st.error(f"Error setting up OAuth: {e}")
        return None

def get_google_service(service_name, version, credentials):
    """Build Google service client"""
    try:
        return build(service_name, version, credentials=credentials)
    except Exception as e:
        st.error(f"Error building {service_name} service: {e}")
        return None

def get_docs_service(credentials):
    """Build Google Docs service"""
    return get_google_service('docs', 'v1', credentials)

def get_drive_service(credentials):
    """Build Google Drive service"""
    return get_google_service('drive', 'v3', credentials)

def is_user_authenticated():
    """Check if user is authenticated"""
    return 'credentials' in st.session_state and st.session_state.credentials is not None

def get_credentials_from_session():
    """Convert session credentials back to Credentials object"""
    if not is_user_authenticated():
        return None
        
    creds_dict = st.session_state.credentials
    try:
        return Credentials(
            token=creds_dict['token'],
            refresh_token=creds_dict.get('refresh_token'),
            token_uri=creds_dict['token_uri'],
            client_id=creds_dict['client_id'],
            client_secret=creds_dict['client_secret'],
            scopes=creds_dict['scopes']
        )
    except Exception as e:
        st.error(f"Error recreating credentials: {e}")
        return None

def logout():
    """Clear session state and logout user"""
    for key in list(st.session_state.keys()):
        del st.session_state[key]