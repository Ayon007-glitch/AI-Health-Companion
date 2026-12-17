import streamlit as st
import pandas as pd
import requests
from PIL import Image
from datetime import datetime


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

    # --------------------------------------------------
    # COMMON HELPER FUNCTIONS
    # --------------------------------------------------

    def get_health_profile():
        return st.session_state.get(
            "health_profile",
            {
                "goals": "",
                "conditions": "",
                "routines": "",
                "preferences": "",
                "restrictions": ""
            }
        )

    def get_profile_text():
        profile = get_health_profile()

        return f"""
        Health Goals: {profile.get("goals", "")}
        Medical Conditions: {profile.get("conditions", "")}
        Daily Routine: {profile.get("routines", "")}
        Food Preferences: {profile.get("preferences", "")}
        Food Restrictions: {profile.get("restrictions", "")}
        """

    def show_gemini_result(prompt, image_data=None):
        """Call Gemini safely and display the result."""

        try:
            with st.spinner("Generating your personalized result..."):
                result = get_gemini_response(prompt, image_data)

            if not result:
                st.warning("No response was received. Please try again.")
                return None

            st.markdown(result)
            return result

        except Exception:
            st.error(
                "Something went wrong while generating the response. "
                "Please try again later."
            )
            return None

    def clear_login():
        st.session_state.logged_in = False
        st.session_state.user_name = ""
        st.session_state.user_email = ""

        if "api_session" in st.session_state:
            st.session_state.api_session.cookies.clear()

        st.warning("Your session has expired. Please log in again.")
        st.rerun()

    
# --------------------------------------------------
# TAB 1: MEAL PLANNER
# --------------------------------------------------

with tab1:

    st.header("🥗 Personalized Meal Planner")

    st.write(
        "Generate a personalized meal plan based on your "
        "health goals, food preferences, and restrictions."
    )

    # --------------------------------------------------
    # HEALTH PROFILE DISPLAY
    # --------------------------------------------------

    profile = get_health_profile()

    st.subheader("Your Health Profile")

    def display_profile_item(label, value):

        st.markdown(f"**{label}**")

        if value and str(value).strip():

            # Preserve every line entered by the user.
            st.text(str(value).strip())

        else:

            st.text("Not specified")

        st.write("")

    display_profile_item(
        "🎯 Goals",
        profile.get("goals")
    )

    display_profile_item(
        "🏥 Medical Conditions",
        profile.get("conditions")
    )

    display_profile_item(
        "🏃 Daily Routine",
        profile.get("routines")
    )

    display_profile_item(
        "🥗 Food Preferences",
        profile.get("preferences")
    )

    display_profile_item(
        "🚫 Food Restrictions",
        profile.get("restrictions")
    )

    st.divider()

    # --------------------------------------------------
    # MEAL PLAN SELECTION
    # --------------------------------------------------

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
            "Example: Include affordable meals "
            "and simple recipes."
        ),
        key="meal_requirements"
    )

    # --------------------------------------------------
    # GENERATE MEAL PLAN
    # --------------------------------------------------

    if st.button(
        "Generate Meal Plan",
        key="generate_meal_plan",
        use_container_width=True
    ):

        prompt = f"""
You are a helpful nutrition assistant.

Create a practical and personalized Indian meal plan.

USER HEALTH PROFILE:

Goals:
{profile.get("goals", "Not specified")}

Medical Conditions:
{profile.get("conditions", "Not specified")}

Daily Routine:
{profile.get("routines", "Not specified")}

Food Preferences:
{profile.get("preferences", "Not specified")}

Food Restrictions:
{profile.get("restrictions", "Not specified")}

MEAL PLAN TYPE:
{meal_type}

ADDITIONAL REQUIREMENTS:
{additional_requirements}

INSTRUCTIONS:

1. Create a detailed 7-day meal plan.
2. Include breakfast, lunch, evening snack, and dinner.
3. Suggest Indian foods and commonly available ingredients.
4. Respect all food preferences and dietary restrictions.
5. Consider the user's stated health conditions.
6. Include approximate calories and protein for each meal
   where reasonably possible.
7. Include daily estimated calorie and protein totals.
8. Provide simple preparation suggestions.
9. Keep the plan affordable and practical.
10. Avoid extreme dieting and unsafe calorie restrictions.
11. Do not make unsupported medical claims.
12. Clearly explain that medical conditions may require
    guidance from a qualified healthcare professional.

Use clear headings, readable tables, and organized sections.
"""

        with st.spinner("🥗 Generating your personalized meal plan..."):

            result = show_gemini_result(prompt)

            if result:

                st.session_state.meal_plan_result = result

    # --------------------------------------------------
    # DISPLAY GENERATED MEAL PLAN
    # --------------------------------------------------

    if st.session_state.get("meal_plan_result"):

        st.divider()

        st.subheader("📋 Your Generated Meal Plan")

        st.markdown(
            st.session_state.meal_plan_result
        )

        st.divider()

        # --------------------------------------------------
        # PDF GENERATION
        # --------------------------------------------------

        if st.button(
            "📄 Prepare Meal Plan PDF",
            key="prepare_meal_pdf",
            use_container_width=True
        ):

            try:

                pdf_path = "meal_plan.pdf"

                create_pdf(
                    st.session_state.meal_plan_result,
                    pdf_path
                )

                with open(pdf_path, "rb") as pdf_file:

                    st.download_button(
                        label="📥 Download Meal Plan PDF",
                        data=pdf_file.read(),
                        file_name="meal_plan.pdf",
                        mime="application/pdf",
                        key="download_meal_pdf",
                        use_container_width=True
                    )

            except Exception as e:

                st.error(
                    f"Unable to create the PDF: {e}"
                )


    # --------------------------------------------------
    # TAB 2: FOOD ANALYSIS
    # --------------------------------------------------

    with tab2:

        st.header("🍎 Food Image Analyzer")

        st.write(
            "Upload a food image to receive an estimated "
            "nutritional analysis."
        )

        uploaded_file = st.file_uploader(
            "Upload a food image",
            type=["jpg", "jpeg", "png"],
            key="food_image"
        )

        if uploaded_file is not None:

            try:
                image = Image.open(uploaded_file)

                st.image(
                    image,
                    caption="Uploaded Food Image",
                    use_container_width=True
                )

            except Exception:
                st.error("The uploaded image could not be opened.")
                uploaded_file = None

        if uploaded_file is not None:

            if st.button(
                "Analyze Food",
                key="analyze_food",
                use_container_width=True
            ):

                prompt = """
Analyze the food visible in the uploaded image.

Provide:

1. Possible food items identified.
2. Estimated portion size.
3. Approximate calories.
4. Approximate protein.
5. Approximate carbohydrates.
6. Approximate fats.
7. Important vitamins and minerals, if identifiable.
8. Whether the meal appears balanced.
9. Suggestions to improve its nutritional value.

IMPORTANT:

- Clearly state that nutritional values are estimates.
- Do not claim exact ingredient quantities from an image.
- Mention uncertainty if the food or portion size is unclear.
- Do not invent nutritional values when identification is uncertain.
- Keep the response easy to understand.
"""

                try:
                    image_data = input_image_setup(uploaded_file)

                    result = show_gemini_result(
                        prompt,
                        image_data
                    )

                    if result:
                        st.session_state.food_analysis_result = result

                except Exception:
                    st.error(
                        "Unable to analyze this image. "
                        "Please try another image."
                    )

        if st.session_state.get("food_analysis_result"):

            st.divider()
            st.subheader("Food Analysis Result")

            st.markdown(
                st.session_state.food_analysis_result
            )

    # --------------------------------------------------
    # TAB 3: HEALTH INSIGHTS
    # --------------------------------------------------

    with tab3:

        st.header("💡 Personal Health Insights")

        st.write(
            "Ask questions about nutrition, healthy habits, "
            "and general wellness."
        )

        health_question = st.text_area(
            "What would you like to know?",
            placeholder=(
                "Example: What are some healthy breakfast "
                "options for my goals?"
            ),
            key="health_question"
        )

        if st.button(
            "Get Health Insights",
            key="get_health_insights",
            use_container_width=True
        ):

            if not health_question.strip():

                st.warning("Please enter a question first.")

            else:

                prompt = f"""
You are a responsible AI health and wellness assistant.

USER HEALTH PROFILE:
{get_profile_text()}

USER QUESTION:
{health_question}

INSTRUCTIONS:

1. Answer the user's question clearly.
2. Consider their health profile.
3. Give practical and realistic suggestions.
4. Explain medical or nutrition terms simply.
5. Avoid diagnosing diseases.
6. Do not prescribe medicines or change medication doses.
7. Do not recommend stopping prescribed treatment.
8. If the question involves a medical condition,
   recommend consulting a qualified healthcare professional.
9. Be supportive, respectful, and easy to understand.

Provide an informative answer with suitable headings.
"""

                result = show_gemini_result(prompt)

                if result:
                    st.session_state.health_insights_result = result

    # --------------------------------------------------
    # TAB 4: WORKOUT PLANNER
    # --------------------------------------------------

    with tab4:

        st.header("🏋️ Personalized Workout Planner")

        st.write(
            "Create a workout plan based on your fitness level, "
            "goals, and available equipment."
        )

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

        if st.button(
            "Generate Workout Plan",
            key="generate_workout",
            use_container_width=True
        ):

            prompt = f"""
You are a responsible fitness and wellness assistant.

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

Include:

1. Daily workout schedule.
2. Exercise names.
3. Sets and repetitions where appropriate.
4. Suggested duration.
5. Warm-up exercises.
6. Cool-down and stretching.
7. Rest and recovery guidance.
8. Beginner-friendly alternatives where appropriate.

SAFETY:

- Respect the user's fitness level.
- Do not recommend extreme exercise routines.
- Include rest and recovery.
- Remind users to stop if they experience pain,
  dizziness, or unusual discomfort.
- Consider stated medical conditions and recommend
  professional advice before starting exercise
  when appropriate.

Use a clear day-by-day format.
"""

            result = show_gemini_result(prompt)

            if result:
                st.session_state.workout_plan_result = result

        if st.session_state.get("workout_plan_result"):

            st.divider()
            st.subheader("Your Workout Plan")

            if st.button(
                "Prepare Workout PDF",
                key="prepare_workout_pdf"
            ):

                try:
                    pdf_path = create_pdf(
                        st.session_state.workout_plan_result,
                        "workout_plan.pdf"
                    )

                    with open(pdf_path, "rb") as pdf_file:

                        st.download_button(
                            label="📥 Download Workout PDF",
                            data=pdf_file,
                            file_name="workout_plan.pdf",
                            mime="application/pdf",
                            key="download_workout_pdf"
                        )

                except Exception:
                    st.error(
                        "Unable to create the workout PDF. "
                        "Please try again."
                    )

    # --------------------------------------------------
    # TAB 5: PROGRESS TRACKER
    # --------------------------------------------------

    with tab5:

        st.header("📊 Health Progress Tracker")

        st.write(
            "Record your health progress and review "
            "your previous entries."
        )

        if not st.session_state.get("logged_in", False):

            st.warning(
                "Please log in to use the Progress Tracker."
            )

        else:

            st.subheader("Record Today's Progress")

            with st.form("progress_form"):

                current_weight = st.number_input(
                    "Current Weight (kg)",
                    min_value=0.0,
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
                    "Save Progress",
                    use_container_width=True
                )

            if submitted:

                if current_weight <= 0:

                    st.warning(
                        "Please enter a valid weight."
                    )

                else:

                    progress_data = {
                        "weight": current_weight,
                        "calories": calories_consumed,
                        "workoutCompleted": (
                            workout_completed == "Yes"
                        ),
                        "date": datetime.now().strftime("%Y-%m-%d")
                    }

                    try:

                        api_session = st.session_state.get(
                            "api_session"
                        )

                        if api_session is None:

                            st.error(
                                "Your login session is unavailable. "
                                "Please log in again."
                            )

                        else:

                            response = api_session.post(
                                f"{JAVA_API_URL}/api/progress",
                                json=progress_data,
                                timeout=30
                            )

                            if response.status_code in [200, 201]:

                                st.success(
                                    "Your progress has been saved!"
                                )

                            elif response.status_code == 401:

                                clear_login()

                            else:

                                st.error(
                                    "Unable to save progress. "
                                    f"Server returned status "
                                    f"{response.status_code}."
                                )

                    except requests.exceptions.Timeout:

                        st.error(
                            "The server took too long to respond. "
                            "Please try again."
                        )

                    except requests.exceptions.ConnectionError:

                        st.error(
                            "Could not connect to the backend. "
                            "Please try again later."
                        )

                    except Exception:

                        st.error(
                            "An unexpected error occurred "
                            "while saving your progress."
                        )

            st.divider()

            st.subheader("Your Progress History")

            if st.button(
                "Refresh Progress History",
                key="refresh_progress"
            ):

                try:

                    api_session = st.session_state.get(
                        "api_session"
                    )

                    if api_session is None:

                        st.error(
                            "Your login session is unavailable. "
                            "Please log in again."
                        )

                    else:

                        response = api_session.get(
                            f"{JAVA_API_URL}/api/progress",
                            timeout=30
                        )

                        if response.status_code == 200:

                            progress_records = response.json()

                            if isinstance(progress_records, dict):

                                progress_records = (
                                    progress_records.get(
                                        "data",
                                        progress_records.get(
                                            "progress",
                                            []
                                        )
                                    )
                                )

                            if progress_records:

                                if isinstance(progress_records, list):

                                    df = pd.DataFrame(
                                        progress_records
                                    )

                                    st.dataframe(
                                        df,
                                        use_container_width=True
                                    )

                                    # Weight chart
                                    if "weight" in df.columns:

                                        st.subheader(
                                            "Weight Progress"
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

                                        st.line_chart(
                                            weight_df["weight"]
                                        )

                                    # Calories chart
                                    if "calories" in df.columns:

                                        st.subheader(
                                            "Calorie History"
                                        )

                                        st.bar_chart(
                                            df["calories"]
                                        )

                                else:

                                    st.info(
                                        "No progress records "
                                        "were found."
                                    )

                            else:

                                st.info(
                                    "You have not recorded any "
                                    "progress yet."
                                )

                        elif response.status_code == 401:

                            clear_login()

                        else:

                            st.error(
                                "Unable to retrieve progress history. "
                                f"Server returned status "
                                f"{response.status_code}."
                            )

                except requests.exceptions.Timeout:

                    st.error(
                        "The server took too long to respond."
                    )

                except requests.exceptions.ConnectionError:

                    st.error(
                        "Could not connect to the backend."
                    )

                except Exception:

                    st.error(
                        "Unable to load your progress history."
                    )