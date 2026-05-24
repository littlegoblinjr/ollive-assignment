import streamlit as st
import requests
import json

st.set_page_config(page_title="AI Personal Assistant", page_icon="🤖", layout="centered")

st.title("🤖 AI Personal Assistant")
st.markdown("Your intelligent companion for task management and more.")

# Sidebar configuration
st.sidebar.title("Settings")
model_option = st.sidebar.radio(
    "Choose Assistant Model:",
    ["Local OSS (Qwen 2.5)", "Cloud Frontier (GPT-4o)"],
    index=0
)
model_type = "oss" if "OSS" in model_option else "frontier"

st.sidebar.divider()
with st.sidebar.expander("📊 Performance & Cost Metrics", expanded=True):
    st.markdown("""
    **OSS Model (Qwen 0.5B)**
    - **Cost:** $0.00 / 1M tokens
    - **Hosting:** Free CPU Tier
    - **Latency:** ~10-20 tokens/sec
    - **Privacy:** 100% Private
    
    **Cloud Frontier (GPT-4o)**
    - **Cost:** ~$0.60+ / 1M tokens
    - **Hosting:** Third-party API
    - **Latency:** ~100+ tokens/sec
    - **Privacy:** Data sent externally
    """)
st.sidebar.divider()
API_URL = "http://localhost:8000/chat"

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("How can I help you today?"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        full_response = ""
        
        try:
            with st.spinner(f"Thinking with {model_option}..."):
                response = requests.post(
                    API_URL, 
                    json={
                        "message": prompt,
                        "history": st.session_state.messages[:-1],
                        "model_type": model_type
                    },
                    stream=True
                )
            
            if response.status_code == 200:
                for chunk in response.iter_content(chunk_size=None, decode_unicode=True):
                    if chunk:
                        full_response += chunk
                        response_placeholder.markdown(full_response + "▌")
                
                response_placeholder.markdown(full_response)
                st.session_state.messages.append({"role": "assistant", "content": full_response})
            else:
                st.error(f"Error: {response.status_code} - {response.text}")
        except Exception as e:
            st.error(f"Connection Error: {e}")

if st.sidebar.button("Clear Chat"):
    st.session_state.messages = []
    st.rerun()
