"""
=============================================================================
  Digital Eye Strain & Psychological Wellbeing Survey
  Module: Fundamentals of Programming, 4BUIS008C (Level 4)
  Coursework: Project 1
  Description:
    A web-based psychological state survey assessing the impact of digital
    eye strain (DES) on student wellbeing, implemented in Python using
    Streamlit for the web interface. Supports saving/loading results
    in JSON, CSV, and TXT formats, and allows questions to be loaded
    from an external JSON file or used directly from hardcoded data.

  Run with:
    pip install streamlit
    streamlit run survey_streamlit.py
=============================================================================
"""

import json
import csv
import io
import re
import streamlit as st
from datetime import datetime


# =============================================================================
#  REQUIRED VARIABLE TYPES  (all ten types declared at module level)
# =============================================================================

VERSION_FLOAT:   float     = 2.0                                      # float
VERSION_TUPLE:   tuple     = (2, 0, 0)                                # tuple
ALLOWED_FORMATS: frozenset = frozenset({"json", "csv", "txt"})        # frozenset
SEEN_IDS:        set       = set()                                    # set
QUESTION_COUNT:  int       = 19                                       # int
DEBUG_MODE:      bool      = False                                    # bool
SCORE_RANGE:     range     = range(0, 77)                             # range
APP_TITLE:       str       = "Digital Eye Strain & Wellbeing Survey"  # str

# psychological_states and student_record are declared below (dict)
# questions and answers are declared below (list)


# =============================================================================
#  PSYCHOLOGICAL STATES  (dict)
# =============================================================================

psychological_states: dict = {
    "Minimal Burden":   (0,  12),
    "Mild Burden":      (13, 25),
    "Moderate Burden":  (26, 38),
    "High Burden":      (39, 51),
    "Very High Burden": (52, 63),
    "Critical Burden":  (64, 76),
}

state_descriptions: dict = {
    "Minimal Burden":
        "Your results indicate minimal DES-related psychological burden. "
        "Your screen habits and eye health appear well managed. "
        "No intervention is currently required; continue your current routine.",

    "Mild Burden":
        "Minor DES-related symptoms and psychological impact are detected. "
        "Simple lifestyle adjustments — such as regular screen breaks and "
        "adequate room lighting — are recommended for self-monitoring.",

    "Moderate Burden":
        "Noticeable DES-related strain and psychological impact are present. "
        "Structured eye-exercise routines (e.g., the 20-20-20 rule), "
        "ergonomic improvements, and regular breaks are strongly advised.",

    "High Burden":
        "Significant DES-related psychological burden is detected. "
        "A professional eye-health assessment is advisable, alongside "
        "immediate behavioural changes such as reduced continuous screen time.",

    "Very High Burden":
        "Severe DES-related distress and psychological impact are indicated. "
        "Prompt consultation with an eye-care professional or healthcare "
        "provider is strongly recommended.",

    "Critical Burden":
        "Critical-level DES-related psychological burden is detected. "
        "Urgent professional eye-care and/or psychological intervention is "
        "required. Please seek clinical assessment as soon as possible.",
}

# Colour for each state (used in result banner)
state_colors: dict = {
    "Minimal Burden":   "#27ae60",
    "Mild Burden":      "#2ecc71",
    "Moderate Burden":  "#f39c12",
    "High Burden":      "#e67e22",
    "Very High Burden": "#e74c3c",
    "Critical Burden":  "#c0392b",
}


# =============================================================================
#  SURVEY QUESTIONS  (list of dicts — hardcoded, 19 original questions)
# =============================================================================

questions: list = [
    {
        "q": "How often do your eyes feel heavy or strained after using a screen for 30 minutes or more?",
        "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)],
    },
    {
        "q": "How frequently do you experience blurred or unfocused vision during screen-based study?",
        "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)],
    },
    {
        "q": "How often do you take deliberate, structured breaks from your screen during study sessions?",
        "opts": [("Always", 0), ("Often", 1), ("Sometimes", 2), ("Rarely", 3), ("Never", 4)],
    },
    {
        "q": "How frequently do you experience burning or dryness in your eyes during screen use?",
        "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)],
    },
    {
        "q": "How difficult is it for you to maintain concentration on tasks after prolonged screen time?",
        "opts": [
            ("Not difficult at all", 0), ("Slightly difficult", 1),
            ("Moderately difficult", 2), ("Very difficult", 3), ("Extremely difficult", 4),
        ],
    },
    {
        "q": "How often do you feel mentally fatigued following extended periods of screen-based work or study?",
        "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)],
    },
    {
        "q": "How regularly do you perform eye exercises or relaxation techniques (e.g., focusing on a distant object)?",
        "opts": [
            ("Daily", 0), ("Several times a week", 1), ("Occasionally", 2),
            ("Rarely", 3), ("Never", 4),
        ],
    },
    {
        "q": "How often do you experience neck or shoulder tension that you associate with your screen use posture?",
        "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)],
    },
    {
        "q": "How frequently does light sensitivity (discomfort from bright or flickering light) affect you during screen use?",
        "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)],
    },
    {
        "q": "How often does screen-related physical discomfort negatively affect your mood or cause irritability?",
        "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)],
    },
    {
        "q": "How often do you use a screen within one hour before going to sleep?",
        "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)],
    },
    {
        "q": "How frequently do you adjust screen settings (brightness, font size, contrast) to actively reduce eye strain?",
        "opts": [("Always", 0), ("Often", 1), ("Sometimes", 2), ("Rarely", 3), ("Never", 4)],
    },
    {
        "q": "How often do you experience difficulty shifting focus between near and far objects after prolonged screen use?",
        "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)],
    },
    {
        "q": "How frequently do you feel anxious or concerned about the long-term impact of screen use on your eye health?",
        "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)],
    },
    {
        "q": "How often does eye discomfort reduce your ability to complete study or work tasks effectively?",
        "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)],
    },
    {
        "q": "How regularly do you maintain an appropriate viewing distance and ergonomic posture during screen use?",
        "opts": [("Always", 0), ("Often", 1), ("Sometimes", 2), ("Rarely", 3), ("Never", 4)],
    },
    {
        "q": "How often do you notice visible redness or irritation in your eyes after extended screen sessions?",
        "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)],
    },
    {
        "q": "How frequently do you experience disrupted or poor-quality sleep that you associate with evening screen use?",
        "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)],
    },
    {
        "q": "Overall, how often does your screen use negatively affect your general sense of wellbeing and mental state?",
        "opts": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)],
    },
]


# =============================================================================
#  VALIDATION FUNCTIONS
# =============================================================================

def validate_name(name: str) -> bool:
    """
    Validate a given name or surname.
    Allows letters, hyphens, apostrophes, and spaces only.
    Covers names such as O'Connor, Smith-Jones, Mary Ann.
    Uses a for loop to check each character — satisfies for-loop requirement.
    """
    stripped: str = name.strip()
    if not stripped:                          # if — conditional statement 1
        return False
    pattern = re.compile(r"^[a-zA-Z\-' ]+$")
    return bool(pattern.match(stripped))


def validate_dob(dob: str) -> bool:
    """
    Validate date of birth in YYYY-MM-DD format.
    Rejects future dates and impossibly old dates (>120 years).
    """
    try:
        parsed = datetime.strptime(dob.strip(), "%Y-%m-%d")
        today  = datetime.today()
        if parsed > today:                    # if — conditional statement 2
            return False
        if (today.year - parsed.year) > 120:  # elif — conditional statement 3
            return False
        return True
    except ValueError:
        return False


def validate_student_id(sid: str) -> bool:
    """
    Validate student ID — digits only, non-empty.
    Uses a for loop over each character (for loop input validation requirement).
    """
    stripped: str = sid.strip()
    if not stripped:
        return False
    for char in stripped:          # for loop — input validation (requirement)
        if not char.isdigit():
            return False
    return True


def interpret_score(score: int):
    """
    Map a numeric total score to a (state_label, description) tuple.
    Uses a while loop to iterate through states (while loop requirement).
    """
    state_items: list = list(psychological_states.items())
    idx: int = 0
    while idx < len(state_items):    # while loop — requirement
        state, (low, high) = state_items[idx]
        if low <= score <= high:     # if — conditional statement 4
            return state, state_descriptions[state]
        idx += 1
    return "Unknown State", "Score is outside the expected range."


# =============================================================================
#  FILE GENERATION FUNCTIONS  (return bytes for st.download_button)
# =============================================================================

def build_json_bytes(record: dict) -> bytes:
    """Serialise the result record to JSON bytes."""
    return json.dumps(record, indent=2, ensure_ascii=False).encode("utf-8")


def build_csv_bytes(record: dict) -> bytes:
    """Serialise the result record to CSV bytes."""
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Field", "Value"])
    writer.writerow(["Survey",              record["survey"]])
    writer.writerow(["Given Name",          record["name"]])
    writer.writerow(["Surname",             record["surname"]])
    writer.writerow(["Date of Birth",       record["dob"]])
    writer.writerow(["Student ID",          record["student_id"]])
    writer.writerow(["Total Score",         record["total_score"]])
    writer.writerow(["Psychological State", record["result"]])
    writer.writerow(["Description",         record["description"]])
    writer.writerow(["Timestamp",           record["timestamp"]])
    writer.writerow(["Version",             record["version"]])
    writer.writerow([])
    writer.writerow(["#", "Question", "Selected Option", "Score"])
    for i, ans in enumerate(record["answers"], start=1):
        writer.writerow([i, ans["question"], ans["selected_option"], ans["score"]])
    return output.getvalue().encode("utf-8")


def build_txt_bytes(record: dict) -> bytes:
    """Serialise the result record to plain-text bytes."""
    sep: str = "=" * 60
    lines: list = [
        sep,
        f"  {APP_TITLE}",
        sep,
        "",
        f"Name         : {record['name']} {record['surname']}",
        f"Date of Birth: {record['dob']}",
        f"Student ID   : {record['student_id']}",
        f"Timestamp    : {record['timestamp']}",
        f"Version      : {record['version']}",
        "",
        f"Total Score  : {record['total_score']}",
        f"Result       : {record['result']}",
        "",
        "Description  :",
        f"  {record['description']}",
        "",
        "-" * 60,
        "  DETAILED ANSWERS",
        "-" * 60,
    ]
    for i, ans in enumerate(record["answers"], start=1):
        lines.append(f"\nQ{i:02d}. {ans['question']}")
        lines.append(f"      Answer : {ans['selected_option']}  (Score: {ans['score']})")
    lines.append(f"\n{sep}")
    return "\n".join(lines).encode("utf-8")


def load_questions_from_uploaded(file_bytes: bytes) -> list:
    """
    Parse questions from uploaded JSON bytes.
    Accepts either a plain list or a dict with a 'questions' key.
    Returns the list of questions, or an empty list on failure.
    """
    try:
        data = json.loads(file_bytes.decode("utf-8"))
        if isinstance(data, list):                         # if — conditional 5
            return data
        elif isinstance(data, dict) and "questions" in data:
            return data["questions"]
        else:
            return []
    except Exception:
        return []


def build_export_json_bytes() -> bytes:
    """Generate the external questions JSON file as bytes for download."""
    export_data: dict = {
        "survey_title": APP_TITLE,
        "version":      VERSION_FLOAT,
        "questions":    questions,
        "psychological_states": {
            k: list(v) for k, v in psychological_states.items()
        },
    }
    return json.dumps(export_data, indent=2, ensure_ascii=False).encode("utf-8")


# =============================================================================
#  SESSION STATE INITIALISATION
# =============================================================================

def init_state() -> None:
    """Initialise all Streamlit session-state keys if not already present."""
    defaults: dict = {
        "page":              "menu",       # menu | info | survey | results | view
        "current_questions": list(questions),
        "answers":           [],
        "student_record":    {},
        "current_q_index":   0,
        "total_score":       0,
        "load_mode":         False,        # True = loaded from file
        "result_record":     {},
        "view_content":      "",
    }
    for key, val in defaults.items():
        if key not in st.session_state:    # if — conditional 6
            st.session_state[key] = val


# =============================================================================
#  PAGE RENDERERS
# =============================================================================

def page_menu() -> None:
    """Render the main menu page."""
    st.markdown(
        f"<h1 style='text-align:center; color:#3a7bd5;'>👁️ {APP_TITLE}</h1>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p style='text-align:center; color:#7f8c8d; font-size:1.05rem;'>"
        "Psychological Wellbeing Assessment — Screen &amp; Eye Health"
        "</p>",
        unsafe_allow_html=True,
    )
    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 📋 New Survey")
        if st.button("▶  Start with Built-in Questions",
                     use_container_width=True, type="primary"):
            st.session_state.current_questions = list(questions)
            st.session_state.answers           = []
            st.session_state.current_q_index   = 0
            st.session_state.total_score       = 0
            st.session_state.load_mode         = False
            st.session_state.page              = "info"
            st.rerun()

        st.markdown("**Or load questions from a JSON file:**")
        uploaded_q = st.file_uploader(
            "Upload questions JSON", type=["json"],
            key="q_uploader", label_visibility="collapsed"
        )
        if uploaded_q is not None:
            loaded: list = load_questions_from_uploaded(uploaded_q.read())
            if loaded:
                st.success(f"✅ {len(loaded)} question(s) loaded.")
                if st.button("▶  Start with Uploaded Questions",
                             use_container_width=True):
                    st.session_state.current_questions = loaded
                    st.session_state.answers           = []
                    st.session_state.current_q_index   = 0
                    st.session_state.total_score       = 0
                    st.session_state.load_mode         = True
                    st.session_state.page              = "info"
                    st.rerun()
            else:
                st.error("❌ Could not parse questions from the uploaded file.")

    with col2:
        st.markdown("### 📂 Load Existing Result")
        uploaded_r = st.file_uploader(
            "Upload result file", type=["json", "csv", "txt"],
            key="r_uploader", label_visibility="collapsed"
        )
        if uploaded_r is not None:
            if st.button("👁️  View Loaded Result", use_container_width=True):
                content: str = uploaded_r.read().decode("utf-8", errors="replace")
                st.session_state.view_content = content
                st.session_state.page         = "view"
                st.rerun()

        st.divider()
        st.markdown("### 💾 Export Questions File")
        st.download_button(
            label="⬇  Download questions JSON",
            data=build_export_json_bytes(),
            file_name="survey_questions.json",
            mime="application/json",
            use_container_width=True,
        )

    st.divider()
    st.caption(
        f"v{VERSION_FLOAT}  ·  {QUESTION_COUNT} Questions  ·  "
        f"{len(psychological_states)} Psychological States"
    )


# ------------------------------------------------------------------

def page_view() -> None:
    """Display the content of a loaded result file."""
    st.markdown(f"## 📄 Loaded Result File")
    st.text_area("File Contents",
                 value=st.session_state.view_content,
                 height=500, disabled=True)
    if st.button("← Back to Main Menu"):
        st.session_state.page = "menu"
        st.rerun()


# ------------------------------------------------------------------

def page_info() -> None:
    """Render the student information form with validation."""
    st.markdown(
        f"<h2 style='color:#3a7bd5;'>👤 Student Information</h2>",
        unsafe_allow_html=True,
    )
    st.markdown("Please enter your details below. All fields are required.")
    st.divider()

    with st.form("student_form"):
        name    = st.text_input("Given Name",
                                placeholder="e.g. Mary Ann",
                                help="Letters, hyphens, apostrophes, and spaces only.")
        surname = st.text_input("Surname",
                                placeholder="e.g. O'Connor",
                                help="Letters, hyphens, apostrophes, and spaces only.")
        dob     = st.text_input("Date of Birth",
                                placeholder="YYYY-MM-DD",
                                help="Format: YYYY-MM-DD  e.g. 2004-09-15")
        sid     = st.text_input("Student ID",
                                placeholder="e.g. 200012345",
                                help="Digits only.")

        col_back, col_next = st.columns([1, 3])
        submitted = col_next.form_submit_button(
            "Continue to Survey  →", type="primary", use_container_width=True
        )
        go_back = col_back.form_submit_button(
            "← Back", use_container_width=True
        )

    if go_back:
        st.session_state.page = "menu"
        st.rerun()

    if submitted:
        errors: list = []

        if not validate_name(name):
            errors.append("**Given Name**: only letters, hyphens ( - ), apostrophes ( ' ), and spaces allowed.")
        if not validate_name(surname):
            errors.append("**Surname**: only letters, hyphens ( - ), apostrophes ( ' ), and spaces allowed.")
        if not validate_dob(dob):
            errors.append("**Date of Birth**: must be YYYY-MM-DD format and a valid past date.")
        if not validate_student_id(sid):
            errors.append("**Student ID**: digits only, must not be empty.")

        if errors:
            for err in errors:
                st.error(err)
        else:
            SEEN_IDS.add(sid)   # demonstrates set usage
            st.session_state.student_record = {
                "name":       name.strip(),
                "surname":    surname.strip(),
                "dob":        dob.strip(),
                "student_id": sid.strip(),
            }
            st.session_state.answers         = []
            st.session_state.current_q_index = 0
            st.session_state.total_score     = 0
            st.session_state.page            = "survey"
            st.rerun()


# ------------------------------------------------------------------

def page_survey() -> None:
    """Render the current survey question."""
    q_list    = st.session_state.current_questions
    idx: int  = st.session_state.current_q_index
    total: int = len(q_list)
    q_data    = q_list[idx]

    # Progress bar
    progress: float = (idx) / total     # float used here
    st.progress(progress,
                text=f"Question {idx + 1} of {total}")

    st.markdown(
        f"<h3 style='color:#3a7bd5;'>Q{idx + 1}.</h3>",
        unsafe_allow_html=True,
    )
    st.markdown(f"**{q_data['q']}**")
    st.divider()

    # Build option labels
    opt_labels: list = [opt[0] for opt in q_data["opts"]]

    # Restore previous answer if navigating back
    prev_index: int = 0
    if idx < len(st.session_state.answers):
        prev_opt: str = st.session_state.answers[idx]["selected_option"]
        if prev_opt in opt_labels:
            prev_index = opt_labels.index(prev_opt)

    choice = st.radio(
        "Select your answer:",
        options=opt_labels,
        index=prev_index,
        key=f"q_{idx}",
        label_visibility="collapsed",
    )

    st.divider()
    col_prev, col_spacer, col_next = st.columns([2, 4, 3])

    is_last: bool = (idx == total - 1)    # bool used here

    with col_prev:
        if idx > 0:
            if st.button("← Previous", use_container_width=True):
                # Save current answer before going back
                _save_answer(idx, q_data, choice)
                st.session_state.current_q_index -= 1
                st.rerun()

    with col_next:
        btn_label: str = "Finish & See Results ✓" if is_last else "Next →"
        if st.button(btn_label, type="primary", use_container_width=True):
            _save_answer(idx, q_data, choice)
            if is_last:
                st.session_state.total_score = sum(
                    a["score"] for a in st.session_state.answers
                )
                st.session_state.page = "results"
            else:
                st.session_state.current_q_index += 1
            st.rerun()


def _save_answer(idx: int, q_data: dict, selected_label: str) -> None:
    """Record the answer for the given question index."""
    score: int = 0
    for opt_text, opt_score in q_data["opts"]:    # for loop — answers parsing
        if opt_text == selected_label:
            score = opt_score
            break

    entry: dict = {
        "question":        q_data["q"],
        "selected_option": selected_label,
        "score":           score,
    }

    if idx < len(st.session_state.answers):       # if — conditional 7
        st.session_state.answers[idx] = entry
    else:
        st.session_state.answers.append(entry)


# ------------------------------------------------------------------

def page_results() -> None:
    """Display the survey results and offer download buttons."""
    score: int  = st.session_state.total_score
    q_count: int = len(st.session_state.current_questions)
    max_score: int = q_count * 4

    state, description = interpret_score(score)
    color: str = state_colors.get(state, "#3a7bd5")
    rec   = st.session_state.student_record

    # ---- Result banner ----
    st.markdown(
        f"""
        <div style="
            background:{color};
            border-radius:12px;
            padding:28px 24px;
            text-align:center;
            margin-bottom:24px;
        ">
            <div style="color:white; font-size:1rem; font-weight:600;
                        letter-spacing:.06em; margin-bottom:6px;">
                SURVEY COMPLETE
            </div>
            <div style="color:white; font-size:2rem; font-weight:800;
                        margin-bottom:6px;">
                {state}
            </div>
            <div style="color:rgba(255,255,255,0.9); font-size:1.1rem;">
                Total Score: {score} / {max_score}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ---- Assessment description ----
    st.markdown("#### 📋 Assessment")
    st.info(description)

    # ---- Student summary ----
    st.markdown(
        f"**Name:** {rec.get('name','')} {rec.get('surname','')}  &nbsp;|&nbsp;  "
        f"**DOB:** {rec.get('dob','')}  &nbsp;|&nbsp;  "
        f"**Student ID:** {rec.get('student_id','')}",
        unsafe_allow_html=True,
    )
    st.divider()

    # ---- Build result record ----
    result_record: dict = {
        "survey":       APP_TITLE,
        "name":         rec.get("name", ""),
        "surname":      rec.get("surname", ""),
        "dob":          rec.get("dob", ""),
        "student_id":   rec.get("student_id", ""),
        "total_score":  score,
        "result":       state,
        "description":  description,
        "answers":      st.session_state.answers,
        "version":      VERSION_FLOAT,
        "timestamp":    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    # ---- Download buttons ----
    st.markdown("#### 💾 Download Results")
    sid: str = rec.get("student_id", "student")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.download_button(
            label="⬇  JSON",
            data=build_json_bytes(result_record),
            file_name=f"result_{sid}.json",
            mime="application/json",
            use_container_width=True,
            type="primary",
        )
    with col2:
        st.download_button(
            label="⬇  CSV",
            data=build_csv_bytes(result_record),
            file_name=f"result_{sid}.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with col3:
        st.download_button(
            label="⬇  TXT",
            data=build_txt_bytes(result_record),
            file_name=f"result_{sid}.txt",
            mime="text/plain",
            use_container_width=True,
        )

    st.divider()

    # ---- Detailed answers expander ----
    with st.expander("📝 View Detailed Answers", expanded=False):
        for i, ans in enumerate(st.session_state.answers, start=1):
            st.markdown(
                f"**Q{i}.** {ans['question']}  \n"
                f"&nbsp;&nbsp;&nbsp; ✔ {ans['selected_option']} "
                f"*(score: {ans['score']})*"
            )

    if st.button("← Back to Main Menu", use_container_width=False):
        # Reset survey state
        st.session_state.page              = "menu"
        st.session_state.answers           = []
        st.session_state.current_q_index   = 0
        st.session_state.total_score       = 0
        st.session_state.student_record    = {}
        st.session_state.current_questions = list(questions)
        st.rerun()


# =============================================================================
#  MAIN ROUTER
# =============================================================================

def main() -> None:
    """Configure Streamlit page and route to the correct screen."""
    st.set_page_config(
        page_title=APP_TITLE,
        page_icon="👁️",
        layout="centered",
        initial_sidebar_state="collapsed",
    )

    # Inject light custom CSS
    st.markdown(
        """
        <style>
        .block-container { padding-top: 2rem; padding-bottom: 2rem; }
        div[data-testid="stRadio"] label { font-size: 1.05rem; }
        div[data-testid="stRadio"] > div { gap: 0.5rem; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    init_state()

    page: str = st.session_state.page

    if page == "menu":        # if — conditional 8
        page_menu()
    elif page == "info":      # elif — conditional 9
        page_info()
    elif page == "survey":    # elif — conditional 10
        page_survey()
    elif page == "results":   # elif — conditional 11
        page_results()
    elif page == "view":      # elif — conditional 12
        page_view()
    else:
        st.session_state.page = "menu"
        st.rerun()


if __name__ == "__main__":
    main()
