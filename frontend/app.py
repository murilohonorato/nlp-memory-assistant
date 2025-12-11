"""
NLP Memory Assistant - Streamlit Frontend

A chat interface with memory visualization and debugging features.
"""

import streamlit as st
import requests
from datetime import datetime

# Configuration
API_URL = "http://localhost:8000"

# Page configuration
st.set_page_config(
    page_title="NLP Memory Assistant",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .stApp {
        background-color: #0e1117;
    }
    
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        display: flex;
        flex-direction: column;
    }
    
    .user-message {
        background-color: #1e3a5f;
        border-left: 4px solid #3b82f6;
    }
    
    .assistant-message {
        background-color: #1a1a2e;
        border-left: 4px solid #8b5cf6;
    }
    
    .memory-card {
        background-color: #1e1e2e;
        padding: 0.75rem;
        border-radius: 0.5rem;
        margin-bottom: 0.5rem;
        border-left: 3px solid #10b981;
    }
    
    .memory-used {
        background-color: #1e2a1e;
        border-left: 3px solid #22c55e;
    }
    
    .memory-new {
        background-color: #2a1e2e;
        border-left: 3px solid #a855f7;
    }
    
    .similarity-badge {
        background-color: #10b981;
        color: white;
        padding: 0.2rem 0.5rem;
        border-radius: 0.25rem;
        font-size: 0.75rem;
    }
    
    .timestamp {
        color: #6b7280;
        font-size: 0.75rem;
    }
    
    .section-header {
        color: #9ca3af;
        font-size: 0.875rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    """Initialize session state variables."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "conversation_history" not in st.session_state:
        st.session_state.conversation_history = []
    if "last_memories_used" not in st.session_state:
        st.session_state.last_memories_used = []
    if "last_memory_saved" not in st.session_state:
        st.session_state.last_memory_saved = None


def check_api_health():
    """Check if the API is available."""
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        return response.status_code == 200
    except:
        return False


def send_message(user_message: str) -> dict:
    """Send a message to the chat API."""
    try:
        response = requests.post(
            f"{API_URL}/chat",
            json={
                "message": user_message,
                "conversation_history": st.session_state.conversation_history[-10:]
            },
            timeout=60
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": str(e)}


def get_all_memories():
    """Get all stored memories from the API."""
    try:
        response = requests.get(f"{API_URL}/memories", timeout=10)
        response.raise_for_status()
        return response.json()
    except:
        return {"count": 0, "memories": []}


def delete_memory(memory_id: str):
    """Delete a memory by ID."""
    try:
        response = requests.delete(f"{API_URL}/memories/{memory_id}", timeout=10)
        return response.status_code == 200
    except:
        return False


def format_timestamp(iso_timestamp: str) -> str:
    """Format ISO timestamp to readable format."""
    try:
        dt = datetime.fromisoformat(iso_timestamp)
        return dt.strftime("%d/%m/%Y %H:%M")
    except:
        return iso_timestamp


def render_chat_message(role: str, content: str, memories_used: list = None, memory_saved: dict = None):
    """Render a chat message with optional memory info."""
    css_class = "user-message" if role == "user" else "assistant-message"
    icon = "👤" if role == "user" else "🤖"
    
    st.markdown(f"""
    <div class="chat-message {css_class}">
        <div style="font-weight: bold; margin-bottom: 0.5rem;">{icon} {"Você" if role == "user" else "Assistente"}</div>
        <div>{content}</div>
    </div>
    """, unsafe_allow_html=True)


def render_memory_card(memory: dict, show_similarity: bool = False, is_new: bool = False):
    """Render a memory card."""
    css_class = "memory-new" if is_new else ("memory-used" if show_similarity else "memory-card")
    
    similarity_html = ""
    if show_similarity and "similarity" in memory:
        similarity_pct = int(memory["similarity"] * 100)
        similarity_html = f'<span class="similarity-badge">{similarity_pct}% similar</span>'
    
    new_badge = '<span style="background-color: #a855f7; color: white; padding: 0.2rem 0.5rem; border-radius: 0.25rem; font-size: 0.75rem; margin-left: 0.5rem;">NOVA</span>' if is_new else ""
    
    timestamp = format_timestamp(memory.get("created_at", ""))
    
    st.markdown(f"""
    <div class="memory-card {css_class}">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <span>{similarity_html}{new_badge}</span>
            <span class="timestamp">{timestamp}</span>
        </div>
        <div style="margin-top: 0.5rem;">{memory.get("text", "")}</div>
    </div>
    """, unsafe_allow_html=True)


def main():
    """Main application."""
    init_session_state()
    
    # Sidebar - Memory Debug Panel
    with st.sidebar:
        st.markdown("## 🧠 Painel de Memórias")
        
        # API Status
        if check_api_health():
            st.success("✅ API Conectada")
        else:
            st.error("❌ API Offline - Inicie o backend")
            st.code("uvicorn backend.app:app --reload")
            st.stop()
        
        st.divider()
        
        # Last memories used
        st.markdown('<p class="section-header">📎 Memórias Usadas (última resposta)</p>', unsafe_allow_html=True)
        
        if st.session_state.last_memories_used:
            for memory in st.session_state.last_memories_used:
                render_memory_card(memory, show_similarity=True)
        else:
            st.info("Nenhuma memória foi usada ainda")
        
        st.divider()
        
        # New memory saved notification
        if st.session_state.last_memory_saved:
            st.markdown('<p class="section-header">💾 Nova Memória Salva</p>', unsafe_allow_html=True)
            render_memory_card(st.session_state.last_memory_saved, is_new=True)
            st.divider()
        
        # All memories
        st.markdown('<p class="section-header">📚 Todas as Memórias</p>', unsafe_allow_html=True)
        
        memories_data = get_all_memories()
        memories = memories_data.get("memories", [])
        
        st.caption(f"Total: {len(memories)} memórias")
        
        if memories:
            for memory in memories[:10]:  # Show last 10
                with st.expander(f"🔹 {memory.get('text', '')[:50]}..."):
                    st.write(memory.get("text", ""))
                    st.caption(f"Criada em: {format_timestamp(memory.get('created_at', ''))}")
                    st.caption(f"Acessos: {memory.get('access_count', 0)}")
                    if st.button("🗑️ Deletar", key=f"del_{memory.get('id')}"):
                        if delete_memory(memory.get("id")):
                            st.success("Memória deletada!")
                            st.rerun()
        else:
            st.info("Nenhuma memória armazenada")
        
        st.divider()
        
        # Clear all memories button
        if st.button("🗑️ Limpar Todas as Memórias", type="secondary"):
            try:
                requests.delete(f"{API_URL}/memories", timeout=10)
                st.success("Todas as memórias foram limpas!")
                st.rerun()
            except:
                st.error("Erro ao limpar memórias")
    
    # Main content - Chat
    st.markdown("# 🧠 NLP Memory Assistant")
    st.markdown("Assistente conversacional com memória persistente")
    
    st.divider()
    
    # Chat history container
    chat_container = st.container()
    
    with chat_container:
        for msg in st.session_state.messages:
            render_chat_message(
                role=msg["role"],
                content=msg["content"],
                memories_used=msg.get("memories_used"),
                memory_saved=msg.get("memory_saved")
            )
    
    # Chat input
    if prompt := st.chat_input("Digite sua mensagem..."):
        # Add user message to history
        st.session_state.messages.append({
            "role": "user",
            "content": prompt
        })
        st.session_state.conversation_history.append({
            "role": "user",
            "content": prompt
        })
        
        # Show user message
        render_chat_message("user", prompt)
        
        # Get response from API
        with st.spinner("Pensando..."):
            response = send_message(prompt)
        
        if "error" in response:
            st.error(f"Erro: {response['error']}")
        else:
            assistant_message = response.get("response", "")
            memories_used = response.get("memories_used", [])
            memory_saved = response.get("memory_saved")
            
            # Update session state
            st.session_state.messages.append({
                "role": "assistant",
                "content": assistant_message,
                "memories_used": memories_used,
                "memory_saved": memory_saved
            })
            st.session_state.conversation_history.append({
                "role": "assistant",
                "content": assistant_message
            })
            st.session_state.last_memories_used = memories_used
            st.session_state.last_memory_saved = memory_saved
            
            # Show assistant message
            render_chat_message("assistant", assistant_message)
            
            # Show notification for new memory
            if memory_saved:
                st.toast(f"💾 Nova memória salva: {memory_saved.get('text', '')[:50]}...", icon="🧠")
        
        # Rerun to update sidebar
        st.rerun()


if __name__ == "__main__":
    main()
