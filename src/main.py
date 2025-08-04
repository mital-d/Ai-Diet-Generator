import pandas as pd
from utils.nutrient_calculator import calculate_tdee, calculate_macros
from generators.meal_planner import MealPlanner
import os # Added for path handling
import sys # Import the sys module

# --- Add these lines to explicitly handle module path ---
# Get the directory of the current script (main.py)
current_script_dir = os.path.dirname(os.path.abspath(__file__))
# Get the parent directory (which is the project root: ai-diet-generator)
project_root_dir = os.path.join(current_script_dir, os.pardir)
# Add the project root to sys.path if it's not already there
if project_root_dir not in sys.path:
    sys.path.insert(0, project_root_dir)
# --- End of added lines ---


def get_user_input():
    print("Welcome to the AI Diet Plan Generator!")
    age = int(input("Enter your age: "))
    gender = input("Enter your gender (male/female): ").lower()
    height_cm = float(input("Enter your height in cm: "))
    weight_kg = float(input("Enter your current weight in kg: "))
    activity_level = input("Enter your activity level (sedentary, light, moderate, active, very_active): ").lower()
    goal = input("Enter your goal (loss, gain, maintain): ").lower()
    diet_pref = input("Any dietary preferences (vegetarian, vegan, keto, none)? ").lower()
    
    # Handle comma-separated input for allergies and dislikes
    allergies_input = input("Any food allergies (comma-separated, e.g., 'dairy, nuts')? (Type 'none' if none): ").lower()
    allergies = [a.strip() for a in allergies_input.split(',') if a.strip() and a.strip() != 'none']
    
    dislikes_input = input("Any food dislikes (comma-separated, e.g., 'broccoli, olives')? (Type 'none' if none): ").lower()
    dislikes = [d.strip() for d in dislikes_input.split(',') if d.strip() and d.strip() != 'none']

    return {
        'age': age, 'gender': gender, 'height_cm': height_cm,
        'weight_kg': weight_kg, 'activity_level': activity_level,
        'goal': goal, 'diet_pref': diet_pref,
        'allergies': allergies,
        'dislikes': dislikes
    }

def load_food_database(filepath="data/food_database.csv"):
    # Construct the absolute path to the food_database.csv
    # This makes it work regardless of where main.py is run from
    # The sys.path modification above should also help, but this is good for robustness
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.abspath(os.path.join(script_dir, os.pardir))
    full_filepath = os.path.join(project_root, filepath)

    try:
        df = pd.read_csv(full_filepath)
        required_cols = ['food_name', 'calories', 'protein', 'carbs', 'fat', 'dietary_tags', 'allergens']
        if not all(col in df.columns for col in required_cols):
            raise ValueError(f"Food database missing required columns: {', '.join(required_cols)}")
        return df
    except FileNotFoundError:
        print(f"Error: Food database not found at {full_filepath}. Please ensure 'food_database.csv' is in the 'data' folder.")
        return pd.DataFrame() # Return empty DataFrame
    except pd.errors.EmptyDataError:
        print(f"Error: Food database '{full_filepath}' is empty. Please populate it.")
        return pd.DataFrame()
    except Exception as e:
        print(f"Error loading food database: {e}")
        return pd.DataFrame()

def main():
    user_data = get_user_input()
    
    # Calculate daily calorie and macro targets
    tdee = calculate_tdee(user_data['age'], user_data['gender'], user_data['weight_kg'], user_data['height_cm'], user_data['activity_level'])
    calorie_target, macro_targets = calculate_macros(tdee, user_data['goal'])

    print(f"\nCalculated Daily Calorie Target: {calorie_target:.0f} kcal")
    print(f"Calculated Macro Targets: Protein {macro_targets['protein']:.0f}g, Carbs {macro_targets['carbs']:.0f}g, Fat {macro_targets['fat']:.0f}g")

    food_db = load_food_database()
    if food_db.empty:
        print("Cannot proceed without a valid food database.")
        return

    meal_generator = MealPlanner(food_db, user_data)
    
    print("\nGenerating your diet plan for 7 days...")
    diet_plan = meal_generator.generate_plan(calorie_target, macro_targets)

    if diet_plan:
        for day, meals in diet_plan.items():
            print(f"\n--- {day} ---")
            total_day_cal = 0
            total_day_protein = 0
            total_day_carbs = 0
            total_day_fat = 0

            for meal_type, meal_items in meals.items():
                print(f"  {meal_type.capitalize()}:")
                for item_name, qty_g in meal_items:
                    # Find the nutritional info for the item
                    item_info_row = food_db[food_db['food_name'] == item_name]
                    if not item_info_row.empty:
                        item_info = item_info_row.iloc[0]
                        cal = item_info['calories'] * (qty_g / 100.0)
                        prot = item_info['protein'] * (qty_g / 100.0)
                        carb = item_info['carbs'] * (qty_g / 100.0)
                        fat = item_info['fat'] * (qty_g / 100.0)
                        
                        print(f"    - {item_name} ({qty_g:.0f}g) | Cal: {cal:.0f} | Prot: {prot:.0f}g | Carbs: {carb:.0f}g | Fat: {fat:.0f}g")
                        
                        total_day_cal += cal
                        total_day_protein += prot
                        total_day_carbs += carb
                        total_day_fat += fat
                    else:
                        print(f"    - Warning: '{item_name}' not found in food database. Skipping nutritional calculation for this item.")
            
            print(f"\n  Day Totals: Calories: {total_day_cal:.0f} | Protein: {total_day_protein:.0f}g | Carbs: {total_day_carbs:.0f}g | Fat: {total_day_fat:.0f}g")
            print(f"  Target for Day: Calories: {calorie_target:.0f} | Protein: {macro_targets['protein']:.0f}g | Carbs: {macro_targets['carbs']:.0f}g | Fat: {macro_targets['fat']:.0f}g")
    else:
        print("Could not generate a diet plan with the given constraints.")

if __name__ == "__main__":
    main()