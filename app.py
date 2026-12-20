
import streamlit as st
import os
import json
import streamlit.components.v1 as components
from groq import Groq

# ================= PAGE SETTINGS =================

st.set_page_config(
    page_title="LingoAI",
    page_icon="🌐",
    layout="wide"
)

# ================= API CONNECTION =================

try:
    API_KEY = st.secrets.get("GROQ_API_KEY", os.getenv("GROQ_API_KEY", ""))
except Exception:
    API_KEY = os.getenv("GROQ_API_KEY", "")

client = Groq(api_key=API_KEY) if API_KEY else None

MODEL = "openai/gpt-oss-120b"
WHISPER_MODEL = "whisper-large-v3-turbo"

# ================= DESIGN =================

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #10172a, #21183d);
    color: white;
}
h1, h2, h3 {
    color: #d9c5ff !important;
}
p, label {
    color: #eeeeff;
}
.stButton > button {
    background: linear-gradient(90deg, #7655e8, #a45be8);
    color: white;
    border-radius: 12px;
    border: none;
    padding: 10px 20px;
    font-weight: bold;
    width: 100%;
}
.stTextInput input, .stTextArea textarea {
    background-color: #202944;
    color: white;
}
</style>
""", unsafe_allow_html=True)

# ================= HELPER FUNCTIONS =================

def ask_ai(prompt, system="You are a friendly English teacher. Use simple English."):
    if not client:
        return "Please configure your Groq API key in Streamlit Secrets."

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": prompt}
            ],
            temperature=0.5
        )
        return response.choices[0].message.content

    except Exception as e:
        return f"AI Error: {e}"


def speak_text(text):
    safe_text = json.dumps(str(text))

    html = f"""
    <button onclick='speakText()'
    style="background:#8056e8;color:white;border:0;
    padding:12px 22px;border-radius:10px;cursor:pointer;
    font-size:16px;font-weight:bold;">
    🔊 Listen to English
    </button>

    <script>
    function speakText() {{
        const text = {safe_text};
        const speech = new SpeechSynthesisUtterance(text);
        speech.lang = "en-US";
        speech.rate = 0.9;
        window.speechSynthesis.cancel();
        window.speechSynthesis.speak(speech);
    }}
    </script>
    """

    components.html(html, height=65)


# ================= HEADER =================

st.title("🌐 LingoAI")
st.subheader("Your Personal AI English Learning Companion")
st.write("Learn English • Speak confidently • Practice every day")

st.divider()

# ================= SIDEBAR =================

st.sidebar.title("🌐 LingoAI Menu")

page = st.sidebar.radio(
    "Choose a Feature",
    [
        "🏠 Home",
        "🌍 Translator",
        "🎤 Speaking Practice",
        "📚 Daily 5 Words",
        "👩‍🏫 AI Teacher",
        "📖 Story Mode",
        "📝 Daily Quiz"
    ]
)

# ================= HOME =================

if page == "🏠 Home":

    st.header("Welcome to LingoAI! 💜")
    st.write("Your personal AI-powered English learning platform.")

    st.info("Choose a feature from the menu to start learning.")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 🌍 Translator")
        st.write("Translate Urdu and English.")

        st.markdown("### 🎤 Speaking Practice")
        st.write("Record your voice and improve your English.")

        st.markdown("### 📚 Daily 5 Words")
        st.write("Learn five useful English words.")

    with col2:
        st.markdown("### 👩‍🏫 AI Teacher")
        st.write("Ask questions and learn English.")

        st.markdown("### 📖 Story Mode")
        st.write("Learn English through stories.")

        st.markdown("### 📝 Daily Quiz")
        st.write("Test your English knowledge.")


# ================= TRANSLATOR =================

elif page == "🌍 Translator":

    st.header("🌍 Urdu ↔ English Translator")

    language = st.radio(
        "Select Translation Direction",
        ["Urdu to English", "English to Urdu"],
        horizontal=True
    )

    text_input = st.text_area(
        "Enter your sentence",
        placeholder="Write your sentence here..."
    )

    if st.button("✨ Translate"):

        if not text_input.strip():
            st.warning("Please enter a sentence.")

        else:
            with st.spinner("Translating..."):

                if language == "Urdu to English":
                    prompt = (
                        "Translate this Urdu or Roman Urdu text "
                        f"into simple natural English: {text_input}"
                    )
                else:
                    prompt = (
                        "Translate this English text into natural Urdu: "
                        f"{text_input}"
                    )

                result = ask_ai(
                    prompt,
                    "You are an accurate Urdu-English translator. "
                    "Return the translation clearly."
                )

            st.success("Translation Complete!")
            st.subheader("Your Translation")
            st.write(result)

            if language == "Urdu to English":
                speak_text(result)


# ================= SPEAKING PRACTICE =================

elif page == "🎤 Speaking Practice":

    st.header("🎤 English Speaking Practice")

    st.write(
        "Record your English sentence using the microphone below. "
        "LingoAI will transcribe it and check your English."
    )

    st.info(
        "Allow microphone permission in your browser. "
        "Then use the recording control below."
    )

    st.subheader("🎙️ Record Your Voice")

    # MIC TEST: This text confirms that this section is running.
    st.success("MIC TEST: Speaking Practice section is loaded.")

    st.write("👇 Your microphone recording control should appear here.")

    # Native Streamlit microphone recorder
    audio = st.audio_input(
        "🎙️ Click here to record your English sentence",
        key="english_audio_recorder"
    )

    if audio is not None:

        st.success("Recording received!")

        st.audio(audio)

        if st.button("✨ Check My English"):

            if not client:
                st.error("Groq API key is not configured.")

            else:
                try:
                    with st.spinner("Listening to your voice..."):

                        transcription = client.audio.transcriptions.create(
                            file=(
                                "recording.wav",
                                audio.getvalue()
                            ),
                            model=WHISPER_MODEL,
                            response_format="json"
                        )

                        spoken_text = transcription.text

                    st.subheader("🗣️ What You Said")
                    st.write(spoken_text)

                    with st.spinner("Checking your English..."):

                        feedback = ask_ai(
                            f"""
                            Check this English sentence:

                            {spoken_text}

                            Give:
                            1. Corrected sentence.
                            2. Grammar mistakes.
                            3. Simple explanation.
                            4. One improvement tip.
                            5. A score out of 10.

                            Be friendly and beginner-friendly.
                            """,
                            "You are a supportive English speaking teacher."
                        )

                    st.subheader("✨ Your English Feedback")
                    st.write(feedback)

                    speak_text(spoken_text)

                except Exception as e:
                    st.error(f"Recording or checking error: {e}")


# ================= DAILY 5 WORDS =================

elif page == "📚 Daily 5 Words":

    st.header("📚 Learn 5 English Words")

    words = [
        ("Beautiful", "خوبصورت", "The weather is beautiful."),
        ("Improve", "بہتر بنانا", "I want to improve my English."),
        ("Confident", "پراعتماد", "Be confident when speaking."),
        ("Journey", "سفر", "Learning is a journey."),
        ("Achieve", "حاصل کرنا", "You can achieve your goals.")
    ]

    for i, (word, meaning, example) in enumerate(words, 1):

        with st.container(border=True):

            st.subheader(f"{i}. {word}")
            st.write(f"Meaning: {meaning}")
            st.write(f"Example: {example}")

            speak_text(example)


# ================= AI TEACHER =================

elif page == "👩‍🏫 AI Teacher":

    st.header("👩‍🏫 Your AI English Teacher")

    question = st.text_area(
        "Ask your English question",
        placeholder="Example: What is the difference between is and are?"
    )

    if st.button("Ask AI Teacher"):

        if question.strip():

            with st.spinner("Your teacher is thinking..."):

                answer = ask_ai(
                    question,
                    "You are a kind English teacher. "
                    "Explain in very simple English with short examples."
                )

            st.subheader("👩‍🏫 Teacher's Answer")
            st.write(answer)

            speak_text(answer)

        else:
            st.warning("Please write a question.")


# ================= STORY MODE =================

elif page == "📖 Story Mode":

    st.header("📖 English Story Mode")

    level = st.selectbox(
        "Choose your English level",
        ["Beginner", "Intermediate"]
    )

    topic = st.text_input(
        "Choose a story topic",
        placeholder="Example: A brave girl"
    )

    if st.button("Generate Story"):

        if topic.strip():

            with st.spinner("Creating your story..."):

                story = ask_ai(
                    f"""
                    Write a short English story about {topic}.
                    English level: {level}.
                    Use easy vocabulary.
                    Give Urdu meanings of five difficult words.
                    """,
                    "You are an English story teacher."
                )

            st.subheader("📖 Your Story")
            st.write(story)

            speak_text(story)

        else:
            st.warning("Please enter a story topic.")


# ================= DAILY QUIZ =================

elif page == "📝 Daily Quiz":

    st.header("📝 English Daily Quiz")

    questions = [
        {
            "question": "Choose the correct sentence:",
            "options": [
                "She go to school.",
                "She goes to school.",
                "She going school."
            ],
            "answer": "She goes to school."
        },
        {
            "question": "What is the past tense of Eat?",
            "options": ["Eated", "Ate", "Eating"],
            "answer": "Ate"
        },
        {
            "question": "Choose the correct word: I ___ happy.",
            "options": ["is", "are", "am"],
            "answer": "am"
        },
        {
            "question": "What is the opposite of Difficult?",
            "options": ["Easy", "Hard", "Strong"],
            "answer": "Easy"
        },
        {
            "question": "Choose the correct article: ___ apple.",
            "options": ["A", "An", "The"],
            "answer": "An"
        }
    ]

    if "quiz_submitted" not in st.session_state:
        st.session_state.quiz_submitted = False

    if not st.session_state.quiz_submitted:

        answers = []

        for i, q in enumerate(questions):

            st.markdown(f"### Question {i + 1}")
            st.write(q["question"])

            selected = st.radio(
                "Select your answer:",
                q["options"],
                key=f"quiz_{i}"
            )

            answers.append(selected)

        if st.button("Submit Quiz"):

            score = sum(
                answers[i] == questions[i]["answer"]
                for i in range(len(questions))
            )

            st.session_state.quiz_score = score
            st.session_state.quiz_submitted = True
            st.rerun()

    else:

        score = st.session_state.quiz_score

        st.success(f"Your Score: {score}/5")

        if score == 5:
            st.balloons()
            st.write("Excellent work! 🎉")

        elif score >= 3:
            st.write("Good job! Keep practising.")

        else:
            st.write("Keep learning. You can do it!")

        if st.button("Try Again"):

            st.session_state.quiz_submitted = False
            st.rerun()


# ================= FOOTER =================

st.divider()

st.markdown(
    "<center>💜 Made with LingoAI | Learn English Every Day</center>",
    unsafe_allow_html=True
)
