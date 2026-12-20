
import streamlit as st
from groq import Groq
import time

st.set_page_config(page_title="LingoAI", page_icon="🌐", layout="centered")

# Keep existing design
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
@media(max-width:600px) {
    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }
}
</style>
""", unsafe_allow_html=True)

# Groq connection
try:
    client = Groq(api_key=st.secrets["GROQ_API_KEY"])
except Exception:
    st.error("Please check your Groq API key in Streamlit Secrets.")
    st.stop()

MODEL = "openai/gpt-oss-120b"


def ask_ai(prompt):
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.4
    )
    return response.choices[0].message.content.strip()


def typewriter(text):
    placeholder = st.empty()
    result = ""
    for char in text:
        result += char
        placeholder.markdown(result)
        time.sleep(0.008)


# Session history
defaults = {
    "translation_history": [],
    "teacher_history": [],
    "story_history": [],
    "word_history": [],
    "recording_version": 0,
    "quiz_questions": [],
    "quiz_started": False,
    "quiz_deadline": None,
    "quiz_result": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# Sidebar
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

    source = st.text_area("Enter your sentence")

    if st.button("Translate"):

        if source.strip():

            try:
                with st.spinner("Translating..."):

                    translated = ask_ai(
                        f"Translate accurately from {direction}. "
                        f"Return only translation:\n{source}"
                    )

                st.success("Translation")
                typewriter(translated)

                st.session_state.translation_history.insert(
                    0,
                    {
                        "source": source,
                        "direction": direction,
                        "result": translated
                    }
                )

            except Exception as e:
                st.error(f"Translation error: {e}")

        else:
            st.warning("Please enter a sentence.")

    st.markdown("---")
    st.subheader("🕘 Translation History")

    if st.session_state.translation_history:

        if st.button("🗑️ Delete All History"):
            st.session_state.translation_history = []
            st.rerun()

        for i, item in enumerate(
            st.session_state.translation_history
        ):

            with st.container(border=True):

                st.caption(item["direction"])
                st.write("Original:", item["source"])
                st.write("Translation:", item["result"])

                if st.button("Delete", key=f"trans_delete_{i}"):
                    st.session_state.translation_history.pop(i)
                    st.rerun()

    else:
        st.caption("No translation history yet.")


# ---------------- SPEAKING PRACTICE ----------------

elif page == "Speaking Practice":

    st.title("🎤 English Speaking Practice")

    st.write(
        "Record your English sentence. LingoAI will convert "
        "your voice into text and check your English."
    )

    st.info(
        "Try saying: Hello, I am learning English."
    )

    audio_key = (
        f"english_audio_{st.session_state.recording_version}"
    )

    audio = st.audio_input(
        "🎙️ Click here to record your English sentence",
        key=audio_key
    )

    if audio is not None:

        st.success("Recording received!")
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
                with st.spinner("Converting voice to text..."):

                    transcript = client.audio.transcriptions.create(
                        file=(
                            "recording.wav",
                            audio.getvalue(),
                            audio.type or "audio/wav"
                        ),
                        model="whisper-large-v3-turbo",
                        language="en"
                    )

                spoken = transcript.text.strip()

                st.subheader("📝 Your Spoken Sentence")
                st.write(spoken)

                with st.spinner("Checking your English..."):

                    feedback = ask_ai(
                        "You are a friendly English teacher. "
                        "Check only the student's actual sentence. "
                        "Do not invent mistakes or mention unrelated languages. "
                        "If the transcript is unclear, say so. "
                        "Give these sections: Correct Sentence, "
                        "Mistakes Explained in simple Urdu, "
                        "One Speaking Tip. "
                        "Do not claim to score pronunciation from text alone. "
                        f"Student sentence: {spoken}"
                    )

                st.subheader("🤖 AI English Feedback")
                st.write(feedback)

                st.info(
                    "Grammar is checked from the transcript. "
                    "A reliable pronunciation score is not available yet."
                )

            except Exception as e:
                st.error(f"Recording error: {e}")

    else:
        st.caption("Use the microphone recorder above.")


# ---------------- DAILY 5 WORDS ----------------

elif page == "Daily 5 Words":

    st.title("📚 Daily 5 English Words")

    if st.button("Generate Today's Words"):

        try:
            with st.spinner("Preparing words..."):

                words = ask_ai(
                    "Give exactly 5 beginner English words. "
                    "Include Urdu meaning, simple English meaning, "
                    "easy Roman Urdu pronunciation and one example."
                )

            st.write(words)

        except Exception as e:
            st.error(str(e))

    st.markdown("---")
    st.subheader("➕ Add Your Own Word")

    own_word = st.text_input("Write an English word")

    if st.button("Explain My Word"):

        if own_word.strip():

            try:
                with st.spinner("Finding word details..."):

                    details = ask_ai(
                        "For this word give: Urdu translation, "
                        "English meaning, Roman Urdu pronunciation, "
                        "one English example and its Urdu translation. "
                        f"Word: {own_word}"
                    )

                st.session_state.word_history.insert(
                    0,
                    {"word": own_word, "details": details}
                )

            except Exception as e:
                st.error(str(e))

        else:
            st.warning("Please enter a word.")

    for i, item in enumerate(st.session_state.word_history):

        with st.container(border=True):

            st.write("**" + item["word"] + "**")
            st.write(item["details"])

            if st.button("Delete", key=f"word_delete_{i}"):
                st.session_state.word_history.pop(i)
                st.rerun()


# ---------------- AI TEACHER ----------------

elif page == "AI Teacher":

    st.title("👩‍🏫 Your AI English Teacher")

    question = st.text_area(
        "Ask about English Grammar, Vocabulary or Sentences"
    )

    if st.button("Ask Teacher"):

        if question.strip():

            try:
                with st.spinner("Preparing explanation..."):

                    answer = ask_ai(
                        "You are a patient English teacher. "
                        "Give an accurate meaning and simple explanation. "
                        "Use Urdu where helpful and include an example. "
                        f"Question: {question}"
                    )

                st.session_state.teacher_history.insert(
                    0,
                    {"question": question, "answer": answer}
                )

            except Exception as e:
                st.error(str(e))

        else:
            st.warning("Please write a question.")

    st.markdown("---")
    st.subheader("🕘 Question History")

    if st.session_state.teacher_history:

        if st.button("🗑️ Delete All History"):
            st.session_state.teacher_history = []
            st.rerun()

        for i, item in enumerate(st.session_state.teacher_history):

            with st.container(border=True):

                st.write("**Question:**", item["question"])
                st.write("**Answer:**", item["answer"])

                st.code(item["answer"], language="text")

                if st.button("Delete", key=f"teacher_delete_{i}"):
                    st.session_state.teacher_history.pop(i)
                    st.rerun()

    else:
        st.caption("No previous questions yet.")


# ---------------- STORY MODE ----------------

elif page == "Story Mode":

    st.title("📖 English Story Mode")

    level = st.selectbox(
        "Choose your English level",
        ["Beginner", "Intermediate", "Advanced"]
    )

    if st.button("Generate Story"):

        try:
            with st.spinner("Creating story..."):

                story = ask_ai(
                    f"Write a short English story for a {level} learner. "
                    "Include title, vocabulary meanings and 3 questions."
                )

            st.session_state.story_history.insert(
                0,
                {"title": f"{level} Story", "story": story}
            )

        except Exception as e:
            st.error(str(e))

    st.markdown("---")
    st.subheader("🎙️ Speak a Story in Urdu")

    urdu_audio = st.audio_input(
        "Record your Urdu story",
        key="urdu_story_audio"
    )

    if urdu_audio is not None:

        st.audio(urdu_audio)

        if st.button("Convert Urdu Story to English"):

            try:
                with st.spinner("Transcribing Urdu story..."):

                    transcript = client.audio.transcriptions.create(
                        file=(
                            "urdu_story.wav",
                            urdu_audio.getvalue(),
                            urdu_audio.type or "audio/wav"
                        ),
                        model="whisper-large-v3-turbo",
                        language="ur"
                    )

                st.write("**Urdu transcript:**")
                st.write(transcript.text)

                with st.spinner("Creating English story..."):

                    english_story = ask_ai(
                        "Convert this Urdu story into a natural, "
                        "beginner-friendly English story. Preserve meaning:\n"
                        + transcript.text
                    )

                st.subheader("📘 English Story")
                st.write(english_story)

                st.download_button(
                    "⬇️ Download English Story",
                    english_story,
                    file_name="english_story.txt"
                )

                st.session_state.story_history.insert(
                    0,
                    {
                        "title": "Urdu to English Story",
                        "story": english_story
                    }
                )

            except Exception as e:
                st.error(str(e))

    st.markdown("---")
    st.subheader("🕘 Story History")

    if st.session_state.story_history:

        if st.button("🗑️ Delete All Stories"):
            st.session_state.story_history = []
            st.rerun()

        for i, item in enumerate(st.session_state.story_history):

            with st.container(border=True):

                st.write("**" + item["title"] + "**")
                st.write(item["story"])

                st.download_button(
                    "⬇️ Download Story",
                    item["story"],
                    file_name=f"story_{i+1}.txt",
                    key=f"story_download_{i}"
                )

                if st.button("Delete", key=f"story_delete_{i}"):
                    st.session_state.story_history.pop(i)
                    st.rerun()

    else:
        st.caption("No stories generated yet.")


# ---------------- DAILY QUIZ ----------------

elif page == "Daily Quiz":

    st.title("🧠 Daily English Quiz")

    try:
        from streamlit_autorefresh import st_autorefresh
        timer_refresh = True
    except ImportError:
        timer_refresh = False

    if not st.session_state.quiz_questions:

        count = st.number_input(
            "Number of questions",
            min_value=5,
            max_value=10,
            value=5
        )

        questions = []

        with st.form("create_quiz"):

            for i in range(int(count)):

                st.markdown(f"**Question {i+1}**")

                q = st.text_input("Question", key=f"q_{i}")
                a = st.text_input("Option A", key=f"a_{i}")
                b = st.text_input("Option B", key=f"b_{i}")
                c = st.text_input("Option C", key=f"c_{i}")

                correct = st.selectbox(
                    "Correct option",
                    ["A", "B", "C"],
                    key=f"correct_{i}"
                )

                questions.append({
                    "q": q,
                    "options": {"A": a, "B": b, "C": c},
                    "answer": correct
                })

            duration = st.number_input(
                "Timer in minutes",
                min_value=1,
                max_value=60,
                value=10
            )

            create = st.form_submit_button("Create Quiz")

        if create:

            valid = all(
                q["q"].strip()
                and all(x.strip() for x in q["options"].values())
                for q in questions
            )

            if valid:

                st.session_state.quiz_questions = questions
                st.session_state.quiz_duration = int(duration) * 60
                st.session_state.quiz_started = False
                st.session_state.quiz_result = None
                st.rerun()

            else:
                st.error("Please fill all questions and options.")

    else:

        if st.session_state.quiz_result is None:

            if not st.session_state.quiz_started:

                st.success(
                    f"Your quiz has {len(st.session_state.quiz_questions)} questions."
                )

                if st.button("▶️ Start Quiz"):

                    st.session_state.quiz_started = True
                    st.session_state.quiz_deadline = (
                        time.time() + st.session_state.quiz_duration
                    )
                    st.rerun()

            else:

                remaining = max(
                    0,
                    int(st.session_state.quiz_deadline - time.time())
                )

                st.subheader(
                    f"⏳ Time Left: {remaining // 60:02d}:{remaining % 60:02d}"
                )

                if timer_refresh and remaining > 0:
                    st_autorefresh(
                        interval=1000,
                        key="quiz_timer"
                    )

                with st.form("active_quiz"):

                    answers = {}

                    for i, q in enumerate(st.session_state.quiz_questions):

                        st.write(f"**Q{i+1}. {q['q']}**")

                        answers[i] = st.radio(
                            "Choose answer",
                            list(q["options"].values()),
                            key=f"answer_{i}"
                        )

                    submit = st.form_submit_button("Submit Quiz")

                if submit or remaining <= 0:

                    score = 0
                    results = []

                    for i, q in enumerate(st.session_state.quiz_questions):

                        chosen = answers.get(i, "")
                        correct = q["options"][q["answer"]]
                        is_correct = chosen == correct

                        if is_correct:
                            score += 1

                        results.append({
                            "question": q["q"],
                            "correct": correct,
                            "is_correct": is_correct
                        })

                    total = len(st.session_state.quiz_questions)
                    percentage = score / total * 100

                    grade = (
                        "A" if percentage >= 80
                        else "B" if percentage >= 70
                        else "C" if percentage >= 50
                        else "Fail"
                    )

                    st.session_state.quiz_result = {
                        "total": total,
                        "correct": score,
                        "percentage": percentage,
                        "grade": grade,
                        "details": results
                    }

                    st.session_state.quiz_started = False
                    st.rerun()

        else:

            result = st.session_state.quiz_result

            st.subheader("🏆 Quiz Result")

            st.metric("Total MCQs", result["total"])
            st.metric("Correct Answers", result["correct"])
            st.metric(
                "Marks Obtained",
                f"{result['correct']} / {result['total']}"
            )
            st.metric("Percentage", f"{result['percentage']:.1f}%")
            st.metric("Grade", result["grade"])

            for i, item in enumerate(result["details"]):

                if item["is_correct"]:
                    st.success(f"Q{i+1}: Correct")
                else:
                    st.error(
                        f"Q{i+1}: Correct answer: {item['correct']}"
                    )

            if st.button("Create Another Quiz"):

                st.session_state.quiz_questions = []
                st.session_state.quiz_started = False
                st.session_state.quiz_result = None
                st.session_state.quiz_deadline = None
                st.rerun()


# ---------------- FOOTER ----------------

st.markdown("---")
st.caption("🌐 LingoAI | Learn English Every Day")
