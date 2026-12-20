
import streamlit as st
from groq import Groq
import os

# PAGE SETTINGS
st.set_page_config(
    page_title="LingoAI Translator",
    page_icon="🌐",
    layout="centered"
)

# PROFESSIONAL DESIGN
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #080d1c, #111b35, #171b3b);
    color: white;
}
.block-container {
    max-width: 850px;
    padding-top: 2.5rem;
}
h1 {
    color: white;
    text-align: center;
    font-size: 48px;
    font-weight: 800;
}
.subtitle {
    color: #aab9df;
    text-align: center;
    font-size: 18px;
}
label {
    color: #dce5ff !important;
}
.stTextArea textarea {
    background-color: #192541;
    color: white;
    border: 1px solid #40517a;
    border-radius: 12px;
}
.stButton > button,
.stDownloadButton > button {
    width: 100%;
    height: 46px;
    border-radius: 12px;
    border: none;
    color: white;
    font-weight: bold;
    background: linear-gradient(90deg, #3867ff, #8655ed);
}
.footer {
    text-align: center;
    color: #8192b8;
    margin-top: 35px;
}
</style>
""", unsafe_allow_html=True)

# TITLE
st.markdown("""
<h1>🌐 LingoAI</h1>
<p class="subtitle">
Your Personal AI-Powered English & Urdu Translator
</p>
""", unsafe_allow_html=True)

st.divider()

# SESSION STATE
if "translation" not in st.session_state:
    st.session_state.translation = ""

if "input_text" not in st.session_state:
    st.session_state.input_text = ""

if "direction" not in st.session_state:
    st.session_state.direction = "English to Urdu"

if "history" not in st.session_state:
    st.session_state.history = []

# FUNCTIONS
def swap_languages():
    if st.session_state.direction == "English to Urdu":
        st.session_state.direction = "Urdu to English"
    else:
        st.session_state.direction = "English to Urdu"

    st.session_state.translation = ""

def clear_text():
    st.session_state.input_text = ""
    st.session_state.translation = ""

def clear_history():
    st.session_state.history = []

# LANGUAGE SELECTION
col1, col2 = st.columns([3, 1])

with col1:
    language = st.selectbox(
        "🌍 Translation Direction",
        ["English to Urdu", "Urdu to English"],
        key="direction"
    )

with col2:
    st.markdown("<br>", unsafe_allow_html=True)
    st.button("⇄ Swap", on_click=swap_languages)

# TEXT INPUT
text = st.text_area(
    "✍️ Enter Your Text",
    placeholder="Write something you want to translate...",
    height=150,
    key="input_text"
)

# CHARACTER COUNTER
st.caption(f"📝 Characters: {len(text)}")

# ACTION BUTTONS
col1, col2 = st.columns(2)

with col1:
    translate_clicked = st.button("✨ Translate Now")

with col2:
    st.button("🗑️ Clear Text", on_click=clear_text)

# TRANSLATION
if translate_clicked:
    if text.strip():
        try:
            client = Groq(
                api_key=os.environ["GROQ_API_KEY"]
            )

            target = (
                "Urdu" if language == "English to Urdu"
                else "English"
            )

            with st.spinner("🤖 AI is translating..."):
                response = client.chat.completions.create(
                    model="openai/gpt-oss-120b",
                    messages=[
                        {
                            "role": "system",
                            "content": (
                                f"You are a professional English-Urdu translator. "
                                f"Translate the complete user text into {target}. "
                                "Preserve the original meaning, tone and context. "
                                "Use natural, fluent and grammatically correct language. "
                                "Do not add explanations or extra information. "
                                "Return only the translation."
                            )
                        },
                        {
                            "role": "user",
                            "content": text
                        }
                    ]
                )

            result = response.choices[0].message.content.strip()

            st.session_state.translation = result

            # SAVE HISTORY
            st.session_state.history.insert(
                0,
                {
                    "original": text,
                    "translation": result,
                    "direction": language
                }
            )

            st.session_state.history = (
                st.session_state.history[:10]
            )

        except Exception as e:
            st.error(f"Translation error: {e}")

    else:
        st.warning("Please enter some text first.")

# TRANSLATION RESULT
if st.session_state.translation:

    st.markdown("### 💬 Your Translation")

    st.text_area(
        "📋 Copy Translation",
        value=st.session_state.translation,
        height=120,
        key="copy_box"
    )

    st.caption(
        "Click the box, press Ctrl + A, then Ctrl + C to copy."
    )

    # DOWNLOAD TRANSLATION
    st.download_button(
        "⬇️ Download Translation",
        data=st.session_state.translation,
        file_name="LingoAI_Translation.txt",
        mime="text/plain",
        use_container_width=True
    )

# TRANSLATION HISTORY
st.divider()

st.markdown("### 📚 Translation History")

if st.session_state.history:

    for i, item in enumerate(st.session_state.history):

        with st.expander(
            f"{i + 1}. {item['direction']}"
        ):
            st.markdown("**Original Text:**")
            st.write(item["original"])

            st.markdown("**Translation:**")
            st.write(item["translation"])

else:
    st.info("No translation history available.")

# CLEAR HISTORY - ALWAYS VISIBLE
st.button(
    "🗑️ Clear History",
    key="clear_history_button",
    on_click=clear_history,
    use_container_width=True
)

# FOOTER
st.divider()

st.markdown("""
<p class="footer">
Powered by Groq AI | Built with LingoAI
</p>
""", unsafe_allow_html=True)
