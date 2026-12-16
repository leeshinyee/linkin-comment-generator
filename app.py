import os
import random
from urllib.parse import quote_plus
import hmac


import streamlit as st

from ai_engine import generate_comments, split_posts


st.set_page_config(page_title="Comment Studio", page_icon="💬", layout="wide")

password = st.text_input("Password", type="password")
expected = st.secrets.get("APP_PASSWORD", "")

if not expected or not hmac.compare_digest(password.encode(), expected.encode()):
    st.info("Enter the password to use this app.")
    st.stop()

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
- Sound like a real person. Short forms are fine now and then.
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


KEYWORDS = [
    "Product onboarding", "User activation", "Build in public", "SaaS growth",
    "Founder lessons", "Customer trust", "Remote work", "AI at work",
    "Leadership", "Career growth",
]
EXAMPLE = (
    "The best onboarding experiences don't start with a product tour. "
    "They start with one small win.\n\n---\n\n"
    "Sharing the messy middle builds more trust than sharing only polished milestones."
)

st.session_state.setdefault("keywords", KEYWORDS[:4])
st.session_state.setdefault("current", 0)


def shuffle():
    st.session_state["keywords"] = random.sample(KEYWORDS, 4)


def use_example():
    st.session_state["pasted"] = EXAMPLE


def move(step):
    st.session_state["current"] += step


# Header and role definition
title_col, role_col = st.columns([3, 1], vertical_alignment="center")
title_col.title("Comment Studio")

with role_col.popover("👤 Role definition", use_container_width=True):
    role_definition = st.text_area("Role", value=DEFAULT_ROLE.strip(), height=130)
    skills_instructions = st.text_area("Writing instructions", value=DEFAULT_SKILLS.strip(), height=220)
    model = st.text_input("OpenAI model", value="gpt-5.6-luna")

# Keywords: each one opens a LinkedIn post search
chips = st.columns(5)
for column, word in zip(chips, st.session_state["keywords"]):
    url = "https://www.linkedin.com/search/results/content/?keywords=" + quote_plus(word)
    column.link_button("# " + word, url, use_container_width=True)
chips[4].button("🔄 Shuffle", on_click=shuffle, use_container_width=True)

left, right = st.columns(2, gap="medium")

with left.container(border=True):
    st.subheader("Pasted posts")
    st.button("Use example", on_click=use_example)
    pasted_content = st.text_area(
        "Pasted posts",
        key="pasted",
        height=320,
        placeholder="Paste LinkedIn posts here. Separate them with --- or Feed post on its own line.",
        label_visibility="collapsed",
    )
    generate = st.button("✨ Generate comments", type="primary", use_container_width=True)
    preview = split_posts(pasted_content)
    st.caption(f"{len(preview)} posts detected")

    with st.expander("Preview separated posts"):
        for n, text in enumerate(preview, start=1):
            st.markdown(f"**Post {n}**")
            st.text(text)

with right.container(border=True):
    st.subheader("Generated comments")

    if generate:
        if not api_key:
            st.error("OpenAI API key not found. Add OPENAI_API_KEY to your secrets.")
        elif not pasted_content.strip():
            st.warning("Please paste some LinkedIn content first.")
        elif not role_definition.strip() or not skills_instructions.strip():
            st.warning("Please fill in Role definition and Writing instructions.")
        elif len(pasted_content) > 50000:
            st.warning("The content is too long. Please split it into smaller batches.")
        else:
            try:
                with st.spinner("Writing comments..."):
                    st.session_state["generated_posts"] = generate_comments(
                        api_key=api_key,
                        model=model,
                        role_definition=role_definition,
                        skills_instructions=skills_instructions,
                        pasted_content=pasted_content,
                    )
                st.session_state["current"] = 0
            except Exception as error:
                st.error("Something went wrong while generating comments.")
                st.exception(error)

    posts = st.session_state.get("generated_posts")

    if not posts:
        st.info("Your comments will appear here.")
    else:
        i = st.session_state["current"]
        post = posts[i]
        st.caption(f"Comment {i + 1} of {len(posts)}")
        # st.code has a built-in copy button in its top right corner
        st.code(post["comment"], language=None, wrap_lines=True)

        with st.expander("View original post excerpt"):
            st.write(post["post_excerpt"])

        previous_col, next_col = st.columns(2)
        previous_col.button("‹ Previous", on_click=move, args=(-1,), disabled=i == 0, use_container_width=True)
        next_col.button("Next ›", on_click=move, args=(1,), disabled=i == len(posts) - 1, use_container_width=True)

        with st.expander("Copy all comments"):
            st.code("\n\n".join(p["comment"] for p in posts), language=None, wrap_lines=True)

st.caption("Review each draft before posting. Nothing is posted automatically.")
