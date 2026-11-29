
import os
import re
import sqlite3
import html
import hashlib
import base64
from io import BytesIO
from pathlib import Path
from datetime import date, datetime

import streamlit as st
from dotenv import load_dotenv
from groq import Groq


# =========================================================
# 1. CONFIGURATION
# =========================================================

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
DB_NAME = BASE_DIR / "mindvault.db"
MODEL_NAME = "openai/gpt-oss-20b"

st.set_page_config(
    page_title="MindVault AI",
    page_icon="🧠",
    layout="wide"
)

if not GROQ_API_KEY:
    st.error("Missing Groq API key. Check your .env file.")
    st.stop()

client = Groq(api_key=GROQ_API_KEY)


# =========================================================
# 2. FUTURISTIC MINDVAULT AI THEME
# =========================================================

st.markdown("""
<style>

/* MAIN BACKGROUND */
.stApp {
    background:
        radial-gradient(ellipse at 15% 5%, rgba(91, 33, 182, 0.16), transparent 35%),
        radial-gradient(ellipse at 90% 20%, rgba(14, 165, 233, 0.10), transparent 35%),
        #080B16;
    color: #E5E7EB;
}

.main .block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

/* SIDEBAR */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #101329 0%, #090D1B 100%);
    border-right: 1px solid rgba(139, 92, 246, 0.25);
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] p {
    color: #E9E7FF;
}

/* HEADINGS */
h1, h2, h3 {
    color: #F3F4F6 !important;
    letter-spacing: -0.4px;
}

h1 {
    font-weight: 800 !important;
}

h2, h3 {
    font-weight: 700 !important;
}

p, label, .stMarkdown {
    color: #CBD5E1;
}

/* BUTTONS */
.stButton > button,
.stFormSubmitButton > button {
    background: linear-gradient(110deg, #6D28D9, #2563EB);
    color: white;
    border: 1px solid rgba(167, 139, 250, 0.45);
    border-radius: 11px;
    font-weight: 650;
    box-shadow: 0 4px 18px rgba(109, 40, 217, 0.15);
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    border-color: #A78BFA;
    box-shadow: 0 0 22px rgba(139, 92, 246, 0.4);
    color: white;
}

/* INPUT FIELDS */
.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"],
.stDateInput input {
    background-color: #11182B !important;
    color: #F8FAFC !important;
    border: 1px solid #303B5C !important;
    border-radius: 9px !important;
}

.stTextInput input:focus,
.stTextArea textarea:focus,
.stDateInput input:focus {
    border-color: #8B5CF6 !important;
    box-shadow: 0 0 0 1px #8B5CF6 !important;
}

/* METRIC CARDS */
[data-testid="stMetric"] {
    background: linear-gradient(145deg, #171B35, #101629);
    border: 1px solid rgba(139, 92, 246, 0.27);
    border-radius: 15px;
    padding: 18px;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.18);
}

[data-testid="stMetricLabel"] {
    color: #A5B4FC !important;
}

[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
    font-weight: 800;
}

/* EXPANDERS */
[data-testid="stExpander"] {
    background: rgba(17, 24, 43, 0.85);
    border: 1px solid #303B5C;
    border-radius: 12px;
}

/* TABS */
.stTabs [data-baseweb="tab-list"] {
    gap: 10px;
}

.stTabs [data-baseweb="tab"] {
    color: #C4B5FD;
}

/* PROGRESS BAR */
.stProgress > div > div > div {
    background: linear-gradient(90deg, #7C3AED, #06B6D4);
}

/* DIVIDERS */
hr {
    border-color: rgba(139, 92, 246, 0.20) !important;
}

/* CAPTIONS */
.stCaption, [data-testid="stCaptionContainer"] {
    color: #94A3B8 !important;
}

/* CHAT MESSAGES */
[data-testid="stChatMessage"] {
    background: rgba(17, 24, 43, 0.75);
    border: 1px solid rgba(99, 102, 241, 0.18);
    border-radius: 14px;
    padding: 12px;
    margin-bottom: 10px;
}

/* SIDEBAR NAVIGATION */
[data-testid="stSidebar"] [role="radiogroup"] label {
    background: rgba(30, 41, 70, 0.45);
    border: 1px solid transparent;
    border-radius: 9px;
    padding: 9px 12px;
    margin-bottom: 5px;
}

[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: rgba(109, 40, 217, 0.22);
    border-color: rgba(139, 92, 246, 0.5);
}

/* STATIC LOGO */
.mv-static-logo {
    display: flex;
    justify-content: center;
    align-items: center;
    padding: 10px 0 25px 0;
}

.mv-static-logo img {
    width: 105px;
    height: 105px;
    object-fit: contain;
}

/* HIDE STREAMLIT DECORATION */
#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

header[data-testid="stHeader"] {
    background: transparent;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. DATABASE
# =========================================================

def get_connection():
    return sqlite3.connect(DB_NAME)


def setup_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS knowledge (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            content TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pdf_chats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pdf_name TEXT NOT NULL,
            pdf_text TEXT NOT NULL,
            file_hash TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pdf_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (chat_id)
                REFERENCES pdf_chats(id)
                ON DELETE CASCADE
        )
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_pdf_messages_chat
        ON pdf_messages(chat_id)
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT DEFAULT '',
            due_date TEXT NOT NULL,
            priority TEXT NOT NULL DEFAULT 'Medium',
            status TEXT NOT NULL DEFAULT 'Pending',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_tasks_due_date
        ON tasks(due_date)
    """)

    conn.commit()
    conn.close()


setup_database()


# =========================================================
# 4. STATIC MINDVAULT AI LOGO — NO ANIMATION
# =========================================================

if "mv_logo_shown" not in st.session_state:
    st.session_state.mv_logo_shown = True

    svg_logo = """
    <svg viewBox="0 0 100 100"
         xmlns="http://www.w3.org/2000/svg"
         fill="none">

        <path d="M50 15 C35 5 20 20 24 35 C10 43 17 65 31 68 C29 84 44 91 50 82"
              stroke="#A78BFA"
              stroke-width="3"
              stroke-linecap="round"/>

        <path d="M50 15 C65 5 80 20 76 35 C90 43 83 65 69 68 C71 84 56 91 50 82"
              stroke="#22D3EE"
              stroke-width="3"
              stroke-linecap="round"/>

        <path d="M50 15 V82 M25 38 L43 45 M75 38 L57 45 M31 68 L45 63 M69 68 L55 63"
              stroke="#C4B5FD"
              stroke-width="2"
              stroke-linecap="round"/>

        <circle cx="50" cy="15" r="4" fill="#22D3EE"/>
        <circle cx="25" cy="38" r="4" fill="#A78BFA"/>
        <circle cx="75" cy="38" r="4" fill="#22D3EE"/>
        <circle cx="31" cy="68" r="4" fill="#22D3EE"/>
        <circle cx="69" cy="68" r="4" fill="#A78BFA"/>
        <circle cx="50" cy="82" r="4" fill="#A78BFA"/>

    </svg>
    """

    svg_base64 = base64.b64encode(
        svg_logo.encode("utf-8")
    ).decode("ascii")

    st.markdown(f"""
    <div class="mv-static-logo">
        <img
            src="data:image/svg+xml;base64,{svg_base64}"
            alt="MindVault AI Logo"
        />
    </div>
    """, unsafe_allow_html=True)


# =========================================================
# 5. TASK PLANNER DATABASE FUNCTIONS
# =========================================================

def add_task(title, description, due_date, priority):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO tasks
        (title, description, due_date, priority, status)
        VALUES (?, ?, ?, ?, 'Pending')
    """, (
        title.strip(),
        description.strip(),
        due_date.isoformat(),
        priority
    ))

    conn.commit()
    conn.close()


def get_all_tasks():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, title, description, due_date,
               priority, status, created_at
        FROM tasks
        ORDER BY
            CASE WHEN status = 'Pending' THEN 0 ELSE 1 END,
            due_date ASC,
            id DESC
    """)

    tasks = cursor.fetchall()
    conn.close()
    return tasks


def get_task(task_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, title, description, due_date,
               priority, status
        FROM tasks
        WHERE id = ?
    """, (task_id,))

    task = cursor.fetchone()
    conn.close()
    return task


def update_task(task_id, title, description, due_date, priority):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE tasks
        SET title = ?,
            description = ?,
            due_date = ?,
            priority = ?
        WHERE id = ?
    """, (
        title.strip(),
        description.strip(),
        due_date.isoformat(),
        priority,
        task_id
    ))

    conn.commit()
    conn.close()


def update_task_status(task_id, status):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE tasks SET status = ?
        WHERE id = ?
    """, (status, task_id))

    conn.commit()
    conn.close()


def delete_task(task_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM tasks WHERE id = ?",
        (task_id,)
    )

    conn.commit()
    conn.close()


# =========================================================
# 6. DASHBOARD DATABASE FUNCTIONS
# =========================================================

def get_dashboard_data():
    conn = get_connection()
    cursor = conn.cursor()

    today = date.today().isoformat()

    cursor.execute("SELECT COUNT(*) FROM knowledge")
    memory_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM pdf_chats")
    pdf_count = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM tasks
        WHERE status = 'Pending'
    """)
    pending_count = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM tasks
        WHERE status = 'Completed'
    """)
    completed_count = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM tasks
        WHERE status = 'Pending' AND due_date = ?
    """, (today,))
    today_count = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM tasks
        WHERE status = 'Pending' AND due_date < ?
    """, (today,))
    overdue_count = cursor.fetchone()[0]

    cursor.execute("""
        SELECT id, title, due_date, priority, status
        FROM tasks
        WHERE status = 'Pending' AND due_date >= ?
        ORDER BY due_date ASC
        LIMIT 5
    """, (today,))
    upcoming_tasks = cursor.fetchall()

    cursor.execute("""
        SELECT id, title, due_date, priority
        FROM tasks
        WHERE status = 'Pending' AND due_date = ?
        ORDER BY priority ASC
    """, (today,))
    today_tasks = cursor.fetchall()

    cursor.execute("""
        SELECT pdf_name, created_at
        FROM pdf_chats
        ORDER BY id DESC
        LIMIT 5
    """)
    recent_pdfs = cursor.fetchall()

    cursor.execute("""
        SELECT title, category
        FROM knowledge
        ORDER BY id DESC
        LIMIT 5
    """)
    recent_memories = cursor.fetchall()

    conn.close()

    return {
        "memory_count": memory_count,
        "pdf_count": pdf_count,
        "pending_count": pending_count,
        "completed_count": completed_count,
        "today_count": today_count,
        "overdue_count": overdue_count,
        "upcoming_tasks": upcoming_tasks,
        "today_tasks": today_tasks,
        "recent_pdfs": recent_pdfs,
        "recent_memories": recent_memories
    }


# =========================================================
# 7. PDF HISTORY FUNCTIONS
# =========================================================

def create_pdf_chat(pdf_name, pdf_text, file_hash):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO pdf_chats
        (pdf_name, pdf_text, file_hash)
        VALUES (?, ?, ?)
    """, (pdf_name, pdf_text, file_hash))

    chat_id = cursor.lastrowid

    conn.commit()
    conn.close()
    return chat_id


def get_all_pdf_chats():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, pdf_name, created_at
        FROM pdf_chats
        ORDER BY id DESC
    """)

    chats = cursor.fetchall()
    conn.close()
    return chats


def get_pdf_chat(chat_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, pdf_name, pdf_text, created_at
        FROM pdf_chats
        WHERE id = ?
    """, (chat_id,))

    chat = cursor.fetchone()
    conn.close()
    return chat


def save_pdf_message(chat_id, role, content):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO pdf_messages
        (chat_id, role, content)
        VALUES (?, ?, ?)
    """, (chat_id, role, content))

    conn.commit()
    conn.close()


def get_pdf_messages(chat_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT role, content, created_at
        FROM pdf_messages
        WHERE chat_id = ?
        ORDER BY id ASC
    """, (chat_id,))

    messages = cursor.fetchall()
    conn.close()
    return messages


# =========================================================
# 8. KNOWLEDGE VAULT SEARCH
# =========================================================

def search_memory(question, limit=3):
    stop_words = {
        "what", "when", "where", "who", "why", "how",
        "is", "are", "was", "were", "the", "a", "an",
        "and", "or", "to", "of", "in", "on", "for",
        "my", "me", "i", "you", "your", "it", "this",
        "that", "do", "does", "did", "can", "could"
    }

    keywords = [
        word for word in re.findall(
            r"[a-zA-Z0-9]+", question.lower()
        )
        if len(word) > 2 and word not in stop_words
    ][:10]

    if not keywords:
        return []

    conditions = []
    values = []

    for word in keywords:
        pattern = f"%{word}%"
        conditions.append(
            "(title LIKE ? OR category LIKE ? OR content LIKE ?)"
        )
        values.extend([pattern, pattern, pattern])

    query = f"""
        SELECT id, title, category, content
        FROM knowledge
        WHERE {" OR ".join(conditions)}
        ORDER BY id DESC
        LIMIT ?
    """

    values.append(limit)

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(query, values)
    results = cursor.fetchall()
    conn.close()

    return results


# =========================================================
# 9. PDF TEXT PROCESSING
# =========================================================

def split_text_into_chunks(text, chunk_size=3500, overlap=400):
    text = text.replace("\r", "")
    paragraphs = text.split("\n")

    chunks = []
    current_chunk = ""

    for paragraph in paragraphs:
        paragraph = paragraph.strip()

        if not paragraph:
            continue

        if len(current_chunk) + len(paragraph) > chunk_size:
            if current_chunk:
                chunks.append(current_chunk)
                current_chunk = current_chunk[-overlap:]

        current_chunk += paragraph + "\n"

    if current_chunk.strip():
        chunks.append(current_chunk.strip())

    return chunks


def search_pdf_chunks(question, chunks, limit=5):
    stop_words = {
        "what", "when", "where", "who", "why", "how",
        "the", "is", "are", "was", "were", "and", "or",
        "for", "with", "from", "this", "that", "about",
        "explain", "tell", "give", "describe"
    }

    keywords = [
        word for word in re.findall(
            r"[a-zA-Z0-9]+", question.lower()
        )
        if len(word) > 2 and word not in stop_words
    ]

    scored_chunks = []

    for index, chunk in enumerate(chunks):
        chunk_lower = chunk.lower()

        score = sum(
            chunk_lower.count(word)
            for word in keywords
        )

        if score > 0:
            scored_chunks.append((score, index, chunk))

    scored_chunks.sort(
        key=lambda item: item[0],
        reverse=True
    )

    return [
        chunk for score, index, chunk
        in scored_chunks[:limit]
    ]


def prepare_pdf_context(chunks, max_chars=7500):
    if not chunks:
        return ""

    total_length = sum(len(chunk) for chunk in chunks)

    if total_length <= max_chars:
        return "\n\n".join(chunks)

    number_of_sections = min(8, len(chunks))
    selected_indexes = []

    if number_of_sections == 1:
        selected_indexes = [0]
    else:
        for i in range(number_of_sections):
            index = round(
                i * (len(chunks) - 1) /
                (number_of_sections - 1)
            )

            if index not in selected_indexes:
                selected_indexes.append(index)

    section_budget = max(
        500,
        max_chars // max(1, len(selected_indexes))
    )

    selected_text = []

    for index in selected_indexes:
        section = chunks[index][:section_budget]
        selected_text.append(
            f"\n[PDF SECTION {index + 1}]\n{section}"
        )

    return "\n\n".join(selected_text)[:max_chars]


# =========================================================
# 10. GROQ ERROR HANDLING
# =========================================================

def is_large_request_error(error):
    error_text = str(error).lower()

    return (
        getattr(error, "status_code", None) == 413
        or "413" in error_text
        or "request too large" in error_text
        or "tokens per minute" in error_text
        or "tpm" in error_text
        or "rate_limit_exceeded" in error_text
    )


def generate_pdf_response(
    system_prompt,
    pdf_content,
    task_prompt,
    max_tokens=2500
):
    user_message = (
        f"PDF CONTENT:\n{pdf_content}\n\n"
        f"TASK:\n{task_prompt}"
    )

    try:
        result = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_message
                }
            ],
            temperature=0.5,
            max_tokens=max_tokens
        )

        return result.choices[0].message.content or ""

    except Exception as first_error:
        if not is_large_request_error(first_error):
            raise

        smaller_context = pdf_content[:4000]

        smaller_task = (
            task_prompt
            + "\nKeep the response concise while covering "
              "the most important information."
        )

        smaller_message = (
            f"PDF CONTENT:\n{smaller_context}\n\n"
            f"TASK:\n{smaller_task}"
        )

        try:
            result = client.chat.completions.create(
                model=MODEL_NAME,
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": smaller_message
                    }
                ],
                temperature=0.5,
                max_tokens=min(max_tokens, 1800)
            )

            return result.choices[0].message.content or ""

        except Exception:
            raise first_error


# =========================================================
# 11. NOTES STYLING
# =========================================================

def add_notes_style():
    st.markdown("""
    <style>
    .notes-title {
        color: #60A5FA;
        font-size: 27px;
        font-weight: 800;
        padding-bottom: 8px;
        border-bottom: 3px solid #3730A3;
        margin-top: 25px;
    }

    .notes-subtitle {
        color: #C4B5FD;
        font-size: 21px;
        font-weight: 750;
        margin-top: 20px;
        margin-bottom: 10px;
    }

    .notes-definition {
        background-color: #172554;
        border-left: 5px solid #3B82F6;
        border-radius: 9px;
        padding: 13px;
        margin: 12px 0;
    }

    .notes-important {
        background-color: #422006;
        border-left: 5px solid #D97706;
        border-radius: 9px;
        padding: 13px;
        margin: 12px 0;
    }

    .notes-example {
        background-color: #052E16;
        border-left: 5px solid #16A34A;
        border-radius: 9px;
        padding: 13px;
        margin: 12px 0;
    }

    .notes-warning {
        background-color: #450A0A;
        border-left: 5px solid #DC2626;
        border-radius: 9px;
        padding: 13px;
        margin: 12px 0;
    }

    .notes-formula {
        background-color: #3B0764;
        border-left: 5px solid #9333EA;
        border-radius: 9px;
        padding: 13px;
        margin: 12px 0;
        font-weight: 600;
    }
    </style>
    """, unsafe_allow_html=True)


def format_note_content(answer):
    lines = answer.splitlines()
    formatted_lines = []

    for line in lines:
        stripped = line.strip()

        if stripped.startswith("### "):
            heading = html.escape(stripped[4:])
            formatted_lines.append(
                f'<h3 class="notes-subtitle">{heading}</h3>'
            )

        elif stripped.startswith("## "):
            heading = html.escape(stripped[3:])
            formatted_lines.append(
                f'<h2 class="notes-title">{heading}</h2>'
            )

        elif stripped.startswith("# "):
            heading = html.escape(stripped[2:])
            formatted_lines.append(
                f'<h2 class="notes-title">{heading}</h2>'
            )

        else:
            formatted_lines.append(line)

    return "\n".join(formatted_lines)


def create_fallback_diagram(answer):
    headings = re.findall(
        r"(?m)^#{1,3}\s+(.+)$",
        answer
    )

    if not headings:
        headings = re.findall(
            r"(?m)^\s*\d+[\.\)]\s+(.+)$",
            answer
        )

    clean_headings = []

    for heading in headings:
        heading = re.sub(r"[*_`]", "", heading).strip()

        if heading and heading not in clean_headings:
            clean_headings.append(heading)

    clean_headings = clean_headings[:7]

    if len(clean_headings) < 2:
        return None

    def dot_escape(value):
        return (
            value.replace("\\", "\\\\")
            .replace('"', '\\"')
            .replace("\n", " ")
        )

    dot = """
    digraph MindVault {
        graph [
            rankdir=TB,
            bgcolor="transparent",
            nodesep=0.45,
            ranksep=0.55
        ];

        node [
            shape=box,
            style="rounded,filled",
            fillcolor="#172554",
            color="#6366F1",
            fontcolor="#E0E7FF",
            fontname="Arial",
            fontsize=12,
            margin=0.18
        ];

        edge [
            color="#8B5CF6",
            penwidth=1.5,
            arrowsize=0.8
        ];
    """

    dot += (
        '\nMain [label="MAIN TOPIC", '
        'fillcolor="#4C1D95", color="#A78BFA", fontcolor="white"];\n'
    )

    for index, heading in enumerate(clean_headings):
        label = dot_escape(heading)

        dot += (
            f'N{index} [label="{label}"];\n'
            f'Main -> N{index};\n'
        )

    dot += "}"
    return dot


def display_ai_answer(answer, colourful_notes=False):
    dot_pattern = r"```(?:dot|graphviz)\s*(.*?)```"

    diagrams = re.findall(
        dot_pattern,
        answer,
        flags=re.IGNORECASE | re.DOTALL
    )

    text_content = re.sub(
        dot_pattern,
        "",
        answer,
        flags=re.IGNORECASE | re.DOTALL
    )

    if colourful_notes:
        add_notes_style()
        text_content = format_note_content(text_content)

    if text_content.strip():
        st.markdown(
            text_content,
            unsafe_allow_html=True
        )

    if diagrams:
        for diagram_number, diagram in enumerate(diagrams, 1):
            st.markdown(f"### 📊 Diagram {diagram_number}")

            try:
                st.graphviz_chart(
                    diagram.strip(),
                    use_container_width=True
                )
            except Exception as error:
                st.warning(
                    f"Diagram could not be rendered: {error}"
                )
                st.code(diagram, language="dot")

    elif colourful_notes:
        st.markdown("### 🧠 Concept Map")

        fallback_diagram = create_fallback_diagram(answer)

        if fallback_diagram:
            try:
                st.graphviz_chart(
                    fallback_diagram,
                    use_container_width=True
                )

                st.caption(
                    "Automatically created from your notes. "
                    "This is a topic map, not a substitute "
                    "for a detailed scientific diagram."
                )
            except Exception as error:
                st.warning(
                    f"Concept map could not be rendered: {error}"
                )
        else:
            st.info(
                "The AI did not provide enough section headings "
                "to build a concept map."
            )


# =========================================================
# 12. NAVIGATION
# =========================================================

st.sidebar.markdown("""
<div style="
    padding: 14px 8px 20px 8px;
    text-align: center;
">
    <div style="
        font-size: 31px;
        font-weight: 900;
        letter-spacing: 2px;
        background: linear-gradient(90deg, #A78BFA, #22D3EE);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    ">
        MINDVAULT
    </div>
    <div style="
        color: #94A3B8;
        font-size: 10px;
        letter-spacing: 5px;
        margin-top: 3px;
    ">
        ARTIFICIAL INTELLIGENCE
    </div>
</div>
""", unsafe_allow_html=True)

PAGES = [
    "📊 Dashboard",
    "🏠 AI Chat",
    "📚 Knowledge Vault",
    "📄 PDF Intelligence",
    "📅 Task Planner"
]


def navigate_to(page_name):
    st.session_state.main_navigation = page_name


page = st.sidebar.radio(
    "Navigation",
    options=PAGES,
    index=0,
    key="main_navigation"
)

dashboard_data = get_dashboard_data()

st.sidebar.divider()

st.sidebar.metric(
    "Saved Memories",
    dashboard_data["memory_count"]
)

st.sidebar.metric(
    "Pending Tasks",
    dashboard_data["pending_count"]
)


# =========================================================
# 13. DASHBOARD
# =========================================================

if page == "📊 Dashboard":

    st.markdown("""
    <div style="
        padding: 22px;
        border-radius: 18px;
        background: linear-gradient(110deg, #171333, #10243A);
        border: 1px solid rgba(139, 92, 246, 0.45);
        box-shadow: 0 8px 30px rgba(0,0,0,0.25);
    ">
        <div style="
            font-size: 30px;
            font-weight: 900;
            letter-spacing: 1px;
            color: #F8FAFC;
        ">
            MINDVAULT <span style="color:#22D3EE;">AI</span>
        </div>
        <div style="
            color: #A5B4FC;
            font-size: 13px;
            margin-top: 7px;
        ">
            YOUR PERSONAL PRODUCTIVITY & KNOWLEDGE HUB
        </div>
    </div>
    """, unsafe_allow_html=True)

    today = date.today()

    st.markdown("### Welcome back!")

    st.caption(today.strftime("%A, %d %B %Y"))

    st.divider()

    st.subheader("📊 Your Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Today's Tasks",
        dashboard_data["today_count"]
    )

    col2.metric(
        "Pending Tasks",
        dashboard_data["pending_count"]
    )

    col3.metric(
        "Saved Memories",
        dashboard_data["memory_count"]
    )

    col4.metric(
        "Saved PDFs",
        dashboard_data["pdf_count"]
    )

    st.divider()
    st.subheader("🎯 Task Progress")

    total_tasks = (
        dashboard_data["pending_count"]
        + dashboard_data["completed_count"]
    )

    if total_tasks > 0:
        progress = (
            dashboard_data["completed_count"] / total_tasks
        )

        st.progress(progress)

        st.caption(
            f"{dashboard_data['completed_count']} of "
            f"{total_tasks} tasks completed "
            f"({round(progress * 100)}%)."
        )
    else:
        st.info(
            "No tasks yet. Add your first task in Task Planner."
        )

    if dashboard_data["overdue_count"] > 0:
        st.warning(
            f"You have {dashboard_data['overdue_count']} "
            "overdue task(s). Check your Task Planner."
        )

    st.divider()
    st.subheader("⚡ Quick Access")

    quick_col1, quick_col2, quick_col3, quick_col4 = st.columns(4)

    with quick_col1:
        st.button(
            "💬 AI Chat",
            use_container_width=True,
            on_click=navigate_to,
            args=("🏠 AI Chat",)
        )

    with quick_col2:
        st.button(
            "📚 Knowledge Vault",
            use_container_width=True,
            on_click=navigate_to,
            args=("📚 Knowledge Vault",)
        )

    with quick_col3:
        st.button(
            "📄 PDF Intelligence",
            use_container_width=True,
            on_click=navigate_to,
            args=("📄 PDF Intelligence",)
        )

    with quick_col4:
        st.button(
            "📅 Task Planner",
            use_container_width=True,
            on_click=navigate_to,
            args=("📅 Task Planner",)
        )

    st.divider()

    left_col, right_col = st.columns(2)

    with left_col:
        st.subheader("📌 Today's Schedule")

        if dashboard_data["today_tasks"]:
            for task in dashboard_data["today_tasks"]:
                task_id, title, due_date, priority, status = task

                priority_icon = {
                    "High": "🔴",
                    "Medium": "🟡",
                    "Low": "🟢"
                }.get(priority, "⚪")

                st.markdown(f"**{priority_icon} {title}**")
                st.caption(f"Priority: {priority}")
                st.divider()
        else:
            st.info("No tasks due today.")

    with right_col:
        st.subheader("🗓️ Upcoming Tasks")

        if dashboard_data["upcoming_tasks"]:
            for task in dashboard_data["upcoming_tasks"]:
                task_id, title, due_date, priority, status = task

                formatted_date = date.fromisoformat(
                    due_date
                ).strftime("%d %b %Y")

                priority_icon = {
                    "High": "🔴",
                    "Medium": "🟡",
                    "Low": "🟢"
                }.get(priority, "⚪")

                st.markdown(f"**{priority_icon} {title}**")
                st.caption(
                    f"Due: {formatted_date} | Priority: {priority}"
                )
                st.divider()
        else:
            st.info("No upcoming pending tasks.")

    st.divider()

    recent_col1, recent_col2 = st.columns(2)

    with recent_col1:
        st.subheader("📄 Recent PDFs")

        if dashboard_data["recent_pdfs"]:
            for pdf_name, created_at in dashboard_data["recent_pdfs"]:
                st.markdown(f"📄 **{pdf_name}**")
                st.caption(f"Added: {created_at}")
        else:
            st.info("No PDFs uploaded yet.")

    with recent_col2:
        st.subheader("🧠 Recent Memories")

        if dashboard_data["recent_memories"]:
            for title, category in dashboard_data["recent_memories"]:
                st.markdown(f"📌 **{title}**")
                st.caption(f"Category: {category}")
        else:
            st.info("No memories saved yet.")

    st.divider()

    st.caption(
        "MindVault AI | Your personal productivity workspace"
    )


# =========================================================
# 14. AI CHAT
# =========================================================

elif page == "🏠 AI Chat":

    st.title("🧠 MindVault AI")

    st.caption(
        "Your personal AI assistant and second brain."
    )

    if "messages" not in st.session_state:
        st.session_state.messages = []

    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    question = st.chat_input("Ask MindVault anything...")

    if question:
        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        memories = search_memory(question, limit=3)
        memory_context = ""

        if memories:
            memory_context = "\n\nRELEVANT SAVED MEMORIES:\n"

            for memory in memories:
                memory_context += (
                    f"\nTitle: {memory[1]}"
                    f"\nCategory: {memory[2]}"
                    f"\nInformation: {memory[3]}\n"
                )

        system_prompt = """
You are MindVault AI, a helpful personal knowledge
and productivity assistant.

Your responsibilities:
1. Answer questions clearly and accurately.
2. Explain difficult topics in simple language.
3. Help users organize information and tasks.
4. Use saved memories when relevant.
5. Never invent information about saved memories.
6. If saved information is insufficient, say so.
7. Give practical examples when useful.
"""

        messages = [{
            "role": "system",
            "content": system_prompt + memory_context
        }]

        messages.extend(st.session_state.messages[-6:])

        with st.chat_message("assistant"):
            try:
                with st.spinner("MindVault is thinking..."):
                    result = client.chat.completions.create(
                        model=MODEL_NAME,
                        messages=messages,
                        temperature=0.6,
                        max_tokens=1024
                    )

                    answer = (
                        result.choices[0].message.content or ""
                    )

                st.markdown(answer)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

                if memories:
                    with st.expander("🧠 Memories used"):
                        for memory in memories:
                            st.write(f"**{memory[1]}**")
                            st.write(memory[3])

            except Exception as error:
                st.error(f"AI Error: {error}")


# =========================================================
# 15. KNOWLEDGE VAULT
# =========================================================

elif page == "📚 Knowledge Vault":

    st.title("📚 Knowledge Vault")

    st.caption("Save information that matters to you.")

    with st.form("save_memory_form"):
        st.subheader("➕ Save New Information")

        title = st.text_input("Title")

        category = st.selectbox(
            "Category",
            [
                "Personal",
                "Study",
                "Work",
                "Ideas",
                "Goals",
                "Tasks",
                "Other"
            ]
        )

        content = st.text_area(
            "Information",
            height=150
        )

        submitted = st.form_submit_button("💾 Save Memory")

        if submitted:
            if title.strip() and content.strip():
                conn = get_connection()
                cursor = conn.cursor()

                cursor.execute("""
                    INSERT INTO knowledge
                    (title, category, content)
                    VALUES (?, ?, ?)
                """, (
                    title.strip(),
                    category,
                    content.strip()
                ))

                conn.commit()
                conn.close()

                st.success("Memory saved successfully!")
                st.rerun()
            else:
                st.warning(
                    "Please enter both title and information."
                )

    st.divider()
    st.subheader("🔍 Search Memories")

    search_query = st.text_input(
        "Search your saved information"
    )

    conn = get_connection()
    cursor = conn.cursor()

    if search_query.strip():
        pattern = f"%{search_query.strip()}%"

        cursor.execute("""
            SELECT id, title, category, content
            FROM knowledge
            WHERE title LIKE ?
            OR category LIKE ?
            OR content LIKE ?
            ORDER BY id DESC
        """, (pattern, pattern, pattern))
    else:
        cursor.execute("""
            SELECT id, title, category, content
            FROM knowledge
            ORDER BY id DESC
        """)

    entries = cursor.fetchall()
    conn.close()

    st.subheader(
        f"Your Saved Information ({len(entries)})"
    )

    if not entries:
        st.info("No saved information found.")

    for entry in entries:
        with st.expander(
            f"📌 {entry[1]} — {entry[2]}"
        ):
            st.write(entry[3])

            if st.button(
                "🗑️ Delete",
                key=f"delete_memory_{entry[0]}"
            ):
                conn = get_connection()
                cursor = conn.cursor()

                cursor.execute(
                    "DELETE FROM knowledge WHERE id = ?",
                    (entry[0],)
                )

                conn.commit()
                conn.close()

                st.success("Memory deleted.")
                st.rerun()


# =========================================================
# 16. PDF INTELLIGENCE
# =========================================================

elif page == "📄 PDF Intelligence":

    from pypdf import PdfReader

    st.title("📄 PDF Intelligence")

    st.caption(
        "Upload, understand and learn from your PDFs."
    )

    st.subheader("📤 Upload a PDF")

    with st.form("pdf_upload_form", clear_on_submit=True):

        uploaded_file = st.file_uploader(
            "Choose your PDF",
            type=["pdf"]
        )

        save_pdf = st.form_submit_button(
            "💾 Save PDF & Start Chat",
            type="primary"
        )

        if save_pdf:
            if uploaded_file is None:
                st.warning("Please select a PDF first.")
            else:
                try:
                    file_bytes = uploaded_file.getvalue()

                    file_hash = hashlib.sha256(
                        file_bytes
                    ).hexdigest()

                    reader = PdfReader(BytesIO(file_bytes))
                    pdf_text = ""

                    for page_number, pdf_page in enumerate(
                        reader.pages
                    ):
                        extracted = pdf_page.extract_text() or ""

                        pdf_text += (
                            f"\n\nPAGE {page_number + 1}\n"
                            + extracted
                        )

                    if not pdf_text.strip():
                        st.warning(
                            "No readable text found. "
                            "This may be a scanned PDF."
                        )
                    else:
                        new_chat_id = create_pdf_chat(
                            uploaded_file.name,
                            pdf_text,
                            file_hash
                        )

                        st.session_state.active_pdf_chat_id = (
                            new_chat_id
                        )

                        st.success(
                            f"PDF saved successfully! "
                            f"{len(reader.pages)} pages."
                        )

                        st.rerun()

                except Exception as error:
                    st.error(f"PDF Error: {error}")

    st.divider()
    st.subheader("🕘 PDF Chat History")

    saved_chats = get_all_pdf_chats()

    if saved_chats:
        chat_ids = [chat[0] for chat in saved_chats]

        chat_labels = {
            chat[0]: f"{chat[1]} — {chat[2]}"
            for chat in saved_chats
        }

        if (
            "active_pdf_chat_id" not in st.session_state
            or st.session_state.active_pdf_chat_id not in chat_ids
        ):
            st.session_state.active_pdf_chat_id = chat_ids[0]

        selected_chat_id = st.selectbox(
            "Open an earlier PDF conversation",
            options=chat_ids,
            format_func=lambda chat_id: chat_labels[chat_id],
            key="pdf_history_selector"
        )

        st.session_state.active_pdf_chat_id = selected_chat_id
        active_chat = get_pdf_chat(selected_chat_id)

    else:
        active_chat = None
        st.info(
            "No PDF conversations saved yet. "
            "Upload a PDF above to start your first conversation."
        )

    if active_chat:

        chat_id = active_chat[0]
        pdf_name = active_chat[1]
        pdf_text = active_chat[2]

        pdf_chunks = split_text_into_chunks(pdf_text)

        st.session_state.pdf_text = pdf_text
        st.session_state.pdf_name = pdf_name
        st.session_state.pdf_chunks = pdf_chunks

        st.divider()
        st.markdown(f"### 📄 {pdf_name}")

        st.caption(
            f"Conversation ID: {chat_id} | "
            f"{len(pdf_chunks)} searchable sections"
        )

        with st.expander("📖 Preview extracted PDF text"):
            st.text(pdf_text[:5000])

        st.subheader("💬 Conversation")

        previous_messages = get_pdf_messages(chat_id)

        if not previous_messages:
            st.info(
                "No questions yet. Choose an action below to begin."
            )

        for message in previous_messages:
            role = message[0]
            content = message[1]

            with st.chat_message(role):
                if role == "assistant":
                    display_ai_answer(content)
                else:
                    st.markdown(content)

        st.divider()
        st.subheader("🧠 What would you like to do?")

        action = st.selectbox(
            "Choose an action",
            [
                "Explain this PDF",
                "Explain for JEE / NEET",
                "Generate detailed notes",
                "Generate MCQs",
                "Summarize chapter",
                "Ask a question"
            ],
            key=f"pdf_action_{chat_id}"
        )

        user_question = ""

        if action == "Ask a question":
            user_question = st.text_input(
                "Ask anything about your PDF",
                key=f"pdf_question_{chat_id}"
            )

        if st.button(
            "✨ Generate",
            type="primary",
            key=f"generate_pdf_{chat_id}"
        ):

            if (
                action == "Ask a question"
                and not user_question.strip()
            ):
                st.warning("Enter a question first.")

            else:

                prompts = {
                    "Explain this PDF": """
Explain the PDF in simple language with examples.
Use clear headings and explain important concepts
step by step.
""",

                    "Explain for JEE / NEET": """
Teach this PDF as a competitive exam foundation lesson.

Start from the student's school-level knowledge.

Explain:
1. Basic concepts from zero.
2. Important definitions.
3. Why and how each concept works.
4. Simple real-life examples.
5. Important formulas and their meanings.
6. Connections to relevant JEE concepts.
7. Connections to relevant NEET concepts.
8. Identify which connections are actually relevant
   and which are only prerequisite knowledge.
9. Solved examples from easy to intermediate.
10. Competitive-exam foundation problems.
11. Common mistakes.
12. A short revision summary.

Do not jump to advanced concepts without prerequisites.
Do not falsely claim that a Class 9 topic is directly
tested at JEE Advanced or NEET level.
Use simple language and step-by-step reasoning.
""",

                    "Generate detailed notes": """
Create detailed, attractive study notes for a school student.

OUTPUT FORMAT:
Use Markdown headings:
# for the main title
## for major sections
### for smaller sections

Do not write the entire answer as plain paragraphs.

CONTENT:
1. Introduction to the topic.
2. Definitions in simple language.
3. Detailed explanation of every important concept.
4. Important facts and key points.
5. Tables for comparisons and classifications.
6. Formulas with meanings of every symbol.
7. Step-by-step solved examples.
8. Real-life applications.
9. Common mistakes.
10. Quick revision summary.

Use these visual labels when relevant:

📘 **DEFINITION:**
⭐ **IMPORTANT:**
🟣 **FORMULA:**
🟢 **EXAMPLE:**
⚠️ **COMMON MISTAKE:**

DIAGRAMS:
Include a relevant Graphviz DOT diagram or flowchart
when the topic supports one.

Put each diagram in its own fenced code block
starting with ```dot and ending with ```.

Use valid Graphviz syntax.
Make the diagram specific to the actual PDF topic.
Do not simply repeat generic labels.
Use meaningful scientific labels and correct connections.

SOURCE:
Use the uploaded PDF as the primary source.
Never invent facts or pretend outside information
came from the PDF.
If outside knowledge is needed, label it clearly.

Make notes detailed, accurate, organized and easy to revise.
""",

                    "Generate MCQs": """
Generate at least 25 unique MCQs based on the PDF.

Requirements:
- Four options per question (A, B, C, D).
- Exactly one best answer per question.
- Show the correct answer.
- Explain why it is correct.
- Avoid repeating the same question.
- Use easy, medium and challenging questions.
- Keep questions relevant to the uploaded material.
- Do not create an interactive quiz.
- If the PDF is short, do not invent unrelated questions.
""",

                    "Summarize chapter": """
Create a structured chapter summary.

Include:
- Main topics
- Key definitions
- Important facts
- Formulas
- Examples where useful
- Final revision points
"""
                }

                prompt = (
                    user_question
                    if action == "Ask a question"
                    else prompts[action]
                )

                if action == "Ask a question":
                    relevant_chunks = search_pdf_chunks(
                        user_question,
                        pdf_chunks,
                        limit=3
                    )

                    pdf_content = "\n\n".join(relevant_chunks)

                    if not pdf_content.strip():
                        pdf_content = (
                            "No matching sections were found "
                            "using keyword search. Explain this limitation."
                        )

                    pdf_content = pdf_content[:6500]

                else:
                    pdf_content = prepare_pdf_context(
                        pdf_chunks,
                        max_chars=7500
                    )

                system_prompt = """
You are MindVault AI, an intelligent PDF learning assistant.

SOURCE RULES:
1. First check whether the answer exists in the supplied PDF.
2. If the PDF contains the answer, explain it using the PDF.
3. If the PDF does not contain the answer, never pretend it does.
4. Clearly mention when PDF information is insufficient.
5. You may use general knowledge when useful.
6. Clearly separate outside knowledge under:
   "Outside your PDF — AI Knowledge".
7. Be honest about uncertainty.
8. Explain prerequisites before advanced concepts.
9. Do not fabricate JEE or NEET relevance.
10. Use simple and accurate language.
11. Do not claim selected excerpts represent every PDF page.

FOR DETAILED NOTES:
- Follow the requested Markdown structure.
- Use the exact visual labels requested.
- Include a valid, topic-specific Graphviz DOT diagram
  whenever the topic supports a diagram.
- Put DOT code inside a fenced dot code block.
- Check that the DOT syntax is valid.
- Never invent scientific relationships.
- Avoid unnecessary repetition.
"""

                token_limits = {
                    "Explain this PDF": 2000,
                    "Explain for JEE / NEET": 2800,
                    "Generate detailed notes": 3000,
                    "Generate MCQs": 4200,
                    "Summarize chapter": 1800,
                    "Ask a question": 1200
                }

                try:
                    with st.spinner(
                        "MindVault is analyzing your PDF..."
                    ):
                        answer = generate_pdf_response(
                            system_prompt=system_prompt,
                            pdf_content=pdf_content,
                            task_prompt=prompt,
                            max_tokens=token_limits[action]
                        )

                    saved_question = (
                        user_question.strip()
                        if action == "Ask a question"
                        else f"Action: {action}"
                    )

                    save_pdf_message(
                        chat_id,
                        "user",
                        saved_question
                    )

                    save_pdf_message(
                        chat_id,
                        "assistant",
                        answer
                    )

                    st.success(
                        "Conversation saved to PDF Chat History."
                    )

                    with st.chat_message("user"):
                        st.markdown(saved_question)

                    with st.chat_message("assistant"):

                        if action == "Generate detailed notes":
                            st.markdown(
                                "## 🎨 Your Colourful Study Notes"
                            )

                            st.caption(
                                "Colour-styled headings, definitions, "
                                "formulas, examples and concept diagrams."
                            )

                        display_ai_answer(
                            answer,
                            colourful_notes=(
                                action == "Generate detailed notes"
                            )
                        )

                except Exception as error:
                    st.error(f"AI Error: {error}")

                    st.info(
                        "If this is a Groq request-size or TPM error, "
                        "try again after your usage limit resets. "
                        "The app also retries once with a smaller request."
                    )


# =========================================================
# 17. TASK PLANNER
# =========================================================

elif page == "📅 Task Planner":

    st.title("📅 Task Planner")

    st.caption(
        "Plan your work, set deadlines and track your progress."
    )

    today = date.today()
    tasks = get_all_tasks()

    pending_tasks = [
        task for task in tasks
        if task[5] == "Pending"
    ]

    completed_tasks = [
        task for task in tasks
        if task[5] == "Completed"
    ]

    overdue_tasks = [
        task for task in pending_tasks
        if task[3] < today.isoformat()
    ]

    st.subheader("📊 Your Progress")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Tasks", len(tasks))
    col2.metric("Pending", len(pending_tasks))
    col3.metric("Completed", len(completed_tasks))
    col4.metric("Overdue", len(overdue_tasks))

    if tasks:
        progress = len(completed_tasks) / len(tasks)
        st.progress(progress)

        st.caption(
            f"{len(completed_tasks)} out of {len(tasks)} tasks "
            f"completed ({round(progress * 100)}%)."
        )

    st.divider()

    # ADD TASK

    st.subheader("➕ Add a New Task")

    with st.form("add_task_form", clear_on_submit=True):

        task_title = st.text_input(
            "Task title",
            placeholder="Example: Complete Maths Chapter 3"
        )

        task_description = st.text_area(
            "Description (optional)",
            placeholder="Add details about what you need to do...",
            height=90
        )

        col1, col2 = st.columns(2)

        with col1:
            task_due_date = st.date_input(
                "Due date",
                value=today,
                min_value=date(2000, 1, 1),
                max_value=date(2100, 12, 31)
            )

        with col2:
            task_priority = st.selectbox(
                "Priority",
                ["High", "Medium", "Low"],
                index=1
            )

        add_submitted = st.form_submit_button(
            "➕ Add Task",
            type="primary",
            use_container_width=True
        )

        if add_submitted:
            if task_title.strip():
                add_task(
                    task_title,
                    task_description,
                    task_due_date,
                    task_priority
                )

                st.success("Task added successfully!")
                st.rerun()
            else:
                st.warning("Please enter a task title.")

    st.divider()

    # TASK FILTERS

    st.subheader("📋 Your Tasks")

    task_view = st.selectbox(
        "Choose which tasks to display",
        [
            "All Tasks",
            "Today's Tasks",
            "Upcoming Tasks",
            "Overdue Tasks",
            "Completed Tasks",
            "Choose a Specific Date"
        ],
        key="task_view_filter"
    )

    filtered_tasks = tasks

    if task_view == "Today's Tasks":
        filtered_tasks = [
            task for task in tasks
            if task[3] == today.isoformat()
            and task[5] == "Pending"
        ]

    elif task_view == "Upcoming Tasks":
        filtered_tasks = [
            task for task in tasks
            if task[3] > today.isoformat()
            and task[5] == "Pending"
        ]

    elif task_view == "Overdue Tasks":
        filtered_tasks = [
            task for task in tasks
            if task[3] < today.isoformat()
            and task[5] == "Pending"
        ]

    elif task_view == "Completed Tasks":
        filtered_tasks = [
            task for task in tasks
            if task[5] == "Completed"
        ]

    elif task_view == "Choose a Specific Date":
        selected_date = st.date_input(
            "Select a date",
            value=today,
            key="task_filter_date"
        )

        filtered_tasks = [
            task for task in tasks
            if task[3] == selected_date.isoformat()
        ]

    st.caption(
        f"Showing {len(filtered_tasks)} task(s)."
    )

    # DISPLAY TASKS

    if not filtered_tasks:
        st.info(
            "No tasks found in this view. Add a task above "
            "or choose another date."
        )

    for task in filtered_tasks:

        task_id = task[0]
        title = task[1]
        description = task[2]
        due_date_text = task[3]
        priority = task[4]
        status = task[5]

        due_date_obj = date.fromisoformat(due_date_text)

        if status == "Completed":
            status_label = "✅ Completed"
        elif due_date_obj < today:
            status_label = "🔴 Overdue"
        elif due_date_obj == today:
            status_label = "🟡 Due Today"
        else:
            status_label = "📅 Upcoming"

        priority_icon = {
            "High": "🔴",
            "Medium": "🟡",
            "Low": "🟢"
        }.get(priority, "⚪")

        with st.expander(
            f"{'✅' if status == 'Completed' else '📝'} "
            f"{title} | {due_date_obj.strftime('%d %b %Y')}"
        ):

            st.write(f"**Status:** {status_label}")
            st.write(f"**Priority:** {priority_icon} {priority}")

            if description.strip():
                st.write("**Description:**")
                st.write(description)
            else:
                st.caption("No description added.")

            st.caption(
                f"Created: {task[6] if task[6] else 'Unknown'}"
            )

            action_col1, action_col2 = st.columns(2)

            with action_col1:

                if status == "Pending":
                    if st.button(
                        "✅ Mark Completed",
                        key=f"complete_task_{task_id}",
                        use_container_width=True
                    ):
                        update_task_status(
                            task_id,
                            "Completed"
                        )
                        st.rerun()

                else:
                    if st.button(
                        "↩️ Mark Pending",
                        key=f"pending_task_{task_id}",
                        use_container_width=True
                    ):
                        update_task_status(
                            task_id,
                            "Pending"
                        )
                        st.rerun()

            with action_col2:
                if st.button(
                    "🗑️ Delete Task",
                    key=f"delete_task_{task_id}",
                    use_container_width=True
                ):
                    delete_task(task_id)
                    st.rerun()

    # EDIT TASK

    st.divider()
    st.subheader("✏️ Edit a Task")

    if tasks:

        task_options = {
            task[0]: f"{task[1]} — {task[3]} ({task[5]})"
            for task in tasks
        }

        selected_edit_id = st.selectbox(
            "Select a task to edit",
            options=list(task_options.keys()),
            format_func=lambda task_id: task_options[task_id],
            key="edit_task_selector"
        )

        selected_task = get_task(selected_edit_id)

        if selected_task:

            with st.form(
                f"edit_task_form_{selected_edit_id}"
            ):

                edit_title = st.text_input(
                    "Task title",
                    value=selected_task[1],
                    key=f"edit_title_{selected_edit_id}"
                )

                edit_description = st.text_area(
                    "Description",
                    value=selected_task[2],
                    height=90,
                    key=f"edit_description_{selected_edit_id}"
                )

                edit_col1, edit_col2 = st.columns(2)

                with edit_col1:
                    edit_due_date = st.date_input(
                        "Due date",
                        value=date.fromisoformat(selected_task[3]),
                        key=f"edit_date_{selected_edit_id}"
                    )

                with edit_col2:
                    edit_priority = st.selectbox(
                        "Priority",
                        ["High", "Medium", "Low"],
                        index=["High", "Medium", "Low"].index(
                            selected_task[4]
                        ),
                        key=f"edit_priority_{selected_edit_id}"
                    )

                update_submitted = st.form_submit_button(
                    "💾 Save Changes",
                    type="primary",
                    use_container_width=True
                )

                if update_submitted:
                    if edit_title.strip():
                        update_task(
                            selected_edit_id,
                            edit_title,
                            edit_description,
                            edit_due_date,
                            edit_priority
                        )

                        st.success("Task updated successfully!")
                        st.rerun()
                    else:
                        st.warning(
                            "Task title cannot be empty."
                        )

    else:
        st.info(
            "Add your first task to start using the planner."
        )

    st.divider()

    st.caption(
        "🔒 Your tasks are stored locally in mindvault.db "
        "and remain saved when you close or restart MindVault AI."
    )
