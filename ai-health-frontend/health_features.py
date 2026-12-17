
import os
from datetime import datetime

import pandas as pd
import requests
import streamlit as st
from PIL import Image


# ============================================================
# MAIN HEALTH FEATURES
# ============================================================

def show_health_features(
    tab1,
    tab2,
    tab3,
    tab4,
    tab5,
    JAVA_API_URL,
    get_gemini_response,
    input_image_setup,
    create_pdf
):

    # ========================================================
    # 1. COMMON HELPER FUNCTIONS
    # ========================================================

    def get_health_profile():

        default_profile = {
            "goals": "",
            "conditions": "",
            "routines": "",
            "preferences": "",
            "restrictions": ""
        }

        profile = st.session_state.get(
            "health_profile",
            default_profile
        )

        return {
            key: str(profile.get(key, "") or "")
            for key in default_profile
        }

    def get_profile_text():

        profile = get_health_profile()

        return f"""
HEALTH GOALS:
{profile['goals'] or 'Not specified'}

MEDICAL CONDITIONS:
{profile['conditions'] or 'Not specified'}

DAILY ROUTINE:
{profile['routines'] or 'Not specified'}

FOOD PREFERENCES:
{profile['preferences'] or 'Not specified'}

FOOD RESTRICTIONS:
{profile['restrictions'] or 'Not specified'}
"""

    def display_profile_item(label, value):

        st.markdown(f"**{label}**")

        if value and value.strip():

            # Preserve user-entered line breaks.
            st.text(value.strip())

        else:

            st.text("Not specified")

        st.write("")

    def show_gemini_result(prompt, image_data=None):

        try:

            with st.spinner(
                "🤖 Generating your personalized result..."
            ):

                result = get_gemini_response(
                    prompt,
                    image_data
                )

            if not result or not str(result).strip():

                st.warning(
                    "Gemini returned an empty response. "
                    "Please try again."
                )

                return None

            # Do not display here.
            # The calling tab displays and stores the result.
            return str(result).strip()

        except Exception as e:

            st.error(
                f"Unable to generate the response: {e}"
            )

            return None

    def initialize_result(key):

        if key not in st.session_state:

            st.session_state[key] = ""

    def generate_pdf_download(
        result_key,
        filename,
        button_label,
        download_label
    ):

        result = st.session_state.get(result_key, "")

        if not result:
            return

        if st.button(
            button_label,
            key=f"prepare_{result_key}",
            use_container_width=True
        ):

            try:

                # Your create_pdf function writes the file.
                # It does not need to return the path.

                create_pdf(
                    result,
                    filename
                )

                if not os.path.isfile(filename):

                    st.error(
                        "PDF generation did not create the file."
                    )

                    return

                with open(filename, "rb") as pdf_file:

                    pdf_data = pdf_file.read()

                st.download_button(
                    label=download_label,
                    data=pdf_data,
                    file_name=os.path.basename(filename),
                    mime="application/pdf",
                    key=f"download_{result_key}",
                    use_container_width=True
                )

            except Exception as e:

                st.error(
                    f"Unable to generate PDF: {e}"
                )

    def get_progress_api_url():

        # Accept either:
        # https://example.com
        # https://example.com/api/progress

        base_url = JAVA_API_URL.rstrip("/")

        if base_url.endswith("/api/progress"):

            return base_url

        return f"{base_url}/api/progress"

    def get_api_session():

        return st.session_state.get("api_session")

    def handle_unauthorized():

        st.session_state.logged_in = False

        session = get_api_session()

        if session:

            session.cookies.clear()

        st.error(
            "Your backend session has expired. "
            "Please log in again."
        )

    # ========================================================
    # 2. INITIALIZE SESSION STATE
    # ========================================================

    result_keys = [
        "meal_plan_result",
        "food_analysis_result",
        "health_insights_result",
        "workout_plan_result"
    ]

    for key in result_keys:

        initialize_result(key)

    # ========================================================
    # TAB 1: PERSONALIZED MEAL PLANNER
    # ========================================================

    with tab1:

        st.header("🥗 Personalized Meal Planner")

        st.write(
            "Generate a personalized meal plan based on "
            "your health goals, food preferences, "
            "medical conditions and dietary restrictions."
        )

        # ----------------------------------------------------
        # HEALTH PROFILE
        # ----------------------------------------------------

        profile = get_health_profile()

        st.subheader("👤 Your Health Profile")

        display_profile_item(
            "🎯 Health Goals",
            profile["goals"]
        )

        display_profile_item(
            "🏥 Medical Conditions",
            profile["conditions"]
        )

        display_profile_item(
            "🏃 Daily Routine",
            profile["routines"]
        )

        display_profile_item(
            "🥗 Food Preferences",
            profile["preferences"]
        )

        display_profile_item(
            "🚫 Dietary Restrictions",
            profile["restrictions"]
        )

        st.divider()

        # ----------------------------------------------------
        # MEAL PLAN OPTIONS
        # ----------------------------------------------------

        meal_type = st.selectbox(
            "Choose your meal plan type",
            [
                "Complete 7-Day Meal Plan",
                "Weight Loss Meal Plan",
                "Weight Gain Meal Plan",
                "Heart Healthy Meal Plan",
                "High Protein Meal Plan",
                "Low Carb Meal Plan"
            ],
            key="meal_type"
        )

        additional_requirements = st.text_area(
            "Any additional requirements?",
            placeholder=(
                "Example: Include affordable Indian meals, "
                "simple recipes and easily available ingredients."
            ),
            key="meal_requirements"
        )

        # ----------------------------------------------------
        # GENERATE MEAL PLAN
        # ----------------------------------------------------

        if st.button(
            "🥗 Generate Meal Plan",
            key="generate_meal_plan",
            use_container_width=True
        ):

            prompt = f"""
You are a responsible AI nutrition assistant.

Create a detailed, practical and personalized
Indian meal plan.

USER HEALTH PROFILE:

{get_profile_text()}

SELECTED MEAL PLAN:

{meal_type}

ADDITIONAL REQUIREMENTS:

{additional_requirements or "No additional requirements."}

INSTRUCTIONS:

1. Create a detailed 7-day meal plan.

2. Include:
   - Breakfast
   - Mid-morning snack
   - Lunch
   - Evening snack
   - Dinner

3. Suggest Indian foods and commonly available ingredients.

4. Respect ALL food preferences and restrictions.

5. Consider the user's stated medical conditions.

6. Include approximate calories and protein for each meal
   where reasonably possible.

7. Include estimated daily calorie and protein totals.

8. Provide simple preparation instructions.

9. Keep the plan affordable and practical.

10. Avoid extreme dieting and unsafe calorie restrictions.

11. Do not invent medical information or make unsupported
    medical claims.

12. Do not assume a safe calorie target without sufficient
    information about the user's age, body measurements,
    activity and medical circumstances.

13. Clearly mention that nutritional values are estimates.

14. Recommend consultation with a qualified healthcare
    professional for medical dietary requirements.

FORMATTING:

- Use clear headings.
- Organize each day separately.
- Use readable tables where appropriate.
- Make the response easy to understand.
"""

            result = show_gemini_result(prompt)

            if result:

                st.session_state.meal_plan_result = result

        # ----------------------------------------------------
        # DISPLAY MEAL PLAN
        # ----------------------------------------------------

        meal_result = st.session_state.get(
            "meal_plan_result"
        )

        if meal_result:

            st.divider()

            st.subheader(
                "📋 Your Generated Meal Plan"
            )

            st.markdown(meal_result)

            st.divider()

            generate_pdf_download(
                result_key="meal_plan_result",
                filename="meal_plan.pdf",
                button_label="📄 Prepare Meal Plan PDF",
                download_label="📥 Download Meal Plan PDF"
            )

    # ========================================================
    # TAB 2: FOOD IMAGE ANALYZER
    # ========================================================

    with tab2:

        st.header("🍎 Food Image Analyzer")

        st.write(
            "Upload a food image to receive an AI-generated "
            "estimate of its nutritional information."
        )

        # ----------------------------------------------------
        # IMAGE UPLOAD
        # ----------------------------------------------------

        uploaded_file = st.file_uploader(
            "Upload a food image",
            type=["jpg", "jpeg", "png"],
            key="food_image"
        )

        if uploaded_file is not None:

            try:

                image = Image.open(uploaded_file)

                image.verify()

                uploaded_file.seek(0)

                image = Image.open(uploaded_file)

                st.image(
                    image,
                    caption="Uploaded Food Image",
                    use_container_width=True
                )

            except Exception:

                st.error(
                    "The uploaded image is invalid. "
                    "Please upload a valid JPG or PNG image."
                )

                uploaded_file = None

        # ----------------------------------------------------
        # ANALYZE IMAGE
        # ----------------------------------------------------

        if uploaded_file is not None:

            if st.button(
                "🔍 Analyze Food",
                key="analyze_food",
                use_container_width=True
            ):

                prompt = """
You are a responsible AI nutrition assistant.

Analyze the food visible in the uploaded image.

PROVIDE:

1. Possible food items identified.
2. Estimated portion size.
3. Approximate calories.
4. Approximate protein.
5. Approximate carbohydrates.
6. Approximate fats.
7. Important vitamins and minerals, if identifiable.
8. Whether the meal appears nutritionally balanced.
9. Suggestions to improve its nutritional value.

IMPORTANT:

- Nutritional values must be estimates.
- Never claim exact ingredient quantities from an image.
- Mention uncertainty when food identification is unclear.
- Do not invent nutritional values.
- Do not claim to identify hidden ingredients.
- Explain that actual nutritional values depend on
  ingredients, preparation and portion size.

Consider the user's health profile where relevant:

"""

                prompt += get_profile_text()

                try:

                    uploaded_file.seek(0)

                    image_data = input_image_setup(
                        uploaded_file
                    )

                    result = show_gemini_result(
                        prompt,
                        image_data
                    )

                    if result:

                        st.session_state.food_analysis_result = result

                except Exception as e:

                    st.error(
                        f"Unable to analyze this image: {e}"
                    )

        # ----------------------------------------------------
        # DISPLAY ANALYSIS
        # ----------------------------------------------------

        food_result = st.session_state.get(
            "food_analysis_result"
        )

        if food_result:

            st.divider()

            st.subheader(
                "📊 Food Analysis Result"
            )

            st.markdown(food_result)

    # ========================================================
    # TAB 3: PERSONAL HEALTH INSIGHTS
    # ========================================================

    with tab3:

        st.header("💡 Personal Health Insights")

        st.write(
            "Ask questions about nutrition, healthy habits, "
            "fitness and general wellness."
        )

        # ----------------------------------------------------
        # USER QUESTION
        # ----------------------------------------------------

        health_question = st.text_area(
            "What would you like to know?",
            placeholder=(
                "Example: What are some healthy breakfast "
                "options for my health goals?"
            ),
            key="health_question"
        )

        # ----------------------------------------------------
        # GENERATE INSIGHTS
        # ----------------------------------------------------

        if st.button(
            "🧠 Get Health Insights",
            key="get_health_insights",
            use_container_width=True
        ):

            if not health_question.strip():

                st.warning(
                    "Please enter a question first."
                )

            else:

                prompt = f"""
You are a responsible AI health and wellness assistant.

USER HEALTH PROFILE:

{get_profile_text()}

USER QUESTION:

{health_question}

INSTRUCTIONS:

1. Answer the question clearly.

2. Consider the user's health profile.

3. Give practical and realistic suggestions.

4. Explain medical and nutrition terms simply.

5. Do not diagnose diseases.

6. Do not prescribe medicines.

7. Do not change medication doses.

8. Never recommend stopping prescribed treatment.

9. If the question involves a medical condition,
   recommend consulting a qualified healthcare professional.

10. Do not invent medical facts.

11. Be supportive, respectful and easy to understand.

Use clear headings and organized explanations.
"""

                result = show_gemini_result(prompt)

                if result:

                    st.session_state.health_insights_result = result

        # ----------------------------------------------------
        # DISPLAY INSIGHTS
        # ----------------------------------------------------

        insights_result = st.session_state.get(
            "health_insights_result"
        )

        if insights_result:

            st.divider()

            st.subheader(
                "💡 Your Health Insights"
            )

            st.markdown(insights_result)

    # ========================================================
    # TAB 4: PERSONALIZED WORKOUT PLANNER
    # ========================================================

    with tab4:

        st.header("🏋️ Personalized Workout Planner")

        st.write(
            "Create a workout plan based on your fitness level, "
            "goals, available equipment and daily routine."
        )

        # ----------------------------------------------------
        # WORKOUT OPTIONS
        # ----------------------------------------------------

        fitness_level = st.selectbox(
            "Select your fitness level",
            [
                "Beginner",
                "Intermediate",
                "Advanced"
            ],
            key="fitness_level"
        )

        workout_location = st.selectbox(
            "Where will you exercise?",
            [
                "At Home",
                "At Gym",
                "Outdoor"
            ],
            key="workout_location"
        )

        equipment = st.selectbox(
            "Available equipment",
            [
                "No Equipment",
                "Dumbbells",
                "Resistance Bands",
                "Full Gym Equipment"
            ],
            key="workout_equipment"
        )

        workout_goal = st.selectbox(
            "Your workout goal",
            [
                "Weight Loss",
                "Muscle Building",
                "General Fitness",
                "Strength Improvement",
                "Flexibility"
            ],
            key="workout_goal"
        )

        workout_duration = st.selectbox(
            "Available time per day",
            [
                "15 Minutes",
                "30 Minutes",
                "45 Minutes",
                "60 Minutes"
            ],
            key="workout_duration"
        )

        # ----------------------------------------------------
        # GENERATE WORKOUT PLAN
        # ----------------------------------------------------

        if st.button(
            "🏋️ Generate Workout Plan",
            key="generate_workout",
            use_container_width=True
        ):

            prompt = f"""
You are a responsible AI fitness and wellness assistant.

USER HEALTH PROFILE:

{get_profile_text()}

FITNESS LEVEL:

{fitness_level}

WORKOUT LOCATION:

{workout_location}

AVAILABLE EQUIPMENT:

{equipment}

FITNESS GOAL:

{workout_goal}

AVAILABLE DAILY TIME:

{workout_duration}

Create a practical 7-day workout plan.

INCLUDE:

1. Daily workout schedule.
2. Exercise names.
3. Sets and repetitions where appropriate.
4. Suggested exercise duration.
5. Warm-up exercises.
6. Cool-down and stretching.
7. Rest and recovery guidance.
8. Beginner-friendly alternatives.
9. Appropriate rest days.

SAFETY:

- Respect the user's fitness level.
- Avoid extreme exercise routines.
- Include recovery time.
- Consider stated medical conditions.
- Do not prescribe exercise as a treatment for disease.
- Recommend professional guidance before starting
  exercise when medical conditions make it necessary.
- Tell users to stop if they experience chest pain,
  dizziness, unusual breathlessness or other concerning symptoms.

Use clear headings and a day-by-day format.
"""

            result = show_gemini_result(prompt)

            if result:

                st.session_state.workout_plan_result = result

        # ----------------------------------------------------
        # DISPLAY WORKOUT PLAN
        # ----------------------------------------------------

        workout_result = st.session_state.get(
            "workout_plan_result"
        )

        if workout_result:

            st.divider()

            st.subheader(
                "📋 Your Personalized Workout Plan"
            )

            st.markdown(workout_result)

            st.divider()

            generate_pdf_download(
                result_key="workout_plan_result",
                filename="workout_plan.pdf",
                button_label="📄 Prepare Workout PDF",
                download_label="📥 Download Workout PDF"
            )

    # ========================================================
    # TAB 5: HEALTH PROGRESS TRACKER
    # ========================================================

    with tab5:

        st.header("📊 Health Progress Tracker")

        st.write(
            "Record your daily health progress and review "
            "your previous entries."
        )

        # ----------------------------------------------------
        # LOGIN CHECK
        # ----------------------------------------------------

        if not st.session_state.get(
            "logged_in",
            False
        ):

            st.warning(
                "Please log in to use the Progress Tracker."
            )

        else:

            progress_url = get_progress_api_url()

            # ------------------------------------------------
            # RECORD PROGRESS
            # ------------------------------------------------

            st.subheader(
                "📝 Record Today's Progress"
            )

            with st.form(
                "progress_form",
                clear_on_submit=False
            ):

                current_weight = st.number_input(
                    "Current Weight (kg)",
                    min_value=0.1,
                    max_value=500.0,
                    value=60.0,
                    step=0.1
                )

                calories_consumed = st.number_input(
                    "Calories Consumed",
                    min_value=0,
                    max_value=20000,
                    value=2000,
                    step=50
                )

                workout_completed = st.selectbox(
                    "Workout Completed?",
                    [
                        "Yes",
                        "No"
                    ]
                )

                submitted = st.form_submit_button(
                    "💾 Save Progress",
                    use_container_width=True
                )

            # ------------------------------------------------
            # SAVE PROGRESS TO SPRING BOOT
            # ------------------------------------------------

            if submitted:

                progress_data = {

                    "weight": current_weight,

                    "calories": calories_consumed,

                    "workoutCompleted": (
                        workout_completed == "Yes"
                    ),

                    "date": datetime.now().strftime(
                        "%Y-%m-%d"
                    )
                }

                api_session = get_api_session()

                if api_session is None:

                    st.error(
                        "Your login session is unavailable. "
                        "Please log in again."
                    )

                else:

                    try:

                        response = api_session.post(
                            progress_url,
                            json=progress_data,
                            timeout=30
                        )

                        if response.status_code in (200, 201):

                            st.success(
                                "✅ Your progress has been saved!"
                            )

                        elif response.status_code == 401:

                            handle_unauthorized()

                        else:

                            st.error(
                                "Unable to save your progress. "
                                f"Server returned "
                                f"{response.status_code}."
                            )

                            try:

                                st.caption(
                                    response.text[:1000]
                                )

                            except Exception:
                                pass

                    except requests.exceptions.Timeout:

                        st.error(
                            "The backend took too long to respond. "
                            "Please try again."
                        )

                    except requests.exceptions.ConnectionError:

                        st.error(
                            "Could not connect to the backend. "
                            "Please check your backend service."
                        )

                    except requests.exceptions.RequestException as e:

                        st.error(
                            f"Progress request failed: {e}"
                        )

            st.divider()

            # ------------------------------------------------
            # PROGRESS HISTORY
            # ------------------------------------------------

            st.subheader(
                "📈 Your Progress History"
            )

            if st.button(
                "🔄 Refresh Progress History",
                key="refresh_progress",
                use_container_width=True
            ):

                api_session = get_api_session()

                if api_session is None:

                    st.error(
                        "Your login session is unavailable. "
                        "Please log in again."
                    )

                else:

                    try:

                        response = api_session.get(
                            progress_url,
                            timeout=30
                        )

                        if response.status_code == 200:

                            progress_records = response.json()

                            # Support common API response formats.

                            if isinstance(
                                progress_records,
                                dict
                            ):

                                progress_records = (
                                    progress_records.get(
                                        "data",
                                        progress_records.get(
                                            "progress",
                                            progress_records.get(
                                                "records",
                                                []
                                            )
                                        )
                                    )
                                )

                            if (
                                isinstance(progress_records, list)
                                and progress_records
                            ):

                                df = pd.DataFrame(
                                    progress_records
                                )

                                st.success(
                                    f"Found {len(df)} progress records."
                                )

                                st.dataframe(
                                    df,
                                    use_container_width=True,
                                    hide_index=True
                                )

                                # --------------------------------
                                # WEIGHT PROGRESS CHART
                                # --------------------------------

                                if "weight" in df.columns:

                                    st.subheader(
                                        "⚖️ Weight Progress"
                                    )

                                    weight_df = df.copy()

                                    if "date" in weight_df.columns:

                                        weight_df["date"] = (
                                            pd.to_datetime(
                                                weight_df["date"],
                                                errors="coerce"
                                            )
                                        )

                                        weight_df = (
                                            weight_df.dropna(
                                                subset=["date"]
                                            )
                                            .sort_values("date")
                                            .set_index("date")
                                        )

                                    weight_df["weight"] = (
                                        pd.to_numeric(
                                            weight_df["weight"],
                                            errors="coerce"
                                        )
                                    )

                                    weight_df = weight_df.dropna(
                                        subset=["weight"]
                                    )

                                    if not weight_df.empty:

                                        st.line_chart(
                                            weight_df["weight"],
                                            y_label="Weight (kg)"
                                        )

                                # --------------------------------
                                # CALORIES CHART
                                # --------------------------------

                                if "calories" in df.columns:

                                    st.subheader(
                                        "🔥 Calorie History"
                                    )

                                    calorie_df = df.copy()

                                    calorie_df["calories"] = (
                                        pd.to_numeric(
                                            calorie_df["calories"],
                                            errors="coerce"
                                        )
                                    )

                                    calorie_df = calorie_df.dropna(
                                        subset=["calories"]
                                    )

                                    if not calorie_df.empty:

                                        st.bar_chart(
                                            calorie_df["calories"],
                                            y_label="Calories"
                                        )

                            elif isinstance(
                                progress_records,
                                list
                            ):

                                st.info(
                                    "You have not recorded any "
                                    "progress yet."
                                )

                            else:

                                st.warning(
                                    "The backend returned an "
                                    "unexpected progress response."
                                )

                        elif response.status_code == 401:

                            handle_unauthorized()

                        else:

                            st.error(
                                "Unable to retrieve progress history. "
                                f"Server returned "
                                f"{response.status_code}."
                            )

                    except requests.exceptions.Timeout:

                        st.error(
                            "The backend took too long to respond."
                        )

                    except requests.exceptions.ConnectionError:

                        st.error(
                            "Could not connect to the backend."
                        )

                    except requests.exceptions.RequestException as e:

                        st.error(
                            f"Unable to retrieve progress: {e}"
                        )

                    except ValueError:

                        st.error(
                            "The backend returned invalid JSON."
                        )

                    except Exception as e:

                        st.error(
                            f"Unable to load progress history: {e}"
                        )
