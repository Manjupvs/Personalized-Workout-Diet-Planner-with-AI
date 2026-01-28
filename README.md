# 🏋️ AI-Powered Fitness & Diet Planner

A comprehensive personalized workout and diet planning system powered by AI/ML algorithms. This application creates customized fitness and nutrition plans based on individual user profiles, goals, and preferences.

## 🌟 Features

### Core Features
- **Personalized Workout Plans**: AI-generated weekly workout schedules based on:
  - Age, gender, height, weight
  - Fitness goals (weight loss, muscle gain, maintenance)
  - Available equipment (no equipment, dumbbells, full gym)
  - Available workout time
  
- **Custom Diet Plans**: Tailored meal plans considering:
  - Dietary preferences (vegetarian, non-vegetarian, vegan)
  - Budget constraints (low, medium, high)
  - Local food habits
  - Calorie and macro targets (protein, carbs, fats)

- **Progress Tracking**: 
  - Log daily weight
  - Track workout completion
  - Monitor calorie intake
  - Add personal notes

- **Smart Recommendations**:
  - BMI calculation and analysis
  - Fitness level assessment
  - Calorie adjustment suggestions
  - Workout intensity recommendations
  - Supplement suggestions

## 🚀 Tech Stack

### Backend
- **Python 3.8+**
- **Flask**: Web framework
- **SQLite**: Database for user data and progress tracking
- **Pandas**: Data manipulation
- **Scikit-learn**: Machine learning algorithms
- **NumPy**: Numerical computations

### Frontend
- **HTML5/CSS3**: Modern, responsive UI
- **JavaScript (Vanilla)**: Dynamic interactions
- **Responsive Design**: Mobile-friendly interface

## 📦 Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Step-by-Step Setup

1. **Clone or Download the Project**
```bash
cd fitness-planner
```

2. **Create Virtual Environment (Recommended)**
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

3. **Install Dependencies**
```bash
pip install -r requirements.txt
```

4. **Run the Application**
```bash
python app.py
```

5. **Access the Application**
Open your browser and navigate to:
```
http://localhost:5000
```

## 📁 Project Structure

```
fitness-planner/
│
├── app.py                  # Main Flask application with routes
├── ml_engine.py           # Advanced ML recommendation engine
├── requirements.txt       # Python dependencies
├── fitness_planner.db    # SQLite database (auto-created)
│
├── templates/
│   └── index.html        # Main frontend interface
│
└── README.md             # This file
```

## 🎯 How to Use

### 1. Profile Setup
- Navigate to the "Profile Setup" tab
- Fill in your personal information:
  - Name, Age, Gender
  - Height (cm), Weight (kg)
  - Fitness goal
  - Diet preference
  - Budget for food
  - Available workout time
  - Equipment access

### 2. Generate Plan
- Click "Generate My Personalized Plan"
- The AI will create:
  - Weekly workout schedule
  - Daily meal plans
  - Nutrition targets (calories, macros)
  - Personalized tips

### 3. Track Progress
- Go to "Track Progress" tab
- Log daily:
  - Current weight
  - Workout completion
  - Calories consumed
  - Personal notes
- View progress history

### 4. Adjust Plans
- The system analyzes your progress
- Provides recommendations for:
  - Calorie adjustments
  - Workout intensity changes
  - Diet modifications

## 🧠 AI/ML Features

### 1. Workout Recommendation Engine
- **Rule-based System**: Creates workout plans based on:
  - Fitness level (beginner/intermediate/advanced)
  - Available equipment
  - Time constraints
  - Specific goals

- **Exercise Database**: 
  - 100+ exercises categorized by:
    - Muscle groups
    - Difficulty level
    - Equipment requirements

### 2. Diet Planning System
- **Calorie Calculation**: 
  - BMR using Mifflin-St Jeor Equation
  - TDEE with activity multipliers
  - Goal-based adjustments

- **Macro Distribution**:
  - Protein: 1.6-2g per kg body weight
  - Optimal fat and carb ratios
  - Goal-specific adjustments

### 3. ML Recommendation Engine
- **User Clustering**: Groups similar users
- **Collaborative Filtering**: Learns from user progress
- **Predictive Analytics**:
  - Calorie adjustment predictions
  - Workout intensity recommendations
  - Progress trend analysis

### 4. Nutrition Optimizer
- **Meal Timing**: Optimizes calorie distribution
- **Water Intake**: Calculates based on body weight
- **Supplement Suggestions**: Based on goals and diet

## 📊 Database Schema

### Users Table
```sql
- id: Primary key
- name, age, gender
- height, weight
- goal, diet_preference
- budget, workout_time, equipment
- created_at
```

### Progress Table
```sql
- id: Primary key
- user_id: Foreign key
- date, weight
- workout_completed
- calories_consumed
- notes
```

### Plans Table
```sql
- id: Primary key
- user_id: Foreign key
- plan_type: 'workout' or 'diet'
- plan_data: JSON
- created_at
```

## 🔧 API Endpoints

### POST `/api/create_user`
Create a new user profile
```json
{
  "name": "John Doe",
  "age": 25,
  "gender": "male",
  "height": 175,
  "weight": 80,
  "goal": "muscle gain",
  "diet_preference": "non_veg",
  "budget": "medium",
  "workout_time": 60,
  "equipment": "gym"
}
```

### POST `/api/generate_plan`
Generate personalized workout and diet plans
- Returns: Workout plan + Diet plan with nutrition targets

### POST `/api/track_progress`
Log daily progress
```json
{
  "user_id": 1,
  "weight": 79.5,
  "workout_completed": true,
  "calories_consumed": 2500,
  "notes": "Great workout today!"
}
```

### GET `/api/get_progress/<user_id>`
Retrieve progress history (last 30 days)

### POST `/api/adjust_plan`
Get plan adjustment recommendations based on progress

## 🎨 Customization

### Adding New Exercises
Edit `app.py` → `WorkoutEngine` class → `workout_database`

### Adding New Foods
Edit `app.py` → `DietEngine` class → `food_database`

### Modifying Calorie Calculations
Edit `app.py` → `DietEngine.calculate_calories()` method

### Enhancing ML Models
Edit `ml_engine.py` → Add new features or algorithms

## 📈 Future Enhancements

### Planned Features
- [ ] Integration with fitness trackers (Fitbit, Apple Health)
- [ ] Recipe suggestions with detailed nutrition info
- [ ] Video tutorials for exercises
- [ ] Social features (share progress, challenges)
- [ ] Mobile app (React Native/Flutter)
- [ ] Advanced ML models (Neural Networks for better predictions)
- [ ] Meal prep shopping lists
- [ ] Integration with food delivery APIs
- [ ] Gamification (badges, streaks, achievements)
- [ ] Export plans to PDF

### ML Improvements
- [ ] Deep learning for image-based food tracking
- [ ] Sentiment analysis on progress notes
- [ ] Time series forecasting for weight prediction
- [ ] Reinforcement learning for adaptive plan adjustments

## 🐛 Troubleshooting

### Database Issues
If you encounter database errors:
```bash
# Delete the database and restart
rm fitness_planner.db
python app.py
```

### Port Already in Use
Change the port in `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Change 5000 to 5001
```

### Module Not Found Errors
Ensure all dependencies are installed:
```bash
pip install -r requirements.txt --upgrade
```

## 📝 Best Practices

### For Students/Developers
1. **Start Simple**: Begin with rule-based systems before adding ML
2. **Data Collection**: More user data = better ML predictions
3. **Version Control**: Use Git to track changes
4. **Testing**: Test with different user profiles
5. **Documentation**: Comment your code thoroughly

### For Users
1. **Consistency**: Track progress regularly
2. **Honesty**: Provide accurate information
3. **Patience**: Results take 4-6 weeks
4. **Adaptation**: Adjust based on how you feel
5. **Professional Advice**: Consult doctors for health concerns

## 🤝 Contributing

This is a student project and contributions are welcome!

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open-source and available for educational purposes.

## 👨‍💻 Developer Notes

### For Academic Presentations
- Highlight the AI/ML components
- Demonstrate the user journey
- Show database schema
- Explain algorithm choices
- Present test cases and results

### For Portfolio
- Deploy on Heroku/PythonAnywhere
- Add screenshots
- Create demo video
- Write case studies
- Document challenges and solutions

## 📞 Support

For questions or issues:
- Check the documentation above
- Review the code comments
- Test with sample data first
- Debug using browser console (F12)

## 🎓 Learning Resources

### Python & Flask
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Python for Data Science](https://www.python.org/)

### Machine Learning
- [Scikit-learn Tutorials](https://scikit-learn.org/stable/tutorial/index.html)
- [ML Crash Course](https://developers.google.com/machine-learning/crash-course)

### Fitness & Nutrition
- Understanding BMR and TDEE
- Macro calculations
- Exercise physiology basics

---

**Built with ❤️ for healthier lifestyles through technology**

**Version**: 1.0.0  
**Last Updated**: January 2026
