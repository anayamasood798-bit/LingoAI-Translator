
import os
import json
import random
from datetime import date

import streamlit as st
import streamlit.components.v1 as components
from groq import Groq


# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="LingoAI - English Learning",
    page_icon="🌐",
    layout="wide"
)


# ---------------- API CONNECTION ----------------

try:
    API_KEY = st.secrets.get("GROQ_API_KEY", os.getenv("GROQ_API_KEY", ""))
except Exception:
    API_KEY = os.getenv("GROQ_API_KEY", "")

client = Groq(api_key=API_KEY) if API_KEY else None

MODEL = "openai/gpt-oss-120b"


# ---------------- DESIGN ----------------

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #081225, #101b36, #171638);
    color: white;
}
h1, h2, h3, p, label {
    color: white !important;
}
.block-container {
    padding-top: 2rem;
}
div.stButton > button {
    background: linear-gradient(90deg, #4776e6, #8e54e9);
    color: white;
    border: none;
    border-radius: 10px;
    padding: 0.55rem 1rem;
    font-weight: bold;
}
div.stButton > button:hover {
    background: #365cc5;
    color: white;
}
[data-testid="stSidebar"] {
    background: #101a32;
}
.feature-card {
    background: rgba(255,255,255,0.07);
    padding: 18px;
    border-radius: 14px;
    border: 1px solid rgba(255,255,255,0.12);
    margin-bottom: 12px;
}
</style>
""", unsafe_allow_html=True)


# ---------------- SESSION STATE ----------------

defaults = {
    "history": [],
    "chat_messages": [
        {
            "role": "assistant",
            "content": "Hello! I am your English teacher. Let's practice English together!"
        }
    ],
    "quiz_answers": {},
    "quiz_submitted": False,
    "quiz_day": str(date.today()),
    "speaking_result": None,
    "story_result": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

if st.session_state.quiz_day != str(date.today()):
    st.session_state.quiz_answers = {}
    st.session_state.quiz_submitted = False
    st.session_state.quiz_day = str(date.today())


# ---------------- AI HELPER ----------------

def ask_ai(system_prompt, user_prompt):
    if not client:
        raise ValueError("GROQ_API_KEY is missing. Add it in Streamlit Secrets.")

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.5,
        max_completion_tokens=1200
    )
    return response.choices[0].message.content


# ---------------- SPEECH OUTPUT ----------------

def speak_text(text):
    safe_text = json.dumps(text).replace("</", "<\\/")
    html = f"""
    <div style="background:#172442;padding:12px;border-radius:10px;">
      <button onclick='speak()'
       style="background:#7655df;color:white;padding:10px 18px;
       border:0;border-radius:8px;cursor:pointer;">
       🔊 Listen to English
      </button>
    </div>
    <script>
      const sentence = {safe_text};
      function speak() {{
        if (!window.speechSynthesis) {{
          alert("Speech is not supported in this browser.");
          return;
        }}
        window.speechSynthesis.cancel();
        const speech = new SpeechSynthesisUtterance(sentence);
        speech.lang = "en-US";
        speech.rate = 0.9;
        window.speechSynthesis.speak(speech);
      }}
    </script>
    """
    components.html(html, height=65)


# ---------------- DAILY WORDS ----------------

WORD_LIST = [
    ("Beautiful", "خوبصورت", "This is a beautiful day."),
    ("Confident", "پراعتماد", "I feel confident today."),
    ("Improve", "بہتر بنانا", "I want to improve my English."),
    ("Achieve", "حاصل کرنا", "You can achieve your goals."),
    ("Curious", "متجسس", "I am curious about AI."),
    ("Brave", "بہادر", "She is a brave girl."),
    ("Honest", "ایماندار", "Always be honest."),
    ("Creative", "تخلیقی", "He has a creative mind."),
    ("Important", "اہم", "Education is important."),
    ("Patient", "صبر کرنے والا", "Be patient while learning."),
    ("Explore", "دریافت کرنا", "I love to explore new ideas."),
    ("Successful", "کامیاب", "Hard work makes you successful."),
    ("Friendly", "دوستانہ", "My teacher is friendly."),
    ("Knowledge", "علم", "Knowledge is powerful."),
    ("Practice", "مشق کرنا", "Practice English every day.")
]

day_number = date.today().timetuple().tm_yday
daily_words = [
    WORD_LIST[(day_number * 5 + i) % len(WORD_LIST)]
    for i in range(5)
]


# ---------------- QUIZ QUESTIONS ----------------

QUIZ = [
    {
        "q": "What is the correct sentence?",
        "options": [
            "I am go to school.",
            "I am going to school.",
            "I going school."
        ],
        "answer": "I am going to school.",
        "explain": "Use 'am + verb-ing' for an action happening now."
    },
    {
        "q": "What is the past tense of 'Go'?",
        "options": ["Goed", "Going", "Went"],
        "answer": "Went",
        "explain": "The past tense of go is went."
    },
    {
        "q": "Choose the correct article: ___ apple",
        "options": ["A", "An", "The"],
        "answer": "An",
        "explain": "Use 'an' before a vowel sound."
    },
    {
        "q": "What is the opposite of 'Happy'?",
        "options": ["Sad", "Excited", "Kind"],
        "answer": "Sad",
        "explain": "Sad is the opposite of happy."
    },
    {
        "q": "Choose the correct sentence.",
        "options": [
            "She have a book.",
            "She has a book.",
            "She having a book."
        ],
        "answer": "She has a book.",
        "explain": "Use 'has' with he, she and it."
    },
    {
        "q": "What is the plural of 'Child'?",
        "options": ["Childs", "Children", "Childes"],
        "answer": "Children",
        "explain": "Children is the plural form of child."
    },
    {
        "q": "Choose the correct word: I ___ a student.",
        "options": ["Is", "Are", "Am"],
        "answer": "Am",
        "explain": "Use 'am' with I."
    }
]

quiz_questions = [
    QUIZ[(day_number * 5 + i) % len(QUIZ)]
    for i in range(5)
]


# ---------------- HEADER ----------------

st.title("🌐 LingoAI")
st.markdown("### Your Personal AI English Learning Companion")
st.caption("Learn English • Speak confidently • Practice every day")

if not API_KEY:
    st.warning("AI features need a Groq API key. Add GROQ_API_KEY in Streamlit Secrets.")


# ---------------- NAVIGATION ----------------

menu = st.sidebar.radio(
    "📚 Learning Menu",
    [
        "🏠 Home",
        "🌍 Translator",
        "🎤 Speaking Practice",
        "📖 Daily 5 Words",
        "🤖 AI Teacher",
        "📚 Story Mode",
        "🎮 Daily Quiz"
    ]
)

st.sidebar.markdown("---")
st.sidebar.caption("Made with ❤️ using LingoAI")


# ---------------- HOME ----------------

if menu == "🏠 Home":

    st.title("Welcome to LingoAI! 👋")
    st.write("Your journey to learning English starts here.")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <div class="feature-card">
        <h3>🌍 Translator</h3>
        Translate between Urdu and English.
        </div>
        <div class="feature-card">
        <h3>🎤 Speaking Practice</h3>
        Speak English and get AI corrections.
        </div>
        <div class="feature-card">
        <h3>📖 Daily 5 Words</h3>
        Learn five useful English words every day.
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="feature-card">
        <h3>🤖 AI Teacher</h3>
        Practice conversations with your AI teacher.
        </div>
        <div class="feature-card">
        <h3>📚 Story Mode</h3>
        Read short stories in English and Urdu.
        </div>
        <div class="feature-card">
        <h3>🎮 Daily Quiz</h3>
        Test your English with five questions.
        </div>
        """, unsafe_allow_html=True)

    st.info("💡 Tip: Learn a little English every day. Practice makes progress!")


# ---------------- TRANSLATOR ----------------

elif menu == "🌍 Translator":

    st.header("🌍 Urdu ↔ English Translator")
    direction = st.radio(
        "Select translation direction",
        ["Urdu to English", "English to Urdu"],
        horizontal=True
    )

    text_input = st.text_area(
        "Enter your text",
        placeholder="Write something here...",
        height=150
    )

    st.caption(f"Characters: {len(text_input)}")

    if st.button("✨ Translate Now", key="translate"):

        if not text_input.strip():
            st.warning("Please enter some text.")
        else:
            with st.spinner("Translating..."):
                try:
                    if direction == "Urdu to English":
                        prompt = "Translate the following Urdu text into natural, correct English. Return only the translation."
                    else:
                        prompt = "Translate the following English text into natural Urdu script. Return only the translation."

                    result = ask_ai(prompt, text_input)

                    st.success("Translation Complete!")
                    st.markdown("### Your Translation")
                    st.write(result)
                    st.session_state.history.insert(
                        0,
                        {"source": text_input, "result": result}
                    )
                    st.session_state.history = st.session_state.history[:10]

                    speak_text(result)

                except Exception as e:
                    st.error(f"Translation error: {e}")

    if st.session_state.history:
        st.markdown("---")
        st.subheader("📚 Translation History")

        for item in st.session_state.history:
            with st.expander(item["source"][:60]):
                st.write(item["result"])

        if st.button("🗑️ Clear History"):
            st.session_state.history = []
            st.rerun()


# ---------------- SPEAKING PRACTICE ----------------

elif menu == "🎤 Speaking Practice":

    st.header("🎤 English Speaking Practice")
    st.write("Record your voice, and LingoAI will check your English.")

    st.info("Allow microphone access when your browser asks.")

    audio = st.audio_input("🎙️ Record your English sentence")

    if audio is not None:
        st.audio(audio)

        if st.button("✨ Check My English"):

            if not client:
                st.error("Please add your Groq API key in Streamlit Secrets.")
            else:
                with st.spinner("Listening and checking your sentence..."):
                    try:
                        transcription = client.audio.transcriptions.create(
                            file=(audio.name, audio.getvalue()),
                            model="whisper-large-v3-turbo",
                            response_format="text"
                        )

                        spoken_text = (
                            transcription if isinstance(transcription, str)
                            else transcription.text
                        )

                        feedback = ask_ai(
                            "You are a kind English teacher for beginners. "
                            "Check the student's English sentence. "
                            "Show: What you heard, Correct sentence, "
                            "What was wrong, and one simple learning tip. "
                            "Use easy English and Urdu explanations. "
                            "Do not criticize the student.",
                            spoken_text
                        )

                        st.session_state.speaking_result = {
                            "spoken": spoken_text,
                            "feedback": feedback
                        }

                    except Exception as e:
                        st.error(f"Speaking practice error: {e}")

    if st.session_state.speaking_result:
        st.markdown("### 📝 Your Speaking Feedback")
        st.write("**What you said:**")
        st.write(st.session_state.speaking_result["spoken"])
        st.write(st.session_state.speaking_result["feedback"])


# ---------------- DAILY WORDS ----------------

elif menu == "📖 Daily 5 Words":

    st.header("📖 Your Daily 5 English Words")
    st.write("Learn five new words and use them in daily conversation.")

    for i, (word, meaning, example) in enumerate(daily_words, 1):
        with st.container(border=True):
            st.subheader(f"{i}. {word}")
            st.write(f"**Urdu Meaning:** {meaning}")
            st.write(f"**Example:** {example}")
            speak_text(f"{word}. {example}")


# ---------------- AI TEACHER ----------------

elif menu == "🤖 AI Teacher":

    st.header("🤖 Chat with Your AI English Teacher")
    st.write("Talk in English or Urdu. Your teacher will help you improve.")

    for message in st.session_state.chat_messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    user_message = st.chat_input("Write your message here...")

    if user_message:
        st.session_state.chat_messages.append(
            {"role": "user", "content": user_message}
        )

        with st.chat_message("user"):
            st.write(user_message)

        with st.chat_message("assistant"):
            with st.spinner("Your teacher is thinking..."):
                try:
                    conversation = [
                        {
                            "role": "system",
                            "content": (
                                "You are LingoAI, a friendly English teacher "
                                "for beginner students. Reply in simple English "
                                "and Urdu when useful. Correct grammar gently. "
                                "Explain mistakes simply and ask helpful "
                                "follow-up questions. Keep replies concise."
                            )
                        }
                    ] + st.session_state.chat_messages[-12:]

                    response = client.chat.completions.create(
                        model=MODEL,
                        messages=conversation,
                        temperature=0.6,
                        max_completion_tokens=800
                    )

                    reply = response.choices[0].message.content
                    st.write(reply)

                    st.session_state.chat_messages.append(
                        {"role": "assistant", "content": reply}
                    )

                except Exception as e:
                    st.error(f"Teacher error: {e}")

    if st.button("Clear Conversation"):
        st.session_state.chat_messages = [
            {
                "role": "assistant",
                "content": "Hello! I am your English teacher. Let's practice English together!"
            }
        ]
        st.rerun()


# ---------------- STORY MODE ----------------

elif menu == "📚 Story Mode":

    st.header("📚 English Story Mode")

    story_language = st.radio(
        "Choose story language",
        ["English", "Urdu", "Both English and Urdu"],
        horizontal=True
    )

    story_level = st.selectbox(
        "Choose your level",
        ["Beginner", "Easy", "Intermediate"]
    )

    if st.button("✨ Generate a New Story"):

        with st.spinner("Creating your story..."):
            try:
                story = ask_ai(
                    "You are a children's educational English teacher. "
                    "Write a short, friendly, age-appropriate learning story. "
                    "Use simple vocabulary and a positive lesson. "
                    "Do not include frightening or graphic content.",
                    f"Write a short story for {story_level} learners. "
                    f"Language: {story_language}. "
                    "Give it a title and a short moral."
                )

                st.session_state.story_result = story

            except Exception as e:
                st.error(f"Story error: {e}")

    if st.session_state.story_result:
        st.markdown("### 📖 Your Story")
        st.write(st.session_state.story_result)


# ---------------- DAILY QUIZ ----------------

elif menu == "🎮 Daily Quiz":

    st.header("🎮 Daily English Quiz")
    st.write("Answer five questions and earn stars!")

    for i, question in enumerate(quiz_questions):
        st.markdown(f"### Question {i + 1}")
        st.write(question["q"])

        selected = st.radio(
            "Choose your answer:",
            question["options"],
            key=f"quiz_{day_number}_{i}",
            index=None
        )

        st.session_state.quiz_answers[i] = selected

    if st.button("Submit My Answers"):

        if any(st.session_state.quiz_answers.get(i) is None for i in range(5)):
            st.warning("Please answer all five questions first.")
        else:
            st.session_state.quiz_submitted = True

    if st.session_state.quiz_submitted:

        score = 0

        for i, question in enumerate(quiz_questions):
            selected = st.session_state.quiz_answers.get(i)

            if selected == question["answer"]:
                score += 1

        st.markdown("---")
        st.subheader(f"⭐ Your Score: {score}/5")

        for i, question in enumerate(quiz_questions):
            selected = st.session_state.quiz_answers.get(i)

            if selected == question["answer"]:
                st.success(f"Question {i + 1}: Correct! ⭐")
            else:
                st.error(f"Question {i + 1}: Incorrect")
                st.write(f"Correct answer: {question['answer']}")

            st.info(question["explain"])

        st.write(f"🌟 You earned {score} stars today!")

        if st.button("Try Again"):
            st.session_state.quiz_answers = {}
            st.session_state.quiz_submitted = False
            st.rerun()


# ---------------- FOOTER ----------------

st.markdown("---")
st.markdown(
    "<center>🌐 <b>LingoAI</b> | Learn English with Confidence ❤️</center>",
    unsafe_allow_html=True
)
