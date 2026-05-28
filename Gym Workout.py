from flask import Flask, render_template, request, jsonify, send_file, redirect, url_for, session
import json
import datetime
import random
import os
import hashlib
from functools import wraps

app = Flask(__name__)
app.secret_key = 'gym-tracker-secret-key-2024-change-this'

print("=" * 60)
print("GYM WORKOUT TRACKER - WEB APPLICATION")
print("=" * 60)


class DataManager:
    def __init__(self):
        self.workout_plans = {}
        self.user_profile = {}

    def load_json_file(self, filename, default=None):
        try:
            with open(filename, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return default if default is not None else {}
        except json.JSONDecodeError:
            return default if default is not None else {}

    def save_json_file(self, filename, data):
        try:
            with open(filename, 'w') as f:
                json.dump(data, f, indent=4)
            return True
        except Exception as e:
            print(f"Error saving file: {e}")
            return False

    def load_workout_plans(self):
        filename = "workout_plans.json"
        data = self.load_json_file(filename)
        if data:
            self.workout_plans = data
            return data
        default_plans = {
            "Chest Day": [
                {"exercise": "Bench Press", "sets": 3, "reps": 10, "muscle_group": "Chest"},
                {"exercise": "Incline Dumbbell Press", "sets": 3, "reps": 12, "muscle_group": "Chest"},
                {"exercise": "Cable Flyes", "sets": 3, "reps": 15, "muscle_group": "Chest"},
                {"exercise": "Push-ups", "sets": 3, "reps": 20, "muscle_group": "Chest"}
            ],
            "Leg Day": [
                {"exercise": "Squats", "sets": 4, "reps": 8, "muscle_group": "Legs"},
                {"exercise": "Leg Press", "sets": 3, "reps": 12, "muscle_group": "Legs"},
                {"exercise": "Lunges", "sets": 3, "reps": 12, "muscle_group": "Legs"},
                {"exercise": "Calf Raises", "sets": 4, "reps": 15, "muscle_group": "Legs"}
            ],
            "Back Day": [
                {"exercise": "Deadlifts", "sets": 4, "reps": 8, "muscle_group": "Back"},
                {"exercise": "Pull-ups", "sets": 3, "reps": 10, "muscle_group": "Back"},
                {"exercise": "Barbell Rows", "sets": 3, "reps": 12, "muscle_group": "Back"}
            ],
            "Shoulder Day": [
                {"exercise": "Overhead Press", "sets": 3, "reps": 10, "muscle_group": "Shoulders"},
                {"exercise": "Lateral Raises", "sets": 3, "reps": 15, "muscle_group": "Shoulders"},
                {"exercise": "Front Raises", "sets": 3, "reps": 12, "muscle_group": "Shoulders"}
            ],
            "Arm Day": [
                {"exercise": "Bicep Curls", "sets": 3, "reps": 12, "muscle_group": "Arms"},
                {"exercise": "Tricep Dips", "sets": 3, "reps": 15, "muscle_group": "Arms"},
                {"exercise": "Hammer Curls", "sets": 3, "reps": 12, "muscle_group": "Arms"}
            ]
        }
        self.save_json_file(filename, default_plans)
        self.workout_plans = default_plans
        return default_plans

    def load_user_profile(self, user_id="default"):
        filename = f"user_{user_id}_profile.json"
        data = self.load_json_file(filename)
        if data and isinstance(data, list) and data:
            self.user_profile = data[0]
            return data[0]
        default_profile = {
            "user_id": user_id,
            "join_date": datetime.datetime.now().strftime("%Y-%m-%d"),
            "goals": [],
            "workout_history": [],
            "statistics": {"total_workouts": 0, "streak": 0, "personal_records": []}
        }
        self.save_json_file(filename, [default_profile])
        self.user_profile = default_profile
        return default_profile

    def get_workout_history(self):
        return self.load_json_file("workout_log.json", [])

    def save_workout_history(self, history):
        return self.save_json_file("workout_log.json", history)

    def get_custom_plans(self):
        return self.load_json_file("custom_plans.json", [])

    def save_custom_plans(self, plans):
        return self.save_json_file("custom_plans.json", plans)


class GoalTracker:
    def calculate_progress(self, goal):
        try:
            total = goal['target'] - goal['start']
            current = goal['current'] - goal['start']
            if total == 0:
                percentage = 100 if current >= goal['target'] else 0
            else:
                percentage = (current / total * 100)
            percentage = max(0, min(100, percentage))
            deadline = datetime.datetime.strptime(goal['deadline'], "%Y-%m-%d")
            days_left = max(0, (deadline - datetime.datetime.now()).days)
            if percentage >= 100:
                status = "Achieved"
            elif percentage >= 75:
                status = "Almost There"
            elif percentage >= 50:
                status = "Good Progress"
            elif percentage >= 25:
                status = "Making Progress"
            else:
                status = "Getting Started"
            return {"percentage": round(percentage, 1), "days_left": days_left, "status": status}
        except:
            return {"percentage": 0, "days_left": 0, "status": "Error"}


class WorkoutAnalyzer:
    def __init__(self, history):
        self.history = history

    def get_total_stats(self):
        if not self.history:
            return {}
        total_sessions = len(self.history)
        total_volume = sum(s.get('volume', 0) for s in self.history)
        total_duration = sum(s.get('duration', 0) for s in self.history)
        total_sets = sum(s.get('sets', 0) for s in self.history)
        exercise_freq = {}
        for s in self.history:
            exercise = s.get('exercise', 'Unknown')
            exercise_freq[exercise] = exercise_freq.get(exercise, 0) + 1
        most_frequent = max(exercise_freq, key=exercise_freq.get) if exercise_freq else "None"
        return {
            "total_sessions": total_sessions,
            "total_volume": round(total_volume, 1),
            "total_duration": total_duration,
            "total_sets": total_sets,
            "avg_volume_per_session": round(total_volume / total_sessions, 1) if total_sessions > 0 else 0,
            "avg_duration_per_session": round(total_duration / total_sessions, 0) if total_sessions > 0 else 0,
            "most_frequent_exercise": most_frequent,
            "exercise_frequency": exercise_freq
        }

    def get_recent_stats(self, days=30):
        sorted_history = sorted(self.history, key=lambda x: x.get('timestamp', ''), reverse=True)
        recent = sorted_history[:days]
        return {
            "total_exercises": len(recent),
            "total_sets": sum(s.get('sets', 0) for s in recent),
            "total_volume": round(sum(s.get('volume', 0) for s in recent), 1),
            "total_duration": sum(s.get('duration', 0) for s in recent)
        }

    def get_trend(self):
        sorted_history = sorted(self.history, key=lambda x: x.get('timestamp', ''), reverse=True)
        recent = sorted_history[:30]
        if len(recent) >= 2:
            first_volume = recent[-1].get('volume', 0)
            last_volume = recent[0].get('volume', 0)
            if last_volume > first_volume:
                return "Improving"
            elif last_volume < first_volume:
                return "Declining"
            else:
                return "Stable"
        return "Not enough data"

    def get_streak(self):
        today = datetime.datetime.now()
        sorted_dates = sorted(set(s.get('timestamp', '')[:10] for s in self.history), reverse=True)
        streak = 0
        check_date = today.date()
        for date_str in sorted_dates:
            try:
                workout_date = datetime.datetime.strptime(date_str, "%Y-%m-%d").date()
                if (check_date - workout_date).days <= 1:
                    streak += 1
                    check_date = workout_date
                else:
                    break
            except:
                break
        return streak

    def get_weekly_workouts(self):
        today = datetime.datetime.now()
        week_start = today - datetime.timedelta(days=today.weekday())
        week_workouts = [s for s in self.history if
                         datetime.datetime.strptime(s.get('timestamp', '2000-01-01')[:10], "%Y-%m-%d") >= week_start]
        return len(week_workouts)

    def compare_sessions(self, s1, s2):
        vol1 = s1.get('volume', 0)
        vol2 = s2.get('volume', 0)
        volume_change = vol2 - vol1
        percentage_change = ((vol2 - vol1) / vol1 * 100) if vol1 > 0 else 0
        if volume_change > 0:
            trend = "Improving"
            trend_color = "success"
        elif volume_change < 0:
            trend = "Declining"
            trend_color = "danger"
        else:
            trend = "Stable"
            trend_color = "warning"
        return {
            "session1": {"exercise": s1.get('exercise'), "date": s1.get('timestamp', '')[:10], "volume": round(vol1, 1),
                         "duration": s1.get('duration', 0), "sets": s1.get('sets', 0)},
            "session2": {"exercise": s2.get('exercise'), "date": s2.get('timestamp', '')[:10], "volume": round(vol2, 1),
                         "duration": s2.get('duration', 0), "sets": s2.get('sets', 0)},
            "comparison": {"volume_change": round(volume_change, 1), "percentage_change": round(percentage_change, 1),
                           "trend": trend, "trend_color": trend_color}
        }


class BMICalculator:
    def calculate(self, weight, height):
        height_m = height / 100
        bmi = weight / (height_m ** 2)
        if bmi < 18.5:
            category, color, advice = "Underweight", "warning", "Consider consulting a nutritionist."
        elif bmi < 25:
            category, color, advice = "Normal Weight", "success", "Great job! Maintain your healthy lifestyle."
        elif bmi < 30:
            category, color, advice = "Overweight", "warning", "Focus on portion control and cardio."
        else:
            category, color, advice = "Obese", "danger", "Consult a healthcare provider."
        min_healthy = round(18.5 * (height_m ** 2), 1)
        max_healthy = round(24.9 * (height_m ** 2), 1)
        return {"bmi": round(bmi, 1), "category": category, "color": color, "advice": advice,
                "healthy_range": f"{min_healthy} - {max_healthy} kg"}


class MotivationEngine:
    def __init__(self):
        self.quotes = [
            "The only bad workout is the one that didn't happen!",
            "Strength doesn't come from what you can do. It comes from overcoming.",
            "The body achieves what the mind believes.",
            "Don't wish for a good body, work for it.",
            "Success isn't always about greatness. It's about consistency.",
            "The pain you feel today will be the strength you feel tomorrow.",
            "Push yourself because no one else is going to do it for you.",
            "Wake up with determination. Go to bed with satisfaction.",
            "It never gets easier. You just get stronger.",
            "Strive for progress, not perfection."
        ]

    def get_quote(self):
        return {"quote": random.choice(self.quotes)}


class ExportManager:
    def generate_report(self, history, profile):
        export_text = "=" * 60 + "\nGYM WORKOUT TRACKER - REPORT\n" + "=" * 60 + "\n\n"
        export_text += f"Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        export_text += f"User: {profile.get('user_id', 'Unknown')}\n\n"
        goals = profile.get("goals", [])
        if goals:
            export_text += "-" * 60 + "\nFITNESS GOALS\n" + "-" * 60 + "\n\n"
            gt = GoalTracker()
            for i, goal in enumerate(goals, 1):
                progress = gt.calculate_progress(goal)
                export_text += f"Goal #{i}: {goal['type'].replace('_', ' ').title()}\n"
                export_text += f"  Progress: {progress['percentage']}% - {progress['status']}\n"
                export_text += f"  Current: {goal['current']} / Target: {goal['target']}\n\n"
        export_text += "-" * 60 + f"\nWORKOUT SESSIONS (Total: {len(history)})\n" + "-" * 60 + "\n\n"
        sorted_history = sorted(history, key=lambda x: x.get('timestamp', ''), reverse=True)
        for i, session in enumerate(sorted_history, 1):
            export_text += f"Session #{i}\n"
            export_text += f"  Date: {session.get('timestamp', 'Unknown')}\n"
            export_text += f"  Exercise: {session.get('exercise', 'Unknown')}\n"
            export_text += f"  Sets: {session.get('sets', 0)}\n"
            export_text += f"  Volume: {session.get('volume', 0):.1f} kg\n"
            export_text += f"  Duration: {session.get('duration', 0)} min\n\n"
        if history:
            total_volume = sum(s.get('volume', 0) for s in history)
            export_text += "=" * 60 + "\nSUMMARY\n" + "=" * 60 + "\n"
            export_text += f"Total Sessions: {len(history)}\n"
            export_text += f"Total Volume: {total_volume:.1f} kg\n"
        filename = f"workout_report_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(filename, 'w') as f:
            f.write(export_text)
        return filename, export_text


# ========== USER AUTHENTICATION ==========

class UserAuth:
    def __init__(self):
        self.users_file = "users.json"

    def load_users(self):
        try:
            with open(self.users_file, 'r') as f:
                return json.load(f)
        except:
            return {}

    def save_users(self, users):
        with open(self.users_file, 'w') as f:
            json.dump(users, f, indent=4)

    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def register(self, username, email, password):
        users = self.load_users()
        if username in users:
            return False, "Username already exists"
        for user in users.values():
            if user.get('email') == email:
                return False, "Email already registered"
        users[username] = {
            "username": username,
            "email": email,
            "password": self.hash_password(password),
            "created": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "profile": {
                "join_date": datetime.datetime.now().strftime("%Y-%m-%d"),
                "goals": [],
                "statistics": {"total_workouts": 0, "streak": 0}
            }
        }
        self.save_users(users)
        return True, "Registration successful"

    def login(self, username, password):
        users = self.load_users()
        if username not in users:
            return False, "User not found"
        if users[username]["password"] != self.hash_password(password):
            return False, "Invalid password"
        return True, users[username]

    def get_profile(self, username):
        users = self.load_users()
        if username in users:
            return users[username].get("profile", {})
        return {}


# ========== INITIALIZE ==========

dm = DataManager()
gt = GoalTracker()
me = MotivationEngine()
bm = BMICalculator()
em = ExportManager()
ua = UserAuth()


# ========== DECORATOR ==========

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            return redirect(url_for('login_page'))
        return f(*args, **kwargs)

    return decorated_function


# ========== AUTH ROUTES ==========

@app.route('/login', methods=['GET', 'POST'])
def login_page():
    if request.method == 'POST':
        data = request.json
        username = data.get('username')
        password = data.get('password')
        success, result = ua.login(username, password)
        if success:
            session['username'] = username
            session['user_data'] = result
            return jsonify({"success": True, "message": "Login successful!", "redirect": "/"})
        else:
            return jsonify({"success": False, "message": result})
    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register_page():
    if request.method == 'POST':
        data = request.json
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        if len(username) < 3:
            return jsonify({"success": False, "message": "Username must be at least 3 characters"})
        if len(password) < 6:
            return jsonify({"success": False, "message": "Password must be at least 6 characters"})
        success, message = ua.register(username, email, password)
        if success:
            return jsonify({"success": True, "message": message, "redirect": "/login"})
        else:
            return jsonify({"success": False, "message": message})
    return render_template('register.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login_page'))


# ========== MAIN ROUTES (PROTECTED) ==========

@app.route('/')
@login_required
def index():
    username = session.get('username')
    history = dm.get_workout_history()
    analyzer = WorkoutAnalyzer(history)
    stats = analyzer.get_total_stats()
    total_workouts = stats.get("total_sessions", 0)
    total_volume = stats.get("total_volume", 0)
    sorted_history = sorted(history, key=lambda x: x.get('timestamp', ''), reverse=True)
    last_workout = sorted_history[0] if sorted_history else None
    return render_template('index.html', username=username, total_workouts=total_workouts, total_volume=total_volume,
                           last_workout=last_workout)


@app.route('/log_workout', methods=['GET', 'POST'])
@login_required
def log_workout():
    if request.method == 'POST':
        try:
            data = request.json
            exercise = data.get('exercise')
            sets = int(data.get('sets', 0))
            reps = data.get('reps', [])
            weights = data.get('weights', [])
            duration = float(data.get('duration', 0))
            notes = data.get('notes', '')
            if not exercise or sets == 0:
                return jsonify({"success": False, "message": "Invalid workout data"})
            volume = sum(r * w for r, w in zip(reps, weights))
            session = {
                "exercise": exercise, "sets": sets, "reps": reps, "weights": weights,
                "duration": duration, "notes": notes,
                "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "volume": volume, "avg_intensity": volume / sets if sets > 0 else 0
            }
            history = dm.get_workout_history()
            history.append(session)
            dm.save_workout_history(history)
            profile = dm.load_user_profile()
            if "statistics" not in profile:
                profile["statistics"] = {}
            profile["statistics"]["total_workouts"] = len(history)
            dm.save_json_file(f"user_{profile['user_id']}_profile.json", [profile])
            return jsonify({"success": True, "message": f"Logged: {exercise} ({sets} sets, {volume:.1f} kg volume)",
                            "session": session})
        except Exception as e:
            return jsonify({"success": False, "message": f"Error: {str(e)}"})
    plans = dm.load_workout_plans()
    return render_template('log_workout.html', plans=plans)


@app.route('/view_history')
@login_required
def view_history():
    history = dm.get_workout_history()
    exercise_filter = request.args.get('exercise', '')
    date_from = request.args.get('date_from', '')
    date_to = request.args.get('date_to', '')
    sorted_history = sorted(history, key=lambda x: x.get('timestamp', ''), reverse=True)
    if exercise_filter:
        sorted_history = [s for s in sorted_history if exercise_filter.lower() in s.get('exercise', '').lower()]
    if date_from:
        sorted_history = [s for s in sorted_history if s.get('timestamp', '')[:10] >= date_from]
    if date_to:
        sorted_history = [s for s in sorted_history if s.get('timestamp', '')[:10] <= date_to]
    all_exercises = list(set(s.get('exercise', '') for s in history))
    return render_template('view_history.html', history=sorted_history, exercises=all_exercises,
                           current_filter=exercise_filter)


@app.route('/api/delete_session/<int:index>', methods=['DELETE'])
@login_required
def delete_session(index):
    try:
        history = dm.get_workout_history()
        sorted_history = sorted(history, key=lambda x: x.get('timestamp', ''), reverse=True)
        if 0 <= index < len(sorted_history):
            session_to_delete = sorted_history[index]
            history.remove(session_to_delete)
            dm.save_workout_history(history)
            return jsonify({"success": True, "message": "Session deleted"})
        return jsonify({"success": False, "message": "Invalid index"})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)})


@app.route('/create_plan', methods=['GET', 'POST'])
@login_required
def create_plan():
    if request.method == 'POST':
        try:
            data = request.json
            category = data.get('category')
            exercises = data.get('exercises', [])
            difficulty = data.get('difficulty', 'Intermediate')
            if not category or not exercises:
                return jsonify({"success": False, "message": "Category and exercises are required"})
            plan = {
                "category": category, "difficulty": difficulty,
                "created_date": datetime.datetime.now().strftime("%Y-%m-%d"), "exercises": exercises,
                "warm_up": ["Dynamic Stretching (5 min)", "Light Cardio (10 min)"],
                "cool_down": ["Static Stretching (5-10 min)", "Deep Breathing (3 min)"]
            }
            custom_plans = dm.get_custom_plans()
            custom_plans.append(plan)
            dm.save_custom_plans(custom_plans)
            return jsonify({"success": True, "message": f"Created '{category}' plan with {len(exercises)} exercises"})
        except Exception as e:
            return jsonify({"success": False, "message": str(e)})
    plans = dm.get_custom_plans()
    default_plans = dm.load_workout_plans()
    return render_template('create_plan.html', plans=plans, default_plans=default_plans)


@app.route('/set_goal', methods=['GET', 'POST'])
@login_required
def set_goal():
    if request.method == 'POST':
        try:
            data = request.json
            goal_type = data.get('goal_type')
            target = float(data.get('target'))
            deadline = data.get('deadline')
            start = float(data.get('start', 0))
            valid_types = ["weight_loss", "strength_gain", "endurance", "muscle_gain", "flexibility", "consistency",
                           "custom"]
            if not goal_type or goal_type not in valid_types:
                return jsonify({"success": False, "message": "Invalid goal type"})
            goal = {"type": goal_type, "target": target, "current": start, "start": start, "deadline": deadline,
                    "created": datetime.datetime.now().strftime("%Y-%m-%d"), "updates": []}
            profile = dm.load_user_profile()
            profile["goals"] = profile.get("goals", [])
            profile["goals"].append(goal)
            dm.save_json_file(f"user_{profile['user_id']}_profile.json", [profile])
            return jsonify({"success": True,
                            "message": f"Set {goal_type.replace('_', ' ').title()} goal: {start} to {target} by {deadline}"})
        except Exception as e:
            return jsonify({"success": False, "message": str(e)})
    profile = dm.load_user_profile()
    goals = profile.get("goals", [])
    goals_with_progress = []
    for goal in goals:
        progress = gt.calculate_progress(goal)
        goals_with_progress.append({**goal, **progress})
    return render_template('set_goal.html', goals=goals_with_progress)


@app.route('/statistics')
@login_required
def statistics():
    profile = dm.load_user_profile()
    history = dm.get_workout_history()
    goals = profile.get("goals", [])
    goals_with_progress = []
    for goal in goals:
        progress = gt.calculate_progress(goal)
        goals_with_progress.append({**goal, **progress})
    analyzer = WorkoutAnalyzer(history)
    stats = analyzer.get_total_stats()
    return render_template('statistics.html', goals=goals_with_progress, stats=stats)


@app.route('/bmi_calculator', methods=['GET', 'POST'])
@login_required
def bmi_calculator():
    if request.method == 'POST':
        try:
            data = request.json
            weight = float(data.get('weight'))
            height = float(data.get('height'))
            result = bm.calculate(weight, height)
            return jsonify(result)
        except Exception as e:
            return jsonify({"error": str(e)})
    return render_template('bmi_calculator.html')


@app.route('/summary')
@login_required
def summary():
    history = dm.get_workout_history()
    if not history:
        return render_template('summary.html', summary=None)
    analyzer = WorkoutAnalyzer(history)
    recent_stats = analyzer.get_recent_stats(30)
    all_time_stats = analyzer.get_total_stats()
    sorted_history = sorted(history, key=lambda x: x.get('timestamp', ''), reverse=True)
    recent = sorted_history[:30]
    exercise_names = [s.get('exercise', '') for s in recent]
    most_common = max(set(exercise_names), key=exercise_names.count) if exercise_names else "None"
    trend = analyzer.get_trend()
    summary_data = {"recent": recent_stats, "all_time": all_time_stats, "most_frequent": most_common, "trend": trend}
    return render_template('summary.html', summary=summary_data)


@app.route('/compare_sessions')
@login_required
def compare_sessions():
    history = dm.get_workout_history()
    sorted_history = sorted(history, key=lambda x: x.get('timestamp', ''), reverse=True)
    recent = sorted_history[:20]
    return render_template('compare_sessions.html', sessions=recent)


@app.route('/api/compare_sessions', methods=['POST'])
@login_required
def api_compare_sessions():
    try:
        data = request.json
        session1_idx = int(data.get('session1'))
        session2_idx = int(data.get('session2'))
        history = dm.get_workout_history()
        sorted_history = sorted(history, key=lambda x: x.get('timestamp', ''), reverse=True)
        if 0 <= session1_idx < len(sorted_history) and 0 <= session2_idx < len(sorted_history):
            s1 = sorted_history[session1_idx]
            s2 = sorted_history[session2_idx]
            analyzer = WorkoutAnalyzer(history)
            result = analyzer.compare_sessions(s1, s2)
            return jsonify({"success": True, **result})
        return jsonify({"success": False, "message": "Invalid session selection"})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)})


@app.route('/motivation')
@login_required
def motivation():
    return jsonify(me.get_quote())


@app.route('/api/dashboard_stats')
@login_required
def dashboard_stats():
    try:
        profile = dm.load_user_profile()
        history = dm.get_workout_history()
        analyzer = WorkoutAnalyzer(history)
        return jsonify({
            "total_workouts": len(history),
            "total_volume": round(sum(s.get('volume', 0) for s in history), 1),
            "workouts_this_week": analyzer.get_weekly_workouts(),
            "streak": analyzer.get_streak(),
            "goals_count": len(profile.get("goals", []))
        })
    except Exception as e:
        return jsonify({"error": str(e)})


@app.route('/export')
@login_required
def export():
    try:
        history = dm.get_workout_history()
        profile = dm.load_user_profile()
        filename, content = em.generate_report(history, profile)
        return jsonify(
            {"success": True, "message": f"Report exported to {filename}", "filename": filename, "content": content})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)})


@app.route('/profile')
@login_required
def profile():
    username = session.get('username')
    profile_data = ua.get_profile(username)
    return render_template('profile.html', username=username, profile=profile_data)


@app.errorhandler(404)
def not_found_error(error):
    return render_template('404.html'), 404


@app.errorhandler(500)
def internal_error(error):
    return render_template('500.html'), 500


def main():
    print("\n" + "=" * 60)
    print("INITIALIZING GYM WORKOUT TRACKER")
    print("=" * 60)

    if not os.path.exists('templates'):
        os.makedirs('templates')
    if not os.path.exists('static'):
        os.makedirs('static')
        os.makedirs('static/css')
        os.makedirs('static/js')

    dm.load_workout_plans()
    dm.load_user_profile()

    print("\n" + "=" * 60)
    print("SERVER STARTING")
    print("=" * 60)
    print("URL: http://localhost:5000")
    print("Press Ctrl+C to stop")
    print("=" * 60)

    app.run(debug=True, host='0.0.0.0', port=5000)


if __name__ == "__main__":
    main()