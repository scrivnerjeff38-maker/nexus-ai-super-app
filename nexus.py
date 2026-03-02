import streamlit as st
import litellm
import os
import base64
from PIL import Image
import io

st.set_page_config(page_title="Nexus — All AIs in One", page_icon="🚀", layout="wide")
st.title("🚀 Nexus — The AI Super App")
st.caption("Grok + GPT + Claude + Gemini + 100+ models. Smart routing. Built for profit.")

# Sidebar - API Keys & Settings
with st.sidebar:
    st.header("🔑 API Keys (Your keys only)")
    use_openrouter = st.toggle("Use OpenRouter (one key for ALL models)", value=True)
    
    if use_openrouter:
        openrouter_key = st.text_input("OpenRouter API Key", type="password", value=os.getenv("OPENROUTER_API_KEY", ""))
        if openrouter_key:
            os.environ["OPENROUTER_API_KEY"] = openrouter_key
    else:
        os.environ["XAI_API_KEY"] = st.text_input("xAI/Grok Key", type="password", value=os.getenv("XAI_API_KEY", ""))
        os.environ["OPENAI_API_KEY"] = st.text_input("OpenAI Key", type="password", value=os.getenv("OPENAI_API_KEY", ""))
        os.environ["ANTHROPIC_API_KEY"] = st.text_input("Anthropic Key", type="password", value=os.getenv("ANTHROPIC_API_KEY", ""))
        os.environ["GOOGLE_API_KEY"] = st.text_input("Google/Gemini Key", type="password", value=os.getenv("GOOGLE_API_KEY", ""))

    st.divider()
    mode = st.radio("Mode", ["Auto (Smart Router)", "Manual Select"])
    
    # Popular models (LiteLLM format)
    models = {
        "Grok 4.1 Fast (xAI - best for reasoning)": "xai/grok-4-1-fast-reasoning" if not use_openrouter else "openrouter/x-ai/grok-4.1-fast",
        "Grok 4.1 Fast Non-Reasoning": "xai/grok-4-1-fast-non-reasoning" if not use_openrouter else "openrouter/x-ai/grok-4.1-fast",
        "GPT-4o (OpenAI)": "openai/gpt-4o" if not use_openrouter else "openrouter/openai/gpt-4o",
        "Claude 3.5 Sonnet (Anthropic)": "anthropic/claude-3-5-sonnet-20241022" if not use_openrouter else "openrouter/anthropic/claude-3.5-sonnet",
        "Gemini 2.5 Pro (Google)": "gemini/gemini-2.5-pro" if not use_openrouter else "openrouter/google/gemini-2.5-pro",
        "GPT-4o Mini (Cheap & Fast)": "openai/gpt-4o-mini" if not use_openrouter else "openrouter/openai/gpt-4o-mini"
    }
    selected_model_display = st.selectbox("Model", list(models.keys())) if mode == "Manual Select" else None

# Main chat
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Input
prompt = st.chat_input("Ask anything or upload an image below...")
uploaded_file = st.file_uploader("📸 Upload image for vision (Grok/GPT/Claude/Gemini)", type=["png", "jpg", "jpeg"])

if prompt or uploaded_file:
    if uploaded_file:
        image = Image.open(uploaded_file)
        buffered = io.BytesIO()
        image.save(buffered, format="JPEG")
        img_base64 = base64.b64encode(buffered.getvalue()).decode()
        content = [
            {"type": "text", "text": prompt or "Describe this image"},
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_base64}"}}
        ]
    else:
        content = prompt

    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt or "📸 Image uploaded"})
    with st.chat_message("user"):
        st.markdown(prompt or "📸 Image uploaded")
        if uploaded_file:
            st.image(uploaded_file, width=300)

    # Smart routing or manual
    if mode == "Auto (Smart Router)":
        lower = (prompt or "").lower()
        if any(word in lower for word in ["code", "python", "debug"]):
            model = "xai/grok-4-1-fast-reasoning" if not use_openrouter else "openrouter/x-ai/grok-4.1-fast"
        elif len(prompt or "") > 800:
            model = "anthropic/claude-3-5-sonnet-20241022" if not use_openrouter else "openrouter/anthropic/claude-3.5-sonnet"
        else:
            model = "openai/gpt-4o-mini" if not use_openrouter else "openrouter/openai/gpt-4o-mini"
    else:
        model = models[selected_model_display]

    # Get response
    with st.chat_message("assistant"):
        with st.spinner("Thinking with " + model.split("/")[-1] + "..."):
            try:
                response = litellm.completion(
                    model=model,
                    messages=st.session_state.messages,
                    stream=True
                )
                full_response = st.write_stream(response)
                st.session_state.messages.append({"role": "assistant", "content": full_response})
            except Exception as e:
                st.error(f"Error: {str(e)}\n\nTip: Add your API key or check OpenRouter credits.")

# Footer
st.caption("Nexus MVP v1.0 • Built by Grok • Deployed & profitable in minutes")
