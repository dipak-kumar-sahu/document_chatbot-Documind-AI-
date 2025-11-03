import streamlit as st
from googleapiclient.errors import HttpError
from auth import get_drive_service, get_docs_service

def list_google_docs(credentials):
    """Fetch all Google Docs from user's account"""
    try:
        if not credentials:
            st.error("❌ No credentials provided")
            return []
            
        drive_service = get_drive_service(credentials)
        if not drive_service:
            st.error("❌ Failed to create Drive service")
            return []
        
        # Query for Google Docs files
        results = drive_service.files().list(
            q="mimeType='application/vnd.google-apps.document'",
            pageSize=100,
            fields="files(id, name, modifiedTime, mimeType)",
            orderBy="modifiedTime desc"
        ).execute()
        
        files = results.get('files', [])
        if files:
            st.success(f"📚 Found {len(files)} Google Docs")
        else:
            st.info("No Google Docs found in your account")
        return files
        
    except HttpError as error:
        st.error(f"Google API error: {error}")
        return []
    except Exception as error:
        st.error(f"Unexpected error: {error}")
        return []

def get_document_content(credentials, document_id, document_name=""):
    """Extract text content from a Google Doc"""
    try:
        docs_service = get_docs_service(credentials)
        if not docs_service:
            st.error(f"❌ Failed to create Docs service for {document_name}")
            return ""
            
        document = docs_service.documents().get(documentId=document_id).execute()
        
        content = []
        # Extract text from document elements
        for element in document.get('body', {}).get('content', []):
            if 'paragraph' in element:
                for paragraph_element in element.get('paragraph', {}).get('elements', []):
                    if 'textRun' in paragraph_element:
                        text = paragraph_element.get('textRun', {}).get('content', '')
                        if text.strip():  # Only add non-empty text
                            content.append(text)
        
        full_content = ''.join(content).strip()
        
        if not full_content:
            st.warning(f"📄 Document '{document_name}' appears to be empty")
            return ""
            
        st.success(f"✅ Successfully read '{document_name}' - {len(full_content)} characters")
        return full_content
        
    except HttpError as error:
        st.error(f"❌ Error reading document '{document_name}': {error}")
        return ""
    except Exception as error:
        st.error(f"❌ Unexpected error with '{document_name}': {error}")
        return ""

def get_selected_docs_content(credentials, selected_docs, docs_list):
    """Get content from all selected documents - SIMPLIFIED"""
    all_content = {}
    
    for doc_id in selected_docs:
        doc_name = next((doc['name'] for doc in docs_list if doc['id'] == doc_id), "Unknown")
        content = get_document_content(credentials, doc_id, doc_name)
        
        if content and content.strip():
            all_content[doc_id] = {
                'name': doc_name,
                'content': content
            }
            st.success(f"✅ {doc_name}")
        else:
            st.warning(f"⚠ No content from {doc_name}")
    
    return all_content