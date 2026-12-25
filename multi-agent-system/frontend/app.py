import os
import uuid

import requests
import streamlit as st

API_URL = os.environ.get("API_URL", "http://localhost:8000")
API_KEY = os.environ.get("API_KEY", "dev-local-key")

st.set_page_config(page_title="Multi-Agent Assistant", page_icon="🤖")
st.title("🤖 Multi-Agent Assistant")

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

query = st.chat_input("Ask something...")
if query:
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.write(query)

    with st.chat_message("assistant"):
        with st.spinner("Routing to the right agent..."):
            try:
                resp = requests.post(
                    f"{API_URL}/chat",
                    json={"query": query, "session_id": st.session_state.session_id},
                    headers={"X-API-Key": API_KEY},
                    timeout=60,
                )
                resp.raise_for_status()
                data = resp.json()
                answer = data["answer"]
                st.caption(f"handled by: {data['agent']}" + (" (cached)" if data.get("cached") else ""))
                st.write(answer)
            except Exception as e:  # noqa: BLE001
                answer = f"Error contacting the backend: {e}"
                st.error(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})
