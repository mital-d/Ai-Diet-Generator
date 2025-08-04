def calculate_bmr(age, gender, weight_kg, height_cm):
    # Mifflin-St Jeor Equation
    if gender == 'male':
        return (10 * weight_kg) + (6.25 * height_cm) - (5 * age) + 5
    else: # female
        return (10 * weight_kg) + (6.25 * height_cm) - (5 * age) - 161

def calculate_tdee(age, gender, weight_kg, height_cm, activity_level):
    bmr = calculate_bmr(age, gender, weight_kg, height_cm)

    activity_factors = {
        'sedentary': 1.2,
        'light': 1.375,
        'moderate': 1.55,
        'active': 1.725,
        'very_active': 1.9
    }

    factor = activity_factors.get(activity_level, 1.2) # Default to sedentary
    return bmr * factor

def calculate_macros(tdee, goal):
    calorie_target = tdee

    # Adjust calorie target based on goal
    if goal == 'loss':
        calorie_target -= 500 # Example: 500 kcal deficit for weight loss
    elif goal == 'gain':
        calorie_target += 300 # Example: 300 kcal surplus for weight gain

    # Define macro percentages (can be more sophisticated based on goal/diet_pref)
    if goal == 'loss':
        protein_percent = 0.35 # Higher protein for satiety and muscle preservation
        carb_percent = 0.40
        fat_percent = 0.25
    elif goal == 'gain':
        protein_percent = 0.30
        carb_percent = 0.50
        fat_percent = 0.20
    else: # maintain
        protein_percent = 0.25
        carb_percent = 0.50
        fat_percent = 0.25

    protein_g = (calorie_target * protein_percent) / 4 # 4 kcal/g protein
    carbs_g = (calorie_target * carb_percent) / 4     # 4 kcal/g carbs
    fat_g = (calorie_target * fat_percent) / 9         # 9 kcal/g fat

    return calorie_target, {'protein': protein_g, 'carbs': carbs_g, 'fat': fat_g}