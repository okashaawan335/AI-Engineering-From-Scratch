import os
import streamlit as st
from dotenv import load_dotenv
from google import genai
# ==========================================
# 1. LOAD ENVIRONMENT VARIABLES
# ==========================================
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL")
# ==========================================
# 2. PAGE CONFIGURATION
# ==========================================
st.set_page_config(page_title="AI Chat Assistant",page_icon="🤖",layout="centered")
# ==========================================
# 3. CUSTOM CSS
# ==========================================
st.markdown("""
<style>
    .main-title {
        text-align: center;
        font-size: 35px;
        font-weight: 700;
        margin-bottom: 5px;
    }

    .subtitle {
        text-align: center;
        color: gray;
        margin-bottom: 30px;
    }
    .stChatMessage {
        border-radius: 12px;
    }
</style>
""", unsafe_allow_html=True)
# ==========================================
# 4. SIDEBAR
# ==========================================
with st.sidebar:
    st.title("🤖 AI Assistant")
    st.caption("Powered by Google Gemini")
    st.divider()
    st.write("**Model:**")
    st.code(MODEL)
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    st.divider()
    st.caption("AI Chat Assistant v1.0")
# ==========================================
# 5. PAGE HEADING
# ==========================================
st.markdown('<div class="main-title">AI Chat Assistant</div>',unsafe_allow_html=True)
st.markdown('<div class="subtitle">Ask anything. Learn anything.</div>',unsafe_allow_html=True)
# ==========================================
# 6. API CONFIGURATION
# ==========================================
if not API_KEY:
    st.error("Gemini API key not found. Check your .env file.")
    st.stop()
if not MODEL:
    st.error("Gemini model not configured in .env file.")
    st.stop()
client = genai.Client(api_key=API_KEY)
# ==========================================
# 7. INITIALIZE CHAT HISTORY
# ==========================================
if "messages" not in st.session_state:
    st.session_state.messages = []
# ==========================================
# 8. DISPLAY PREVIOUS CONVERSATION
# ==========================================
if not st.session_state.messages:
    st.info("👋 Welcome! Start a conversation by asking a question.")
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
# ==========================================
# 9. USER INPUT
# =========================================
user_question = st.chat_input("Write your question here...")
# ==========================================
# 10. SEND QUESTION TO GEMINI
# ==========================================
if user_question:
    # Display user question
    with st.chat_message("user"):
        st.markdown(user_question)
    # Prepare conversation history
    api_messages = []
    for message in st.session_state.messages:
        api_role = ("user"if message["role"] == "user" else "model")
        api_messages.append({"role": api_role,"parts": [{"text": message["content"]}]})
    # Add current question
    api_messages.append({
        "role": "user",
        "parts": [{"text": user_question}]
    })
    # Generate AI response
    with st.chat_message("assistant"):
        try:
            with st.spinner("Gemini is thinking..."):
                import time
                for attempt in range(3):
                    try:
                        response = client.models.generate_content(model=MODEL,contents=api_messages)
                        break
                    except Exception as error:
                        if "503" in str(error) and attempt < 2:
                            time.sleep(2 ** (attempt + 1))
                        else:
                            raise
                ai_response = response.text
                if not ai_response:
                    raise ValueError("Gemini returned an empty response.")
            # Display AI response
            st.markdown(ai_response)
            # Save conversation history
            st.session_state.messages.append({"role": "user","content": user_question})
            st.session_state.messages.append({"role": "assistant","content": ai_response})
        except Exception as error:
            st.error("Something went wrong while contacting Gemini.")
            st.code(str(error))