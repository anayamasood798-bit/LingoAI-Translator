
import streamlit as st
from groq import Groq

# ---------------- PAGE SETTINGS ----------------

st.set_page_config(
    page_title="LingoAI",
    page_icon="🌐",
    layout="centered"
)

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #10172a, #172554);
    color: white;
}
h1, h2, h3, p, label {
    color: white !important;
}
.stButton button {
    border-radius: 12px;
    font-weight: bold;
    width: 100%;
}
</style>
""", unsafe_allow_html=True)

# ---------------- GROQ CONNECTION ----------------

try:
    api_key = st.secrets["GROQ_API_KEY"]
    client = Groq(api_key=api_key)
except Exception:
    st.error("Groq API key is missing. Please check Streamlit Secrets.")
    st.stop()

MODEL = "openai/gpt-oss-120b"

def ask_ai(prompt):
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

# ---------------- SESSION STATE ----------------

if "recording_version" not in st.session_state:
    st.session_state.recording_version = 0

if "page" not in st.session_state:
    st.session_state.page = "Home"

# ---------------- SIDEBAR ----------------

st.sidebar.title("🌐 LingoAI")

pages = [
    "Home",
    "Translator",
    "Speaking Practice",
    "Daily 5 Words",
    "AI Teacher",
    "Story Mode",
    "Daily Quiz"
]

page = st.sidebar.radio("Choose a section", pages)

# ---------------- HOME ----------------

if page == "Home":
    st.title("🌐 Welcome to LingoAI")
    st.subheader("Your Personal AI English Learning Companion")

    st.write("Learn English • Speak confidently • Practice every day")

    st.info(
        "LingoAI helps you improve English through translation, "
        "speaking practice, vocabulary and AI lessons."
    )

# ---------------- TRANSLATOR ----------------

elif page == "Translator":
    st.title("🌍 Urdu-English Translator")

    direction = st.selectbox(
        "Select translation direction",
        ["Urdu to English", "English to Urdu"]
    )

    text = st.text_area("Enter your sentence")

    if st.button("Translate"):
        if text.strip():
            with st.spinner("Translating..."):
                result = ask_ai(
                    f"Translate this text. Direction: {direction}. "
                    f"Give only the translation:\n{text}"
                )
            st.success("Translation")
            st.write(result)
        else:
            st.warning("Please enter a sentence.")

# ---------------- SPEAKING PRACTICE ----------------

elif page == "Speaking Practice":
    st.title("🎤 English Speaking Practice")

    st.write(
        "Record your English sentence. LingoAI will convert "
        "your voice into text and check your English."
    )

    st.info(
        "Try saying: Hello, my name is Anaya. "
        "I am learning English."
    )

    # A new key is used whenever the user deletes or restarts.
    audio_key = f"english_audio_recorder_{st.session_state.recording_version}"

    audio = st.audio_input(
        "🎙️ Record your English sentence",
        key=audio_key
    )

    if audio is not None:
        st.success("Recording received successfully!")

        st.audio(audio)

        col1, col2 = st.columns(2)

        with col1:
            if st.button("🗑️ Delete Recording"):
                st.session_state.recording_version += 1
                st.rerun()

        with col2:
            if st.button("🔄 Record Again"):
                st.session_state.recording_version += 1
                st.rerun()

        if st.button("✨ Check My English"):
            try:
                with st.spinner("Converting your voice into text..."):
                    transcription = client.audio.transcriptions.create(
                        file=(
                            "recording.wav",
                            audio.getvalue(),
                            audio.type or "audio/wav"
                        ),
                        model="whisper-large-v3-turbo"
                    )

                spoken_text = transcription.text

                st.subheader("📝 Your Spoken Sentence")
                st.write(spoken_text)

                with st.spinner("Checking your English..."):
                    feedback = ask_ai(
                        "You are a friendly English teacher. "
                        "Check this student's English sentence. "
                        "Show the corrected sentence, explain mistakes "
                        "in simple English, and give one improvement tip. "
                        f"Student sentence: {spoken_text}"
                    )

                st.subheader("🤖 AI English Feedback")
                st.write(feedback)

            except Exception as e:
                st.error(f"Could not process the recording: {e}")

    else:
        st.caption(
            "No recording yet. Use the microphone control above "
            "to record your sentence."
        )

# ---------------- DAILY 5 WORDS ----------------

elif page == "Daily 5 Words":
    st.title("📚 Daily 5 English Words")

    if st.button("Generate Today's Words"):
        with st.spinner("Preparing your words..."):
            result = ask_ai(
                "Give me 5 useful English words. "
                "For each word provide its simple meaning in Urdu "
                "and one easy English example sentence."
            )
        st.write(result)

# ---------------- AI TEACHER ----------------

elif page == "AI Teacher":
    st.title("👩‍🏫 Your AI English Teacher")

    question = st.text_area(
        "Ask anything about English grammar, vocabulary or sentences"
    )

    if st.button("Ask Teacher"):
        if question.strip():
            with st.spinner("Your teacher is preparing an answer..."):
                answer = ask_ai(
                    "Explain this to an English beginner in simple words: "
                    + question
                )
            st.write(answer)
        else:
            st.warning("Please write your question.")

# ---------------- STORY MODE ----------------

elif page == "Story Mode":
    st.title("📖 English Story Mode")

    level = st.selectbox(
        "Choose your English level",
        ["Beginner", "Intermediate", "Advanced"]
    )

    if st.button("Generate Story"):
        with st.spinner("Creating your story..."):
            story = ask_ai(
                f"Write a short English learning story for a "
                f"{level} learner. Include a title, simple vocabulary "
                "meanings and 3 comprehension questions."
            )
        st.write(story)

# ---------------- DAILY QUIZ ----------------

elif page == "Daily Quiz":
    st.title("🧠 Daily English Quiz")

    questions = [
        {
            "q": "What is the past tense of Go?",
            "options": ["Goed", "Went", "Going"],
            "answer": "Went",
            "explanation": "Went is the past form of Go."
        },
        {
            "q": "Choose the correct sentence.",
            "options": [
                "She go to school.",
                "She goes to school.",
                "She going school."
            ],
            "answer": "She goes to school.",
            "explanation": "With she, we use goes in the present simple."
        },
        {
            "q": "What is the opposite of Happy?",
            "options": ["Sad", "Excited", "Kind"],
            "answer": "Sad",
            "explanation": "Sad is the opposite of Happy."
        },
        {
            "q": "Choose the correct article: ___ apple",
            "options": ["A", "An", "The"],
            "answer": "An",
            "explanation": "We use An before a vowel sound."
        },
        {
            "q": "What is the plural of Child?",
            "options": ["Childs", "Children", "Childes"],
            "answer": "Children",
            "explanation": "Children is the plural form of Child."
        }
    ]

    answers = []

    for i, q in enumerate(questions):
        st.subheader(f"Question {i + 1}")
        st.write(q["q"])

        selected = st.radio(
            f"Select your answer for question {i + 1}",
            q["options"],
            key=f"quiz_{i}"
        )

        answers.append(selected)

    if st.button("Submit Quiz"):
        score = 0

        for i, q in enumerate(questions):
            if answers[i] == q["answer"]:
                score += 1
                st.success(f"Q{i + 1}: Correct! ⭐")
            else:
                st.error(
                    f"Q{i + 1}: Correct answer: {q['answer']}"
                )

            st.caption(q["explanation"])

        st.subheader(f"Your Score: {score}/5")

        if score == 5:
            st.balloons()
            st.success("Excellent work!")

        elif score >= 3:
            st.success("Good effort! Keep practising.")

        else:
            st.info("Keep learning. You can improve!")

# ---------------- FOOTER ----------------

st.markdown("---")
st.caption("🌐 LingoAI | Learn English Every Day")
