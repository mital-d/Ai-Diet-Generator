import streamlit as st
from src.utils.nutrient_calculator import calculate_tdee, calculate_macros
from src.generators.meal_planner import MealPlanner
import pandas as pd
import os

def load_food_database(filepath="data/food_database.csv"):
    full_path = os.path.join(os.path.dirname(__file__), filepath)
    try:
        df = pd.read_csv(full_path)
        return df
    except:
        st.error("❌ Could not load food database.")
        return pd.DataFrame()

def main():
    st.title("🥗 AI Diet Plan Generator")

    with st.form("user_input_form"):
        age = st.number_input("Age", min_value=10, max_value=100, step=1)
        gender = st.selectbox("Gender", ["male", "female"])
        height_cm = st.number_input("Height (cm)", min_value=100.0, max_value=250.0)
        weight_kg = st.number_input("Weight (kg)", min_value=30.0, max_value=200.0)
        activity_level = st.selectbox("Activity Level", ["sedentary", "light", "moderate", "active", "very_active"])
        goal = st.selectbox("Goal", ["loss", "gain", "maintain"])
        diet_pref = st.selectbox("Diet Preference", ["none", "vegetarian", "vegan", "keto"])
        allergies_input = st.text_input("Food Allergies (comma-separated)", value="none")
        dislikes_input = st.text_input("Food Dislikes (comma-separated)", value="none")
        submitted = st.form_submit_button("Generate Plan")

    if submitted:
        allergies = [a.strip() for a in allergies_input.split(',') if a.strip() != 'none']
        dislikes = [d.strip() for d in dislikes_input.split(',') if d.strip() != 'none']

        user_data = {
            'age': age,
            'gender': gender,
            'height_cm': height_cm,
            'weight_kg': weight_kg,
            'activity_level': activity_level,
            'goal': goal,
            'diet_pref': diet_pref,
            'allergies': allergies,
            'dislikes': dislikes
        }

        tdee = calculate_tdee(age, gender, weight_kg, height_cm, activity_level)
        calorie_target, macro_targets = calculate_macros(tdee, goal)

        st.success(f"🎯 Calorie Target: {calorie_target:.0f} kcal")
        st.info(f"Macros → Protein: {macro_targets['protein']:.0f}g | Carbs: {macro_targets['carbs']:.0f}g | Fat: {macro_targets['fat']:.0f}g")

        food_db = load_food_database()
        if food_db.empty:
            st.stop()

        planner = MealPlanner(food_db, user_data)
        st.write("🧠 Generating your 7-day diet plan...")
        plan = planner.generate_plan(calorie_target, macro_targets)

        if plan:
            for day, meals in plan.items():
                st.subheader(day)
                for meal_type, meal_items in meals.items():
                    st.markdown(f"**{meal_type.capitalize()}**")
                    for item_name, qty in meal_items:
                        st.markdown(f"- {item_name} ({qty:.0f}g)")
        else:
            st.error("Could not generate a valid plan. Try adjusting your preferences.")

if __name__ == "__main__":
    main()
