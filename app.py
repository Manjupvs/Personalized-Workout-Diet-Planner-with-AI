from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
import sqlite3
import json
from datetime import datetime
import numpy as np

app = Flask(__name__)
CORS(app)

# Database initialization
def init_db():
    conn = sqlite3.connect('fitness_tracker.db')
    c = conn.cursor()
    
    # User profiles table
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  age INTEGER,
                  gender TEXT,
                  height INTEGER,
                  weight REAL,
                  goal TEXT,
                  activity_level TEXT,
                  diet_type TEXT,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    # Progress tracking table
    c.execute('''CREATE TABLE IF NOT EXISTS progress
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER,
                  weight REAL,
                  date DATE,
                  notes TEXT,
                  FOREIGN KEY (user_id) REFERENCES users(id))''')
    
    # Workout logs table
    c.execute('''CREATE TABLE IF NOT EXISTS workout_logs
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER,
                  exercise_name TEXT,
                  sets INTEGER,
                  reps INTEGER,
                  weight_used REAL,
                  date DATE,
                  FOREIGN KEY (user_id) REFERENCES users(id))''')
    
    conn.commit()
    conn.close()

# BMR Calculation using Mifflin-St Jeor Equation
def calculate_bmr(age, gender, height, weight):
    if gender.lower() == 'male':
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    else:
        bmr = 10 * weight + 6.25 * height - 5 * age - 161
    return round(bmr, 2)

# TDEE Calculation
def calculate_tdee(bmr, activity_level):
    multipliers = {
        'sedentary': 1.2,
        'light': 1.375,
        'moderate': 1.55,
        'active': 1.725,
        'very_active': 1.9
    }
    return round(bmr * multipliers.get(activity_level, 1.55), 2)

# Target calories based on goal
def calculate_target_calories(tdee, goal):
    if goal == 'weight_loss':
        return round(tdee - 500, 2)
    elif goal == 'muscle_gain':
        return round(tdee + 300, 2)
    return tdee

# Macro calculation
def calculate_macros(calories, goal):
    if goal == 'muscle_gain':
        protein_percent = 0.30
        fat_percent = 0.25
        carb_percent = 0.45
    elif goal == 'weight_loss':
        protein_percent = 0.35
        fat_percent = 0.30
        carb_percent = 0.35
    else:
        protein_percent = 0.25
        fat_percent = 0.30
        carb_percent = 0.45
    
    return {
        'protein': round((calories * protein_percent) / 4),
        'carbs': round((calories * carb_percent) / 4),
        'fat': round((calories * fat_percent) / 9)
    }

# Advanced workout plan generator
def generate_workout_plan(goal, workout_time, equipment, experience_level='beginner'):
    workout_library = {
        'weight_loss': {
            'beginner': [
                {
                    'day': 'Monday - Full Body HIIT',
                    'exercises': [
                        {'name': 'Warm-up: Jumping Jacks', 'sets': 1, 'reps': '5 min', 'rest': '30s'},
                        {'name': 'Burpees', 'sets': 3, 'reps': 10, 'rest': '60s'},
                        {'name': 'Mountain Climbers', 'sets': 3, 'reps': 20, 'rest': '45s'},
                        {'name': 'Squat Jumps', 'sets': 3, 'reps': 15, 'rest': '60s'},
                        {'name': 'Push-ups', 'sets': 3, 'reps': 12, 'rest': '45s'},
                        {'name': 'Plank', 'sets': 3, 'reps': '45s', 'rest': '30s'},
                        {'name': 'Cool-down Stretch', 'sets': 1, 'reps': '5 min', 'rest': '0s'}
                    ]
                },
                {
                    'day': 'Wednesday - Cardio & Core',
                    'exercises': [
                        {'name': 'Running/Jogging', 'sets': 1, 'reps': '20 min', 'rest': '0s'},
                        {'name': 'Bicycle Crunches', 'sets': 3, 'reps': 20, 'rest': '30s'},
                        {'name': 'Leg Raises', 'sets': 3, 'reps': 15, 'rest': '30s'},
                        {'name': 'Russian Twists', 'sets': 3, 'reps': 20, 'rest': '30s'},
                        {'name': 'High Knees', 'sets': 3, 'reps': '30s', 'rest': '45s'},
                        {'name': 'Stretching', 'sets': 1, 'reps': '10 min', 'rest': '0s'}
                    ]
                },
                {
                    'day': 'Friday - Total Body Circuit',
                    'exercises': [
                        {'name': 'Jump Rope', 'sets': 3, 'reps': '3 min', 'rest': '60s'},
                        {'name': 'Lunges', 'sets': 3, 'reps': '12 each leg', 'rest': '45s'},
                        {'name': 'Tricep Dips', 'sets': 3, 'reps': 12, 'rest': '45s'},
                        {'name': 'Wall Sits', 'sets': 3, 'reps': '60s', 'rest': '60s'},
                        {'name': 'Flutter Kicks', 'sets': 3, 'reps': 20, 'rest': '30s'},
                        {'name': 'Cool-down Walk', 'sets': 1, 'reps': '5 min', 'rest': '0s'}
                    ]
                }
            ]
        },
        'muscle_gain': {
            'beginner': [
                {
                    'day': 'Monday - Chest & Triceps',
                    'exercises': [
                        {'name': 'Warm-up: Light Cardio', 'sets': 1, 'reps': '5 min', 'rest': '0s'},
                        {'name': 'Bench Press', 'sets': 4, 'reps': '8-10', 'rest': '90s'},
                        {'name': 'Incline Dumbbell Press', 'sets': 3, 'reps': '10-12', 'rest': '60s'},
                        {'name': 'Cable Flyes', 'sets': 3, 'reps': '12-15', 'rest': '60s'},
                        {'name': 'Tricep Pushdowns', 'sets': 3, 'reps': 12, 'rest': '45s'},
                        {'name': 'Overhead Tricep Extension', 'sets': 3, 'reps': '10-12', 'rest': '45s'},
                        {'name': 'Stretching', 'sets': 1, 'reps': '5 min', 'rest': '0s'}
                    ]
                },
                {
                    'day': 'Wednesday - Back & Biceps',
                    'exercises': [
                        {'name': 'Warm-up: Rowing Machine', 'sets': 1, 'reps': '5 min', 'rest': '0s'},
                        {'name': 'Deadlifts', 'sets': 4, 'reps': '6-8', 'rest': '120s'},
                        {'name': 'Pull-ups/Lat Pulldown', 'sets': 3, 'reps': '8-10', 'rest': '60s'},
                        {'name': 'Barbell Rows', 'sets': 4, 'reps': 10, 'rest': '60s'},
                        {'name': 'Dumbbell Curls', 'sets': 3, 'reps': 12, 'rest': '45s'},
                        {'name': 'Hammer Curls', 'sets': 3, 'reps': 12, 'rest': '45s'},
                        {'name': 'Stretching', 'sets': 1, 'reps': '5 min', 'rest': '0s'}
                    ]
                },
                {
                    'day': 'Friday - Legs & Shoulders',
                    'exercises': [
                        {'name': 'Warm-up: Leg Swings', 'sets': 1, 'reps': '5 min', 'rest': '0s'},
                        {'name': 'Squats', 'sets': 4, 'reps': '8-10', 'rest': '120s'},
                        {'name': 'Leg Press', 'sets': 3, 'reps': 12, 'rest': '60s'},
                        {'name': 'Romanian Deadlifts', 'sets': 3, 'reps': 10, 'rest': '60s'},
                        {'name': 'Shoulder Press', 'sets': 4, 'reps': 10, 'rest': '60s'},
                        {'name': 'Lateral Raises', 'sets': 3, 'reps': 15, 'rest': '45s'},
                        {'name': 'Calf Raises', 'sets': 4, 'reps': 20, 'rest': '30s'}
                    ]
                }
            ]
        },
        'maintenance': {
            'beginner': [
                {
                    'day': 'Monday - Full Body Strength',
                    'exercises': [
                        {'name': 'Warm-up', 'sets': 1, 'reps': '5 min', 'rest': '0s'},
                        {'name': 'Squats', 'sets': 3, 'reps': 12, 'rest': '60s'},
                        {'name': 'Push-ups', 'sets': 3, 'reps': 15, 'rest': '45s'},
                        {'name': 'Dumbbell Rows', 'sets': 3, 'reps': '12 each', 'rest': '60s'},
                        {'name': 'Lunges', 'sets': 3, 'reps': '10 each', 'rest': '45s'},
                        {'name': 'Plank', 'sets': 3, 'reps': '60s', 'rest': '30s'}
                    ]
                },
                {
                    'day': 'Wednesday - Cardio & Core',
                    'exercises': [
                        {'name': 'Jogging', 'sets': 1, 'reps': '20 min', 'rest': '0s'},
                        {'name': 'Bicycle Crunches', 'sets': 3, 'reps': 20, 'rest': '30s'},
                        {'name': 'Leg Raises', 'sets': 3, 'reps': 15, 'rest': '30s'},
                        {'name': 'Mountain Climbers', 'sets': 3, 'reps': '30s', 'rest': '45s'},
                        {'name': 'Side Plank', 'sets': 3, 'reps': '30s each', 'rest': '30s'}
                    ]
                },
                {
                    'day': 'Friday - Upper Body',
                    'exercises': [
                        {'name': 'Warm-up', 'sets': 1, 'reps': '5 min', 'rest': '0s'},
                        {'name': 'Bench Press', 'sets': 3, 'reps': 12, 'rest': '60s'},
                        {'name': 'Pull-ups', 'sets': 3, 'reps': 8, 'rest': '60s'},
                        {'name': 'Shoulder Press', 'sets': 3, 'reps': 12, 'rest': '60s'},
                        {'name': 'Bicep Curls', 'sets': 3, 'reps': 12, 'rest': '45s'},
                        {'name': 'Tricep Extensions', 'sets': 3, 'reps': 12, 'rest': '45s'}
                    ]
                }
            ]
        }
    }
    
    return workout_library.get(goal, {}).get(experience_level, workout_library['maintenance']['beginner'])

# Meal plan generator
def generate_meal_plan(diet_type, cuisine, calories, macros, budget):
    meal_database = {
        'vegetarian': {
            'indian': {
                'low': {
                    'breakfast': {
                        'name': 'Vegetable Poha with Sprouts',
                        'items': ['Poha (150g)', 'Mixed vegetables (100g)', 'Moong sprouts (50g)', 'Peanuts (20g)', 'Green tea'],
                        'calories': round(calories * 0.25),
                        'protein': round(macros['protein'] * 0.20),
                        'carbs': round(macros['carbs'] * 0.30),
                        'fat': round(macros['fat'] * 0.20)
                    },
                    'lunch': {
                        'name': 'Dal, Roti, Sabzi & Curd',
                        'items': ['2 Whole wheat roti (120g)', 'Moong dal (150g)', 'Seasonal vegetable curry', 'Curd (100g)', 'Salad'],
                        'calories': round(calories * 0.35),
                        'protein': round(macros['protein'] * 0.35),
                        'carbs': round(macros['carbs'] * 0.40),
                        'fat': round(macros['fat'] * 0.30)
                    },
                    'snack': {
                        'name': 'Banana Smoothie',
                        'items': ['1 Banana', 'Peanut butter (1 tbsp)', 'Milk (200ml)', 'Oats (30g)'],
                        'calories': round(calories * 0.15),
                        'protein': round(macros['protein'] * 0.15),
                        'carbs': round(macros['carbs'] * 0.15),
                        'fat': round(macros['fat'] * 0.20)
                    },
                    'dinner': {
                        'name': 'Chickpea Curry with Roti',
                        'items': ['Chickpea curry (200g)', '2 Roti', 'Spinach sabzi', 'Cucumber salad'],
                        'calories': round(calories * 0.25),
                        'protein': round(macros['protein'] * 0.30),
                        'carbs': round(macros['carbs'] * 0.15),
                        'fat': round(macros['fat'] * 0.30)
                    }
                },
                'medium': {
                    'breakfast': {
                        'name': 'Paneer Paratha with Curd',
                        'items': ['2 Paneer paratha', 'Curd (150g)', 'Mixed pickle', 'Green tea'],
                        'calories': round(calories * 0.25),
                        'protein': round(macros['protein'] * 0.25),
                        'carbs': round(macros['carbs'] * 0.25),
                        'fat': round(macros['fat'] * 0.25)
                    },
                    'lunch': {
                        'name': 'Paneer Butter Masala with Rice',
                        'items': ['Paneer (150g)', 'Brown rice (150g)', 'Dal', 'Raita', 'Salad'],
                        'calories': round(calories * 0.35),
                        'protein': round(macros['protein'] * 0.40),
                        'carbs': round(macros['carbs'] * 0.35),
                        'fat': round(macros['fat'] * 0.35)
                    },
                    'snack': {
                        'name': 'Protein Shake & Nuts',
                        'items': ['Whey protein (30g)', 'Almonds (30g)', 'Banana', 'Milk (250ml)'],
                        'calories': round(calories * 0.15),
                        'protein': round(macros['protein'] * 0.20),
                        'carbs': round(macros['carbs'] * 0.15),
                        'fat': round(macros['fat'] * 0.20)
                    },
                    'dinner': {
                        'name': 'Tofu Tikka with Quinoa',
                        'items': ['Tofu (200g)', 'Quinoa (100g)', 'Grilled vegetables', 'Mint chutney'],
                        'calories': round(calories * 0.25),
                        'protein': round(macros['protein'] * 0.15),
                        'carbs': round(macros['carbs'] * 0.25),
                        'fat': round(macros['fat'] * 0.20)
                    }
                }
            }
        },
        'non_vegetarian': {
            'indian': {
                'medium': {
                    'breakfast': {
                        'name': 'Egg Bhurji with Toast',
                        'items': ['3 Eggs', '2 Whole wheat toast', 'Tomatoes & onions', 'Green tea'],
                        'calories': round(calories * 0.25),
                        'protein': round(macros['protein'] * 0.30),
                        'carbs': round(macros['carbs'] * 0.25),
                        'fat': round(macros['fat'] * 0.25)
                    },
                    'lunch': {
                        'name': 'Chicken Curry with Rice',
                        'items': ['Chicken breast (200g)', 'Brown rice (150g)', 'Dal', 'Raita', 'Salad'],
                        'calories': round(calories * 0.35),
                        'protein': round(macros['protein'] * 0.45),
                        'carbs': round(macros['carbs'] * 0.35),
                        'fat': round(macros['fat'] * 0.30)
                    },
                    'snack': {
                        'name': 'Boiled Eggs & Fruit',
                        'items': ['2 Boiled eggs', 'Apple', 'Walnuts (20g)'],
                        'calories': round(calories * 0.15),
                        'protein': round(macros['protein'] * 0.15),
                        'carbs': round(macros['carbs'] * 0.15),
                        'fat': round(macros['fat'] * 0.20)
                    },
                    'dinner': {
                        'name': 'Grilled Fish with Vegetables',
                        'items': ['Fish fillet (200g)', 'Roasted vegetables', '1 Roti', 'Green salad'],
                        'calories': round(calories * 0.25),
                        'protein': round(macros['protein'] * 0.10),
                        'carbs': round(macros['carbs'] * 0.25),
                        'fat': round(macros['fat'] * 0.25)
                    }
                }
            }
        },
        'vegan': {
            'indian': {
                'medium': {
                    'breakfast': {
                        'name': 'Oats Chilla with Tofu',
                        'items': ['Oats (100g)', 'Tofu scramble (100g)', 'Vegetables', 'Almond milk'],
                        'calories': round(calories * 0.25),
                        'protein': round(macros['protein'] * 0.25),
                        'carbs': round(macros['carbs'] * 0.30),
                        'fat': round(macros['fat'] * 0.20)
                    },
                    'lunch': {
                        'name': 'Rajma Chawal Bowl',
                        'items': ['Rajma (200g)', 'Brown rice (150g)', 'Mixed vegetables', 'Salad'],
                        'calories': round(calories * 0.35),
                        'protein': round(macros['protein'] * 0.35),
                        'carbs': round(macros['carbs'] * 0.35),
                        'fat': round(macros['fat'] * 0.30)
                    },
                    'snack': {
                        'name': 'Hummus with Veggies',
                        'items': ['Hummus (100g)', 'Carrot & cucumber sticks', 'Almonds (30g)', 'Orange'],
                        'calories': round(calories * 0.15),
                        'protein': round(macros['protein'] * 0.15),
                        'carbs': round(macros['carbs'] * 0.15),
                        'fat': round(macros['fat'] * 0.25)
                    },
                    'dinner': {
                        'name': 'Lentil Curry with Quinoa',
                        'items': ['Mixed lentil curry (200g)', 'Quinoa (100g)', 'Stir-fried vegetables', 'Salad'],
                        'calories': round(calories * 0.25),
                        'protein': round(macros['protein'] * 0.25),
                        'carbs': round(macros['carbs'] * 0.20),
                        'fat': round(macros['fat'] * 0.25)
                    }
                }
            }
        }
    }
    
    # Get meal plan based on preferences
    diet_plan = meal_database.get(diet_type, {}).get(cuisine, {}).get(budget, {})
    
    # If specific combination not found, use defaults
    if not diet_plan:
        diet_plan = meal_database['vegetarian']['indian']['medium']
    
    return diet_plan

# API Endpoints
@app.route('/api/calculate', methods=['POST'])
def calculate_plan():
    try:
        data = request.json
        
        # Extract user data
        age = data.get('age')
        gender = data.get('gender')
        height = data.get('height')
        weight = data.get('weight')
        goal = data.get('goal')
        activity_level = data.get('activityLevel')
        workout_time = data.get('workoutTime')
        equipment = data.get('equipment', [])
        diet_type = data.get('diet')
        budget = data.get('budget')
        cuisine = data.get('cuisine')
        
        # Calculate nutritional requirements
        bmr = calculate_bmr(age, gender, height, weight)
        tdee = calculate_tdee(bmr, activity_level)
        target_calories = calculate_target_calories(tdee, goal)
        macros = calculate_macros(target_calories, goal)
        
        # Generate plans
        workout_plan = generate_workout_plan(goal, workout_time, equipment)
        meal_plan = generate_meal_plan(diet_type, cuisine, target_calories, macros, budget)
        
        # Calculate BMI
        bmi = round(weight / ((height / 100) ** 2), 1)
        
        # Prepare response
        response = {
            'stats': {
                'bmi': bmi,
                'bmr': bmr,
                'tdee': tdee,
                'targetCalories': target_calories,
                'macros': macros
            },
            'workoutPlan': workout_plan,
            'mealPlan': meal_plan,
            'recommendations': generate_recommendations(bmi, goal, age)
        }
        
        return jsonify(response)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 400

def generate_recommendations(bmi, goal, age):
    recommendations = []
    
    if bmi < 18.5:
        recommendations.append('Your BMI indicates you are underweight. Focus on calorie-dense, nutritious foods.')
    elif bmi > 25:
        recommendations.append('Your BMI indicates you are overweight. Combine cardio with strength training.')
    
    if goal == 'muscle_gain':
        recommendations.append('Ensure adequate protein intake (1.6-2.2g per kg body weight).')
        recommendations.append('Progressive overload is key - gradually increase weights.')
    elif goal == 'weight_loss':
        recommendations.append('Maintain a consistent calorie deficit but don\'t go below your BMR.')
        recommendations.append('Include both cardio and resistance training for best results.')
    
    if age > 40:
        recommendations.append('Include mobility and flexibility exercises in your routine.')
        recommendations.append('Focus on joint-friendly exercises and proper warm-up.')
    
    recommendations.append('Stay hydrated - aim for 3-4 liters of water daily.')
    recommendations.append('Get 7-9 hours of quality sleep for optimal recovery.')
    
    return recommendations

@app.route('/api/save_user', methods=['POST'])
def save_user():
    try:
        data = request.json
        conn = sqlite3.connect('fitness_tracker.db')
        c = conn.cursor()
        
        c.execute('''INSERT INTO users (age, gender, height, weight, goal, activity_level, diet_type)
                     VALUES (?, ?, ?, ?, ?, ?, ?)''',
                  (data['age'], data['gender'], data['height'], data['weight'],
                   data['goal'], data['activityLevel'], data['diet']))
        
        user_id = c.lastrowid
        conn.commit()
        conn.close()
        
        return jsonify({'user_id': user_id, 'message': 'User saved successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/log_progress', methods=['POST'])
def log_progress():
    try:
        data = request.json
        conn = sqlite3.connect('fitness_tracker.db')
        c = conn.cursor()
        
        c.execute('''INSERT INTO progress (user_id, weight, date, notes)
                     VALUES (?, ?, ?, ?)''',
                  (data['user_id'], data['weight'], data['date'], data.get('notes', '')))
        
        conn.commit()
        conn.close()
        
        return jsonify({'message': 'Progress logged successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/get_progress/<int:user_id>', methods=['GET'])
def get_progress(user_id):
    try:
        conn = sqlite3.connect('fitness_tracker.db')
        c = conn.cursor()
        
        c.execute('SELECT * FROM progress WHERE user_id = ? ORDER BY date DESC', (user_id,))
        rows = c.fetchall()
        
        progress_data = []
        for row in rows:
            progress_data.append({
                'id': row[0],
                'weight': row[2],
                'date': row[3],
                'notes': row[4]
            })
        
        conn.close()
        return jsonify(progress_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/')
def index():
    with open('/home/claude/fitness_planner.html', 'r') as f:
        html_content = f.read()
    return render_template_string(html_content)

if __name__ == '__main__':
    init_db()
    print("🏋️ Fitness & Diet Planner API Server")
    print("=" * 50)
    print("Initializing database...")
    print("Server starting on http://localhost:5000")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)