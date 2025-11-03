import streamlit as st
from auth import get_oauth_flow, is_user_authenticated, logout, get_credentials_from_session
from google_docs import list_google_docs, get_selected_docs_content
from chatbot_brain import RAGPipeline
import config

st.set_page_config(
    page_title="DocuMind AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
    :root {
        --primary: #4F46E5;
        --primary-light: #6366F1;
        --secondary: #10B981;
        --bg-primary: #FFFFFF;
        --bg-secondary: #F9FAFB;
        --bg-tertiary: #F3F4F6;
        --text-primary: #111827;
        --text-secondary: #6B7280;
        --border: #E5E7EB;
        --shadow: rgba(0, 0, 0, 0.1);
        --card-hover: rgba(79, 70, 229, 0.05);
    }
    
    [data-theme="dark"] {
        --primary: #6366F1;
        --primary-light: #818CF8;
        --secondary: #34D399;
        --bg-primary: #0F172A;
        --bg-secondary: #1E293B;
        --bg-tertiary: #334155;
        --text-primary: #F1F5F9;
        --text-secondary: #94A3B8;
        --border: #334155;
        --shadow: rgba(0, 0, 0, 0.3);
        --card-hover: rgba(99, 102, 241, 0.1);
    }

    .main {
        background-color: var(--bg-primary) !important;
        color: var(--text-primary) !important;
    }

    .stApp {
        background-color: var(--bg-primary) !important;
    }

    [data-testid="stAppViewContainer"] {
        background-color: var(--bg-primary) !important;
    }

    [data-testid="stHeader"] {
        background-color: var(--bg-primary) !important;
    }

    section[data-testid="stSidebar"] {
        background-color: var(--bg-secondary) !important;
    }

    .hero-container {
        text-align: center;
        padding: 3rem 2rem;
        background: linear-gradient(135deg, var(--primary) 0%, var(--primary-light) 100%);
        border-radius: 20px;
        margin-bottom: 2rem;
        box-shadow: 0 10px 40px var(--shadow);
    }

    .hero-title {
        font-size: 3.5rem;
        font-weight: 800;
        color: white;
        margin-bottom: 0.5rem;
        text-shadow: 0 2px 10px rgba(0,0,0,0.2);
    }

    .hero-subtitle {
        font-size: 1.25rem;
        color: rgba(255, 255, 255, 0.95);
        font-weight: 400;
    }

    .modern-card {
        background-color: var(--bg-secondary);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 2rem;
        margin: 1rem 0;
        box-shadow: 0 4px 6px var(--shadow);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }

    .modern-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 24px var(--shadow);
        background-color: var(--card-hover);
    }

    .login-card {
        background: var(--bg-secondary);
        border: 1px solid var(--border);
        border-radius: 20px;
        padding: 2.5rem;
        text-align: center;
        box-shadow: 0 8px 32px var(--shadow);
        max-width: 500px;
        margin: 2rem auto;
    }

    .google-btn {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        gap: 12px;
        background: white;
        color: #1f2937;
        border: 2px solid var(--border);
        border-radius: 12px;
        padding: 14px 32px;
        font-size: 1.1rem;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.3s ease;
        text-decoration: none;
        width: 100%;
        margin: 1.5rem 0;
    }

    .google-btn:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(66, 133, 244, 0.3);
        border-color: #4285f4;
    }

    .status-badge {
        display: inline-block;
        padding: 8px 16px;
        border-radius: 20px;
        font-size: 0.9rem;
        font-weight: 600;
        margin: 0.5rem;
    }

    .badge-success {
        background: rgba(16, 185, 129, 0.1);
        color: var(--secondary);
        border: 1px solid var(--secondary);
    }

    .badge-warning {
        background: rgba(245, 158, 11, 0.1);
        color: #F59E0B;
        border: 1px solid #F59E0B;
    }

    .metric-box {
        background: var(--bg-secondary);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 1.5rem;
        text-align: center;
        transition: all 0.3s ease;
    }

    .metric-box:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 16px var(--shadow);
    }

    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        color: var(--primary);
        margin: 0;
    }

    .metric-label {
        font-size: 0.9rem;
        color: var(--text-secondary);
        margin-top: 0.5rem;
    }

    .chat-message {
        padding: 1rem 1.5rem;
        border-radius: 16px;
        margin: 1rem 0;
        max-width: 85%;
        animation: slideIn 0.3s ease;
    }

    @keyframes slideIn {
        from {
            opacity: 0;
            transform: translateY(10px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    .chat-user {
        background: linear-gradient(135deg, var(--primary), var(--primary-light));
        color: white;
        margin-left: auto;
        border-radius: 16px 16px 4px 16px;
    }

    .chat-assistant {
        background: var(--bg-secondary);
        color: var(--text-primary);
        border: 1px solid var(--border);
        border-radius: 16px 16px 16px 4px;
    }

    .stButton button {
        border-radius: 10px;
        font-weight: 600;
        border: none;
        transition: all 0.3s ease;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    }

    .stButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.25);
    }

    .stButton button[kind="primary"] {
        box-shadow: 0 6px 16px rgba(79, 70, 229, 0.4);
    }

    .stButton button[kind="primary"]:hover {
        box-shadow: 0 10px 24px rgba(79, 70, 229, 0.5);
    }

    .stButton button[kind="secondary"] {
        background-color: #EF4444 !important;
        color: white !important;
        box-shadow: 0 4px 12px rgba(239, 68, 68, 0.3);
    }

    .stButton button[kind="secondary"]:hover {
        background-color: #DC2626 !important;
        box-shadow: 0 8px 20px rgba(239, 68, 68, 0.4);
    }

    div[data-testid="column"]:has(button[key*="theme_toggle"]) button {
        background: var(--bg-secondary) !important;
        border: 2px solid var(--border) !important;
        border-radius: 50% !important;
        width: 50px !important;
        height: 50px !important;
        font-size: 1.5rem !important;
        padding: 0 !important;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2) !important;
        color: var(--text-primary) !important;
    }

    div[data-testid="column"]:has(button[key*="theme_toggle"]) button:hover {
        transform: scale(1.1) !important;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.3) !important;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: transparent;
    }

    .stTabs [data-baseweb="tab"] {
        background: var(--bg-secondary);
        border-radius: 10px;
        border: 1px solid var(--border);
        color: var(--text-primary);
    }

    .stTabs [aria-selected="true"] {
        background: var(--primary) !important;
        color: white !important;
    }

    .stChatInput textarea {
        border-radius: 12px !important;
        border: 2px solid var(--border) !important;
        background-color: var(--bg-secondary) !important;
        color: var(--text-primary) !important;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1) !important;
        font-size: 1rem !important;
    }

    .stChatInput textarea:focus {
        border-color: var(--primary) !important;
        box-shadow: 0 6px 20px rgba(79, 70, 229, 0.2) !important;
    }

    .stChatInput button {
        background: linear-gradient(135deg, #4F46E5, #6366F1) !important;
        color: white !important;
        border-radius: 12px !important;
        box-shadow: 0 6px 20px rgba(79, 70, 229, 0.6) !important;
        padding: 12px 24px !important;
        font-weight: 700 !important;
        font-size: 1.1rem !important;
        border: 2px solid #6366F1 !important;
    }

    .stChatInput button:hover {
        box-shadow: 0 10px 30px rgba(79, 70, 229, 0.8) !important;
        transform: translateY(-3px) scale(1.05) !important;
        background: linear-gradient(135deg, #6366F1, #818CF8) !important;
    }

    .stChatInput button svg {
        width: 24px !important;
        height: 24px !important;
    }

    .features-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 1.5rem;
        margin: 2rem 0;
    }

    @media (max-width: 1200px) {
        .features-grid {
            grid-template-columns: repeat(2, 1fr);
        }
    }

    @media (max-width: 768px) {
        .features-grid {
            grid-template-columns: 1fr;
        }
    }

    .feature-card {
        background: var(--bg-secondary);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 1.5rem;
        text-align: center;
        transition: all 0.3s ease;
        height: 100%;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
    }

    .feature-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 8px 20px var(--shadow);
    }

    .feature-icon {
        font-size: 2.5rem;
        margin-bottom: 1rem;
    }

    .feature-card h3 {
        font-size: 1.1rem;
        margin: 0.5rem 0;
        min-height: 2rem;
        display: flex;
        align-items: center;
        justify-content: center;
    }

    .feature-card p {
        font-size: 0.9rem;
        margin: 0;
        min-height: 3rem;
        display: flex;
        align-items: center;
        justify-content: center;
    }

    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }

    ::-webkit-scrollbar-track {
        background: var(--bg-tertiary);
        border-radius: 4px;
    }

    ::-webkit-scrollbar-thumb {
        background: var(--primary);
        border-radius: 4px;
    }

    ::-webkit-scrollbar-thumb:hover {
        background: var(--primary-light);
    }

    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    defaults = {
        'credentials': None,
        'selected_docs': [],
        'rag_pipeline': RAGPipeline(),
        'chat_history': [],
        'docs_list': None,
        'knowledge_base_ready': False,
        'dark_mode': False,
        'toggle_key': 0
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

def apply_theme():
    theme = "dark" if st.session_state.dark_mode else "light"
    st.markdown(f"""
    <style>
        html, body, .stApp, .main, [data-testid="stAppViewContainer"] {{
            background-color: {'#0F172A' if theme == 'dark' else '#FFFFFF'} !important;
            color: {'#F1F5F9' if theme == 'dark' else '#111827'} !important;
        }}
    </style>
    <script>
        (function() {{
            document.documentElement.setAttribute('data-theme', '{theme}');
            document.body.setAttribute('data-theme', '{theme}');
            
            // Force immediate style update
            const style = document.createElement('style');
            style.innerHTML = `
                * {{
                    transition: background-color 0.3s ease, color 0.3s ease !important;
                }}
            `;
            document.head.appendChild(style);
        }})();
    </script>
    """, unsafe_allow_html=True)

def create_theme_toggle():
    icon = "🌙" if not st.session_state.dark_mode else "☀️"
    if st.button(icon, key=f"theme_toggle_{st.session_state.get('toggle_key', 0)}", type="secondary"):
        st.session_state.dark_mode = not st.session_state.dark_mode
        st.session_state.toggle_key = st.session_state.get('toggle_key', 0) + 1
        st.rerun()

def show_login_section():
    apply_theme()
    
    col1, col2, col3 = st.columns([6, 1, 1])
    with col3:
        create_theme_toggle()
    
    config_errors = config.validate_config()
    if config_errors:
        st.error("⚠️ Configuration Error")
        for error in config_errors:
            st.error(f"❌ {error}")
        with st.expander("📖 Setup Instructions"):
            st.code("""
GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret  
OPENAI_API_KEY=your_openai_api_key
SECRET_KEY=any-random-string
            """, language="bash")
        return

    st.markdown("""
    <div class="hero-container">
        <div class="hero-title">🤖 DocuMind AI</div>
        <div class="hero-subtitle">Transform Your Google Docs into Intelligent Conversations</div>
    </div>
    """, unsafe_allow_html=True)

    flow = get_oauth_flow()
    if flow:
        authorization_url, state = flow.authorization_url(
            access_type='offline',
            include_granted_scopes='true',
            prompt='consent'
        )
        
        st.markdown("""
        <div class="login-card">
            <h2 style="margin-bottom: 1rem; color: var(--text-primary);">Get Started</h2>
            <p style="color: var(--text-secondary); margin-bottom: 1.5rem;">
                Connect your Google account to analyze your documents with AI
            </p>
        """, unsafe_allow_html=True)
        
        st.markdown(f"""
            <a href="{authorization_url}" target="_self" class="google-btn">
                <svg width="20" height="20" viewBox="0 0 24 24">
                    <path fill="#4285f4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/>
                    <path fill="#34a853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
                    <path fill="#fbbc05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"/>
                    <path fill="#ea4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"/>
                </svg>
                Continue with Google
            </a>
            <p style="font-size: 0.85rem; color: var(--text-secondary); margin-top: 1rem;">
                🔒 Secure OAuth 2.0 • Read-only access • No data stored
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="features-grid">', unsafe_allow_html=True)
    
    features = [
        ("🔍", "Smart Search", "Find information instantly across all documents"),
        ("💬", "Natural Chat", "Ask questions in plain English"),
        ("⚡", "Real-time", "Get answers in seconds"),
        ("🔒", "Secure", "Your data stays private")
    ]
    
    cols = st.columns(4)
    for col, (icon, title, desc) in zip(cols, features):
        with col:
            st.markdown(f"""
            <div class="feature-card">
                <div class="feature-icon">{icon}</div>
                <h3 style="color: var(--text-primary); margin: 0.5rem 0;">{title}</h3>
                <p style="color: var(--text-secondary); font-size: 0.9rem;">{desc}</p>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    query_params = st.query_params
    if 'code' in query_params:
        try:
            with st.spinner("🔐 Authenticating..."):
                auth_code = query_params['code'][0] if isinstance(query_params['code'], list) else query_params['code']
                flow.fetch_token(code=auth_code)
                credentials = flow.credentials
                
                st.session_state.credentials = {
                    'token': credentials.token,
                    'refresh_token': credentials.refresh_token,
                    'token_uri': credentials.token_uri,
                    'client_id': credentials.client_id,
                    'client_secret': credentials.client_secret,
                    'scopes': credentials.scopes
                }
                
                st.query_params.clear()
                st.success("✅ Successfully authenticated!")
                st.rerun()
        except Exception as e:
            st.error(f"❌ Authentication failed: {str(e)}")

def show_main_application():
    apply_theme()
    
    col1, col2, col3 = st.columns([4, 1, 1])
    with col1:
        st.markdown("# 🤖 DocuMind AI")
    with col2:
        create_theme_toggle()
    with col3:
        if st.button("🚪 Logout", use_container_width=True, type="secondary"):
            logout()
            st.rerun()
    
    st.markdown("---")
    
    credentials = get_credentials_from_session()
    if not credentials:
        st.error("Authentication error. Please sign in again.")
        logout()
        return
    
    tab1, tab2 = st.tabs(["📚 Documents", "💬 Chat"])
    
    with tab1:
        show_document_management(credentials)
    
    with tab2:
        show_chat_interface()

def show_document_management(credentials):
    col1, col2, col3, col4 = st.columns(4)
    
    total_docs = len(st.session_state.docs_list) if st.session_state.docs_list else 0
    
    with col1:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-value">{total_docs}</div>
            <div class="metric-label">Total Docs</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-value">{len(st.session_state.selected_docs)}</div>
            <div class="metric-label">Selected</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        status = "✅" if st.session_state.knowledge_base_ready else "⏳"
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-value">{status}</div>
            <div class="metric-label">Status</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        if st.button("🔄 Refresh", use_container_width=True):
            st.session_state.docs_list = None
            st.session_state.knowledge_base_ready = False
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    
    st.markdown('<div class="modern-card">', unsafe_allow_html=True)
    st.subheader("📋 Select Documents")
    
    if st.session_state.docs_list is None:
        with st.spinner("🔍 Loading documents..."):
            st.session_state.docs_list = list_google_docs(credentials)
    
    if not st.session_state.docs_list:
        st.info("📝 No documents found. Create some Google Docs first!")
        st.markdown('</div>', unsafe_allow_html=True)
        return
    
    doc_options = {f"{doc['name']}": doc['id'] for doc in st.session_state.docs_list}
    
    selected_doc_names = st.multiselect(
        "Choose documents:",
        options=list(doc_options.keys()),
        placeholder="Select one or more documents..."
    )
    
    selected_doc_ids = [doc_options[name] for name in selected_doc_names]
    
    if st.button("🚀 Build Knowledge Base", type="primary", use_container_width=True):
        if selected_doc_ids:
            with st.spinner("📊 Processing documents..."):
                documents_content = get_selected_docs_content(
                    credentials, 
                    selected_doc_ids,
                    st.session_state.docs_list
                )
                
                if documents_content:
                    success = st.session_state.rag_pipeline.create_knowledge_base(documents_content)
                    if success:
                        st.session_state.selected_docs = selected_doc_ids
                        st.session_state.knowledge_base_ready = True
                        st.success("✅ Knowledge base ready!")
                        st.balloons()
                    else:
                        st.error("❌ Failed to build knowledge base")
                else:
                    st.error("❌ Could not extract content")
        else:
            st.warning("⚠️ Please select at least one document")
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    if st.session_state.knowledge_base_ready:
        st.markdown(f'<div class="status-badge badge-success">✅ {len(st.session_state.selected_docs)} document(s) loaded</div>', unsafe_allow_html=True)

def show_chat_interface():
    if not st.session_state.knowledge_base_ready:
        st.markdown('<div class="modern-card">', unsafe_allow_html=True)
        st.info("📚 Please build a knowledge base first in the Documents tab!")
        st.markdown('</div>', unsafe_allow_html=True)
        return
    
    st.markdown(f'<div class="status-badge badge-success">✅ Ready to chat with {len(st.session_state.selected_docs)} document(s)</div>', unsafe_allow_html=True)
    
    st.markdown("### 💡 Quick Questions")
    col1, col2, col3 = st.columns(3)
    
    quick_questions = [
        ("📋 Summarize", "Summarize the main points from my documents"),
        ("🔍 Key topics", "What are the key topics covered?"),
        ("📊 Insights", "What are the main insights?")
    ]
    
    for col, (label, question) in zip([col1, col2, col3], quick_questions):
        with col:
            if st.button(label, use_container_width=True):
                st.session_state.chat_history.append({"role": "user", "content": question})
                process_user_question(question)
    
    st.markdown("### 💬 Conversation")
    for message in st.session_state.chat_history:
        if message["role"] == "user":
            st.markdown(f'<div class="chat-message chat-user">👤 {message["content"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="chat-message chat-assistant">🤖 {message["content"]}</div>', unsafe_allow_html=True)
    
    if prompt := st.chat_input("Ask a question about your documents..."):
        st.session_state.chat_history.append({"role": "user", "content": prompt})
        process_user_question(prompt)
        st.rerun()

def process_user_question(question):
    with st.spinner("🔍 Thinking..."):
        doc_response, found_in_docs = st.session_state.rag_pipeline.query_documents(question)
        
        if found_in_docs and doc_response:
            response = doc_response
        else:
            response = st.session_state.rag_pipeline.query_general_knowledge(question)
        
        st.session_state.chat_history.append({
            "role": "assistant", 
            "content": response
        })
    
    st.rerun()

def main():
    initialize_session_state()
    apply_theme()
    
    if not is_user_authenticated():
        show_login_section()
    else:
        show_main_application()

if __name__ == "__main__":
    main()