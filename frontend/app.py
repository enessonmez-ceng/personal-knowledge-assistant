# Personal Knowledge Assistant - Streamlit UI
import streamlit as st
import sys
import os

# Add backend modules to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from chunking import process_uploaded_file, add_to_vectorstore
from agent import query_with_history, ChatMemory

# === PAGE CONFIG ===
st.set_page_config(
    page_title="Personal Knowledge Assistant",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# === CUSTOM CSS ===
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 1rem;
    }
    .upload-box {
        border: 2px dashed #667eea;
        border-radius: 10px;
        padding: 2rem;
        text-align: center;
        background: linear-gradient(135deg, #f5f7fa 0%, #e4e8ec 100%);
    }
    .success-msg {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
    .user-message {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        margin-left: 20%;
    }
    .ai-message {
        background: linear-gradient(135deg, #f5f7fa 0%, #e4e8ec 100%);
        color: #333;
        margin-right: 20%;
    }
    .source-card {
        background: #fff;
        border: 1px solid #e0e0e0;
        border-radius: 8px;
        padding: 0.8rem;
        margin: 0.5rem 0;
        font-size: 0.85rem;
    }
</style>
""", unsafe_allow_html=True)

# === SESSION STATE ===
if "chat_memory" not in st.session_state:
    st.session_state.chat_memory = ChatMemory(max_messages=10)

if "messages" not in st.session_state:
    st.session_state.messages = []

if "docs_uploaded" not in st.session_state:
    st.session_state.docs_uploaded = 0

# === SIDEBAR ===
with st.sidebar:
    st.markdown("## 📤 Upload Documents")
    
    uploaded_files = st.file_uploader(
        "Upload PDF, TXT, or DOCX files",
        type=['pdf', 'txt', 'docx'],
        accept_multiple_files=True,
        help="Maximum 200MB per file"
    )
    
    if uploaded_files:
        if st.button("📥 Process Documents", type="primary", use_container_width=True):
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            for i, file in enumerate(uploaded_files):
                status_text.text(f"Processing: {file.name}")
                
                try:
                    # Process the file
                    chunks = process_uploaded_file(
                        file_bytes=file.getvalue(),
                        filename=file.name
                    )
                    
                    # Add to vector store
                    add_to_vectorstore(chunks)
                    st.session_state.docs_uploaded += 1
                    
                except Exception as e:
                    st.error(f"❌ Error ({file.name}): {str(e)}")
                
                progress_bar.progress((i + 1) / len(uploaded_files))
            
            status_text.empty()
            progress_bar.empty()
            st.success(f"✅ {len(uploaded_files)} file(s) successfully processed!")
    
    st.divider()
    
    # Statistics
    st.markdown("### 📊 Statistics")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Files Uploaded", st.session_state.docs_uploaded)
    with col2:
        st.metric("Messages", len(st.session_state.messages))
    
    st.divider()
    
    # Clear chat button
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.chat_memory.clear()
        st.rerun()

# === MAIN CONTENT ===
st.markdown('<h1 class="main-header">🧠 Personal Knowledge Assistant</h1>', unsafe_allow_html=True)
st.markdown(
    '<p style="text-align: center; color: #666;">Upload your documents and ask questions!</p>',
    unsafe_allow_html=True
)

st.divider()

# === CHAT CONTAINER ===
chat_container = st.container()

with chat_container:
    for message in st.session_state.messages:
        if message["role"] == "user":
            with st.chat_message("user", avatar="👤"):
                st.markdown(message["content"])
        else:
            with st.chat_message("assistant", avatar="🧠"):
                st.markdown(message["content"])
                
                # Show sources
                if "sources" in message and message["sources"]:
                    with st.expander("📚 Sources", expanded=False):
                        for source in message["sources"]:
                            st.markdown(f"""
                            <div class="source-card">
                                <strong>📄 {source['source']}</strong>
                                {f" | Page: {source['page']}" if source.get('page') else ""}
                                <br><small>{source.get('content_preview', '')}</small>
                            </div>
                            """, unsafe_allow_html=True)

# === CHAT INPUT ===
if prompt := st.chat_input("Ask a question..."):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.session_state.chat_memory.add_message("human", prompt)
    
    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)
    
    # AI response
    with st.chat_message("assistant", avatar="🧠"):
        with st.spinner("Thinking..."):
            try:
                result = query_with_history(
                    question=prompt,
                    chat_history=st.session_state.chat_memory.get_history()
                )
                
                answer = result["answer"]
                sources = result["sources"]
                
                st.markdown(answer)
                
                # Show sources
                if sources:
                    with st.expander("📚 Sources", expanded=False):
                        for source in sources:
                            st.markdown(f"""
                            <div class="source-card">
                                <strong>📄 {source['source']}</strong>
                                {f" | Page: {source['page']}" if source.get('page') else ""}
                                <br><small>{source.get('content_preview', '')}</small>
                            </div>
                            """, unsafe_allow_html=True)
                
                # Add to session state
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                })
                st.session_state.chat_memory.add_message("ai", answer)
                
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")

# === FOOTER ===
st.divider()
st.markdown(
    '<p style="text-align: center; color: #999; font-size: 0.8rem;">Personal Knowledge Assistant | Powered by LangChain & OpenAI</p>',
    unsafe_allow_html=True
)
