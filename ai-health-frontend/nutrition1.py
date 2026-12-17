
import os
import re
from html import escape
from datetime import datetime

import requests
import streamlit as st
import google.generativeai as genai

from dotenv import load_dotenv
from PIL import Image
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    HRFlowable,
)
from reportlab.lib import colors
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle,
)
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from streamlit_cookies_controller import CookieController
from google.generativeai.types import RequestOptions

from health_features import show_health_features


# ============================================================
# 1. CONFIGURATION
# ============================================================

load_dotenv()

st.set_page_config(
    page_title="AI Health Companion",
    page_icon="🌐",
    layout="wide"
)

JAVA_API_URL = (
    "https://ai-health-backend-exe2.onrender.com/api/progress"
)

AUTH_API_URL = (
    "https://ai-health-backend-exe2.onrender.com/api/auth"
)

# Support local .env and Streamlit Cloud secrets.
try:
    GOOGLE_API_KEY = (
        st.secrets.get("GOOGLE_API_KEY")
        or os.getenv("GOOGLE_API_KEY")
    )
except Exception:
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if GOOGLE_API_KEY:
    genai.configure(api_key=GOOGLE_API_KEY)

cookie_controller = CookieController(
    key="auth_cookie_controller"
)


# ============================================================
# 2. SESSION STATE
# ============================================================

defaults = {
    "logged_in": False,
    "user_name": "",
    "user_email": "",
    "api_session": requests.Session(),
    "health_profile": {
        "goals": "Lose 5kg in 1 month\nImprove Heart health",
        "conditions": "High BP",
        "routines": "15 Minutes Of Exercise Daily",
        "preferences": "Vegetarian\nLow carb\nMore Protein",
        "restrictions": "No Oil\nNo Dairy\nNo Sugar"
    }
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ============================================================
# 3. AUTHENTICATION HELPERS
# ============================================================

def set_user_session(data):
    """Save authenticated user information."""

    st.session_state.user_name = (
        data.get("name")
        or data.get("userName")
        or ""
    )

    st.session_state.user_email = (
        data.get("email")
        or ""
    )

    st.session_state.logged_in = True


def restore_login(cookie_value):
    """Restore login using Spring Boot /me endpoint."""

    try:
        session = st.session_state.api_session

        session.cookies.set(
            "JSESSIONID",
            cookie_value,
            path="/"
        )

        response = session.get(
            f"{AUTH_API_URL}/me",
            timeout=30
        )

        if response.status_code == 200:
            set_user_session(response.json())
            return True

        session.cookies.clear()
        cookie_controller.remove("JSESSIONID")

        return False

    except requests.exceptions.RequestException:
        return False


def clear_login():
    """Clear the current application session."""

    try:
        st.session_state.api_session.post(
            f"{AUTH_API_URL}/logout",
            timeout=15
        )
    except requests.exceptions.RequestException:
        pass

    st.session_state.api_session.cookies.clear()

    try:
        cookie_controller.remove("JSESSIONID")
    except Exception:
        pass

    st.session_state.logged_in = False
    st.session_state.user_name = ""
    st.session_state.user_email = ""


# ============================================================
# 4. LOGIN AND REGISTRATION PAGE
# ============================================================

def show_auth_page():

    left, center, right = st.columns([1, 2, 1])

    with center:

        st.title("🌐 AI Health Companion")

        st.write(
            "Your personalized AI-powered health assistant"
        )

        login_tab, register_tab = st.tabs(
            ["Login", "Register"]
        )

        # ---------------- LOGIN ----------------

        with login_tab:

            st.subheader("Welcome Back")

            email = st.text_input(
                "Email",
                key="login_email",
                placeholder="Enter your email"
            )

            password = st.text_input(
                "Password",
                type="password",
                key="login_password",
                placeholder="Enter your password"
            )

            if st.button(
                "Login",
                type="primary",
                use_container_width=True,
                key="login_button"
            ):

                if not email.strip() or not password:

                    st.warning(
                        "Please enter your email and password."
                    )

                else:

                    try:

                        response = (
                            st.session_state.api_session.post(
                                f"{AUTH_API_URL}/login",
                                json={
                                    "email": email.strip(),
                                    "password": password
                                },
                                timeout=30
                            )
                        )

                        if response.status_code == 200:

                            data = response.json()

                            session_id = (
                                response.cookies.get("JSESSIONID")
                                or st.session_state.api_session
                                .cookies.get("JSESSIONID")
                            )

                            if not session_id:

                                st.error(
                                    "Login succeeded, but the backend "
                                    "did not provide a session cookie."
                                )

                            else:

                                st.session_state.api_session.cookies.set(
                                    "JSESSIONID",
                                    session_id,
                                    path="/"
                                )

                                set_user_session(data)

                                cookie_controller.set(
                                    "JSESSIONID",
                                    session_id,
                                    path="/"
                                )

                                st.success("Login successful!")

                                st.rerun()

                        elif response.status_code == 401:

                            st.error(
                                "Invalid email or password."
                            )

                        else:

                            st.error(
                                f"Login failed. "
                                f"Status: {response.status_code}"
                            )

                    except requests.exceptions.RequestException:

                        st.error(
                            "Unable to connect to the backend. "
                            "Please try again."
                        )

                    except ValueError:

                        st.error(
                            "The backend returned an invalid response."
                        )

        # ---------------- REGISTRATION ----------------

        with register_tab:

            st.subheader("Create Your Account")

            name = st.text_input(
                "Full Name",
                key="register_name"
            )

            reg_email = st.text_input(
                "Email",
                key="register_email"
            )

            reg_password = st.text_input(
                "Password",
                type="password",
                key="register_password"
            )

            confirm_password = st.text_input(
                "Confirm Password",
                type="password",
                key="register_confirm_password"
            )

            if st.button(
                "Create Account",
                type="primary",
                use_container_width=True,
                key="register_button"
            ):

                if (
                    not name.strip()
                    or not reg_email.strip()
                    or not reg_password
                    or not confirm_password
                ):

                    st.warning(
                        "Please fill in all fields."
                    )

                elif reg_password != confirm_password:

                    st.error(
                        "Passwords do not match."
                    )

                else:

                    try:

                        response = requests.post(
                            f"{AUTH_API_URL}/register",
                            json={
                                "name": name.strip(),
                                "email": reg_email.strip(),
                                "password": reg_password
                            },
                            timeout=30
                        )

                        if response.status_code in (200, 201):

                            st.success(
                                "Registration successful! "
                                "You can now login."
                            )

                        elif response.status_code == 409:

                            st.error(
                                "An account with this email already exists."
                            )

                        else:

                            try:
                                message = response.json().get(
                                    "message",
                                    "Registration failed."
                                )
                            except ValueError:
                                message = "Registration failed."

                            st.error(message)

                    except requests.exceptions.RequestException:

                        st.error(
                            "Unable to connect to the backend. "
                            "Please try again."
                        )


# ============================================================
# 5. RESTORE LOGIN
# ============================================================

if not st.session_state.logged_in:

    cookie_value = cookie_controller.get("JSESSIONID")

    if cookie_value:

        restore_login(cookie_value)

if not st.session_state.logged_in:

    show_auth_page()

    st.stop()


# ============================================================
# 6. CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>

    .stApp {
        background: linear-gradient(
            135deg,
            #f4f9f8 0%,
            #edf4fb 100%
        );
        color: #20332f;
    }

    .main .block-container {
        max-width: 1200px;
        padding: 2rem 2rem 3rem 2rem;
    }

    h1, h2, h3 {
        color: #174c43 !important;
        font-weight: 700 !important;
    }

    [data-testid="stSidebar"] {
        background: #e5f1ed;
        border-right: 1px solid #d4e5df;
    }

    .stButton > button,
    .stDownloadButton > button {
        background: linear-gradient(
            135deg,
            #087f68,
            #12a184
        );
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.65rem 1.2rem;
        font-weight: 600;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# 7. LOGGED-IN USER SIDEBAR
# ============================================================

with st.sidebar:

    st.subheader("👤 My Account")

    st.write(
        f"**Name:** {st.session_state.user_name}"
    )

    st.write(
        f"**Email:** {st.session_state.user_email}"
    )

    st.divider()

    if st.button(
        "Logout",
        use_container_width=True
    ):

        clear_login()

        st.rerun()

    st.divider()

    st.subheader("Your Health Profile")

    health_goals = st.text_area(
        "Health Goals",
        value=st.session_state.health_profile["goals"],
        key="profile_goals"
    )

    medical_conditions = st.text_area(
        "Medical Conditions",
        value=st.session_state.health_profile["conditions"],
        key="profile_conditions"
    )

    fitness_routines = st.text_area(
        "Fitness Routines",
        value=st.session_state.health_profile["routines"],
        key="profile_routines"
    )

    food_preferences = st.text_area(
        "Food Preferences",
        value=st.session_state.health_profile["preferences"],
        key="profile_preferences"
    )

    restrictions = st.text_area(
        "Dietary Restrictions",
        value=st.session_state.health_profile["restrictions"],
        key="profile_restrictions"
    )

    if st.button(
        "Update Profile",
        use_container_width=True
    ):

        st.session_state.health_profile = {
            "goals": health_goals,
            "conditions": medical_conditions,
            "routines": fitness_routines,
            "preferences": food_preferences,
            "restrictions": restrictions
        }

        st.success("Health profile updated!")


# ============================================================
# 8. GEMINI RESPONSE FUNCTION
# ============================================================

def get_gemini_response(input_prompt, image_data=None):

    if not GOOGLE_API_KEY:

        return (
            "The AI service is temporarily unavailable. "
            "Please try again later."
        )

    try:

        model = genai.GenerativeModel(
            model_name="gemini-3.8-flash",
            generation_config={
                "temperature": 0.4,
                "max_output_tokens": 4096
            }
        )

        content = [input_prompt]

        if image_data:
            content.extend(image_data)

        # One API attempt. No automatic retries.
        response = model.generate_content(
            content,
            request_options=RequestOptions(
                retry=None,
                timeout=120
            )
        )

        if response is None:

            return (
                "The AI service returned no response. "
                "Please try again."
            )

        try:
            answer = response.text
        except (ValueError, AttributeError):
            answer = None

        if answer and answer.strip():

            return answer.strip()

        return (
            "The AI could not generate an answer. "
            "Please try again with a different prompt or image."
        )

    except Exception as e:

        error_message = str(e).lower()

        if (
            "429" in error_message
            or "quota" in error_message
            or "resource_exhausted" in error_message
        ):

            return (
                "⚠️ Our AI service has reached its current usage "
                "limit. Please try again after the service quota "
                "resets."
            )

        if (
            "503" in error_message
            or "service unavailable" in error_message
        ):

            return (
                "⚠️ Our AI service is temporarily busy. "
                "Please try again later."
            )

        if (
            "504" in error_message
            or "deadline" in error_message
            or "timeout" in error_message
        ):

            return (
                "⚠️ The request took too long. "
                "Please try again."
            )

        # Keep technical details out of the public interface.
        print("Gemini API error:", str(e))

        return (
            "⚠️ Unable to generate a response right now. "
            "Please try again later."
        )


# ============================================================
# 9. IMAGE INPUT
# ============================================================

def input_image_setup(uploaded_file):

    if uploaded_file is None:
        return None

    try:

        image = Image.open(uploaded_file)

        image.verify()

        uploaded_file.seek(0)

        return [
            {
                "mime_type": uploaded_file.type,
                "data": uploaded_file.getvalue()
            }
        ]

    except Exception:

        st.error(
            "Invalid image. Please upload a valid JPG or PNG image."
        )

        return None


# ============================================================
# 10. PDF GENERATION
# ============================================================

def create_pdf(text, filename):

    doc = SimpleDocTemplate(
        filename,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=20 * mm,
        bottomMargin=18 * mm,
        title="AI Health Companion Plan",
        author="AI Health Companion"
    )

    styles = getSampleStyleSheet()

    dark_green = colors.HexColor("#205C45")
    medium_green = colors.HexColor("#398267")
    light_green = colors.HexColor("#EAF4EE")

    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        fontSize=22,
        leading=28,
        textColor=dark_green,
        alignment=1,
        spaceAfter=12
    )

    heading_style = ParagraphStyle(
        "CustomHeading",
        parent=styles["Heading2"],
        fontSize=14,
        leading=19,
        textColor=dark_green,
        spaceBefore=12,
        spaceAfter=7
    )

    body_style = ParagraphStyle(
        "CustomBody",
        parent=styles["BodyText"],
        fontSize=9.5,
        leading=14,
        spaceAfter=6
    )

    content = []

    content.append(
        Paragraph(
            "AI HEALTH COMPANION",
            title_style
        )
    )

    content.append(
        Paragraph(
            "Your Personalized Health Plan",
            styles["Normal"]
        )
    )

    content.append(Spacer(1, 10))

    content.append(
        HRFlowable(
            width="100%",
            thickness=1,
            color=medium_green,
            spaceAfter=12
        )
    )

    def clean_inline(value):

        value = escape(value)

        value = re.sub(
            r"\*\*(.+?)\*\*",
            r"<b>\1</b>",
            value
        )

        value = re.sub(
            r"(?<!\*)\*([^*]+)\*(?!\*)",
            r"<i>\1</i>",
            value
        )

        return value

    for raw_line in str(text).splitlines():

        line = raw_line.strip()

        if not line:
            content.append(Spacer(1, 4))
            continue

        if re.fullmatch(r"[-*_]{3,}", line):
            content.append(Spacer(1, 5))
            continue

        heading_match = re.match(
            r"^(#{1,6})\s+(.+)$",
            line
        )

        if heading_match:

            heading_text = heading_match.group(2)

            content.append(
                Paragraph(
                    clean_inline(heading_text),
                    heading_style
                )
            )

            continue

        if re.match(r"^[-*+]\s+", line):

            bullet = re.sub(
                r"^[-*+]\s+",
                "",
                line
            )

            content.append(
                Paragraph(
                    "&#8226; " + clean_inline(bullet),
                    body_style
                )
            )

            continue

        number_match = re.match(
            r"^(\d+)[.)]\s+(.+)$",
            line
        )

        if number_match:

            content.append(
                Paragraph(
                    f"<b>{number_match.group(1)}.</b> "
                    + clean_inline(number_match.group(2)),
                    body_style
                )
            )

            continue

        content.append(
            Paragraph(
                clean_inline(line),
                body_style
            )
        )

    def add_footer(canvas, document):

        canvas.saveState()

        page_width, _ = A4

        canvas.setStrokeColor(light_green)

        canvas.line(
            doc.leftMargin,
            13 * mm,
            page_width - doc.rightMargin,
            13 * mm
        )

        canvas.setFont("Helvetica", 8)

        canvas.setFillColor(dark_green)

        canvas.drawString(
            doc.leftMargin,
            8 * mm,
            "AI Health Companion"
        )

        canvas.drawRightString(
            page_width - doc.rightMargin,
            8 * mm,
            f"Page {document.page}"
        )

        canvas.restoreState()

    doc.build(
        content,
        onFirstPage=add_footer,
        onLaterPages=add_footer
    )


# ============================================================
# 11. MAIN HEADER
# ============================================================

st.header("🌐 AI Health Companion")

st.success(
    f"Welcome, {st.session_state.user_name}! 👋"
)

st.warning(
    "🚨 This app provides AI-generated guidance and is not "
    "a substitute for professional medical advice."
)


# ============================================================
# 12. HEALTH FEATURES
# ============================================================

tabs = st.tabs(
    [
        "🍽️ Meal Planner",
        "🔍 Food Analyzer",
        "🧠 Health Insights",
        "🏋️ Workout Planner",
        "📈 Progress Tracker"
    ]
)

show_health_features(
    *tabs,
    JAVA_API_URL,
    get_gemini_response,
    input_image_setup,
    create_pdf
)
