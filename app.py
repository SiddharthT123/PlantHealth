import os
import time

import streamlit as st
from PIL import Image
from google import genai
from google.genai import types
from dotenv import load_dotenv

import auth


# ---------------------------
# CONFIGURATION
# ---------------------------

load_dotenv()

st.set_page_config(
    page_title="Plant Health AI",
    page_icon="🌱",
    layout="wide"
)

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = "gemini-3.5-flash-lite"


# ---------------------------
# DATABASE AND SESSION STATE
# ---------------------------

auth.create_database()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user_name" not in st.session_state:
    st.session_state.user_name = ""


# ---------------------------
# STYLING
# ---------------------------

st.markdown(
    """
    <style>
    :root {
        --leaf: #315b43;
        --leaf-dark: #203d2d;
        --moss: #dce8d9;
        --paper: #f6f7f1;
        --ink: #202a23;
        --muted: #647064;
        --line: #dfe4da;
    }

    .stApp {
        background: var(--paper);
        color: var(--ink);
    }

    .block-container {
        max-width: 1180px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    h1, h2, h3 {
        color: var(--ink);
    }

    h1 {
        font-family: Georgia, serif;
        font-weight: 500;
    }

    [data-testid="stSidebar"] {
        background: #edf1e9;
        border-right: 1px solid var(--line);
    }

    [data-testid="stFileUploader"] section {
        background: #fff;
        border: 1px dashed #9aaa96;
        border-radius: 8px;
    }

    .stButton > button[kind="primary"] {
        background: var(--leaf);
        border-color: var(--leaf);
        color: white;
    }

    .stButton > button[kind="primary"]:hover {
        background: var(--leaf-dark);
        border-color: var(--leaf-dark);
    }

    [data-testid="stImage"] img {
        border-radius: 8px;
    }

    .eyebrow {
        color: var(--leaf);
        font-size: .76rem;
        font-weight: 700;
        letter-spacing: .08em;
        text-transform: uppercase;
    }

    .status {
        display: inline-block;
        padding: .35rem .65rem;
        border-radius: 20px;
        font-size: .8rem;
        font-weight: 600;
    }

    .local {
        background: var(--moss);
        color: var(--leaf-dark);
    }
    </style>
    """,
    unsafe_allow_html=True
)


# ---------------------------
# GEMINI CONNECTION
# ---------------------------

@st.cache_resource
def get_client():
    if not API_KEY:
        return None
    return genai.Client(api_key=API_KEY)


client = get_client()


# ==========================================================
# LOGIN SCREEN
# ==========================================================

if not st.session_state.logged_in:

    st.markdown(
        """
        <div style="text-align:center; padding: 2rem 0 1rem 0;">
            <div style="font-size:3rem;">🌱</div>
            <h1 style="color:#315b43; margin-bottom:0;">
                Plant Health AI
            </h1>
            <p style="color:#647064;">
                Your intelligent plant health companion.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    left_space, form_col, right_space = st.columns([1, 1.3, 1])

    with form_col:
        login_tab, signup_tab = st.tabs(["Login", "Create Account"])

        with login_tab:
            st.subheader("Welcome Back")

            email = st.text_input("Email", key="login_email")
            password = st.text_input(
                "Password",
                type="password",
                key="login_password"
            )

            if st.button("Login", type="primary", use_container_width=True):
                if not email or not password:
                    st.error("Please enter your email and password.")
                elif auth.login(email.strip().lower(), password):
                    st.session_state.logged_in = True
                    st.session_state.user_name = email.strip()
                    st.rerun()
                else:
                    st.error("Incorrect email or password.")

        with signup_tab:
            st.subheader("Create Your Account")

            name = st.text_input("Full Name", key="signup_name")
            new_email = st.text_input("Email", key="signup_email")
            new_password = st.text_input(
                "Create Password",
                type="password",
                key="signup_password"
            )
            confirm_password = st.text_input(
                "Confirm Password",
                type="password",
                key="confirm_password"
            )

            if st.button(
                "Create Account",
                type="primary",
                use_container_width=True
            ):
                if not name.strip() or not new_email.strip() or not new_password:
                    st.error("Please fill in all fields.")
                elif new_password != confirm_password:
                    st.error("Passwords do not match.")
                elif len(new_password) < 8:
                    st.error("Password must be at least 8 characters.")
                elif auth.signup(
                    name.strip(),
                    new_email.strip().lower(),
                    new_password
                ):
                    st.success("Account created! You can now log in.")
                else:
                    st.error("An account with this email already exists.")

    st.divider()
    st.caption("Plant Health AI · Powered by Gemini")


# ==========================================================
# MAIN PLANT HEALTH APP
# This entire section only appears after a successful login.
# ==========================================================

else:

    # ---------------------------
    # HEADER
    # ---------------------------

    header_col, logout_col = st.columns([5, 1])

    with header_col:
        st.markdown(
            '<div class="eyebrow">Community garden companion</div>',
            unsafe_allow_html=True
        )
        st.title("Plant Health AI")
        st.write(
            f"Welcome, {st.session_state.user_name}! "
            "Upload a photograph to investigate your plant's health."
        )

    with logout_col:
        st.write("")
        st.write("")
        if st.button("Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.user_name = ""
            st.rerun()

    st.divider()

    # ---------------------------
    # SIDEBAR
    # ---------------------------

    with st.sidebar:
        st.markdown(
            '<div class="eyebrow">About</div>',
            unsafe_allow_html=True
        )

        st.header("Plant Health AI")
        st.write(
            "An AI-powered tool that helps gardeners "
            "understand common plant health problems."
        )

        st.divider()
        st.subheader("Photo guide")
        st.write(
            "1. Choose a clear photo\n"
            "2. Include affected and healthy areas\n"
            "3. Use good lighting\n"
            "4. Upload the photo for analysis"
        )

        st.divider()
        st.caption("Powered by Google's Gemini AI.")

    # ---------------------------
    # IMAGE UPLOAD
    # ---------------------------

    st.subheader("Analyze a plant photo")
    st.write(
        "Upload a close, well-lit photograph of the "
        "leaves, stems, or affected area."
    )

    uploaded_file = st.file_uploader(
        "Choose a plant photograph",
        type=["jpg", "jpeg", "png"]
    )

    # ---------------------------
    # IMAGE PREVIEW AND ANALYSIS
    # ---------------------------

    if uploaded_file:

        try:
            image = Image.open(uploaded_file).convert("RGB")

        except Exception:
            st.error(
                "This image could not be opened. "
                "Try another JPG or PNG photograph."
            )
            st.stop()

        image_col, details_col = st.columns([1.15, 1])

        with image_col:
            st.image(
                image,
                caption=uploaded_file.name,
                use_container_width=True
            )

        with details_col:
            st.markdown(
                '<div class="eyebrow">Your photo</div>',
                unsafe_allow_html=True
            )

            st.subheader("Photo details")
            st.write(
                "Your uploaded photograph will be "
                "examined by Gemini AI."
            )

            st.caption(
                f"{image.width} × {image.height} px · "
                f"{uploaded_file.size / 1024:.0f} KB"
            )

            st.info(
                "The image is sent to Google's Gemini API "
                "when you request analysis."
            )

        st.divider()

        # ---------------------------
        # ANALYSIS BUTTON
        # ---------------------------

        if st.button(
            "Analyze Plant Health",
            type="primary",
            use_container_width=True
        ):

            if not API_KEY or client is None:
                st.error(
                    "API key missing. Check your .env file "
                    "and make sure GEMINI_API_KEY is configured."
                )

            else:

                prompt = """
                You are a plant health analysis assistant.

                Carefully examine the uploaded plant photograph.

                Provide the following sections:

                1. PLANT IDENTIFICATION
                Identify the plant if possible.

                2. HEALTH ASSESSMENT
                Describe its visible condition.

                3. POSSIBLE PROBLEMS
                Identify possible diseases, pests, or
                environmental problems if visible.

                4. VISUAL EVIDENCE
                Explain which visible features support
                your observations.

                5. POSSIBLE CAUSES
                Explain what might be causing the problem.

                6. CARE RECOMMENDATIONS
                Give practical suggestions for improving
                the plant's health.

                7. PREVENTION
                Explain how the gardener can prevent
                similar problems in the future.

                Be careful not to make unsupported diagnoses.
                If the image is unclear, explain what
                additional information is needed.
                """

                image_bytes = uploaded_file.getvalue()

                image_part = types.Part.from_bytes(
                    data=image_bytes,
                    mime_type=uploaded_file.type
                )

                # ---------------------------
                # GEMINI API WITH RETRIES
                # ---------------------------

                response = None

                with st.spinner("Gemini is examining your plant..."):

                    for attempt in range(3):

                        try:
                            response = client.models.generate_content(
                                model=MODEL,
                                contents=[prompt, image_part]
                            )
                            break

                        except Exception as e:
                            error_message = str(e)

                            if (
                                ("503" in error_message or
                                 "429" in error_message)
                                and attempt < 2
                            ):
                                wait_time = 2 ** (attempt + 1)
                                time.sleep(wait_time)

                            else:
                                response = None

                                if (
                                    "503" in error_message or
                                    "429" in error_message
                                ):
                                    st.error(
                                        "Gemini is currently busy. "
                                        "Please wait a little and "
                                        "try again."
                                    )

                                elif "404" in error_message:
                                    st.error(
                                        "The selected Gemini model "
                                        "could not be found or is "
                                        "not available to your API key."
                                    )

                                else:
                                    st.error(
                                        "Unable to analyze the image. "
                                        "Check your API configuration "
                                        "and try again."
                                    )

                                break

                # ---------------------------
                # DISPLAY RESULTS
                # ---------------------------

                if response is not None:
                    st.divider()

                    st.markdown(
                        '<div class="eyebrow">AI-generated report</div>',
                        unsafe_allow_html=True
                    )

                    st.header("Analysis Results")

                    if response.text:
                        st.markdown(response.text)
                    else:
                        st.warning(
                            "I can't get a response. Please try again."
                        )

                    st.divider()

                    st.caption(
                        "AI results can be inaccurate. "
                        "Confirm important findings with an "
                        "experienced gardener."
                    )

    else:
        st.info(
            "Upload a photograph to begin your plant analysis."
        )

    # ---------------------------
    # FOOTER
    # ---------------------------

    st.divider()
    st.caption("Plant Health AI · Powered by Gemini")


