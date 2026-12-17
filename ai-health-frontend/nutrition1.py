
import os
import time
from html import escape

import requests
import streamlit as st
import google.generativeai as genai
from dotenv import load_dotenv
from PIL import Image
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from streamlit_cookies_controller import CookieController

from health_features import show_health_features
from google.generativeai.types import RequestOptions

# ============================================================
# CONFIGURATION
# ============================================================

load_dotenv()

st.set_page_config(
    page_title="AI Health Companion",
    page_icon="🌐",
    layout="wide"
)

# JAVA_API_URL = "http://localhost:8080/api/progress"
# AUTH_API_URL = "http://localhost:8080/api/auth"

JAVA_API_URL = "https://ai-health-backend-exe2.onrender.com/api/progress"
AUTH_API_URL = "https://ai-health-backend-exe2.onrender.com/api/auth"

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if GOOGLE_API_KEY:
    genai.configure(api_key=GOOGLE_API_KEY)

cookie_controller = CookieController(key="auth_cookie_controller")


# ============================================================
# SESSION STATE
# ============================================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user_name" not in st.session_state:
    st.session_state.user_name = ""

if "user_email" not in st.session_state:
    st.session_state.user_email = ""

if "api_session" not in st.session_state:
    st.session_state.api_session = requests.Session()

if "health_profile" not in st.session_state:
    st.session_state.health_profile = {
        "goals": "Lose 5kg in 1 month\nImprove Heart health",
        "conditions": "High BP",
        "routines": "15 Minutes Of Exercise Daily",
        "preferences": "Vegetarian\nLow carb\nMore Protein",
        "restrictions": "No Oil\nNo Dairy\nNo Sugar"
    }



# ============================================================
# AUTHENTICATION PAGE
# ============================================================

def show_auth_page():
    left, center, right = st.columns([1, 2, 1])

    with center:
        st.title("🌐 AI Health Companion")
        st.write("Your personalized AI-powered health assistant")

        login_tab, register_tab = st.tabs(["Login", "Register"])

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
                    st.warning("Please enter your email and password.")
                else:
                    try:
                        response = st.session_state.api_session.post(
                            f"{AUTH_API_URL}/login",
                            json={
                                "email": email.strip(),
                                "password": password
                            },
                            timeout=120
                        )

                        if response.status_code == 200:
                            data = response.json()

                            session_id = (
                                response.cookies.get("JSESSIONID")
                                or st.session_state.api_session.cookies.get(
                                    "JSESSIONID"
                                )
                            )

                            if not session_id:
                                st.error(
                                    "Login response did not provide a "
                                    "JSESSIONID cookie. Check your "
                                    "Spring Boot login endpoint."
                                )
                            else:
                                st.session_state.api_session.cookies.set(
                                    "JSESSIONID",
                                    session_id,
                                    path="/"
                                )

                                st.session_state.user_name = data.get(
                                    "name", data.get("userName", "")
                                )
                                st.session_state.user_email = data.get(
                                    "email", email.strip()
                                )
                                st.session_state.logged_in = True

                                # Persist the backend session in the browser.
                                cookie_controller.set(
                                    "JSESSIONID",
                                    session_id,
                                    path="/"
                                )

                                st.success("Login successful!")
                                st.rerun()

                        else:
                            try:
                                message = response.json().get(
                                    "message",
                                    "Invalid email or password."
                                )
                            except ValueError:
                                message = "Invalid email or password."

                            st.error(message)

                    except requests.exceptions.RequestException as e:
                        st.error(
                            "Could not connect to the Spring Boot backend. "
                            f"Details: {e}"
                        )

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
                if not name.strip() or not reg_email.strip() or not reg_password:
                    st.warning("Please fill in all fields.")
                elif reg_password != confirm_password:
                    st.error("Passwords do not match.")
                else:
                    try:
                        response = requests.post(
                            f"{AUTH_API_URL}/register",
                            json={
                                "name": name.strip(),
                                "email": reg_email.strip(),
                                "password": reg_password
                            },
                            timeout=120
                        )

                        if response.status_code in (200, 201):
                            st.success(
                                "Registration successful! You can now login."
                            )
                        else:
                            try:
                                message = response.json().get(
                                    "message", "Registration failed."
                                )
                            except ValueError:
                                message = "Registration failed."

                            st.error(message)

                    except requests.exceptions.RequestException as e:
                        st.error(
                            f"Could not register with the backend: {e}"
                        )





# ============================================================
# CHECK / RESTORE LOGIN
# ============================================================

if not st.session_state.logged_in:
    cookie_value = cookie_controller.get("JSESSIONID")

    if cookie_value:
        restore_login(cookie_value)

if not st.session_state.logged_in:
    show_auth_page()
    st.stop()


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(135deg, #f4f9f8 0%, #edf4fb 100%);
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
        background: linear-gradient(135deg, #087f68, #12a184);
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
# LOGGED-IN USER SIDEBAR
# ============================================================

with st.sidebar:
    st.subheader("👤 My Account")
    st.write(f"**Name:** {st.session_state.user_name}")
    st.write(f"**Email:** {st.session_state.user_email}")

    st.divider()

    if st.button("Logout", use_container_width=True):
        try:
            st.session_state.api_session.post(
                f"{AUTH_API_URL}/logout",
                timeout=120
            )
        except requests.exceptions.RequestException:
            pass

        # Clear the backend cookie from the Python session.
        st.session_state.api_session.cookies.clear()

        # Clear the browser cookie.
        cookie_controller.remove("JSESSIONID")

        st.session_state.logged_in = False
        st.session_state.user_name = ""
        st.session_state.user_email = ""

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

    if st.button("Update Profile", use_container_width=True):
        st.session_state.health_profile = {
            "goals": health_goals,
            "conditions": medical_conditions,
            "routines": fitness_routines,
            "preferences": food_preferences,
            "restrictions": restrictions
        }
        st.success("Health profile updated!")


# ============================================================
# GEMINI RESPONSE
# ============================================================


# ============================================================
# GEMINI RESPONSE — LIMITED RETRIES
# ============================================================

def get_gemini_response(input_prompt, image_data=None):

    if not GOOGLE_API_KEY:
        return "Gemini API key is not configured."

    try:
        model = genai.GenerativeModel("gemini-3.8-flash")

        content = [input_prompt]

        if image_data:
            content.extend(image_data)

        response = model.generate_content(
            content,
            request_options=RequestOptions(
                retry=None,
                timeout=30
            )
        )

        if response and response.text:
            return response.text

        return "Gemini returned an empty response. Please try again later."

    except Exception as e:

        error_message = str(e)

        if "503" in error_message:
            return (
                "Gemini is temporarily unavailable. "
                "Please try again after some time. "
                "No repeated automatic attempts were requested."
            )

        if "429" in error_message:
            return (
                "Gemini daily API quota has been reached. "
                "Please try again after the quota resets."
            )

        return f"Unable to generate response: {error_message}"



# ============================================================
# IMAGE SETUP
# ============================================================

def input_image_setup(uploaded_file):
    if uploaded_file is None:
        return None

    return [
        {
            "mime_type": uploaded_file.type,
            "data": uploaded_file.getvalue()
        }
    ]


# ============================================================
# CREATE PDF
# ============================================================


from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    HRFlowable,
    KeepTogether,
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from xml.sax.saxutils import escape
import re


def create_pdf(text, filename):
    # Page setup
    doc = SimpleDocTemplate(
        filename,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=20 * mm,
        bottomMargin=18 * mm,
        title="Personalized Indian Meal Plan",
        author="AI Health Companion",
    )

    # Theme colors
    dark_green = colors.HexColor("#205C45")
    medium_green = colors.HexColor("#398267")
    light_green = colors.HexColor("#EAF4EE")
    dark_text = colors.HexColor("#26332D")
    grey = colors.HexColor("#66736B")
    line_color = colors.HexColor("#D8E5DC")

    base = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "MealTitle",
        parent=base["Title"],
        fontName="Helvetica-Bold",
        fontSize=23,
        leading=29,
        textColor=dark_green,
        alignment=TA_CENTER,
        spaceAfter=10,
    )

    subtitle_style = ParagraphStyle(
        "MealSubtitle",
        parent=base["Normal"],
        fontName="Helvetica",
        fontSize=10,
        leading=15,
        textColor=grey,
        alignment=TA_CENTER,
        spaceAfter=18,
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=base["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=15,
        leading=20,
        textColor=dark_green,
        spaceBefore=14,
        spaceAfter=8,
        keepWithNext=True,
    )

    day_style = ParagraphStyle(
        "DayHeading",
        parent=base["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=14,
        leading=19,
        textColor=dark_green,
        backColor=light_green,
        borderPadding=(7, 8, 7, 8),
        spaceBefore=12,
        spaceAfter=9,
        keepWithNext=True,
    )

    meal_style = ParagraphStyle(
        "MealHeading",
        parent=base["Heading3"],
        fontName="Helvetica-Bold",
        fontSize=10.5,
        leading=14,
        textColor=medium_green,
        spaceBefore=7,
        spaceAfter=3,
        keepWithNext=True,
    )

    body_style = ParagraphStyle(
        "MealBody",
        parent=base["BodyText"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=14,
        textColor=dark_text,
        alignment=TA_LEFT,
        spaceAfter=5,
        splitLongWords=True,
    )

    bullet_style = ParagraphStyle(
        "MealBullet",
        parent=body_style,
        leftIndent=13,
        firstLineIndent=-9,
        bulletIndent=0,
        spaceAfter=4,
    )

    small_style = ParagraphStyle(
        "SmallText",
        parent=body_style,
        fontSize=8.5,
        leading=12,
        textColor=grey,
    )

    content = []

    # Cover heading
    content.append(Spacer(1, 12 * mm))
    content.append(Paragraph(
        "YOUR PERSONALIZED<br/>MEAL PLAN",
        title_style,
    ))
    content.append(Paragraph(
        "7-day nutrition guide | AI Health Companion",
        subtitle_style,
    ))
    content.append(HRFlowable(
        width="100%",
        thickness=1.2,
        color=medium_green,
        spaceAfter=16,
    ))

    # Convert simple Markdown into readable ReportLab paragraphs.
    # ReportLab does not render Markdown directly.
    def clean_inline(value):
        value = value.strip()
        value = escape(value)

        # Bold Markdown: **text** or __text__
        value = re.sub(
            r"\*\*(.+?)\*\*",
            r"<b>\1</b>",
            value,
        )
        value = re.sub(
            r"__(.+?)__",
            r"<b>\1</b>",
            value,
        )

        # Italic Markdown: *text* or _text_
        value = re.sub(
            r"(?<!\*)\*([^*]+)\*(?!\*)",
            r"<i>\1</i>",
            value,
        )

        return value

    lines = text.splitlines()
    first_content_heading = True

    for raw_line in lines:
        line = raw_line.strip()

        if not line:
            continue

        # Remove Markdown horizontal rules
        if re.fullmatch(r"[-*_]{3,}", line):
            content.append(Spacer(1, 4))
            continue

        # Markdown headings: #, ##, ###
        heading_match = re.match(r"^(#{1,6})\s+(.+)$", line)

        if heading_match:
            heading_text = heading_match.group(2).strip()
            plain_heading = re.sub(
                r"[*_`]",
                "",
                heading_text,
            ).strip()

            # Avoid repeating the document title
            if plain_heading.upper() in (
                "YOUR PERSONALIZED INDIAN MEAL PLAN",
                "PERSONALIZED MEAL PLAN",
            ):
                continue

            is_day = bool(re.match(
                r"(?i)^day\s+\d+\b",
                plain_heading,
            ))

            if is_day:
                content.append(Spacer(1, 4))
                content.append(Paragraph(
                    clean_inline(heading_text),
                    day_style,
                ))
            else:
                if first_content_heading:
                    first_content_heading = False

                content.append(Paragraph(
                    clean_inline(heading_text),
                    heading_style,
                ))

                content.append(HRFlowable(
                    width="100%",
                    thickness=0.5,
                    color=line_color,
                    spaceAfter=6,
                ))

            continue

        # Markdown bullet points
        if re.match(r"^[-*+]\s+", line):
            bullet_text = re.sub(r"^[-*+]\s+", "", line)
            content.append(Paragraph(
                "&#8226; " + clean_inline(bullet_text),
                bullet_style,
            ))
            continue

        # Numbered lists
        number_match = re.match(r"^(\d+)[.)]\s+(.+)$", line)
        if number_match:
            content.append(Paragraph(
                f"<b>{number_match.group(1)}.</b> "
                + clean_inline(number_match.group(2)),
                bullet_style,
            ))
            continue

        # Identify meal labels such as Breakfast, Lunch, Dinner,
        # and snack headings even when Gemini uses bold Markdown.
        plain_line = re.sub(r"[*_`]", "", line).strip()

        meal_match = re.match(
            r"(?i)^(breakfast|mid[- ]morning snack|"
            r"lunch|evening snack|dinner)"
            r"(\s*\([^)]*\))?\s*:?\s*(.*)$",
            plain_line,
        )

        if meal_match:
            label = meal_match.group(1).title()
            details = meal_match.group(2) or ""
            remainder = meal_match.group(3) or ""

            content.append(Paragraph(
                clean_inline(label + details),
                meal_style,
            ))

            if remainder:
                content.append(Paragraph(
                    clean_inline(remainder),
                    body_style,
                ))
            continue

        # Highlight daily totals and weekly averages
        if re.match(
            r"(?i)^(total daily|daily total|weekly average|"
            r"average daily calories|average daily protein)",
            plain_line,
        ):
            content.append(KeepTogether([
                Spacer(1, 3),
                Paragraph(
                    clean_inline(line),
                    ParagraphStyle(
                        "SummaryHighlight",
                        parent=body_style,
                        fontName="Helvetica-Bold",
                        textColor=dark_green,
                        backColor=light_green,
                        borderPadding=7,
                        spaceBefore=4,
                        spaceAfter=8,
                    ),
                ),
            ]))
            continue

        # Normal paragraph
        content.append(Paragraph(
            clean_inline(line),
            body_style,
        ))

    # Consistent footer with page numbers
    def add_page_footer(canvas, document):
        canvas.saveState()
        page_width, _ = A4

        canvas.setStrokeColor(line_color)
        canvas.setLineWidth(0.6)
        canvas.line(
            doc.leftMargin,
            13 * mm,
            page_width - doc.rightMargin,
            13 * mm,
        )

        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(grey)
        canvas.drawString(
            doc.leftMargin,
            8 * mm,
            "AI Health Companion | Personalized Meal Plan",
        )
        canvas.drawRightString(
            page_width - doc.rightMargin,
            8 * mm,
            f"Page {document.page}",
        )
        canvas.restoreState()

    doc.build(
        content,
        onFirstPage=add_page_footer,
        onLaterPages=add_page_footer,
    )


# ============================================================
# MAIN HEADER
# ============================================================

st.header("🌐 AI Health Companion")
st.success(f"Welcome, {st.session_state.user_name}! 👋")

st.warning(
    "🚨 This app provides AI-generated guidance and is not "
    "a substitute for professional medical advice."
)


# ============================================================
# HEALTH FEATURES IN health_features.py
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