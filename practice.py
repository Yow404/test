import streamlit as st
import json
import random
from pathlib import Path

# 1. PAGE CONFIGURATION

st.set_page_config(
    page_title="DeutschMeister",
    page_icon="🇩🇪",
    layout="wide"
)

# 2. CUSTOM CSS

st.markdown("""
<style>
    .stApp {
        background-color: #0E1118;
        color: white;
    }

    [data-testid="stSidebar"] {
        background-color: #161b22;
    }

    [data-testid="stMetric"] {
        background-color: #161b22;
        border: 1px solid #30363d;
        padding: 20px;
        border-radius: 12px;
    }

    .stButton > button {
        border-radius: 8px;
        width: 100%;
    }

    h1 {
        color: #B6F23D;
    }
</style>
""", unsafe_allow_html=True)

# 3. VOCABULARY DATABASE

SAMPLE_WORDS = [
    ("der Apfel", "apple", "تفاحة", "A1"),
    ("die Wohnung", "apartment", "شقة", "A1"),
    ("lernen", "to learn", "يتعلم", "A1"),
    ("arbeiten", "to work", "يعمل", "A1"),

    ("die Erfahrung", "experience", "خبرة", "A2"),
    ("die Bewerbung", "application", "طلب توظيف", "A2"),
    ("entscheiden", "to decide", "يقرر", "A2"),
    ("verbessern", "to improve", "يحسن", "A2"),

    ("die Herausforderung", "challenge", "تحدٍ", "B1"),
    ("die Voraussetzung", "requirement", "شرط مسبق", "B1"),
    ("vermeiden", "to avoid", "يتجنب", "B1"),
    ("unterstützen", "to support", "يدعم", "B1"),

    ("die Verantwortung", "responsibility", "مسؤولية", "B2"),
    ("die Auswirkung", "impact", "تأثير", "B2"),
    ("berücksichtigen", "to take into account", "يأخذ بعين الاعتبار", "B2"),
    ("gewährleisten", "to ensure", "يضمن", "B2")
]


@st.cache_data
def load_vocabulary():

    path = Path(__file__).parent / "vocabulary.json"

    if path.exists():
        try:
            with open(path, "r", encoding="utf-8") as file:
                data = json.load(file)

            if isinstance(data, list):
                valid_words = [
                    word for word in data
                    if isinstance(word, dict)
                    and all(
                        isinstance(word.get(key), str)
                        and word[key].strip()
                        for key in [
                            "german", "english", "arabic", "level"
                        ]
                    )
                ]

                if valid_words:
                    return valid_words, "JSON database"

        except (OSError, ValueError):
            pass

    return [
        {
            "german": german,
            "english": english,
            "arabic": arabic,
            "level": level
        }
        for german, english, arabic, level in SAMPLE_WORDS
    ], "Sample database"


vocabulary, database_source = load_vocabulary()

# 4. SESSION STATE

defaults = {
    "learned_words": set(),
    "correct_answers": 0,
    "total_answers": 0,
    "card_index": 0,
    "show_answer": False,
    "quiz_index": 0,
    "quiz_score": 0,
    "quiz_answered": False,
    "quiz_round": 0,
    "quiz_feedback": "",
    "active_level": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


def reset_quiz():
    st.session_state.quiz_index = 0
    st.session_state.quiz_score = 0
    st.session_state.quiz_answered = False
    st.session_state.quiz_feedback = ""
    st.session_state.quiz_round += 1


def word_id(word):
    return (word["level"], word["german"])

# 5. SIDEBAR

with st.sidebar:

    st.title("🇩🇪 DeutschMeister")
    st.caption("Your German learning companion")

    st.divider()

    name = st.text_input("Your name")

    level = st.selectbox(
        "Your German level",
        ["A1", "A2", "B1", "B2"]
    )

    page = st.radio(
        "Navigation",
        [
            "🏠 Dashboard",
            "📚 Vocabulary",
            "🃏 Flashcards",
            "📝 Quiz",
            "📖 Grammar",
            "📊 Progress",
            "ℹ️ About"
        ]
    )

    st.divider()
    st.caption("DeutschMeister Beta v0.1")
    st.caption(database_source)


# Reset exercises when the level changes

if st.session_state.active_level != level:

    st.session_state.active_level = level
    st.session_state.card_index = 0
    st.session_state.show_answer = False

    reset_quiz()


# Filter vocabulary by level

words = [
    word for word in vocabulary
    if word["level"] == level
]

# Remove repeated German words within the level

words = list({
    word_id(word): word for word in words
}.values())

learned = len(st.session_state.learned_words)

level_learned = sum(
    word_id(word) in st.session_state.learned_words
    for word in words
)

progress = level_learned / len(words) if words else 0

accuracy = (
    st.session_state.correct_answers
    / st.session_state.total_answers * 100
    if st.session_state.total_answers > 0
    else 0
)

# 6. DASHBOARD

if page == "🏠 Dashboard":

    st.title("Willkommen!")

    if name:
        st.subheader(f"Hallo, {name}!")

    st.write(
        "Learn German, improve your vocabulary "
        "and achieve your language goals."
    )

    st.divider()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("German Level", level)
    col2.metric("Words Learned", learned)
    col3.metric("Quiz Accuracy", f"{accuracy:.0f}%")
    col4.metric("Questions Answered",
                st.session_state.total_answers)

    st.divider()

    st.header("Your Learning Journey")

    st.progress(progress)

    st.write(
        f"You have learned {level_learned} "
        f"out of {len(words)} words at level {level}."
    )

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📚 Vocabulary")
        st.write("Discover new German words and translations.")

    with col2:
        st.subheader("🃏 Flashcards")
        st.write("Practice vocabulary using interactive cards.")

    with col1:
        st.subheader("📝 Quiz")
        st.write("Test your knowledge and improve your score.")

    with col2:
        st.subheader("📖 Grammar")
        st.write("Learn German grammar with simple examples.")

    st.info("Select an activity from the sidebar to begin.")

# 7. VOCABULARY PAGE

elif page == "📚 Vocabulary":

    st.title("German Vocabulary")
    st.subheader(f"Level {level}")

    search = st.text_input("🔍 Search for a word")

    filtered_words = [
        word for word in words
        if search.casefold() in word["german"].casefold()
        or search.casefold() in word["english"].casefold()
        or search in word["arabic"]
    ]

    st.write(f"{len(filtered_words)} words available")

    table_data = [
        {
            "German": word["german"],
            "English": word["english"],
            "Arabic": word["arabic"],
            "Status": (
                "Learned"
                if word_id(word) in st.session_state.learned_words
                else "New"
            )
        }
        for word in filtered_words
    ]

    if table_data:
        st.dataframe(
            table_data,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No matching vocabulary found.")

# 8. FLASHCARDS

elif page == "🃏 Flashcards":

    st.title("Vocabulary Flashcards")
    st.subheader(f"Level {level}")

    if not words:
        st.warning("No vocabulary available for this level.")
        st.stop()

    index = st.session_state.card_index % len(words)
    word = words[index]

    st.progress((index + 1) / len(words))
    st.caption(f"Card {index + 1} of {len(words)}")

    with st.container(border=True):

        st.caption("GERMAN")

        st.title(word["german"])

        if st.session_state.show_answer:

            st.divider()

            st.subheader("English")
            st.write(word["english"])

            st.subheader("Arabic")
            st.write(word["arabic"])

    col1, col2, col3 = st.columns(3)

    with col1:

        if st.button("Show / Hide Answer"):
            st.session_state.show_answer = (
                not st.session_state.show_answer
            )
            st.rerun()

    with col2:

        if st.button("✅ I Know This"):
            st.session_state.learned_words.add(word_id(word))
            st.session_state.card_index += 1
            st.session_state.show_answer = False
            st.rerun()

    with col3:

        if st.button("Next Word ➡"):
            st.session_state.card_index += 1
            st.session_state.show_answer = False
            st.rerun()

    st.metric("Words Learned at This Level", level_learned)

# 9. QUIZ PAGE

elif page == "📝 Quiz":

    st.title("German Vocabulary Quiz")
    st.subheader(f"Level {level}")

    translations = list(dict.fromkeys(
        word["english"] for word in vocabulary
    ))

    if not words or len(translations) < 2:
        st.warning("Not enough vocabulary to create a quiz.")
        st.stop()

    rng = random.Random(
        f"{level}-{st.session_state.quiz_round}"
    )

    questions = rng.sample(words, min(5, len(words)))

    index = st.session_state.quiz_index

    if index >= len(questions):

        st.success("Quiz completed! 🎉")

        st.metric(
            "Final Score",
            f"{st.session_state.quiz_score}/{len(questions)}"
        )

        if st.session_state.quiz_score == len(questions):
            st.balloons()

        if st.button("Play Again"):
            reset_quiz()
            st.rerun()

    else:

        question = questions[index]
        correct_answer = question["english"]

        wrong_answers = [
            answer for answer in translations
            if answer != correct_answer
        ]

        options = rng.sample(
            wrong_answers,
            min(3, len(wrong_answers))
        )

        options.append(correct_answer)
        rng.shuffle(options)

        st.progress(index / len(questions))

        st.caption(
            f"Question {index + 1} of {len(questions)}"
        )

        st.subheader(
            f"What does '{question['german']}' mean?"
        )

        answer = st.radio(
            "Choose the correct translation:",
            options,
            index=None,
            key=f"quiz_{st.session_state.quiz_round}_{index}",
            disabled=st.session_state.quiz_answered
        )

        if not st.session_state.quiz_answered:

            if st.button("Submit Answer"):

                if answer is None:
                    st.warning("Please select an answer.")

                else:

                    st.session_state.total_answers += 1
                    st.session_state.quiz_answered = True

                    if answer == correct_answer:

                        st.session_state.quiz_score += 1
                        st.session_state.correct_answers += 1
                        st.session_state.quiz_feedback = "correct"

                    else:

                        st.session_state.quiz_feedback = "incorrect"

                    st.rerun()

        if st.session_state.quiz_answered:

            if st.session_state.quiz_feedback == "correct":
                st.success("Richtig! Correct answer!")

            else:
                st.error(
                    f"Incorrect! Correct answer: {correct_answer}"
                )

            if st.button("Next Question"):

                st.session_state.quiz_index += 1
                st.session_state.quiz_answered = False
                st.session_state.quiz_feedback = ""

                st.rerun()

        st.metric("Current Score", st.session_state.quiz_score)

# 10. GRAMMAR PAGE

elif page == "📖 Grammar":

    st.title("German Grammar")

    lessons = {

        "A1": [
            (
                "Personal Pronouns",
                "ich, du, er, sie, es, wir, ihr, sie, Sie",
                "Ich lerne Deutsch."
            ),
            (
                "Verb Conjugation",
                "Regular verbs change according to the subject.",
                "Ich spiele. Du spielst. Er spielt."
            ),
            (
                "Akkusativ",
                "The accusative often marks the direct object. "
                "Masculine der becomes den.",
                "Ich sehe den Mann."
            )
        ],

        "A2": [
            (
                "Perfekt",
                "haben or sein + past participle",
                "Ich habe Deutsch gelernt."
            ),
            (
                "Dativ",
                "The dative often marks the indirect object.",
                "Ich helfe dem Kind."
            ),
            (
                "Modal Verbs",
                "können, müssen, wollen, dürfen, sollen, mögen",
                "Ich möchte in Deutschland arbeiten."
            )
        ],

        "B1": [
            (
                "Subordinate Clauses",
                "weil, dass, obwohl, wenn",
                "Ich lerne Deutsch, weil ich in Deutschland arbeiten möchte."
            ),
            (
                "Passive Voice",
                "werden + past participle",
                "Das Programm wird installiert."
            )
        ],

        "B2": [
            (
                "Konjunktiv II",
                "Express hypothetical situations and wishes.",
                "Wenn ich mehr Zeit hätte, würde ich mehr lernen."
            ),
            (
                "Advanced Connectors",
                "sowohl ... als auch, weder ... noch",
                "Ich lerne sowohl Deutsch als auch Englisch."
            )
        ]
    }

    st.subheader(f"Grammar Lessons — {level}")

    for title, explanation, example in lessons[level]:

        with st.expander(title):

            st.write(explanation)

            st.markdown("**Example:**")

            st.info(example)

# 11. PROGRESS PAGE

elif page == "📊 Progress":

    st.title("Your Learning Progress")

    col1, col2, col3 = st.columns(3)

    col1.metric("Words Learned", learned)
    col2.metric("Correct Answers",
                st.session_state.correct_answers)
    col3.metric("Quiz Accuracy", f"{accuracy:.0f}%")

    st.divider()

    st.header("Progress by Level")

    for current_level in ["A1", "A2", "B1", "B2"]:

        level_ids = {
            word_id(word)
            for word in vocabulary
            if word["level"] == current_level
        }

        completed = len(
            level_ids & st.session_state.learned_words
        )

        total = len(level_ids)

        percentage = completed / total if total else 0

        st.write(
            f"**{current_level}** — {completed}/{total} words"
        )

        st.progress(percentage)

    st.caption(
        "Beta version: progress is stored in the current session only."
    )

    if st.button("Reset All Progress"):

        st.session_state.learned_words = set()
        st.session_state.correct_answers = 0
        st.session_state.total_answers = 0
        st.session_state.card_index = 0
        st.session_state.show_answer = False

        reset_quiz()

        st.rerun()

# 12. ABOUT PAGE

elif page == "ℹ️ About":

    st.title("About DeutschMeister")

    st.subheader("Learn. Practice. Improve.")

    st.write("""
    DeutschMeister is a personal software development project
    designed to help learners improve their German language skills
    through interactive vocabulary exercises, flashcards, quizzes
    and grammar lessons.
    """)

    st.header("Technologies")

    st.markdown("""
    - Python
    - Streamlit
    - JSON
    - HTML & CSS
    """)

    st.header("Developer")

    st.write("Younes Ouchen")
    st.write("IT & Software Development")

    st.header("Version")

    st.write("DeutschMeister Beta v0.1")

# 13. FOOTER

st.divider()

st.caption(
    "© 2026 DeutschMeister | Personal IT Project | Beta v0.1"
)
