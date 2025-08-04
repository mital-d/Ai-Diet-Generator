import pandas as pd
import random

class MealPlanner:
    def __init__(self, food_db, user_data):
        self.food_db = food_db
        self.user_data = user_data
        self.filtered_db = self._filter_food_db()

    def _filter_food_db(self):
        filtered = self.food_db.copy()

        # Apply dietary preferences
        if 'diet_pref' in self.user_data and self.user_data['diet_pref'] != 'none':
            if self.user_data['diet_pref'] == 'vegetarian':
                filtered = filtered[~filtered['dietary_tags'].str.contains('meat', case=False, na=False)]
            elif self.user_data['diet_pref'] == 'vegan':
                filtered = filtered[~filtered['dietary_tags'].str.contains('animal_product', case=False, na=False)]
            # Add more specific preference filters (keto, paleo, etc.)

        # Apply allergies
        if 'allergies' in self.user_data and self.user_data['allergies']:
            for allergy in self.user_data['allergies']:
                filtered = filtered[~filtered['allergens'].str.contains(allergy, case=False, na=False)]

        # Apply dislikes
        if 'dislikes' in self.user_data and self.user_data['dislikes']:
            for dislike in self.user_data['dislikes']:
                # Ensure 'food_name' column exists and is string type before applying .str.contains()
                if 'food_name' in filtered.columns and pd.api.types.is_string_dtype(filtered['food_name']):
                    filtered = filtered[~filtered['food_name'].str.contains(dislike, case=False, na=False)]


        return filtered

    def generate_plan(self, calorie_target, macro_targets, num_days=7):
        daily_plan = {}
        for day_num in range(num_days):
            day_name = f"Day {day_num + 1}"
            daily_plan[day_name] = self._generate_daily_meals(calorie_target, macro_targets)
        return daily_plan

    def _generate_daily_meals(self, calorie_target, macro_targets):
        # This is a very simplified meal generation.
        # A real AI would use optimization algorithms (e.g., linear programming)
        # or more advanced heuristic search to select meals that precisely
        # meet targets while maximizing variety and user satisfaction.

        meals = {
            'breakfast': [],
            'lunch': [],
            'dinner': [],
            'snack1': [],
            'snack2': []
        }

        # Distribute targets across meals (example distribution)
        meal_distribution = {
            'breakfast': {'calories': 0.25, 'protein': 0.25, 'carbs': 0.25, 'fat': 0.25},
            'lunch': {'calories': 0.35, 'protein': 0.35, 'carbs': 0.35, 'fat': 0.35},
            'dinner': {'calories': 0.30, 'protein': 0.30, 'carbs': 0.30, 'fat': 0.30},
            'snack1': {'calories': 0.05, 'protein': 0.05, 'carbs': 0.05, 'fat': 0.05},
            'snack2': {'calories': 0.05, 'protein': 0.05, 'carbs': 0.05, 'fat': 0.05}
        }

        for meal_type, ratios in meal_distribution.items():
            meal_cal_target = calorie_target * ratios['calories']
            # meal_macro_targets = { # Not directly used in this simplified version, but good for future
            #     'protein': macro_targets['protein'] * ratios['protein'],
            #     'carbs': macro_targets['carbs'] * ratios['carbs'],
            #     'fat': macro_targets['fat'] * ratios['fat']
            # }

            meal_foods = []
            current_calories = 0

            # Simple loop to add up to 2 items per meal for diversity
            for _ in range(2): 
                available_foods = self.filtered_db # Filtered food database

                # You might want to filter by meal type specific categories here
                # e.g., 'breakfast_foods', 'lunch_foods'

                if available_foods.empty:
                    break

                selected_food = available_foods.sample(n=1).iloc[0]

                # Calculate portion size based on remaining calories and a max for a single item
                if selected_food['calories'] > 0:
                    # Ensure we don't try to add more than the remaining calories for a sensible portion
                    portion_g = min(150.0, (meal_cal_target - current_calories) / (selected_food['calories'] / 100.0) if (selected_food['calories'] / 100.0) > 0 else 100)
                    portion_g = max(20.0, portion_g) # Minimum sensible portion
                else:
                    portion_g = 50.0 # Default if calories are zero or very low

                if portion_g > 0:
                    meal_foods.append((selected_food['food_name'], portion_g))
                    current_calories += selected_food['calories'] * (portion_g / 100.0)
                    # In a real system, you'd also track and adjust macros here

            meals[meal_type] = meal_foods

        return meals