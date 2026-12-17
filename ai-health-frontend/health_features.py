import streamlit as st
import pandas as pd
import requests

from PIL import Image
from datetime import datetime

def show_health_features(
    tab1, tab2, tab3, tab4, tab5,
    JAVA_API_URL,
    get_gemini_response,
    input_image_setup,
    create_pdf,
):

# ============================================================
# TAB 1 — MEAL PLANNER
# ============================================================
    with tab1:
        st.subheader(
            "🍽️ Personalized Meal Planning"
        )
        user_input = st.text_area(
            "Additional Requirements (optional)"
        )
        col1, col2 = st.columns(2)
        with col1:
            st.write("### Your Health Profile")
            st.json(
                st.session_state.health_profile
            )
        if st.button(
            "Generate Personalized Meal Plan",
            type="primary"
        ):
            if not any(
                st.session_state.health_profile.values()
            ):
                st.warning(
                    "Please complete your health profile "
                    "in the sidebar first."
                )
            else:
                with st.spinner(
                    "Creating your personalized meal plan..."
                ):
                    
                    
                    prompt = f"""
                    Create a practical, personalized 7-day INDIAN meal plan.

                    USER HEALTH PROFILE
                    - Goals: {st.session_state.health_profile.get("goals", "")}
                    - Medical conditions: {st.session_state.health_profile.get("conditions", "")}
                    - Daily routine: {st.session_state.health_profile.get("routine", "")}
                    - Food preferences: {st.session_state.health_profile.get("preferences", "")}
                    - Dietary restrictions: {st.session_state.health_profile.get("restrictions", "")}
                    - Additional requirements: {user_input}

                    STRICT RULES — FOLLOW THESE FIRST:
                    1. Food must be Indian-style home cooking, using familiar Indian ingredients
                    and dishes. Do not produce a Western diet menu.
                    2. Respect the user's food preferences exactly. If vegetarian is listed,
                    every meal must be vegetarian. Do not include chicken, fish, meat,
                    seafood, eggs, or meat-based stock in a vegetarian plan.
                    3. Respect every dietary restriction. If no dairy is listed, exclude milk,
                    curd, paneer, cheese, ghee, butter, cream and whey protein.
                    If no oil is listed, use boiling, steaming, pressure cooking,
                    baking or a non-stick pan without added oil.
                    If no sugar is listed, do not add sugar, jaggery, honey or syrups.
                    4. Never silently change vegetarian to non-vegetarian, or ignore a restriction.
                    5. Use Indian staples and recipes, such as moong dal chilla, besan chilla,
                    vegetable poha, vegetable upma, idli with sambar, dal, rajma, chana,
                    sprouts, seasonal sabzi, millet or small portions of roti, and
                    vegetable khichdi where appropriate. Choose only options that fit
                    the user's actual restrictions and goals.
                    6. Use ingredients commonly available in India. Avoid turkey, salmon,
                    cod, asparagus, Brussels sprouts, avocado, edamame, kale and
                    other uncommon or unnecessary Western-diet ingredients.
                    7. Account for the user's medical conditions, but do not claim the plan
                    treats or cures a condition. For high blood pressure, avoid recommending
                    excessive salt or salty packaged foods.
                    8. Do not prescribe an extreme calorie deficit or promise rapid weight loss.
                    Calorie and protein estimates should be reasonable and clearly marked
                    as estimates. If essential information such as age, height, weight
                    or activity level is missing, explain that estimates are approximate.
                    9. Do not contradict the profile in the explanation, shopping list,
                    meal plan or summary.

                    OUTPUT FORMAT:
                    - Give a 7-day plan, Day 1 through Day 7.
                    - For each day include breakfast, mid-morning snack, lunch,
                    evening snack and dinner.
                    - Give practical portions and brief preparation instructions.
                    - Include estimated calories and protein where possible.
                    - Include a categorized Indian grocery list and simple preparation tips.
                    - Explain how the plan accommodates the user's stated preferences
                    and restrictions.
                    - Output in clear Markdown with headings and readable bullet points.
                    - Before finalizing, check every meal against every preference and
                    restriction. Replace any conflicting dish or ingredient.
                    """

                    response = get_gemini_response(
                        prompt
                    )
                    st.subheader(
                        "Your Personalized Meal Plan"
                    )
                    st.markdown(
                        response
                    )
                    # Create PDF
                    pdf_file = "meal_plan.pdf"
                    create_pdf(
                        response,
                        pdf_file
                    )
                    with open(
                        pdf_file,
                        "rb"
                    ) as f:
                        st.download_button(
                            label="Download Meal Plan as PDF",
                            data=f,
                            file_name="meal_plan.pdf",
                            mime="application/pdf"
                        )
    # ============================================================
    # TAB 2 — FOOD ANALYSIS
    # ============================================================
    with tab2:
        st.subheader(
            "🔍 Food Analysis"
        )
        uploaded_file = st.file_uploader(
            "Upload an image of your food",
            type=[
                "jpg",
                "jpeg",
                "png"
            ]
        )
        if uploaded_file is not None:
            image = Image.open(
                uploaded_file
            )
            st.image(
                image,
                caption="Uploaded Food Image",
                use_container_width=True
            )
            if st.button(
                "Analyze Food",
                type="primary"
            ):
                with st.spinner(
                    "Analyzing your food..."
                ):
                    image_data = input_image_setup(
                        uploaded_file
                    )
                    prompt = """
                    You are a nutrition analysis assistant.
                    Carefully examine the food image.
                    Identify visible food items.
                    For each item provide:
                    - Estimated portion size
                    - Approximate calories
                    - Protein
                    - Carbohydrates
                    - Fat
                    - Key micronutrients if identifiable
                    - Potential health benefits
                    - Possible dietary concerns
                    Then provide:
                    - Total estimated calories
                    - Overall nutritional assessment
                    - 1-2 practical improvement suggestions
                    Keep estimates realistic and clearly
                    identify them as estimates.
                    Present the answer using headings
                    and bullet points.
                    """
                    response = get_gemini_response(
                        prompt,
                        image_data
                    )
                    st.subheader(
                        "Food Analysis Results"
                    )
                    st.markdown(
                        response
                    )
    # ============================================================
    # TAB 3 — HEALTH INSIGHTS
    # ============================================================
    with tab3:
        st.subheader(
            "🧠 Health Insights"
        )
        health_query = st.text_input(
            "Ask any health/nutrition-related question",
            placeholder="e.g., How can I improve my gut health?"
        )
        if st.button(
            "Get Expert Insights",
            type="primary"
        ):
            if not health_query:
                st.warning(
                    "Please enter a health question."
                )
            else:
                with st.spinner(
                    "Researching your question..."
                ):
                    prompt = f"""
                    You are a health and nutrition information assistant.
                    User Question:
                    {health_query}
                    User Health Profile:
                    Goals:
                    {st.session_state.health_profile["goals"]}
                    Conditions:
                    {st.session_state.health_profile["conditions"]}
                    Routine:
                    {st.session_state.health_profile["routines"]}
                    Preferences:
                    {st.session_state.health_profile["preferences"]}
                    Restrictions:
                    {st.session_state.health_profile["restrictions"]}
                    Provide:
                    1. Clear explanation of the topic.
                    2. How it relates to the user's profile.
                    3. Practical recommendations.
                    4. Relevant precautions.
                    5. Suggested foods or lifestyle adjustments.
                    Keep the language simple and medically cautious.
                    Structure the response using headings
                    and bullet points.
                    """
                    response = get_gemini_response(
                        prompt
                    )
                    st.subheader(
                        "Health Insights"
                    )
                    st.markdown(
                        response
                    )
    # ============================================================
    # TAB 4 — WORKOUT PLANNER
    # ============================================================
    with tab4:
        st.subheader(
            "🏋️ AI Weekly Workout Generator"
        )
        fitness_level = st.selectbox(
            "Select Fitness Level",
            [
                "Beginner",
                "Intermediate",
                "Advanced"
            ]
        )
        workout_location = st.selectbox(
            "Workout Location",
            [
                "Home",
                "Gym"
            ]
        )
        equipment = st.selectbox(
            "Available Equipment",
            [
                "Bodyweight Only",
                "Dumbbells",
                "Full Gym Equipment"
            ]
        )
        workout_goal = st.selectbox(
            "Primary Goal",
            [
                "Fat Loss",
                "Muscle Gain",
                "General Fitness"
            ]
        )
        if st.button(
            "Generate Weekly Workout Plan",
            type="primary"
        ):
            with st.spinner(
                "Designing your AI workout program..."
            ):
                prompt = f"""
                Create a structured 7-day workout plan.
                Fitness Level:
                {fitness_level}
                Location:
                {workout_location}
                Equipment:
                {equipment}
                Goal:
                {workout_goal}
                Provide:
                1. Weekly split
                2. Daily exercise list
                3. Sets and reps
                4. Rest intervals
                5. Estimated workout duration
                6. Safety notes
                Format clearly using headings and bullet points.
                """
                response = get_gemini_response(
                    prompt
                )
                st.subheader(
                    "Your AI Weekly Workout Plan"
                )
                st.markdown(
                    response
                )
                pdf_file = "workout_plan.pdf"
                create_pdf(
                    response,
                    pdf_file
                )
                with open(
                    pdf_file,
                    "rb"
                ) as f:
                    st.download_button(
                        label="Download Workout Plan as PDF",
                        data=f,
                        file_name="workout_plan.pdf",
                        mime="application/pdf"
                    )
    # ============================================================
    # TAB 5 — PROGRESS TRACKING
    # ============================================================
    with tab5:
        st.subheader("📈 Health Progress Tracker")
        weight = st.number_input(
            "Current Weight (kg)",
            min_value=0.0,
            step=0.1
        )
        calories = st.number_input(
            "Calories Consumed Today",
            min_value=0,
            step=50
        )
        workout_done = st.selectbox(
            "Workout Completed Today?",
            [
                "Yes",
                "No"
            ]
        )
        # ========================================================
        # SAVE TODAY'S DATA
        # ========================================================
        if st.button(
            "Save Today's Data",
            type="primary"
        ):
            today = datetime.now().strftime("%Y-%m-%d")
            progress_data = {
                "date": today,
                "weight": weight,
                "calories": calories,
                "workoutCompleted": workout_done == "Yes"
            }
            try:
                response = st.session_state.api_session.post(
                    JAVA_API_URL,
                    json=progress_data,
                    timeout=120
                )
                if response.status_code in [200, 201]:
                    st.success(
                        "Today's progress saved successfully! ✅"
                    )
                elif response.status_code == 401:
                    st.error(
                        "Your session has expired. Please login again."
                    )
                    st.session_state.logged_in = False
                    st.rerun()
                else:
                    st.error(
                        f"Could not save progress. "
                        f"Status: {response.status_code}"
                    )
            except requests.exceptions.ConnectionError:
                st.error(
                    "Could not connect to the Spring Boot backend. "
                    "Make sure it is running on port 8080."
                )
            except Exception as e:
                st.error(
                    f"Something went wrong: {str(e)}"
                )
        # ========================================================
        # LOAD USER'S PROGRESS
        # ========================================================
        st.divider()
        st.subheader("Your Progress History")
        try:
            response = st.session_state.api_session.get(
                JAVA_API_URL,
                timeout=120
            )
            if response.status_code == 200:
                progress_list = response.json()
                if progress_list:
                    df = pd.DataFrame(progress_list)
                    # --------------------------------------------
                    # TABLE
                    # --------------------------------------------
                    st.dataframe(
                        df,
                        use_container_width=True
                    )
                    # --------------------------------------------
                    # WEIGHT PROGRESS
                    # --------------------------------------------
                    st.subheader("⚖️ Weight Progress")
                    if "date" in df.columns and "weight" in df.columns:
                        weight_df = df[
                            ["date", "weight"]
                        ].copy()
                        weight_df["date"] = pd.to_datetime(
                            weight_df["date"]
                        )
                        weight_df = weight_df.sort_values("date")
                        st.line_chart(
                            weight_df.set_index("date")["weight"]
                        )
                    # --------------------------------------------
                    # CALORIES
                    # --------------------------------------------
                    st.subheader("🔥 Calories Intake Trend")
                    if "date" in df.columns and "calories" in df.columns:
                        calories_df = df[
                            ["date", "calories"]
                        ].copy()
                        calories_df["date"] = pd.to_datetime(
                            calories_df["date"]
                        )
                        calories_df = calories_df.sort_values("date")
                        st.line_chart(
                            calories_df.set_index("date")["calories"]
                        )
                    # --------------------------------------------
                    # WORKOUT CONSISTENCY
                    # --------------------------------------------
                    st.subheader("🏋️ Workout Consistency")
                    if "workoutCompleted" in df.columns:
                        workout_percentage = (
                            df["workoutCompleted"].sum()
                            / len(df)
                        ) * 100
                        st.metric(
                            "Workout Consistency",
                            f"{workout_percentage:.2f}%"
                        )
                else:
                    st.info(
                        "No progress data available yet. "
                        "Start tracking today!"
                    )
            elif response.status_code == 401:
                st.error(
                    "Your session has expired. Please login again."
                )
                st.session_state.logged_in = False
                st.rerun()
            else:
                st.error(
                    f"Could not load progress. "
                    f"Status: {response.status_code}"
                )
        except requests.exceptions.ConnectionError:
            st.error(
                "Could not connect to the Spring Boot backend."
            )
        except Exception as e:
            st.error(
                f"Something went wrong: {str(e)}"
            )