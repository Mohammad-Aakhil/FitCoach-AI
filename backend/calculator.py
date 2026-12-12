"""BMI, TDEE, and Macro calculations using Mifflin-St Jeor equation."""


def calculate_bmi(weight_kg: float, height_cm: float) -> tuple[float, str]:
    """Returns (bmi_value, category)."""
    height_m = height_cm / 100
    bmi = round(weight_kg / (height_m ** 2), 1)

    if bmi < 18.5:
        category = "Underweight"
    elif bmi < 25:
        category = "Normal"
    elif bmi < 30:
        category = "Overweight"
    else:
        category = "Obese"

    return bmi, category


def calculate_bmr(weight_kg: float, height_cm: float, age: int, gender: str) -> float:
    """Mifflin-St Jeor equation for Basal Metabolic Rate."""
    if gender == "male":
        return 10 * weight_kg + 6.25 * height_cm - 5 * age + 5
    else:
        return 10 * weight_kg + 6.25 * height_cm - 5 * age - 161


def calculate_tdee(bmr: float, activity_level: float) -> float:
    """TDEE = BMR × activity multiplier."""
    return round(bmr * activity_level, 1)


def adjust_calories(tdee: float, goal: str) -> float:
    """Adjust calories based on fitness goal."""
    if goal == "cut":
        return round(tdee - 500)
    elif goal == "bulk":
        return round(tdee + 400)
    else:  # maintain
        return round(tdee)


def calculate_macros(daily_calories: float, goal: str) -> dict:
    """Calculate protein, carbs, fat in grams based on goal."""
    if goal == "cut":
        protein_pct, carbs_pct, fat_pct = 0.35, 0.35, 0.30
    elif goal == "bulk":
        protein_pct, carbs_pct, fat_pct = 0.30, 0.45, 0.25
    else:  # maintain
        protein_pct, carbs_pct, fat_pct = 0.30, 0.40, 0.30

    protein_g = round((daily_calories * protein_pct) / 4)
    carbs_g = round((daily_calories * carbs_pct) / 4)
    fat_g = round((daily_calories * fat_pct) / 9)

    return {"protein_g": protein_g, "carbs_g": carbs_g, "fat_g": fat_g}


def full_calculate(age: int, gender: str, weight_kg: float, height_cm: float,
                   activity_level: float, goal: str) -> dict:
    """Run all calculations and return a single result dict."""
    bmi, bmi_category = calculate_bmi(weight_kg, height_cm)
    bmr = calculate_bmr(weight_kg, height_cm, age, gender)
    tdee = calculate_tdee(bmr, activity_level)
    daily_calories = adjust_calories(tdee, goal)
    macros = calculate_macros(daily_calories, goal)

    return {
        "bmi": bmi,
        "bmi_category": bmi_category,
        "bmr": round(bmr, 1),
        "tdee": tdee,
        "daily_calories": daily_calories,
        "goal": goal,
        **macros,
    }
