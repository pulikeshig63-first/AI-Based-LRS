
import requests

url = "http://127.0.0.1:5000/api/recommend"

data = {
    "student_id": "student001",
    "mood": "confused",
    "top_n": 5,
    "student_profile": {
        "subject": "Python",
        "current_level": "Beginner",
        "recommendation_mode": "hybrid",
        "selected_topic": "Loops",
        "learning_goal": "I want to understand loops",
        "available_minutes": 40,
        "quiz_scores": {
            "Loops": 90,
            "Variables and Data Types": 90,
            "Conditional Statements": 45
        },
        "preferred_formats": ["Video", "Practice"]
    }
}

response = requests.post(url, json=data)

print("Status Code:", response.status_code)
print("Response:")
print(response.json())
