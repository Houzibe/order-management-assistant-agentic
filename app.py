#Streamlit Front for the Agentic AI Demo
import streamlit as st
import requests
import json
import time

#Page Configuration
st.set_page_config(
    page_title="Order Mangement Agentic AI",
    page_icon="🤖",
    layout="centered"
)

#Custom CSS
st.markdown("""
<style>
    .main-header {
        text-align: center;
        margin-bottom: 20px;
    }
    .main-header h1 {
        color: #1E3A5F;
        font-size: 2.5rem;
        margin-bottom: 0;
    }
    .main-header p {
        color: #666;
        font-size: 1.1rem;
        margin-top: 5px;
    }
    .status-badge {
        display: inline-block;
        padding: 4px 16px;
        background: #00b894;
        color: white;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
        letter-spacing: 0.5px;
    }
    .system-info {
        background: #f0f2f6;
        padding: 15px 20px;
        border-radius: 10px;
        margin-bottom: 20px;
        border-left: 4px solid #4A90D9;
    }
    .agent-badge {
        display: inline-block;
        padding: 2px 10px;
        border-radius: 12px;
        font-size: 0.7rem;
        font-weight: 600;
        margin-left: 8px;
    }
    .badge-supervisor {
        background: #6C63FF;
        color: white;
    }
    .badge-order {
        background: #00b894;
        color: white;
    }
    .badge-support {
        background: #fdcb6e;
        color: #2d3436;
    }
    .footer {
        text-align: center;
        color: #999;
        font-size: 0.8rem;
        margin-top: 30px;
        padding-top: 20px;
        border-top: 1px solid #eee;
    }
</style>
""", unsafe_allow_html=True)

#Header
st.markdown("""
<div>
    <h1>🤖 Order Management Agentic AI</h1>
    <p>Multi-Agent System<p>
    <span class="status-badge">● Online</span>
</div>
""", unsafe_allow_html=True)

#System info
with st.expander("ℹ️ How the System Works", expanded=False):
    st.markdown("""
        ### Architecture Overview
    
        Your query goes through a **team of specialized AI agents**:
        1. **Supervisor Agent** - Routes your query to the right specialist
        2. **Order Agent** - Handles all order-related queries (status, history, summary)
        3. **Support Agent** - Handles general support queries

        ### Try These Example Queries

        - *"What is the status of order ORD-001?"*
        - *"Show me my recent orders"*
        - *"Tell me about all orders"*
        - *"Hello, how are you?"*
    """)

#Check Backend Connection
@st.cache_resource
def check_backend():
    print("check backend...")
    try:
        response = requests.get("http://localhost:8000/status", timeout=100)
        print("server response 1: ", response)
        if response.status_code == 200:
            data = response.json()
            return True, data.get("model", "unknown")
        return False, None
    except Exception as e:
        print("Error connecting to backend:", e)  # This will show the actual error
        return False, None
    
backend_connected, model_name = check_backend()
if backend_connected:
    st.success(f"✅ Connected to backend | Model: {model_name}")
else:
    st.error("⚠️ Cannot connect to backend. Please ensure FastAPI is running.")

#Chat Interface
st.markdown("### 💬 Chat with the Agent System")

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "👋 Hello! I'm the Agentic AI system.\n\nTry asking me about orders:\n- *'What is the status of order ORD-001?'*\n- *'Show me my recent orders'*\n- *'Hello, how are you?'*"
        }
    ]

if "thread_id" not in st.session_state:
    st.session_state.thread_id = "1"

# Display messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Input
if prompt := st.chat_input("Type your message here..."):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Get response
    with st.chat_message("assistant"):
        with st.spinner("🤔 Thinking..."):
            # ✅ Initialize reply with a default value
            reply = "⚠️ An unexpected error occurred. Please try again."
            
            if not backend_connected:
                reply = "⚠️ Backend is not connected. Please ensure FastAPI is running: `python main.py`"
            else:
                try:
                    response = requests.post(
                        "http://localhost:8000/chat",
                        json={
                            "query": prompt,
                            "thread_id": st.session_state.thread_id
                        },
                        timeout=500
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        reply = result["response"]
                    else:
                        reply = f"⚠️ Error: {response.status_code} - {response.text}"
                        
                except requests.exceptions.ConnectionError:
                    reply = "⚠️ Cannot connect to backend. Please ensure FastAPI is running on port 8000."
                except requests.exceptions.Timeout:
                    reply = "⏱️ Request timed out. The agent is thinking too long. Please try again."
                except Exception as e:
                    reply = f"⚠️ Unexpected error: {str(e)}"
        
        # ✅ reply is always defined at this point
        st.markdown(reply)
        st.session_state.messages.append({"role": "assistant", "content": reply})
#Quick Actions
st.markdown("---")
st.markdown("### 🔥 Quick Actions")

col1, col2, col3, col4 = st.columns(4)

with col1:
    if st.button("📦 Check ORD-001"):
        prompt = "What is the status of order ORD-001?"
        # Simulate input (we need to handle this properly)
        st.session_state.messages.append({"role": "user", "content": prompt})
        st.rerun()

with col2:
    if st.button("📋 Recent Orders"):
        prompt = "Show me my recent orders"
        st.session_state.messages.append({"role": "user", "content": prompt})
        st.rerun()

with col3:
    if st.button("📊 Order Summary"):
        prompt = "Tell me about all orders"
        st.session_state.messages.append({"role": "user", "content": prompt})
        st.rerun()

with col4:
    if st.button("👋 Say Hello"):
        prompt = "Hello, how are you?"
        st.session_state.messages.append({"role": "user", "content": prompt})
        st.rerun()

# ============= Clear Chat =============

if st.button("🗑️ Clear Chat History"):
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "👋 Chat cleared! How can I help you today?"
        }
    ]
    st.rerun()

# ============= Footer =============

st.markdown("""
<div class="footer">
Built  using LangGraph, FastAPI, and Streamlit<br>
By Houzibe Denis
</div>
""", unsafe_allow_html=True)
