
import os
import streamlit as st

from ai_engine import generate_comments


# -----------------------------
# PAGE SETTINGS
# -----------------------------

st.set_page_config(
    page_title="LinkedIn Comment Generator",
    page_icon="💬",
    layout="wide"
)

st.title("💬 LinkedIn Comment Generator")

st.caption(
    "Paste LinkedIn page content and generate thoughtful comments "
    "for each detected post."
)


# -----------------------------
# DEFAULT INSTRUCTIONS
# -----------------------------

DEFAULT_ROLE = """
You are a thoughtful business and technology professional
who writes meaningful LinkedIn comments.
You communicate like a real person, not a marketing bot.
"""

DEFAULT_SKILLS = """
- Write natural, human-sounding comments.
- Be insightful and add a useful perspective.
- Show that you understand the main point of the post.
- Avoid generic comments such as "Great post" or "Well said".
- Keep comments concise, usually 1 to 3 sentences.
- Do not use dashes.
- Do not use exclamation marks.
- Avoid excessive praise.
- Do not repeat the entire post.
- Do not add hashtags.
- Use professional but conversational English.
"""


# -----------------------------
# GET API KEY
# -----------------------------

def get_api_key():
    try:
        return st.secrets["OPENAI_API_KEY"]
    except Exception:
        return os.getenv("OPENAI_API_KEY")


api_key = get_api_key()


# -----------------------------
# SIDEBAR SETTINGS
# -----------------------------

with st.sidebar:
    st.header("⚙️ AI Settings")

    model = st.text_input(
        "OpenAI Model",
        value="gpt-6.3-astra",
        help="Change this if your API account does not have access to this model."
    )

    st.caption(
        "Your role and writing instructions can be changed "
        "whenever you need."
    )


# -----------------------------
# ROLE DEFINITION
# -----------------------------

st.subheader("1. Role Definition")

role_definition = st.text_area(
    "Tell AI what role to adopt",
    value=DEFAULT_ROLE,
    height=130
)


# -----------------------------
# SKILLS / INSTRUCTIONS
# -----------------------------

st.subheader("2. Skills / Instructions")

skills_instructions = st.text_area(
    "Tell AI how to write the comments",
    value=DEFAULT_SKILLS,
    height=220
)


# -----------------------------
# LINKEDIN INPUT
# -----------------------------

st.subheader("3. Paste LinkedIn Page Content")

pasted_content = st.text_area(
    "Paste the copied content here",
    placeholder=(
        "Copy the LinkedIn page content and paste it here. "
        "It can contain multiple posts."
    ),
    height=300
)

st.caption(
    "Tip: You can paste multiple LinkedIn posts together. "
    "The AI will try to identify each post and keep the original order."
)


# -----------------------------
# GENERATE COMMENTS
# -----------------------------

if st.button("✨ Generate Comments", type="primary", use_container_width=True):

    if not api_key:
        st.error(
            "OpenAI API key not found. Please configure "
            "OPENAI_API_KEY in your secrets."
        )

    elif not pasted_content.strip():
        st.warning("Please paste some LinkedIn content first.")

    elif not role_definition.strip():
        st.warning("Please provide a Role Definition.")

    elif not skills_instructions.strip():
        st.warning("Please provide Skills / Instructions.")

    elif len(pasted_content) > 50000:
        st.warning(
            "Your pasted content is very long. "
            "Please split it into smaller batches."
        )

    else:
        try:
            with st.spinner(
                "AI is detecting posts and generating comments..."
            ):
                posts = generate_comments(
                    api_key=api_key,
                    model=model,
                    role_definition=role_definition,
                    skills_instructions=skills_instructions,
                    pasted_content=pasted_content
                )

            st.session_state["generated_posts"] = posts

        except Exception as error:
            st.error("Something went wrong while generating comments.")
            st.exception(error)


# -----------------------------
# DISPLAY RESULTS
# -----------------------------

if "generated_posts" in st.session_state:

    posts = st.session_state["generated_posts"]

    st.divider()
    st.subheader("4. Generated Comments")

    st.success(
        f"AI detected {len(posts)} post(s) and generated "
        f"{len(posts)} comment(s)."
    )

    if not posts:
        st.warning(
            "No posts were detected. Try pasting the content again."
        )

    for index, post in enumerate(posts):

        st.markdown(f"### Comment {index + 1} for Post {post['post_number']}")

        with st.expander("View detected post excerpt"):
            st.write(post["post_excerpt"])

        st.code(
            post["comment"],
            language=None
        )

        st.divider()
