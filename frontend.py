import streamlit as st

from backend import ask_ollama

st.set_page_config(
    page_title="Ollama Chatbot",
    page_icon="🤖",
    layout="centered",
)

# ---------- Styling (CSS) ----------
st.markdown(
    """
    <style>
    /* Page background */
    .stApp {
        background: linear-gradient(135deg, #0f0c29, #1f1b4d, #24243e);
        color: #f1f1f8;
    }
    header[data-testid="stHeader"] { background: transparent; }

    /* Make text readable on the dark background */
    .stApp p, .stApp li, .stApp h1, .stApp h2, .stApp h3,
    header[data-testid="stHeader"] * { color: #f1f1f8; }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: #15122e;
        border-right: 1px solid rgba(255,255,255,0.08);
    }

    /* Title banner */
    .hero { text-align: center; padding: 10px 0 25px 0; }
    .hero-title {
        font-size: 2.7rem;
        font-weight: 800;
        background: linear-gradient(90deg, #00d2ff, #a97bff, #ff6ec4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .hero-sub { opacity: 0.75; font-size: 1rem; }

    /* Chat message cards */
    div[data-testid="stChatMessage"] {
        background: rgba(255,255,255,0.07);
        border: 1px solid rgba(255,255,255,0.12);
        border-radius: 18px;
        padding: 14px 18px;
        margin-bottom: 12px;
    }

    /* Buttons */
    .stButton > button {
        width: 100%;
        background: rgba(255,255,255,0.07);
        border: 1px solid rgba(169,123,255,0.5);
        border-radius: 14px;
        padding: 12px;
        transition: 0.25s;
    }
    .stButton > button:hover {
        background: linear-gradient(90deg, #5b5ff0, #b04fd8);
        border-color: transparent;
        transform: translateY(-3px);
    }

    /* Bottom chat input area */
    div[data-testid="stBottom"],
    div[data-testid="stBottom"] > div,
    div[data-testid="stBottomBlockContainer"] { background: #1b1840; }
    div[data-testid="stChatInput"] div { background-color: #ffffff; }
    div[data-testid="stChatInput"] textarea {
        color: #1b1840;
        caret-color: #1b1840;
    }

    /* Code blocks keep their own colours */
    .stApp pre p, .stApp pre li { color: inherit; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------- Memory for chat history ----------
if "messages" not in st.session_state:
    st.session_state.messages = []

AVATARS = {"user": "🧑‍💻", "assistant": "🤖"}


def clear_chat():
    st.session_state.messages = []


def use_suggestion(text):
    st.session_state.pending = text


# ---------- Sidebar ----------
with st.sidebar:
    st.header("⚙️ Control Panel")
    st.markdown("**Model:** Llama 3.2")
    st.markdown("**Engine:** Ollama")
    asked = sum(1 for m in st.session_state.messages if m["role"] == "user")
    counter = st.empty()
    st.divider()
    st.button("🗑️ Clear chat", on_click=clear_chat)

# ---------- Title ----------
st.markdown(
    """
    <div class="hero">
        <div class="hero-title">🤖 Ollama Chatbot</div>
        <div class="hero-sub">✨ Powered by Llama 3.2</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------- Read the question ----------
typed = st.chat_input("Ask me anything...")
question = typed or st.session_state.pop("pending", None)

# ---------- Welcome screen with suggestions ----------
if not st.session_state.messages and not question:
    st.markdown("### 👋 Hello! How can I help you today?")
    suggestions = [
        "🐍 Explain Python lists in simple words",
        "🧠 What is agentic AI?",
        "📝 Give me 5 interview questions on testing",
        "💡 Suggest a chatbot project idea",
    ]
    cols = st.columns(2)
    for i, text in enumerate(suggestions):
        cols[i % 2].button(text, key=f"s{i}", on_click=use_suggestion, args=(text,))

# ---------- Show old messages ----------
for message in st.session_state.messages:
    with st.chat_message(message["role"], avatar=AVATARS[message["role"]]):
        st.markdown(message["content"])

# ---------- Handle a new question ----------
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    asked += 1
    with st.chat_message("user", avatar=AVATARS["user"]):
        st.markdown(question)

    with st.chat_message("assistant", avatar=AVATARS["assistant"]):
        try:
            with st.spinner("Thinking..."):
                answer = ask_ollama(question)
            st.markdown(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})
        except Exception as error:
            st.error(f"Could not get an answer. Is Ollama running? Details: {error}")

counter.metric("Questions asked", asked)