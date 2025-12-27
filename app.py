import streamlit as st
from transformers import pipeline

@st.cache_resource(show_spinner=True)
def load_model():
    return pipeline("text-generation", model="gpt2")

generator = load_model()

def build_prompt(topic, tone):
    return {
        "clickbait": f"Write a clickbait YouTube title about {topic}:",
        "professional": f"Write a professional YouTube title about {topic}:",
        "funny": f"Write a funny YouTube title about {topic}:"
    }[tone]

def clean_title(prompt, text):
    title = text.replace(prompt, "").strip()
    return title.strip('"').strip(".")

def paraphrase_title(title, tone, count):
    prompt = f"Rewrite this YouTube title in {tone} style: \"{title}\""
    results = generator(prompt, max_length=30, num_return_sequences=count, do_sample=True)
    return [r["generated_text"].replace(prompt, "").strip() for r in results]

st.set_page_config("YouTube Title Generator", layout="centered")

if "history" not in st.session_state:
    st.session_state.history = []

if "show_about" not in st.session_state:
    st.session_state.show_about = False

# --- STYLES ---
st.markdown("""
    <link href="https://fonts.googleapis.com/css2?family=Poppins&display=swap" rel="stylesheet">
    <style>
        body, .css-18e3th9 {
            font-family: 'Poppins', sans-serif;
        }
        .neon-button {
            background: #0ff;
            color: #000;
            font-weight: 700;
            border-radius: 8px;
            padding: 8px 16px;
            cursor: pointer;
            box-shadow:
                0 0 5px #0ff,
                0 0 15px #0ff,
                0 0 30px #0ff;
            border: none;
            transition: all 0.3s ease;
            margin-bottom: 12px;
            width: 100%;
            text-align: center;
        }
        .neon-button:hover {
            box-shadow:
                0 0 10px #0ff,
                0 0 25px #0ff,
                0 0 50px #0ff;
            transform: scale(1.05);
        }
        .neon-text {
            color: #0ff;
            text-shadow:
                0 0 5px #0ff,
                0 0 10px #0ff;
        }
        .about-box {
            background: #001a1a;
            border: 2px solid #0ff;
            border-radius: 15px;
            padding: 15px;
            margin-bottom: 20px;
            color: #a0ffff;
            font-size: 0.95rem;
            line-height: 1.4;
            box-shadow:
                0 0 8px #0ff,
                inset 0 0 5px #0ff;
        }
        /* Dark mode overrides */
        body.dark-mode, .dark-mode .css-18e3th9 {
            background-color: #121212 !important;
            color: #ddd !important;
        }
        .dark-mode textarea, .dark-mode input, .dark-mode select {
            background-color: #333 !important;
            color: white !important;
        }
        .stButton > button {
            width: 100% !important;
            font-size: 1rem !important;
            margin-top: 10px !important;
        }
    </style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.title("⚙️ Settings")
    dark_mode = st.checkbox("Enable Dark Mode")

    if st.button("ℹ️ About", key="about_btn"):
        st.session_state.show_about = not st.session_state.show_about

    if st.session_state.show_about:
        st.markdown("""
        <div class="about-box">
            <h3 class="neon-text">About This Project</h3>
            <p>
            This simple YouTube Title Generator uses GPT-2 from Huggingface transformers to generate catchy video titles.<br><br>
            Features:<br>
            - Generate titles in different tones: clickbait, professional, funny.<br>
            - Improve existing titles with multiple variants.<br>
            - Light/Dark mode toggle with neon-themed styling.<br><br>
            Made with ❤️ by Ammar.
            </p>
        </div>
        """, unsafe_allow_html=True)

# Apply dark mode class toggle
if dark_mode:
    st.markdown(
        """
        <script>
        document.body.classList.add('dark-mode');
        </script>
        """,
        unsafe_allow_html=True,
    )
else:
    st.markdown(
        """
        <script>
        document.body.classList.remove('dark-mode');
        </script>
        """,
        unsafe_allow_html=True,
    )

# Main UI
st.title("🎬 YouTube Title Generator")

topic = st.text_input("Enter your video topic or keyword:")
tone = st.selectbox("Select Tone:", ["clickbait", "professional", "funny"])
num_titles = st.slider("Number of titles to generate:", 1, 5, 3)

if st.button("Generate Titles"):
    if topic.strip() == "":
        st.warning("Please enter a topic!")
    else:
        prompt = build_prompt(topic, tone)
        results = generator(prompt, max_length=30, num_return_sequences=num_titles, do_sample=True)
        titles = []
        st.subheader("Generated Titles:")
        for i, res in enumerate(results, 1):
            title = clean_title(prompt, res["generated_text"])
            titles.append(title)
            st.write(f"{i}. {title} ({len(title)} chars)")
        st.session_state.history.extend(titles)

st.markdown("---")

st.subheader("Improve an Existing Title")
existing_title = st.text_area("Paste your current title:")
num_variants = st.slider("Number of variants:", 1, 3, 2)

if st.button("Improve Title"):
    if existing_title.strip() == "":
        st.warning("Please paste a title to improve!")
    else:
        paraphrases = paraphrase_title(existing_title, tone, num_variants)
        st.subheader("Improved Title Variants:")
        for i, pt in enumerate(paraphrases, 1):
            st.write(f"{i}. {pt}")

if st.session_state.history:
    st.markdown("---")
    st.subheader("History (Last 10 Titles)")
    for title in st.session_state.history[-10:]:
        st.write("- " + title)
